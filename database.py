import psycopg2

import config
from lib.data_models import SensorDataRow
from lib.enums import House, Source
from datetime import datetime, timedelta, timezone

# Get every column of sensor_data_virtual for the boards we want
SQL = """
SELECT id, cmd, retain, qos, dup, length, payload, topic, "time", "createdAt", "updatedAt"
FROM sensor_data_virtual
WHERE "time" >= %s AND "time" < %s
  AND payload->>'asset_uid' = ANY(%s)
"""


def query_db(db_url, uids, sensor_type, start, end):
    conn = psycopg2.connect(db_url)
    cur = conn.cursor()
    cur.execute(SQL, (start, end, uids))
    rows = [SensorDataRow(*r) for r in cur.fetchall()]
    conn.close()

    # Use the sensor metadata to pull the right values out of each row
    readings = []
    for row in rows:
        readings += config.SENSOR_CONFIG.parse(row, sensor_type)
    return readings


def fetch_readings(sensor_type, start, end):
    """Get readings from both databases between start and end."""
    house_a_uids = config.SENSOR_CONFIG.asset_uids(sensor_type, House.A)
    house_b_uids = config.SENSOR_CONFIG.asset_uids(sensor_type, House.B)

    # Database A contains House A data and shared House B data after sharing started.
    readings = query_db(
        config.DB_A_URL, house_a_uids + house_b_uids, sensor_type, start, end
    )
    for r in readings:
        if r.house == House.A:
            r.source = Source.DATABASE_A
        else:
            r.source = Source.SHARED_IN_DATABASE_A

    # House B data before sharing started is only available in database B.
    sharing_start = config.SHARING_START or end
    if house_b_uids and start < sharing_start:
        try:
            old = query_db(
                config.DB_B_URL,
                house_b_uids,
                sensor_type,
                start,
                min(end, sharing_start),
            )
            for r in old:
                r.source = Source.DATABASE_B
            readings += old
        except Exception as e:
            print("Could not reach database B:", e)

    # Keep everything sorted by time 
    readings.sort(key=lambda r: r.row.time)
    return readings


# Cache of the last fetch for each sensor type:
CACHE = {}
CACHE_MAX_AGE = timedelta(minutes=5)


def get_readings(sensor_type, start, end):
    """Same as fetch_readings, but reuses the last result if it is less than
    5 minutes old and already covers the requested time window."""
    now = datetime.now(timezone.utc)
    cached = CACHE.get(sensor_type)

    if cached:
        fresh = now - cached["fetched_at"] < CACHE_MAX_AGE
        covers = cached["start"] <= start and end <= cached["end"] + CACHE_MAX_AGE
        if fresh and covers:
            print(f"Cache hit for {sensor_type.value}")
            return [r for r in cached["readings"] if start <= r.row.time < end]

    print(f"Querying NeonDB for {sensor_type.value}")
    readings = fetch_readings(sensor_type, start, end)
    CACHE[sensor_type] = {"fetched_at": now, "start": start, "end": end, "readings": readings}
    return readings

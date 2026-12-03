import json
from dataclasses import dataclass, field
from datetime import datetime
from lib.enums import House, SensorType, Source


@dataclass
class SensorDataRow:
    """One row of the sensor_data_virtual table"""
    id: int
    cmd: str
    retain: bool
    qos: int
    dup: bool
    length: int
    payload: dict
    topic: str
    time: datetime
    createdAt: datetime
    updatedAt: datetime


@dataclass
class Reading:
    """One sensor value pulled out of a row"""
    row: SensorDataRow
    house: House
    sensor_type: SensorType
    value: float
    source: Source | None = None


@dataclass
class SensorConfigItem:
    house: House
    asset_uid: str          
    key: str                
    sensor_type: SensorType

    def matches(self, payload):
        # return whether the message came from that sensor
        return payload.get("asset_uid") == self.asset_uid and self.key in payload

    def read_value(self, payload):
        return float(payload[self.key])               


@dataclass
class SensorConfig:
    items: list[SensorConfigItem] = field(default_factory=list)

    def of_type(self, sensor_type, house=None):
        # All sensors of one type, optionally only from one house
        return [i for i in self.items
                if i.sensor_type == sensor_type and (house is None or i.house == house)]

    def asset_uids(self, sensor_type, house=None):
        # Board ids to put in the SQL query
        return list({i.asset_uid for i in self.of_type(sensor_type, house)})

    def parse(self, row, sensor_type):
        # Turn one row from NeonDB into readings, one per matching sensor
        readings = []
        for item in self.of_type(sensor_type):
            if item.matches(row.payload):
                readings.append(Reading(row, item.house, item.sensor_type,
                    item.read_value(row.payload)))
        return readings


def load_sensor_config(path="devices.json"):
    with open(path) as f:
        data = json.load(f)

    items = []
    for d in data:
        items.append(SensorConfigItem(House(d["house"]), d["asset_uid"], d["key"], SensorType(d["sensor"])))
    return SensorConfig(items)


# Loaded once when the server starts
SENSOR_CONFIG = load_sensor_config()
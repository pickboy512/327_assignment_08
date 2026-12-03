import socket
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from database import get_readings
from lib.enums import House, SensorType

QUERIES = [
    "What is the average moisture inside our kitchen fridges in the past hours, week and month?",
    "What is the average water consumption per cycle across our smart dishwashers in the past hour, week and month?",
    "Which house consumed more electricity in the past 24 hours, and by how much?",
]

PST = ZoneInfo("America/Los_Angeles")
LITERS_PER_GALLON = 3.78541
VOLTAGE = 120


def average(values):
    if len(values) == 0:
        return 0
    return sum(values) / len(values)


def moisture_query():
    now = datetime.now(timezone.utc)
    readings = get_readings(SensorType.MOISTURE, now - timedelta(days=30), now)

    answer = "Average moisture inside the kitchen fridges\n"
    answer += "As of " + now.astimezone(PST).strftime("%m/%d/%Y %I:%M %p") + " PST\n\n"

    windows = [("Past hour", timedelta(hours=1)), ("Past week", timedelta(days=7)), ("Past month", timedelta(days=30))]
    for name, length in windows:
        house_a = []
        house_b = []
        for r in readings:
            if r.row.time >= now - length:
                if r.house == House.A:
                    house_a.append(r.value)
                else:
                    house_b.append(r.value)

        answer += f"{name}: {average(house_a + house_b):.1f}%"
        answer += f" (House A: {average(house_a):.1f}%, House B: {average(house_b):.1f}%)\n"

    return answer


def water_query():
    now = datetime.now(timezone.utc)
    readings = get_readings(SensorType.WATER, now - timedelta(days=30), now)

    answer = "Average water used per cycle across the dishwashers\n"
    answer += "As of " + now.astimezone(PST).strftime("%m/%d/%Y %I:%M %p") + " PST\n\n"

    windows = [("Past hour", timedelta(hours=1)), ("Past week", timedelta(days=7)), ("Past month", timedelta(days=30))]
    for name, length in windows:
        house_a = []
        house_b = []
        for r in readings:
            if r.row.time >= now - length:
                # each reading is liters used in one cycle, change it to gallons
                gallons = r.value / LITERS_PER_GALLON
                if r.house == House.A:
                    house_a.append(gallons)
                else:
                    house_b.append(gallons)

        answer += f"{name}: {average(house_a + house_b):.2f} gallons"
        answer += f" (House A: {average(house_a):.2f} gal, House B: {average(house_b):.2f} gal)\n"

    return answer


def electricity_query():
    now = datetime.now(timezone.utc)
    readings = get_readings(SensorType.CURRENT, now - timedelta(hours=24), now)

    # each reading is the amps for 1 minute
    # kWh = amps * volts * hours / 1000
    house_a = 0
    house_b = 0
    for r in readings:
        kwh = r.value * VOLTAGE * (1 / 60) / 1000
        if r.house == House.A:
            house_a += kwh
        else:
            house_b += kwh

    answer = "Electricity used in the past 24 hours\n"
    answer += "As of " + now.astimezone(PST).strftime("%m/%d/%Y %I:%M %p") + " PST\n\n"
    answer += f"House A: {house_a:.2f} kWh\n"
    answer += f"House B: {house_b:.2f} kWh\n\n"

    if house_a > house_b:
        answer += f"House A used {house_a - house_b:.2f} kWh more than House B\n"
    else:
        answer += f"House B used {house_b - house_a:.2f} kWh more than House A\n"

    return answer


def handle_query(message):
    if message == QUERIES[0]:
        return moisture_query()
    if message == QUERIES[1]:
        return water_query()
    if message == QUERIES[2]:
        return electricity_query()
    return "Sorry, this query cannot be processed. Please try one of the supported queries."


def main():
    # Get the port
    try:
        port = int(input("Port to listen on: "))
    except ValueError:
        print("Error: invalid port number.")
        return

    # Create the socket
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("0.0.0.0", port))
    except (OSError, OverflowError):
        print("Error: invalid port")
        return
    s.listen(5)
    print(f"Server listening on port {port}...")

    # Accept clients
    while True:
        conn, addr = s.accept()
        print("Connected by", addr)

        # Receive queries and send back the answer
        while True:
            data = conn.recv(1024)
            if not data:
                break
            message = data.decode("utf-8")
            print("Received:", message)

            try:
                answer = handle_query(message)
            except Exception as e:
                print("Error:", e)
                answer = "Error: something went wrong with the query."
            conn.sendall(answer.encode("utf-8"))
            print("Response:", answer)

        print("Client disconnected")
        conn.close()


if __name__ == "__main__":
    main()

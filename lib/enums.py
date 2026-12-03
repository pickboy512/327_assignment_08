from enum import Enum


class Source(Enum):
    DATABASE_A = "database A"
    SHARED_IN_DATABASE_A = "shared into database A"
    DATABASE_B = "database B"


class House(Enum):
    A = "House A"
    B = "House B"


class SensorType(Enum):
    CURRENT = "current"
    MOISTURE = "moisture"
    WATER = "water"
    TEMPERATURE = "temperature"
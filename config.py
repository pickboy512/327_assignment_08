import os
from datetime import datetime
from dotenv import load_dotenv
from lib.data_models import load_sensor_config

load_dotenv()

DB_A_URL = os.getenv("JACKS_URL")
DB_B_URL = os.getenv("SIMRANS_URL")

SHARING_START = datetime.fromisoformat("2026-12-02T18:19:00-08:00")

# Loaded once when the server starts
SENSOR_CONFIG = load_sensor_config()

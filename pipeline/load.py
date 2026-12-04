import logging
import sqlite3
from contextlib import closing
from pathlib import Path

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS weather (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    temperature REAL,
    windspeed REAL
)
"""

# One observation per time and place -> running the pipeline twice is safe.
CREATE_UNIQUE_INDEX = """
CREATE UNIQUE INDEX IF NOT EXISTS ux_weather_observation
ON weather (timestamp, latitude, longitude)
"""

INSERT = """
INSERT OR IGNORE INTO weather (timestamp, latitude, longitude, temperature, windspeed)
VALUES (:timestamp, :latitude, :longitude, :temperature, :windspeed)
"""


def load_weather(record, db_path):
    """Insert a record idempotently. Returns True if a new row was added."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(db_path)) as conn:  # always closes the connection
        with conn:  # commits on success, rolls back on error
            conn.execute(CREATE_TABLE)
            conn.execute(CREATE_UNIQUE_INDEX)
            inserted = conn.execute(INSERT, record).rowcount == 1

    if inserted:
        logging.info("Saved new observation for %s", record["timestamp"])
    else:
        logging.info("Observation for %s already stored, skipped", record["timestamp"])
    return inserted

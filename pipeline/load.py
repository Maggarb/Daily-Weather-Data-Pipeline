import logging

import psycopg

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS weather (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    observed_at TIMESTAMP        NOT NULL,
    latitude    DOUBLE PRECISION NOT NULL,
    longitude   DOUBLE PRECISION NOT NULL,
    temperature DOUBLE PRECISION,
    windspeed   DOUBLE PRECISION,
    loaded_at   TIMESTAMPTZ      NOT NULL DEFAULT now(),
    -- One observation per time and place -> running the pipeline twice is safe.
    UNIQUE (observed_at, latitude, longitude)
)
"""

INSERT = """
INSERT INTO weather (observed_at, latitude, longitude, temperature, windspeed)
VALUES (%(timestamp)s, %(latitude)s, %(longitude)s, %(temperature)s, %(windspeed)s)
ON CONFLICT (observed_at, latitude, longitude) DO NOTHING
"""


def load_weather(record, database_url):
    """Insert a record idempotently. Returns True if a new row was added."""
    # The "with" block commits on success, rolls back on error and always closes.
    with psycopg.connect(database_url) as conn:
        conn.execute(CREATE_TABLE)
        inserted = conn.execute(INSERT, record).rowcount == 1

    if inserted:
        logging.info("Saved new observation for %s", record["timestamp"])
    else:
        logging.info("Observation for %s already stored, skipped", record["timestamp"])
    return inserted

"""Integration tests: they need a real PostgreSQL and are skipped without one.

Set TEST_DATABASE_URL to a THROWAWAY database (the tests drop the weather table).
"""
import os

import psycopg
import pytest

from pipeline.load import load_weather

TEST_DB = os.getenv("TEST_DATABASE_URL")

pytestmark = pytest.mark.skipif(
    not TEST_DB, reason="TEST_DATABASE_URL not set (needs a PostgreSQL database)"
)

RECORD = {
    "timestamp": "2026-04-05T14:00:00",
    "latitude": 64.14,
    "longitude": -21.94,
    "temperature": 3.5,
    "windspeed": 12.0,
}


@pytest.fixture(autouse=True)
def clean_table():
    with psycopg.connect(TEST_DB) as conn:
        conn.execute("DROP TABLE IF EXISTS weather CASCADE")  # CASCADE also drops dbt views built on it


def count_rows():
    with psycopg.connect(TEST_DB) as conn:
        return conn.execute("SELECT COUNT(*) FROM weather").fetchone()[0]


def test_load_inserts_a_row():
    assert load_weather(RECORD, TEST_DB) is True
    assert count_rows() == 1


def test_running_twice_does_not_duplicate():
    load_weather(RECORD, TEST_DB)
    assert load_weather(RECORD, TEST_DB) is False
    assert count_rows() == 1


def test_different_timestamp_is_a_new_row():
    load_weather(RECORD, TEST_DB)
    load_weather({**RECORD, "timestamp": "2026-04-05T15:00:00"}, TEST_DB)
    assert count_rows() == 2


def test_stored_values_match_the_record():
    load_weather(RECORD, TEST_DB)
    with psycopg.connect(TEST_DB) as conn:
        temperature, windspeed = conn.execute(
            "SELECT temperature, windspeed FROM weather"
        ).fetchone()
    assert (temperature, windspeed) == (3.5, 12.0)

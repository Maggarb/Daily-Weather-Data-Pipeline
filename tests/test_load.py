import sqlite3

from pipeline.load import load_weather

RECORD = {
    "timestamp": "2026-04-05T14:00:00",
    "latitude": 64.14,
    "longitude": -21.94,
    "temperature": 3.5,
    "windspeed": 12.0,
}


def count_rows(db):
    conn = sqlite3.connect(db)
    try:
        return conn.execute("SELECT COUNT(*) FROM weather").fetchone()[0]
    finally:
        conn.close()


def test_load_inserts_a_row(tmp_path):
    db = tmp_path / "w.db"
    assert load_weather(RECORD, db) is True
    assert count_rows(db) == 1


def test_running_twice_does_not_duplicate(tmp_path):
    db = tmp_path / "w.db"
    load_weather(RECORD, db)
    assert load_weather(RECORD, db) is False
    assert count_rows(db) == 1


def test_different_timestamp_is_a_new_row(tmp_path):
    db = tmp_path / "w.db"
    load_weather(RECORD, db)
    load_weather({**RECORD, "timestamp": "2026-04-05T15:00:00"}, db)
    assert count_rows(db) == 2

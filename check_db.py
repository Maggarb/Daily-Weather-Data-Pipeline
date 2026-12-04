"""Print all stored records. Run with: py check_db.py"""
import psycopg

from pipeline.config import load_config

with psycopg.connect(load_config().database_url) as conn:
    for row in conn.execute(
        "SELECT id, observed_at, latitude, longitude, temperature, windspeed "
        "FROM weather ORDER BY observed_at"
    ):
        print(row)

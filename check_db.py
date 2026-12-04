"""Print all stored records. Run with: python check_db.py"""
import sqlite3
from contextlib import closing

from pipeline.config import load_config

with closing(sqlite3.connect(load_config().db_path)) as conn:
    for row in conn.execute("SELECT * FROM weather ORDER BY timestamp"):
        print(row)

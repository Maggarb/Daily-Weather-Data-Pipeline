"""Plot stored temperatures. Run with: python -m analysis.visualize"""
import sqlite3
from contextlib import closing

import matplotlib.pyplot as plt
import pandas as pd

from pipeline.config import load_config


def main():
    config = load_config()
    with closing(sqlite3.connect(config.db_path)) as conn:
        df = pd.read_sql("SELECT * FROM weather ORDER BY timestamp", conn)

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    plt.plot(df["timestamp"], df["temperature"], marker="o")
    plt.title("Temperature over time")
    plt.ylabel("Temperature (°C)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()

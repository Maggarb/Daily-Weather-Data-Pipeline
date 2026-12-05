"""Plot stored temperatures. Run with: py -m analysis.visualize"""
import matplotlib.pyplot as plt
import pandas as pd
import psycopg

from pipeline.config import load_config


def main():
    with psycopg.connect(load_config().database_url) as conn:
        rows = conn.execute(
            "SELECT observed_at, temperature FROM weather ORDER BY observed_at"
        ).fetchall()

    df = pd.DataFrame(rows, columns=["observed_at", "temperature"])
    plt.plot(df["observed_at"], df["temperature"], marker="o")
    plt.title("Temperature over time")
    plt.ylabel("Temperature (°C)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()

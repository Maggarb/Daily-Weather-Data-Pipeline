"""Load a few days of SAMPLE data into the TEST database, so dbt has something to model in CI.

Never run this against your real database: it only reads TEST_DATABASE_URL.
Run with: python -m scripts.seed_sample_data
"""
import os
from datetime import datetime, timedelta

from pipeline.load import load_weather


def main():
    database_url = os.environ["TEST_DATABASE_URL"]
    start = datetime(2026, 1, 30, 0, 0)  # spans two months on purpose
    for step in range(12):
        observed = start + timedelta(hours=12 * step)
        load_weather(
            {
                "timestamp": observed.isoformat(),
                "latitude": 64.14,
                "longitude": -21.97,
                "temperature": round(2.0 + (step % 5) * 0.5, 1),
                "windspeed": 10.0 + step,
            },
            database_url,
        )


if __name__ == "__main__":
    main()

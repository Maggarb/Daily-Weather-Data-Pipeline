import logging
import sys

from pipeline.config import load_config
from pipeline.extract import extract_weather
from pipeline.load import load_weather
from pipeline.transform import transform_weather
from utils.logger import setup_logger


def run():
    """Run extract -> transform -> load. Returns True on success."""
    try:
        logging.info("Pipeline started")
        config = load_config()
        raw = extract_weather(config.latitude, config.longitude)
        record = transform_weather(raw)
        load_weather(record, config.database_url)
        logging.info("Pipeline finished successfully")
        return True
    except Exception:
        logging.exception("Pipeline failed")  # logs the full traceback
        return False


def main():
    setup_logger()
    # A non-zero exit code lets a scheduler (cron, Airflow, CI) see the failure.
    sys.exit(0 if run() else 1)


if __name__ == "__main__":
    main()

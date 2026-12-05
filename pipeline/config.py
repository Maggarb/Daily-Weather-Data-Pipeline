"""Central place for settings, read from environment variables / .env."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    latitude: float
    longitude: float
    database_url: str


def load_config() -> Config:
    load_dotenv()
    try:
        latitude = float(os.environ["LATITUDE"])
        longitude = float(os.environ["LONGITUDE"])
        database_url = os.environ["DATABASE_URL"]
    except KeyError as exc:
        raise RuntimeError(
            f"Missing setting {exc}. Copy .env.example to .env and fill it in."
        ) from exc
    except ValueError as exc:
        raise RuntimeError("LATITUDE and LONGITUDE must be numbers.") from exc

    return Config(latitude=latitude, longitude=longitude, database_url=database_url)

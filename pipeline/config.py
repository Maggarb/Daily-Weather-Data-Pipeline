"""Central place for settings, read from environment variables / .env."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    latitude: float
    longitude: float
    db_path: Path


def load_config() -> Config:
    load_dotenv()
    try:
        latitude = float(os.environ["LATITUDE"])
        longitude = float(os.environ["LONGITUDE"])
    except KeyError as exc:
        raise RuntimeError(
            f"Missing setting {exc}. Copy .env.example to .env and fill it in."
        ) from exc
    except ValueError as exc:
        raise RuntimeError("LATITUDE and LONGITUDE must be numbers.") from exc

    return Config(
        latitude=latitude,
        longitude=longitude,
        db_path=Path(os.getenv("DB_PATH", "data/weather.db")),
    )

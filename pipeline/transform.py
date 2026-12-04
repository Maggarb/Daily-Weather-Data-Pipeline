from datetime import datetime


def transform_weather(data):
    """Turn the raw API response into one validated record (a dict)."""
    try:
        current = data["current_weather"]
        record = {
            "timestamp": datetime.fromisoformat(current["time"]).isoformat(),
            "latitude": float(data["latitude"]),
            "longitude": float(data["longitude"]),
            "temperature": float(current["temperature"]),
            "windspeed": float(current["windspeed"]),
        }
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"Malformed API response: {exc!r}") from exc

    _validate(record)
    return record


def _validate(record):
    """Data quality checks: reject values that cannot be real."""
    if not -90 <= record["latitude"] <= 90:
        raise ValueError(f"Latitude out of range: {record['latitude']}")
    if not -180 <= record["longitude"] <= 180:
        raise ValueError(f"Longitude out of range: {record['longitude']}")
    if not -90 <= record["temperature"] <= 60:
        raise ValueError(f"Temperature out of range: {record['temperature']}")
    if record["windspeed"] < 0:
        raise ValueError(f"Negative windspeed: {record['windspeed']}")

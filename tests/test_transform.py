import pytest

from pipeline.transform import transform_weather

VALID = {
    "latitude": 64.14,
    "longitude": -21.94,
    "current_weather": {"time": "2026-04-05T14:00", "temperature": 3.5, "windspeed": 12.0},
}


def test_valid_response_is_transformed():
    record = transform_weather(VALID)
    assert record["timestamp"] == "2026-04-05T14:00:00"
    assert record["temperature"] == 3.5
    assert record["windspeed"] == 12.0


def test_missing_field_raises():
    with pytest.raises(ValueError, match="Malformed"):
        transform_weather({"latitude": 1, "longitude": 1})


def test_impossible_temperature_is_rejected():
    bad = {**VALID, "current_weather": {**VALID["current_weather"], "temperature": 500}}
    with pytest.raises(ValueError, match="Temperature"):
        transform_weather(bad)


def test_negative_windspeed_is_rejected():
    bad = {**VALID, "current_weather": {**VALID["current_weather"], "windspeed": -1}}
    with pytest.raises(ValueError, match="windspeed"):
        transform_weather(bad)

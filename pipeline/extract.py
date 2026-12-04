import logging
import time

import requests

API_URL = "https://api.open-meteo.com/v1/forecast"


def extract_weather(latitude, longitude, retries=3, backoff=2.0, timeout=10):
    """Fetch current weather. Retries transient failures, raises if all fail."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current_weather": True,
    }

    for attempt in range(1, retries + 1):
        try:
            response = requests.get(API_URL, params=params, timeout=timeout)
            response.raise_for_status()  # turn HTTP 4xx/5xx into an exception
            return response.json()
        except (requests.RequestException, ValueError) as exc:
            logging.warning("API attempt %d/%d failed: %s", attempt, retries, exc)
            if attempt == retries:
                raise
            time.sleep(backoff ** attempt)

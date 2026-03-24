from __future__ import annotations

import requests
from flask import current_app


def weather_for_plant(_location: str) -> dict:
    # location geocoding intentionally skipped for offline reliability
    params = {
        "latitude": 40.0,
        "longitude": -105.0,
        "current": "temperature_2m,cloud_cover,wind_speed_10m",
    }
    try:
        response = requests.get(
            current_app.config["WEATHER_API_URL"],
            params=params,
            timeout=current_app.config["WEATHER_TIMEOUT_SEC"],
        )
        response.raise_for_status()
        data = response.json().get("current", {})
        analysis = "Cloudy conditions may reduce irradiance." if data.get("cloud_cover", 0) > 60 else "Clear weather supports stable output."
        return {
            "source": "open-meteo",
            "temperature": data.get("temperature_2m"),
            "cloud_cover": data.get("cloud_cover"),
            "wind_speed": data.get("wind_speed_10m"),
            "analysis": analysis,
            "fallback": False,
        }
    except Exception:  # noqa: BLE001
        return {
            "source": "fallback",
            "temperature": 28,
            "cloud_cover": 30,
            "wind_speed": 10,
            "analysis": "Offline weather fallback applied.",
            "fallback": True,
        }

import os
import requests
from ..core.plugins import register


API_URL = "https://api.open-meteo.com/v1/forecast"


@register("weather")
def weather_plugin(params):
    """Get simple weather by coordinates. Params: lat, lon"""
    lat = params.get("lat")
    lon = params.get("lon")
    if not lat or not lon:
        return "Provide lat,lon e.g., -p lat=52.52 -p lon=13.41"
    try:
        resp = requests.get(
            API_URL,
            params={
                "latitude": float(lat),
                "longitude": float(lon),
                "current_weather": True,
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("current_weather", data)
    except Exception as exc:
        return f"weather error: {exc}"


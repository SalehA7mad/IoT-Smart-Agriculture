"""Open-Meteo forecasts for the study area. Network failures are returned, never fabricated."""
from __future__ import annotations

from urllib.parse import urlencode
from urllib.request import urlopen
import json

DEFAULT_LAT = 30.21
DEFAULT_LON = 30.37


def fetch_forecast(lat: float = DEFAULT_LAT, lon: float = DEFAULT_LON, timeout: float = 8.0):
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,et0_fao_evapotranspiration",
        "daily": "temperature_2m_mean,precipitation_sum",
        "forecast_days": 7,
        "timezone": "Africa/Cairo",
    }
    url = "https://api.open-meteo.com/v1/forecast?" + urlencode(params)
    try:
        with urlopen(url, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        return None, f"Live weather unavailable: {exc}".splitlines()[0][:180]

    hourly = payload.get("hourly", {})
    daily = payload.get("daily", {})
    et0_today = None
    et0 = hourly.get("et0_fao_evapotranspiration") or []
    if len(et0) >= 24:
        et0_today = sum(et0[:24])

    return {
        "lat": payload.get("latitude", lat),
        "lon": payload.get("longitude", lon),
        "timezone": payload.get("timezone", "Africa/Cairo"),
        "et0_mm": round(float(et0_today), 2) if et0_today is not None else None,
        "rain_7d_mm": round(float(sum(daily.get("precipitation_sum") or [])), 1),
        "rain_48h_mm": round(float(sum((hourly.get("precipitation") or [])[:48])), 1),
        "temperature_c": round(float((daily.get("temperature_2m_mean") or [None])[0]), 1)
        if (daily.get("temperature_2m_mean") or [None])[0] is not None else None,
    }, None

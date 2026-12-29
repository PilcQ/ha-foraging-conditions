"""Open-Meteo client for the Foraging Conditions integration."""

from __future__ import annotations

import asyncio
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
import json
from typing import Any

import aiohttp

from .const import ARCHIVE_URL, FORECAST_DAYS, FORECAST_URL, PAST_DAYS

# The archive (ERA5) has no 0 cm ground temperature, so for archived days the
# ground minimum is estimated from the 2 m air minimum. Clear, calm nights make
# the forest floor about this much colder than the screen-level reading.
ARCHIVE_GROUND_OFFSET = 2.0
RETRY_DELAY = 5.0

DAILY_VARS = (
    "precipitation_sum",
    "temperature_2m_min",
    "temperature_2m_max",
    "temperature_2m_mean",
)
HOURLY_VARS = (
    "soil_temperature_0cm",
    "soil_temperature_6cm",
    "soil_moisture_3_to_9cm",
    "snow_depth",
)


class OpenMeteoError(Exception):
    """Raised when Open-Meteo cannot be reached or returns bad data."""


@dataclass(slots=True)
class DayWeather:
    """Weather for one local calendar day."""

    day: date
    precipitation: float
    temp_min: float | None
    temp_max: float | None
    temp_mean: float | None
    ground_min: float | None
    soil_temp: float | None
    soil_moisture: float | None
    snow_depth: float | None
    source: str  # "archive", "observed" or "forecast"


def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def parse_forecast(payload: dict[str, Any], today: date) -> list[DayWeather]:
    """Turn an Open-Meteo forecast response into one DayWeather per day."""
    try:
        daily = payload["daily"]
        hourly = payload["hourly"]
        days = [date.fromisoformat(d) for d in daily["time"]]
    except (KeyError, TypeError, ValueError) as err:
        raise OpenMeteoError(f"Unexpected forecast response: {err}") from err

    buckets: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for i, stamp in enumerate(hourly.get("time", [])):
        key = stamp[:10]
        for var in HOURLY_VARS:
            values = hourly.get(var) or []
            if i < len(values) and values[i] is not None:
                buckets[key][var].append(float(values[i]))

    result: list[DayWeather] = []
    for i, day in enumerate(days):

        def daily_value(var: str, idx: int = i) -> float | None:
            values = daily.get(var) or []
            value = values[idx] if idx < len(values) else None
            return float(value) if value is not None else None

        hours = buckets.get(day.isoformat(), {})
        ground = hours.get("soil_temperature_0cm", [])
        snow = hours.get("snow_depth", [])
        result.append(
            DayWeather(
                day=day,
                precipitation=daily_value("precipitation_sum") or 0.0,
                temp_min=daily_value("temperature_2m_min"),
                temp_max=daily_value("temperature_2m_max"),
                temp_mean=daily_value("temperature_2m_mean"),
                ground_min=min(ground) if ground else None,
                soil_temp=_mean(hours.get("soil_temperature_6cm", [])),
                soil_moisture=_mean(hours.get("soil_moisture_3_to_9cm", [])),
                snow_depth=max(snow) if snow else None,
                source="forecast" if day > today else "observed",
            )
        )
    return result


def parse_archive(payload: dict[str, Any]) -> list[DayWeather]:
    """Turn an Open-Meteo archive response into DayWeather rows."""
    try:
        daily = payload["daily"]
        days = [date.fromisoformat(d) for d in daily["time"]]
    except (KeyError, TypeError, ValueError) as err:
        raise OpenMeteoError(f"Unexpected archive response: {err}") from err

    def values(var: str) -> list[float | None]:
        raw = daily.get(var) or []
        return [float(v) if v is not None else None for v in raw] + [None] * (len(days) - len(raw))

    precip = values("precipitation_sum")
    tmin = values("temperature_2m_min")
    tmax = values("temperature_2m_max")
    tmean = values("temperature_2m_mean")
    return [
        DayWeather(
            day=day,
            precipitation=precip[i] or 0.0,
            temp_min=tmin[i],
            temp_max=tmax[i],
            temp_mean=tmean[i],
            ground_min=(tmin[i] - ARCHIVE_GROUND_OFFSET) if tmin[i] is not None else None,
            soil_temp=None,
            soil_moisture=None,
            snow_depth=None,
            source="archive",
        )
        for i, day in enumerate(days)
    ]


class OpenMeteoClient:
    """Small async client for the two Open-Meteo endpoints we use."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def _get(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        """GET JSON, retrying once on a network error or timeout."""
        last_err: Exception | None = None
        for attempt in range(2):
            try:
                async with self._session.get(
                    url, params=params, timeout=aiohttp.ClientTimeout(total=60)
                ) as resp:
                    # The body and the URL can name the forest's location: keep them out of errors.
                    if resp.status != 200:
                        raise OpenMeteoError(f"HTTP {resp.status}")
                    body = await resp.read()
                # Months of hourly values: decode off the event loop.
                return await asyncio.to_thread(json.loads, body)
            except ValueError:
                raise OpenMeteoError("Response is not JSON") from None
            except (aiohttp.ClientError, TimeoutError) as err:
                last_err = err
                if attempt == 0:
                    await asyncio.sleep(RETRY_DELAY)
        # Only the type: the error text holds the request URL with the coordinates.
        raise OpenMeteoError(type(last_err).__name__) from None

    async def async_get_forecast(
        self, latitude: float, longitude: float, today: date
    ) -> list[DayWeather]:
        """Fetch the last 92 days plus a 16-day forecast."""
        payload = await self._get(
            FORECAST_URL,
            {
                "latitude": round(latitude, 4),
                "longitude": round(longitude, 4),
                "daily": ",".join(DAILY_VARS),
                "hourly": ",".join(HOURLY_VARS),
                "past_days": PAST_DAYS,
                "forecast_days": FORECAST_DAYS,
                "timezone": "auto",
            },
        )
        return await asyncio.to_thread(parse_forecast, payload, today)

    async def async_get_archive(
        self, latitude: float, longitude: float, start: date, end: date
    ) -> list[DayWeather]:
        """Fetch daily history (used for the season-long degree-day sum)."""
        payload = await self._get(
            ARCHIVE_URL,
            {
                "latitude": round(latitude, 4),
                "longitude": round(longitude, 4),
                "start_date": start.isoformat(),
                "end_date": end.isoformat(),
                "daily": ",".join(DAILY_VARS),
                "timezone": "auto",
            },
        )
        return await asyncio.to_thread(parse_archive, payload)

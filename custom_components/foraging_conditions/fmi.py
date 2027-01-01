"""Finnish Meteorological Institute (FMI) open data: daily station observations.

Used in Finland to replace Open-Meteo's modelled history with measured values
from the nearest FMI stations: rain, air temperature, ground minimum and snow.
Soil temperature and the forecast still come from Open-Meteo.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
import math
from typing import TYPE_CHECKING
from xml.etree import ElementTree as ET

import aiohttp

if TYPE_CHECKING:
    from .api import DayWeather

FMI_WFS_URL = "https://opendata.fmi.fi/wfs"
DAILY_QUERY = "fmi::observations::weather::daily::simple"
PARAMETERS = ("rrday", "tday", "tmin", "tmax", "TG_PT12H_min", "snow")

# Rough bounding box of Finland (lat, lon). Used for the "auto" data source.
FINLAND_BOX = (59.5, 19.0, 70.2, 31.7)
# Search box half-sizes in degrees: about 45 km north-south, 45 km east-west at 62 N.
SEARCH_LAT = 0.4
SEARCH_LON = 0.85
MAX_DISTANCE_KM = 60.0
# The service at times answers 200 with no observations at all, and has them a moment later.
EMPTY_ATTEMPTS = 5
EMPTY_RETRY_DELAY = 1  # seconds
# The empty answer tends to repeat for the same address, so each attempt asks for a
# slightly larger box (about 100 m).
EMPTY_RETRY_GROWTH = 0.001  # degrees

NS = {
    "wfs": "http://www.opengis.net/wfs/2.0",
    "BsWfs": "http://xml.fmi.fi/schema/wfs/2.0",
    "gml": "http://www.opengis.net/gml/3.2",
}


class FmiError(Exception):
    """FMI could not be reached or returned unusable data."""


class FmiNoDataError(FmiError):
    """FMI answered every attempt without a single observation."""


def in_finland(latitude: float, longitude: float) -> bool:
    lat0, lon0, lat1, lon1 = FINLAND_BOX
    return lat0 <= latitude <= lat1 and lon0 <= longitude <= lon1


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(a))


@dataclass(slots=True)
class FmiDaily:
    """Per day, per parameter: the value from the nearest station that reported it."""

    values: dict[date, dict[str, float]] = field(default_factory=dict)
    distances: dict[str, float] = field(default_factory=dict)  # nearest station per parameter
    empty: bool = False  # the answer held no observations, not even from far stations


def parse_daily(xml_text: str | bytes, latitude: float, longitude: float) -> FmiDaily:
    """Parse a daily::simple response, keeping the nearest station per value."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as err:
        raise FmiError(f"Bad XML from FMI: {err}") from err
    if root.tag.endswith("ExceptionReport"):
        text = " ".join(t.strip() for t in root.itertext() if t.strip())
        raise FmiError(f"FMI error: {text[:200]}")

    best: dict[tuple[date, str], tuple[float, float]] = {}
    elements = root.findall(".//BsWfs:BsWfsElement", NS)
    for el in elements:
        pos = el.findtext(".//gml:pos", default="", namespaces=NS).split()
        time = el.findtext("BsWfs:Time", default="", namespaces=NS)
        name = el.findtext("BsWfs:ParameterName", default="", namespaces=NS)
        raw = el.findtext("BsWfs:ParameterValue", default="", namespaces=NS)
        if len(pos) < 2 or not time or not name:
            continue
        try:
            value = float(raw)
            st_lat, st_lon = float(pos[0]), float(pos[1])
            day = date.fromisoformat(time[:10])
        except ValueError:
            continue
        if math.isnan(value):
            continue
        dist = distance_km(latitude, longitude, st_lat, st_lon)
        if dist > MAX_DISTANCE_KM:
            continue
        key = (day, name)
        if key not in best or dist < best[key][0]:
            best[key] = (dist, value)

    result = FmiDaily(empty=not elements)
    for (day, name), (dist, value) in best.items():
        result.values.setdefault(day, {})[name] = value
        result.distances[name] = min(dist, result.distances.get(name, dist))
    return result


def merge(days: list[DayWeather], fmi: FmiDaily, today: date) -> list[DayWeather]:
    """Replace Open-Meteo values with FMI measurements for days before today."""
    merged: list[DayWeather] = []
    for d in days:
        obs = fmi.values.get(d.day)
        if obs is None or d.day >= today:
            merged.append(d)
            continue
        changes: dict[str, float | str | None] = {"source": "fmi"}
        if "rrday" in obs:
            changes["precipitation"] = max(0.0, obs["rrday"])  # -1 means no rain
        if "tday" in obs:
            changes["temp_mean"] = obs["tday"]
        if "tmin" in obs:
            changes["temp_min"] = obs["tmin"]
        if "tmax" in obs:
            changes["temp_max"] = obs["tmax"]
        if "TG_PT12H_min" in obs:
            changes["ground_min"] = obs["TG_PT12H_min"]
        if "snow" in obs:
            changes["snow_depth"] = max(0.0, obs["snow"]) / 100  # cm -> m
        merged.append(replace(d, **changes))
    return merged


class FmiClient:
    """Async client for FMI's WFS download service (no API key needed)."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def async_get_daily(
        self, latitude: float, longitude: float, start: date, end: date
    ) -> FmiDaily:
        """Fetch daily values, asking again when the answer has no observations."""
        for attempt in range(EMPTY_ATTEMPTS):
            if attempt:
                await asyncio.sleep(EMPTY_RETRY_DELAY)
            result = await self._async_fetch(
                latitude, longitude, start, end, attempt * EMPTY_RETRY_GROWTH
            )
            if not result.empty:
                return result
        raise FmiNoDataError("no observations in the answer")

    async def _async_fetch(
        self, latitude: float, longitude: float, start: date, end: date, growth: float
    ) -> FmiDaily:
        half_lat, half_lon = SEARCH_LAT + growth, SEARCH_LON + growth
        bbox = (
            f"{longitude - half_lon:.3f},{latitude - half_lat:.3f},"
            f"{longitude + half_lon:.3f},{latitude + half_lat:.3f}"
        )
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "getFeature",
            "storedquery_id": DAILY_QUERY,
            "bbox": bbox,
            "parameters": ",".join(PARAMETERS),
            "starttime": f"{start.isoformat()}T00:00:00Z",
            "endtime": f"{(end + timedelta(days=1)).isoformat()}T00:00:00Z",
        }
        try:
            async with self._session.get(
                FMI_WFS_URL, params=params, timeout=aiohttp.ClientTimeout(total=60)
            ) as resp:
                # The body and the URL can name the forest's location: keep them out of errors.
                if resp.status != 200:
                    raise FmiError(f"HTTP {resp.status}")
                body = await resp.read()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise FmiError(type(err).__name__) from None
        # Thousands of XML elements: too slow for the event loop.
        return await asyncio.to_thread(parse_daily, body, latitude, longitude)

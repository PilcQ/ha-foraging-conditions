"""Shared fixtures: synthetic Open-Meteo responses."""

from __future__ import annotations

import asyncio
from datetime import date, timedelta
import functools
import importlib
from typing import Any

import pytest

from custom_components.foraging_conditions.api import DayWeather


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable custom integrations in every test."""
    return


def make_days(
    end: date,
    count: int,
    *,
    rain: float = 3.0,
    tmean: float = 14.0,
    tmin: float = 8.0,
    tmax: float = 20.0,
    soil: float | None = 14.0,
    ground_min: float | None = 6.0,
    snow: float = 0.0,
) -> list[DayWeather]:
    """Uniform weather ending on `end`, oldest first."""
    start = end - timedelta(days=count - 1)
    return [
        DayWeather(
            day=start + timedelta(days=i),
            precipitation=rain,
            temp_min=tmin,
            temp_max=tmax,
            temp_mean=tmean,
            ground_min=ground_min,
            soil_temp=soil,
            soil_moisture=0.25,
            snow_depth=snow,
            source="observed",
        )
        for i in range(count)
    ]


def forecast_payload(today: date, past: int = 92, future: int = 16, **kw: Any) -> dict:
    """Open-Meteo style forecast JSON with uniform weather."""
    days = make_days(today + timedelta(days=future - 1), past + future, **kw)
    hourly_time, g0, s6, sm, snow = [], [], [], [], []
    for d in days:
        for h in range(24):
            hourly_time.append(f"{d.day.isoformat()}T{h:02d}:00")
            g0.append(d.ground_min)
            s6.append(d.soil_temp)
            sm.append(d.soil_moisture)
            snow.append(d.snow_depth)
    return {
        "daily": {
            "time": [d.day.isoformat() for d in days],
            "precipitation_sum": [d.precipitation for d in days],
            "temperature_2m_min": [d.temp_min for d in days],
            "temperature_2m_max": [d.temp_max for d in days],
            "temperature_2m_mean": [d.temp_mean for d in days],
        },
        "hourly": {
            "time": hourly_time,
            "soil_temperature_0cm": g0,
            "soil_temperature_6cm": s6,
            "soil_moisture_3_to_9cm": sm,
            "snow_depth": snow,
        },
    }


def archive_payload(start: date, end: date, tmean: float = 14.0) -> dict:
    """Open-Meteo style archive JSON."""
    n = (end - start).days + 1
    return {
        "daily": {
            "time": [(start + timedelta(days=i)).isoformat() for i in range(n)],
            "precipitation_sum": [2.0] * n,
            "temperature_2m_min": [6.0] * n,
            "temperature_2m_max": [18.0] * n,
            "temperature_2m_mean": [tmean] * n,
        }
    }


def fmi_xml(days: list[date], stations: list[tuple[float, float, dict[str, float]]]) -> str:
    """FMI daily::simple style XML: one element per station, day and parameter."""
    members = []
    for day in days:
        for lat, lon, values in stations:
            for name, value in values.items():
                members.append(
                    "<wfs:member><BsWfs:BsWfsElement>"
                    f"<BsWfs:Location><gml:Point><gml:pos>{lat} {lon} </gml:pos></gml:Point>"
                    "</BsWfs:Location>"
                    f"<BsWfs:Time>{day.isoformat()}T00:00:00Z</BsWfs:Time>"
                    f"<BsWfs:ParameterName>{name}</BsWfs:ParameterName>"
                    f"<BsWfs:ParameterValue>{value}</BsWfs:ParameterValue>"
                    "</BsWfs:BsWfsElement></wfs:member>"
                )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<wfs:FeatureCollection xmlns:wfs="http://www.opengis.net/wfs/2.0" '
        'xmlns:BsWfs="http://xml.fmi.fi/schema/wfs/2.0" '
        'xmlns:gml="http://www.opengis.net/gml/3.2">'
        + "".join(members)
        + "</wfs:FeatureCollection>"
    )


# Slow parsing that must run in an executor thread, never in Home Assistant's event loop.
# Add every new parser here as "module used from.function".
PARSERS = [
    "custom_components.foraging_conditions.fmi.parse_daily",
]


def _only_outside_event_loop(func, name):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return func(*args, **kwargs)
        raise AssertionError(f"{name} ran in the event loop; use an executor job")

    return wrapper


@pytest.fixture(autouse=True)
def no_parsing_in_event_loop(monkeypatch):
    """Fail every test in which a parser blocks the event loop."""
    for name in PARSERS:
        module, _, attribute = name.rpartition(".")
        owner = importlib.import_module(module)
        guarded = _only_outside_event_loop(getattr(owner, attribute), name)
        monkeypatch.setattr(owner, attribute, guarded)

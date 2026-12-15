"""Tests for the FMI open data source."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from custom_components.foraging_conditions.fmi import (
    FmiError,
    in_finland,
    merge,
    parse_daily,
)

from .conftest import fmi_xml, make_days

LAT, LON = 62.0, 25.7
DAY = date(2026, 8, 18)


def test_in_finland() -> None:
    assert in_finland(60.17, 24.94)  # Helsinki
    assert in_finland(69.0, 27.0)  # Inari
    assert not in_finland(59.33, 18.07)  # Stockholm
    assert not in_finland(47.0, 8.0)


def test_parse_keeps_nearest_station_per_parameter() -> None:
    xml = fmi_xml(
        [DAY],
        [
            (62.05, 25.70, {"rrday": 4.0, "tday": 12.0}),  # about 6 km away
            (62.30, 25.70, {"rrday": 9.0, "TG_PT12H_min": -1.5}),  # about 33 km away
            (63.50, 25.70, {"rrday": 30.0}),  # over 60 km: ignored
            (62.01, 25.70, {"tmin": float("nan")}),  # NaN: ignored
        ],
    )
    data = parse_daily(xml, LAT, LON)
    assert data.values[DAY] == {"rrday": 4.0, "tday": 12.0, "TG_PT12H_min": -1.5}
    assert data.distances["rrday"] == pytest.approx(5.6, abs=0.3)
    assert data.distances["TG_PT12H_min"] == pytest.approx(33.4, abs=0.5)


def test_parse_raises_on_exception_report() -> None:
    with pytest.raises(FmiError):
        parse_daily("<ExceptionReport><Exception>bad query</Exception></ExceptionReport>", 1, 1)
    with pytest.raises(FmiError):
        parse_daily("not xml", 1, 1)


def test_merge_overrides_past_days_only() -> None:
    today = DAY + timedelta(days=2)
    days = make_days(today + timedelta(days=1), 5, rain=3.0, tmin=8.0, ground_min=6.0, snow=0.0)
    xml = fmi_xml(
        [DAY, today],
        [(62.0, 25.7, {"rrday": -1.0, "tmin": 2.0, "TG_PT12H_min": -3.5, "snow": 4.0})],
    )
    merged = merge(days, parse_daily(xml, LAT, LON), today)
    by_day = {d.day: d for d in merged}
    fmi_day = by_day[DAY]
    assert fmi_day.source == "fmi"
    assert fmi_day.precipitation == 0.0  # -1 means no rain
    assert fmi_day.temp_min == 2.0
    assert fmi_day.ground_min == -3.5
    assert fmi_day.snow_depth == pytest.approx(0.04)
    assert fmi_day.soil_temp == 14.0  # kept from Open-Meteo
    assert by_day[today].source == "observed"  # today is not replaced
    assert by_day[today].precipitation == 3.0

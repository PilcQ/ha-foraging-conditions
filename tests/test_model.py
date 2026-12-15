"""Tests for the pure scoring model."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta

import pytest

from custom_components.foraging_conditions.api import parse_archive, parse_forecast
from custom_components.foraging_conditions.model import (
    Series,
    compute,
    is_supported_latitude,
    season_start,
    trapezoid,
)

from .conftest import archive_payload, forecast_payload, make_days

LAT = 62.0
AUG = date(2026, 8, 20)


@pytest.mark.parametrize(
    ("x", "expected"),
    [(None, 0.0), (5, 0.0), (10, 0.0), (20, 0.5), (30, 1.0), (80, 1.0), (115, 0.5), (150, 0.0)],
)
def test_trapezoid(x, expected) -> None:
    assert trapezoid(x, 10, 30, 80, 150) == pytest.approx(expected)


def test_season_start_hemispheres() -> None:
    assert season_start(date(2026, 8, 1), 60) == date(2026, 1, 1)
    assert season_start(date(2026, 8, 1), -40) == date(2026, 7, 1)
    assert season_start(date(2026, 3, 1), -40) == date(2025, 7, 1)


def test_supported_latitude() -> None:
    assert is_supported_latitude(62)
    assert is_supported_latitude(-45)
    assert not is_supported_latitude(10)
    assert not is_supported_latitude(78)


def test_good_chanterelle_week_scores_high() -> None:
    series = Series(make_days(AUG, 60, rain=3.5, soil=14), LAT)
    result = compute("chanterelle", series, len(series.days) - 1)
    assert result.in_season
    assert result.score >= 90
    assert "rain_14d" in result.factors


def test_drought_lowers_chanterelle() -> None:
    wet = Series(make_days(AUG, 60, rain=3.5), LAT)
    dry = Series(make_days(AUG, 60, rain=0.0), LAT)
    i = len(wet.days) - 1
    assert compute("chanterelle", dry, i).score == 0
    assert compute("chanterelle", wet, i).score >= 90


def test_snow_closes_mushroom_season() -> None:
    series = Series(make_days(AUG, 30, snow=0.2), LAT)
    result = compute("chanterelle", series, 29)
    assert not result.in_season
    assert result.score == 0


def test_ground_frost_kills_boletes() -> None:
    days = make_days(AUG, 40, rain=4)
    days[-1] = replace(days[-1], ground_min=-3.0)
    series = Series(days, LAT)
    assert compute("bolete", series, 39).score == 0


def test_bolete_cold_shock_bonus() -> None:
    warm = make_days(AUG - timedelta(days=15), 30, tmean=16, rain=4)
    cool = make_days(AUG, 15, tmean=12.5, rain=4)
    series = Series(warm + cool, LAT)
    result = compute("bolete", series, len(series.days) - 1)
    assert "cold-shock trigger 7-14 days ago" in result.notes


def test_autumn_mushrooms_tolerate_light_frost() -> None:
    days = make_days(date(2026, 10, 15), 30, tmean=7, soil=6, ground_min=-2.5, rain=3)
    series = Series(days, LAT)
    result = compute("autumn_mushrooms", series, 29)
    assert result.in_season
    assert result.score > 60


def test_bilberry_follows_degree_days() -> None:
    start = date(2026, 1, 1)
    # 12 degree days a day: 720 Cd after 60 days, 1200 Cd after 100 days.
    days = make_days(start + timedelta(days=119), 120, tmean=17, rain=2)
    series = Series(days, LAT)
    assert compute("bilberry", series, 30).score == 0  # 372 Cd, unripe
    assert compute("bilberry", series, 59).score >= 90  # 720 Cd, ripe
    assert compute("bilberry", series, 99).score == 0  # 1200 Cd, season over


def test_flowering_frost_caps_bilberry() -> None:
    start = date(2026, 1, 1)
    days = make_days(start + timedelta(days=79), 80, tmean=17, rain=2)
    for k in (10, 11, 12):  # degree days 132-156, during flowering
        days[k] = replace(days[k], ground_min=-4.0)
    series = Series(days, LAT)
    result = compute("bilberry", series, 59)
    assert result.factors["flowering_frost_nights"].value == 3
    assert result.score <= 40


def test_lingonberry_holds_until_snow_and_gets_frost_bonus() -> None:
    start = date(2026, 1, 1)
    days = make_days(start + timedelta(days=119), 120, tmean=17, rain=2)
    days[110] = replace(days[110], ground_min=-3.0)
    series = Series(days, LAT)
    result = compute("lingonberry", series, 119)
    assert result.score == 100
    assert result.notes
    snowy = Series([*days[:-1], replace(days[-1], snow_depth=0.1)], LAT)
    assert compute("lingonberry", snowy, 119).score == 0


def test_parse_forecast_aggregates_hourly() -> None:
    today = date(2026, 8, 20)
    payload = forecast_payload(today, past=3, future=2, ground_min=-1.0)
    days = parse_forecast(payload, today)
    assert len(days) == 5
    assert days[0].ground_min == -1.0
    assert days[-1].source == "forecast"
    assert days[-2].source == "observed"


def test_parse_archive_estimates_ground() -> None:
    days = parse_archive(archive_payload(date(2026, 1, 1), date(2026, 1, 3)))
    assert len(days) == 3
    assert days[0].ground_min == pytest.approx(4.0)
    assert days[0].source == "archive"


def test_best_day_picks_peak_and_splits_trend() -> None:
    from custom_components.foraging_conditions.model import best_day

    # Dry history, then steady rain from day 50: chanterelle score climbs.
    days = make_days(AUG, 50, rain=0.0) + make_days(AUG + timedelta(days=16), 16, rain=4.0)
    series = Series(days, LAT)
    today = 49
    best = best_day("chanterelle", series, today)
    assert len(best.daily) == 8  # today + 7 days
    assert len(best.trend) == 9  # the rest of the 16-day forecast
    assert best.score == max(best.daily.values())
    assert best.day > series.days[today].day


def test_best_day_prefers_earliest_on_tie() -> None:
    from custom_components.foraging_conditions.model import best_day

    series = Series(make_days(AUG + timedelta(days=16), 76, rain=3.5), LAT)
    best = best_day("chanterelle", series, 60)
    assert best.day == series.days[60].day


def test_flush_countdown_after_soaking_rain() -> None:
    from custom_components.foraging_conditions.model import next_flush

    days = make_days(AUG + timedelta(days=16), 76, rain=1.0)
    today = 60
    days[today - 3] = replace(days[today - 3], precipitation=20.0)
    series = Series(days, LAT)
    flush = next_flush(series, today)
    assert flush.trigger_day == series.days[today - 3].day
    assert flush.days_until == 7  # expected 10 days after the trigger
    # A week later the window is open.
    assert next_flush(series, today + 5).days_until == 0


def test_flush_needs_warm_soil_and_rain() -> None:
    from custom_components.foraging_conditions.model import next_flush

    days = make_days(AUG + timedelta(days=16), 76, rain=1.0, soil=5.0)
    days[57] = replace(days[57], precipitation=20.0)
    assert next_flush(Series(days, LAT), 60).days_until is None
    dry = make_days(AUG + timedelta(days=16), 76, rain=1.0)
    assert next_flush(Series(dry, LAT), 60).days_until is None


def test_cloudberry_ripens_before_bilberry() -> None:
    start = date(2026, 1, 1)
    days = make_days(start + timedelta(days=119), 120, tmean=17, rain=2)  # 12 Cd a day
    series = Series(days, LAT)
    assert compute("cloudberry", series, 44).score >= 90  # 540 Cd
    assert compute("bilberry", series, 44).score == 0
    assert compute("cloudberry", series, 79).score == 0  # 960 Cd, over


def test_cloudberry_flowering_frost_is_severe() -> None:
    start = date(2026, 1, 1)
    days = make_days(start + timedelta(days=59), 60, tmean=17, rain=2)
    days[6] = replace(days[6], ground_min=-3.0)  # 84 Cd, in flowering
    days[8] = replace(days[8], ground_min=-3.0)
    series = Series(days, LAT)
    assert compute("cloudberry", series, 44).score <= 40


def test_morels_only_in_spring() -> None:
    spring = make_days(date(2026, 5, 10), 40, tmean=8, soil=12, rain=3)  # few degree days
    series = Series(spring, LAT)
    result = compute("morel", series, 39)
    assert result.in_season
    assert result.score >= 80
    summer = Series(make_days(AUG, 240, tmean=14, soil=12, rain=3), LAT)
    assert compute("morel", summer, 239).score == 0


def test_milk_caps_like_cool_wet_autumn() -> None:
    days = make_days(date(2026, 9, 15), 40, tmean=11, soil=11, rain=3.5)
    series = Series(days, LAT)
    assert compute("milk_cap", series, 39).score >= 90
    dry = Series(make_days(date(2026, 9, 15), 40, tmean=11, soil=11, rain=0), LAT)
    assert compute("milk_cap", dry, 39).score == 0

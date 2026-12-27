"""Tests for the pure scoring model."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta

import pytest

from custom_components.foraging_conditions.api import parse_archive, parse_forecast
from custom_components.foraging_conditions.model import (
    Series,
    annual_degree_days,
    compute,
    is_supported_latitude,
    ripeness_scale,
    season_day,
    season_start,
    trapezoid,
)

from .conftest import archive_payload, forecast_payload, make_days

LAT = 62.0
AUG = date(2026, 8, 20)
SEP = date(2026, 9, 10)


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
    assert "rain_26d" in result.factors
    assert "season" in result.factors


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


def test_ground_frost_halves_boletes() -> None:
    days = make_days(SEP, 40, rain=4)
    mild = compute("bolete", Series(days, LAT), 39).score
    days[-1] = replace(days[-1], ground_min=-3.0)
    frosty = compute("bolete", Series(days, LAT), 39).score
    assert frosty == pytest.approx(mild / 2, abs=1)


def test_heavy_rain_is_not_a_minus() -> None:
    wet = Series(make_days(SEP, 60, rain=4), LAT)
    very_wet = Series(make_days(SEP, 60, rain=12), LAT)
    for group in ("chanterelle", "bolete", "autumn_mushrooms", "milk_cap"):
        assert compute(group, very_wet, 59).score >= compute(group, wet, 59).score


@pytest.mark.parametrize("group", ["chanterelle", "bolete", "autumn_mushrooms", "milk_cap"])
def test_mushroom_season_follows_the_calendar(group) -> None:
    """The same weather scores nothing in May and high in September."""

    def score(end: date, latitude: float) -> int:
        days = make_days(end, 60, tmean=12, soil=12, rain=3.5)
        return compute(group, Series(days, latitude), 59).score

    assert score(date(2026, 5, 20), LAT) == 0
    assert score(date(2026, 9, 28), LAT) >= 90
    assert score(date(2026, 3, 30), -40) >= 90  # southern autumn
    assert score(date(2026, 11, 20), -40) == 0  # southern spring


def _after_winter(end: date, thaw_days: int = 10) -> list:
    """Mild autumn, three weeks of frost (66 freezing degree days), then a wet thaw."""
    winter_end = end - timedelta(days=thaw_days)
    autumn = make_days(winter_end - timedelta(days=22), 60, tmean=8, soil=8, rain=3)
    winter = make_days(winter_end, 22, tmean=-3, soil=-1, ground_min=-6, rain=2, snow=0.1)
    thaw = make_days(end, thaw_days, tmean=5, soil=4, ground_min=1, rain=4)
    return autumn + winter + thaw


@pytest.mark.parametrize(
    ("end", "latitude"),
    [(date(2026, 12, 27), 60.7), (date(2027, 1, 5), 60.7), (date(2026, 6, 27), -45)],
)
@pytest.mark.parametrize("group", ["chanterelle", "bolete", "autumn_mushrooms", "milk_cap"])
def test_winter_thaw_does_not_reopen_mushrooms(group, end, latitude) -> None:
    """Seen on 27 December 2026: autumn mushrooms 65, best day 92 after New Year."""
    days = _after_winter(end)
    result = compute(group, Series(days, latitude), len(days) - 1)
    assert not result.in_season
    assert result.score == 0


@pytest.mark.parametrize(("tmean", "low", "high"), [(-0.8, 90, 100), (-2.5, 40, 60)])
def test_short_frost_only_lowers_autumn_mushrooms(tmean, low, high) -> None:
    """8 and 25 freezing degree days: a cold snap does not end the season."""
    days = make_days(date(2026, 12, 27), 90, tmean=6, soil=5, ground_min=1, rain=4)
    for k in range(-40, -30):
        days[k] = replace(days[k], temp_mean=tmean)
    result = compute("autumn_mushrooms", Series(days, LAT), 89)
    assert result.in_season
    assert low <= result.score <= high


def test_mild_winter_keeps_autumn_mushrooms_open() -> None:
    days = make_days(date(2027, 1, 20), 110, tmean=8, soil=8, ground_min=2, rain=4)
    assert compute("autumn_mushrooms", Series(days, 44.0), 109).score >= 90


def test_last_spring_frost_does_not_count_as_winter() -> None:
    spring = make_days(date(2026, 6, 30), 60, tmean=-3, rain=3)
    summer = make_days(date(2026, 7, 25), 25, tmean=14, rain=4)
    result = compute("chanterelle", Series(spring + summer, LAT), 84)
    assert result.factors["freezing_degree_days"].value == 0


def test_morels_ignore_the_past_winter() -> None:
    winter = make_days(date(2026, 4, 1), 60, tmean=-5, rain=2)
    spring = make_days(date(2026, 5, 11), 40, tmean=9, soil=8, rain=3)
    assert compute("morel", Series(winter + spring, LAT), 99).score >= 80


def test_season_day_hemispheres() -> None:
    assert season_day(date(2026, 1, 1), 60) == 1
    assert season_day(date(2026, 12, 31), 60) == 365
    assert season_day(date(2026, 7, 2), -40) in (365, 1)
    assert season_day(date(2028, 12, 31), 60) == 366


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


@pytest.mark.parametrize("snow", [True, False])
def test_midwinter_thaw_does_not_reopen_lingonberry(snow) -> None:
    """Seen on 23 December 2026: 0 today, then 100 for the thaw days after it."""
    end = date(2026, 12, 24)
    ripe = make_days(date(2026, 11, 20), 324, tmean=9, rain=2)
    if snow:
        winter = make_days(end - timedelta(days=5), 29, tmean=1, soil=1, snow=0.1)
    else:
        winter = make_days(end - timedelta(days=5), 29, tmean=-3, soil=0)
    thaw = make_days(end, 5, tmean=4, soil=3, rain=3)
    series = Series(ripe + winter + thaw, LAT)
    assert compute("lingonberry", series, 323).score >= 90
    result = compute("lingonberry", series, len(series.days) - 1)
    assert not result.in_season
    assert result.score == 0


def test_short_early_snow_keeps_lingonberry_open() -> None:
    days = make_days(date(2026, 10, 20), 293, tmean=10, rain=2)
    for k in range(-9, -5):
        days[k] = replace(days[k], snow_depth=0.05)
    assert compute("lingonberry", Series(days, LAT), 292).in_season


def test_annual_degree_days_needs_a_full_year() -> None:
    assert annual_degree_days(make_days(AUG, 200, tmean=9)) is None
    assert annual_degree_days(make_days(AUG, 1096, tmean=9)) == pytest.approx(1461)
    assert annual_degree_days(make_days(AUG, 1096, tmean=-3)) == 0


@pytest.mark.parametrize(
    ("annual", "scale"), [(None, 1.0), (1600, 1.0), (900, 0.75), (0, 0.6), (9000, 1.4)]
)
def test_ripeness_scale(annual, scale) -> None:
    assert ripeness_scale(annual) == pytest.approx(scale)


def test_berries_ripen_on_less_warmth_in_a_cold_climate() -> None:
    start = date(2026, 1, 1)
    days = make_days(start + timedelta(days=119), 120, tmean=17, rain=2)  # 12 Cd a day
    default, cold = Series(days, LAT), Series(days, LAT, 900)
    # 600 Cd: lingonberry opens at 715 Cd by default, at 536 Cd in Lapland.
    assert compute("lingonberry", default, 49).score == 0
    assert compute("lingonberry", cold, 49).in_season
    # 456 Cd: bilberry opens at 555 Cd by default, at 416 Cd in Lapland.
    assert compute("bilberry", default, 37).score == 0
    assert compute("bilberry", cold, 37).in_season
    # Mushrooms and cloudberry do not depend on it.
    for group in ("chanterelle", "morel", "cloudberry"):
        assert compute(group, default, 45).score == compute(group, cold, 45).score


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

"""Scoring model: pure functions, no Home Assistant imports.

Each index = 100 x season gate x min(weighted factor sum, cap) + bonus,
clamped to 0..100. For mushrooms the cap also includes a limiting-factor rule:
twice the weaker of the rain and warmth scores, so no rain means no mushrooms.
Every factor is scored 0..1 with a trapezoid. See the
scoring model spec linked in the README for where the numbers come from.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date
from typing import TYPE_CHECKING

from .const import (
    GROUP_AUTUMN,
    GROUP_BILBERRY,
    GROUP_BOLETE,
    GROUP_CHANTERELLE,
    GROUP_CLOUDBERRY,
    GROUP_LINGONBERRY,
    GROUP_MILK_CAP,
    GROUP_MOREL,
)

if TYPE_CHECKING:
    from .api import DayWeather

# Raise by one when scores change, so that logged finds are scored again.
MODEL_VERSION = 1

INF = float("inf")
DEGREE_DAY_BASE = 5.0
FROST_C = -2.0
HEAT_C = 28.0
SOAKING_RAIN_MM = 5.0
SUPPORTED_LAT = (35.0, 70.0)


def trapezoid(x: float | None, lo0: float, lo1: float, hi1: float, hi0: float) -> float:
    """0 at/below lo0, rising to 1 at lo1, flat to hi1, back to 0 at hi0."""
    if x is None:
        return 0.0
    if x <= lo0 or x >= hi0:
        return 0.0
    if lo1 <= x <= hi1:
        return 1.0
    if x < lo1:
        return (x - lo0) / (lo1 - lo0)
    return (hi0 - x) / (hi0 - hi1)


def season_start(day: date, latitude: float) -> date:
    """Degree days restart on 1 Jan (north) or 1 Jul (south)."""
    if latitude >= 0:
        return date(day.year, 1, 1)
    return date(day.year if day.month >= 7 else day.year - 1, 7, 1)


def is_supported_latitude(latitude: float) -> bool:
    """Models are built for temperate and boreal forest."""
    return SUPPORTED_LAT[0] <= abs(latitude) <= SUPPORTED_LAT[1]


@dataclass(slots=True)
class Factor:
    """One explained input to a score."""

    value: float | None
    score: float
    unit: str = ""

    def as_text(self) -> str:
        if self.value is None:
            return f"unknown ({self.score:.2f})"
        return f"{self.value:.1f}{(' ' + self.unit) if self.unit else ''} ({self.score:.2f})"


@dataclass(slots=True)
class IndexResult:
    """A computed index with its explanation."""

    score: int
    in_season: bool
    factors: dict[str, Factor] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


class Series:
    """Daily weather with window helpers. Index 0 is the oldest day."""

    def __init__(self, days: Sequence[DayWeather], latitude: float) -> None:
        self.days = list(days)
        self.latitude = latitude
        self._dd: list[float] = []
        running = 0.0
        current_start: date | None = None
        for d in self.days:
            start = season_start(d.day, latitude)
            if start != current_start:
                current_start = start
                running = 0.0
            if d.temp_mean is not None:
                running += max(0.0, d.temp_mean - DEGREE_DAY_BASE)
            self._dd.append(running)

    def index_of(self, day: date) -> int | None:
        for i, d in enumerate(self.days):
            if d.day == day:
                return i
        return None

    def window(self, i: int, length: int) -> list[DayWeather]:
        return self.days[max(0, i - length + 1) : i + 1]

    def rain(self, i: int, length: int) -> float:
        return sum(d.precipitation for d in self.window(i, length))

    def mean_air(self, i: int, length: int) -> float | None:
        vals = [d.temp_mean for d in self.window(i, length) if d.temp_mean is not None]
        return sum(vals) / len(vals) if vals else None

    def mean_soil(self, i: int, length: int) -> float | None:
        vals = [d.soil_temp for d in self.window(i, length) if d.soil_temp is not None]
        if vals:
            return sum(vals) / len(vals)
        return self.mean_air(i, length)  # archive days have no soil temperature

    def frost_nights(self, i: int, length: int, threshold: float = FROST_C) -> int:
        return sum(
            1
            for d in self.window(i, length)
            if d.ground_min is not None and d.ground_min < threshold
        )

    def hot_days(self, i: int, length: int) -> int:
        return sum(
            1 for d in self.window(i, length) if d.temp_max is not None and d.temp_max > HEAT_C
        )

    def days_since_rain(self, i: int, limit: int = 30) -> int:
        """Days since the last 3-day spell that brought a soaking rain."""
        for back in range(min(limit, i + 1)):
            if self.rain(i - back, 3) >= SOAKING_RAIN_MM:
                return back
        return limit

    def snow_cover(self, i: int) -> bool:
        return any((d.snow_depth or 0) > 0.01 for d in self.window(i, 3))

    def degree_days(self, i: int) -> float:
        return self._dd[i]

    def frost_during(self, i: int, dd_lo: float, dd_hi: float) -> int:
        """Ground-frost nights while the degree-day sum was in [dd_lo, dd_hi]."""
        start = season_start(self.days[i].day, self.latitude)
        count = 0
        for k in range(i + 1):
            if self.days[k].day < start:
                continue
            if dd_lo <= self._dd[k] <= dd_hi:
                g = self.days[k].ground_min
                if g is not None and g < FROST_C:
                    count += 1
        return count

    def cold_shock(self, i: int, lag_from: int = 7, lag_to: int = 14) -> bool:
        """Weekly mean air temperature fell below 14 C between 7 and 14 days ago."""
        for back in range(lag_from, lag_to + 1):
            k = i - back
            if k < 7:
                break
            now, before = self.mean_air(k, 7), self.mean_air(k - 1, 7)
            if now is not None and before is not None and now < 14.0 <= before:
                return True
        return False


def _drought(series: Series, i: int) -> Factor:
    days = series.days_since_rain(i)
    return Factor(days, trapezoid(days, -INF, -1, 5, 15), "d")


def _heat_multiplier(series: Series, i: int) -> float:
    return max(0.5, 1.0 - 0.1 * series.hot_days(i, 7))


def _limiting(*scores: float) -> float:
    """Mushrooms need both moisture and warmth: the weakest caps the total."""
    return min(1.0, 2 * min(scores))


def _finish(raw: float, cap: float, gate: bool, bonus: float = 0.0) -> int:
    if not gate:
        return 0
    return max(0, min(100, round(100 * (min(raw, cap) + bonus))))


def chanterelle(series: Series, i: int) -> IndexResult:
    soil = series.mean_soil(i, 7)
    rain = series.rain(i, 14)
    f = {
        "rain_14d": Factor(rain, trapezoid(rain, 10, 30, 80, 150), "mm"),
        "soil_temp_7d": Factor(soil, trapezoid(soil, 8, 12, 18, 24), "°C"),
        "drought": _drought(series, i),
    }
    frost = series.frost_nights(i, 7)
    f["frost_nights_7d"] = Factor(frost, 1.0 if frost < 2 else 0.3)
    gate = soil is not None and soil > 5 and not series.snow_cover(i)
    raw = 0.5 * f["rain_14d"].score + 0.3 * f["soil_temp_7d"].score + 0.2 * f["drought"].score
    raw *= _heat_multiplier(series, i)
    cap = min(1.0 if frost < 2 else 0.3, _limiting(f["rain_14d"].score, f["soil_temp_7d"].score))
    return IndexResult(_finish(raw, cap, gate), gate, f)


def bolete(series: Series, i: int) -> IndexResult:
    air = series.mean_air(i, 20)
    soil = series.mean_soil(i, 7)
    rain = series.rain(i, 26)
    f = {
        "rain_26d": Factor(rain, trapezoid(rain, 20, 60, 120, 200), "mm"),
        "air_temp_20d": Factor(air, trapezoid(air, 7, 11, 16, 21), "°C"),
        "drought": _drought(series, i),
    }
    frost = series.frost_nights(i, 7)
    f["frost_nights_7d"] = Factor(frost, 1.0 if frost == 0 else 0.0)
    shock = series.cold_shock(i)
    gate = soil is not None and soil > 5 and not series.snow_cover(i)
    raw = 0.45 * f["rain_26d"].score + 0.35 * f["air_temp_20d"].score + 0.2 * f["drought"].score
    raw *= _heat_multiplier(series, i)
    cap = min(1.0 if frost == 0 else 0.0, _limiting(f["rain_26d"].score, f["air_temp_20d"].score))
    bonus = 0.1 if shock and cap > 0 else 0.0
    notes = ["cold-shock trigger 7-14 days ago"] if shock else []
    return IndexResult(_finish(raw, cap, gate, bonus), gate, f, notes)


def autumn_mushrooms(series: Series, i: int) -> IndexResult:
    air = series.mean_air(i, 20)
    soil = series.mean_soil(i, 7)
    rain = series.rain(i, 14)
    f = {
        "rain_14d": Factor(rain, trapezoid(rain, 8, 25, 70, 140), "mm"),
        "air_temp_20d": Factor(air, trapezoid(air, 0, 4, 12, 16), "°C"),
        "drought": _drought(series, i),
    }
    hard = series.frost_nights(i, 7, threshold=-4.0)
    f["hard_frost_nights_7d"] = Factor(hard, 1.0 if hard < 3 else 0.0)
    gate = soil is not None and soil > 2 and not series.snow_cover(i)
    raw = 0.5 * f["rain_14d"].score + 0.3 * f["air_temp_20d"].score + 0.2 * f["drought"].score
    cap = min(1.0 if hard < 3 else 0.0, _limiting(f["rain_14d"].score, f["air_temp_20d"].score))
    return IndexResult(_finish(raw, cap, gate), gate, f)


def bilberry(series: Series, i: int) -> IndexResult:
    dd = series.degree_days(i)
    rain = series.rain(i, 14)
    hot = series.hot_days(i, 7)
    f = {
        "degree_days": Factor(dd, trapezoid(dd, 555, 650, 1030, 1150), "°Cd"),
        "rain_14d": Factor(rain, min(1.0, rain / 15), "mm"),
        "hot_days_7d": Factor(hot, max(0.0, 1 - hot / 7)),
    }
    flower_frost = series.frost_during(i, 70, 200)
    f["flowering_frost_nights"] = Factor(flower_frost, max(0.4, 1 - 0.2 * flower_frost))
    gate = 555 < dd < 1150 and not series.snow_cover(i)
    raw = 0.7 * f["degree_days"].score + 0.2 * f["rain_14d"].score + 0.1 * f["hot_days_7d"].score
    return IndexResult(_finish(raw, f["flowering_frost_nights"].score, gate), gate, f)


def lingonberry(series: Series, i: int) -> IndexResult:
    dd = series.degree_days(i)
    rain = series.rain(i, 14)
    f = {
        # Ripe berries stay on the bushes until snow, so ripeness holds past 1130 °Cd.
        "degree_days": Factor(dd, trapezoid(dd, 715, 900, INF, INF), "°Cd"),
        "rain_14d": Factor(rain, min(1.0, rain / 10), "mm"),
    }
    flower_frost = series.frost_during(i, 120, 320)
    f["flowering_frost_nights"] = Factor(flower_frost, max(0.4, 1 - 0.2 * flower_frost))
    first_frost = series.frost_during(i, 715, INF) > 0
    gate = dd > 715 and not series.snow_cover(i)
    raw = 0.8 * f["degree_days"].score + 0.2 * f["rain_14d"].score
    bonus = 0.1 if first_frost else 0.0
    notes = ["first frost has sweetened the berries"] if first_frost else []
    return IndexResult(_finish(raw, f["flowering_frost_nights"].score, gate, bonus), gate, f, notes)


def cloudberry(series: Series, i: int) -> IndexResult:
    """Bog berry that ripens before bilberry; very sensitive to frost at flowering.

    Bands are starting heuristics (no published degree-day study found):
    ripe at about 450-650 Cd, flowering at about 50-150 Cd.
    """
    dd = series.degree_days(i)
    rain = series.rain(i, 14)
    hot = series.hot_days(i, 7)
    f = {
        "degree_days": Factor(dd, trapezoid(dd, 400, 450, 650, 800), "°Cd"),
        "rain_14d": Factor(rain, min(1.0, rain / 15), "mm"),
        "hot_days_7d": Factor(hot, max(0.0, 1 - hot / 7)),
    }
    flower_frost = series.frost_during(i, 50, 150)
    f["flowering_frost_nights"] = Factor(flower_frost, max(0.1, 1 - 0.3 * flower_frost))
    gate = 400 < dd < 800 and not series.snow_cover(i)
    raw = 0.7 * f["degree_days"].score + 0.2 * f["rain_14d"].score + 0.1 * f["hot_days_7d"].score
    return IndexResult(_finish(raw, f["flowering_frost_nights"].score, gate), gate, f)


def morel(series: Series, i: int) -> IndexResult:
    """Spring morels: soil warming to 10-16 C after snowmelt, with spring rain.

    Only scored early in the season (under 500 Cd). Soil band from extension
    guidance of 50-60 F at 4 inches; the rest are starting heuristics.
    """
    soil = series.mean_soil(i, 7)
    rain = series.rain(i, 14)
    dd = series.degree_days(i)
    f = {
        "rain_14d": Factor(rain, trapezoid(rain, 10, 25, 70, 140), "mm"),
        "soil_temp_7d": Factor(soil, trapezoid(soil, 7, 10, 16, 20), "°C"),
        "drought": _drought(series, i),
        "degree_days": Factor(dd, 1.0 if dd < 500 else 0.0, "°Cd"),
    }
    frost = series.frost_nights(i, 3)
    f["frost_nights_3d"] = Factor(frost, 1.0 if frost == 0 else 0.5)
    gate = dd < 500 and soil is not None and soil > 5 and not series.snow_cover(i)
    raw = 0.4 * f["rain_14d"].score + 0.4 * f["soil_temp_7d"].score + 0.2 * f["drought"].score
    cap = min(1.0 if frost == 0 else 0.5, _limiting(f["rain_14d"].score, f["soil_temp_7d"].score))
    return IndexResult(_finish(raw, cap, gate), gate, f)


def milk_cap(series: Series, i: int) -> IndexResult:
    """Late-summer and autumn milk caps (Lactarius): like boletes, a bit cooler."""
    air = series.mean_air(i, 20)
    soil = series.mean_soil(i, 7)
    rain = series.rain(i, 21)
    f = {
        "rain_21d": Factor(rain, trapezoid(rain, 20, 50, 110, 180), "mm"),
        "air_temp_20d": Factor(air, trapezoid(air, 5, 9, 15, 19), "°C"),
        "drought": _drought(series, i),
    }
    frost = series.frost_nights(i, 7)
    f["frost_nights_7d"] = Factor(frost, 1.0 if frost < 2 else 0.0)
    gate = soil is not None and soil > 4 and not series.snow_cover(i)
    raw = 0.45 * f["rain_21d"].score + 0.35 * f["air_temp_20d"].score + 0.2 * f["drought"].score
    raw *= _heat_multiplier(series, i)
    cap = min(1.0 if frost < 2 else 0.0, _limiting(f["rain_21d"].score, f["air_temp_20d"].score))
    return IndexResult(_finish(raw, cap, gate), gate, f)


MODELS = {
    GROUP_CHANTERELLE: chanterelle,
    GROUP_BOLETE: bolete,
    GROUP_AUTUMN: autumn_mushrooms,
    GROUP_BILBERRY: bilberry,
    GROUP_LINGONBERRY: lingonberry,
    GROUP_CLOUDBERRY: cloudberry,
    GROUP_MOREL: morel,
    GROUP_MILK_CAP: milk_cap,
}


def compute(group: str, series: Series, i: int) -> IndexResult:
    """Compute one group's index for day i of the series."""
    return MODELS[group](series, i)


# --- Forecast features -------------------------------------------------------

BEST_DAY_HORIZON = 7
FLUSH_TRIGGER_MM = 15.0
FLUSH_MIN_SOIL_C = 8.0
FLUSH_LAG_DAYS = 10
FLUSH_WINDOW = (7, 14)


@dataclass(slots=True)
class BestDay:
    """Highest-scoring day in the coming week for one group."""

    day: date
    score: int
    daily: dict[str, int]
    trend: dict[str, int]


@dataclass(slots=True)
class Flush:
    """Expected mushroom flush after a soaking rain."""

    days_until: int | None
    trigger_day: date | None = None
    expected_day: date | None = None
    window_start: date | None = None
    window_end: date | None = None


def best_day(group: str, series: Series, today: int, horizon: int = BEST_DAY_HORIZON) -> BestDay:
    """Score today and the next `horizon` days; days beyond go to a trend."""
    last = len(series.days) - 1
    daily: dict[str, int] = {}
    for i in range(today, min(today + horizon, last) + 1):
        daily[series.days[i].day.isoformat()] = compute(group, series, i).score
    trend = {
        series.days[i].day.isoformat(): compute(group, series, i).score
        for i in range(min(today + horizon, last) + 1, last + 1)
    }
    # Earliest day wins a tie, so "today" is preferred when nothing is better.
    best_key = max(daily, key=lambda k: (daily[k], -date.fromisoformat(k).toordinal()))
    return BestDay(date.fromisoformat(best_key), daily[best_key], daily, trend)


def next_flush(series: Series, today: int) -> Flush:
    """Days until mushrooms are expected after a >= 15 mm rain in warm soil.

    Triggers are looked for from 14 days ago to 7 days ahead. 0 means a flush
    window is open now; None means no trigger in that range.
    """
    lo, hi = FLUSH_WINDOW
    today_day = series.days[today].day
    best: Flush | None = None
    for k in range(max(0, today - hi), min(len(series.days) - 1, today + BEST_DAY_HORIZON) + 1):
        if series.rain(k, 3) < FLUSH_TRIGGER_MM:
            continue
        soil = series.mean_soil(k, 7)
        if soil is None or soil < FLUSH_MIN_SOIL_C or series.snow_cover(k):
            continue
        trigger = series.days[k].day
        start = trigger.fromordinal(trigger.toordinal() + lo)
        end = trigger.fromordinal(trigger.toordinal() + hi)
        if end < today_day:
            continue
        expected = trigger.fromordinal(trigger.toordinal() + FLUSH_LAG_DAYS)
        days = 0 if start <= today_day else (expected - today_day).days
        candidate = Flush(days, trigger, expected, start, end)
        if best is None or candidate.days_until < best.days_until:  # type: ignore[operator]
            best = candidate
    return best or Flush(None)

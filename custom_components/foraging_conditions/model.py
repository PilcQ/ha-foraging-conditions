"""Scoring model: pure functions, no Home Assistant imports.

Berries: 100 x season gate x min(weighted factor sum, cap) + bonus.
Mushrooms: 100 x season (0..1, faded out by winter frost) x min(weighted factor
sum, limiting-factor cap) x frost and heat multipliers. The cap is twice the weaker
of the rain and warmth scores, so no rain means no mushrooms. Everything is clamped
to 0..100 and every factor is scored 0..1 with a trapezoid. The mushroom numbers were
fitted to public finds (GBIF, 2016-2025) and ERA5 weather, and checked on separate
places.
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
MODEL_VERSION = 4

INF = float("inf")
DEGREE_DAY_BASE = 5.0
FROST_C = -2.0
HEAT_C = 28.0
SOAKING_RAIN_MM = 5.0
SUPPORTED_LAT = (35.0, 70.0)
# Freezing degree days (sum of daily means below 0 °C) that end the mushroom season.
# Finds go on after a cold snap of up to about 35, so the season fades, not stops.
WINTER_FDD = (10.0, 40.0)
# The forecast request always brings 92 past days, so this window is always known.
WINTER_WINDOW_DAYS = 90
# Berries ripen on a smaller degree-day sum where summers are cold. The published
# limits hold as they are where a year brings about REFERENCE_ANNUAL_DD.
REFERENCE_ANNUAL_DD = 1600.0
RIPENESS_SCALE = (0.6, 1.4)
CLIMATE_GROUPS = (GROUP_BILBERRY, GROUP_LINGONBERRY)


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


def annual_degree_days(days: Sequence[DayWeather]) -> float | None:
    """Mean yearly degree-day sum; None if less than a year of temperatures is known."""
    sums = [max(0.0, d.temp_mean - DEGREE_DAY_BASE) for d in days if d.temp_mean is not None]
    if len(sums) < 365:
        return None
    return 365.25 * sum(sums) / len(sums)


def ripeness_scale(annual: float | None) -> float:
    """How large the local ripeness limits are compared with the published ones."""
    if annual is None:
        return 1.0
    low, high = RIPENESS_SCALE
    return min(high, max(low, (annual / REFERENCE_ANNUAL_DD) ** 0.5))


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

    def __init__(
        self,
        days: Sequence[DayWeather],
        latitude: float,
        annual_degree_days: float | None = None,
    ) -> None:
        self.days = list(days)
        self.annual_degree_days = annual_degree_days
        self.ripeness_scale = ripeness_scale(annual_degree_days)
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

    def winter_since(self, i: int, dd_from: float) -> bool:
        """Has winter come since the degree-day sum passed dd_from this season?

        Winter means a week of snow cover or a 10-day mean air temperature below
        0 °C. It stays true until the season restarts, so a thaw does not undo it.
        """
        start = season_start(self.days[i].day, self.latitude)
        for k in range(i, -1, -1):
            if self.days[k].day < start or self._dd[k] <= dd_from:
                return False
            week = self.window(k, 7)
            if len(week) == 7 and all((d.snow_depth or 0) > 0.01 for d in week):
                return True
            mean = self.mean_air(k, 10)
            if k >= 9 and mean is not None and mean < 0:
                return True
        return False

    def freezing_degree_days(self, i: int) -> float:
        """Frost sum of the last 90 days, not counting the spring before the season.

        It keeps its value through a thaw and over New Year.
        """
        since_midsummer = (season_day(self.days[i].day, self.latitude) - 183) % 365 + 1
        window = self.window(i, min(WINTER_WINDOW_DAYS, since_midsummer))
        return sum(max(0.0, -d.temp_mean) for d in window if d.temp_mean is not None)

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


def season_day(day: date, latitude: float) -> int:
    """Day of the year, shifted by half a year in the southern hemisphere."""
    number = day.timetuple().tm_yday
    return number if latitude >= 0 else (number + 181) % 365 + 1


def _calendar_season(series: Series, i: int, start: int, full: int) -> Factor:
    """Mushroom season by calendar: builds up from `start` to `full`, fades in early spring.

    Winter frost ends the season earlier where winters are cold (see `_winter`); where
    they are mild (Mediterranean, California) it goes on past New Year.
    """
    number = season_day(series.days[i].day, series.latitude)
    rising = trapezoid(number, start, full, INF, INF)
    carried_over = trapezoid(number, -INF, -1, 60, 100)
    return Factor(number, max(rising, carried_over), "day")


def _winter(series: Series, i: int) -> Factor:
    """Fades to 0 as winter frost adds up, so a midwinter thaw does not reopen the season."""
    frost = series.freezing_degree_days(i)
    return Factor(frost, trapezoid(frost, -INF, -1, *WINTER_FDD), "°Cd")


def _limiting(*scores: float) -> float:
    """Mushrooms need both moisture and warmth: the weakest caps the total."""
    return min(1.0, 2 * min(scores))


def _finish(raw: float, cap: float, gate: bool, bonus: float = 0.0) -> int:
    if not gate:
        return 0
    return max(0, min(100, round(100 * (min(raw, cap) + bonus))))


def _mushroom_index(
    series: Series,
    i: int,
    *,
    rain_days: int,
    rain_mm: tuple[float, float],
    air: tuple[float, float, float, float],
    dry_limit: float,
    frost: tuple[int, float],
    heat_step: float,
    season: Factor,
    weights: tuple[float, float, float],
    bonus: float = 0.0,
    ends_in_winter: bool = True,
) -> IndexResult:
    """Shared shape of the mushroom indexes, fitted to public finds 2016-2025.

    Long rain memory carries the most weight, and heavy rain is never a minus:
    finds keep getting more common up to the wettest weeks in the data.
    """
    w_long, w_week, w_air = weights
    rain = series.rain(i, rain_days)
    week = series.rain(i, 7)
    temp = series.mean_air(i, 20)
    soil = series.mean_soil(i, 7)
    days = series.days_since_rain(i)
    frosty = series.frost_nights(i, 7)
    frost_limit, frost_factor = frost
    f = {
        f"rain_{rain_days}d": Factor(rain, trapezoid(rain, *rain_mm, INF, INF), "mm"),
        "rain_7d": Factor(week, trapezoid(week, 0, 30, INF, INF), "mm"),
        "air_temp_20d": Factor(temp, trapezoid(temp, *air), "°C"),
        "drought": Factor(days, trapezoid(days, -INF, -1, 3, dry_limit), "d"),
        "frost_nights_7d": Factor(frosty, frost_factor if frosty >= frost_limit else 1.0),
        "season": season,
    }
    season_score = season.score
    if ends_in_winter:
        f["freezing_degree_days"] = _winter(series, i)
        season_score *= f["freezing_degree_days"].score
    long_score, air_score = f[f"rain_{rain_days}d"].score, f["air_temp_20d"].score
    raw = (
        w_long * long_score
        + w_week * f["rain_7d"].score
        + w_air * air_score
        + (1 - w_long - w_week - w_air) * f["drought"].score
    )
    raw = min(raw, _limiting(long_score, air_score))
    raw *= f["frost_nights_7d"].score
    raw *= max(0.4, 1.0 - heat_step * series.hot_days(i, 7))
    gate = season_score > 0 and soil is not None and soil > 2 and not series.snow_cover(i)
    if raw <= 0:
        bonus = 0.0
    return IndexResult(_finish((raw + bonus) * season_score, 1.0, gate), gate, f)


def chanterelle(series: Series, i: int) -> IndexResult:
    return _mushroom_index(
        series,
        i,
        rain_days=26,
        rain_mm=(20, 90),
        air=(5, 9, 18, 26),
        dry_limit=15,
        frost=(2, 0.5),
        heat_step=0.05,
        season=_calendar_season(series, i, 150, 230),
        weights=(0.6, 0.2, 0.1),
    )


def bolete(series: Series, i: int) -> IndexResult:
    shock = series.cold_shock(i)
    result = _mushroom_index(
        series,
        i,
        rain_days=26,
        rain_mm=(10, 80),
        air=(5, 8, 14, 21),
        dry_limit=20,
        frost=(1, 0.5),
        heat_step=0.1,
        season=_calendar_season(series, i, 160, 240),
        weights=(0.6, 0.1, 0.2),
        bonus=0.1 if shock else 0.0,
    )
    if shock:
        result.notes.append("cold-shock trigger 7-14 days ago")
    return result


def autumn_mushrooms(series: Series, i: int) -> IndexResult:
    return _mushroom_index(
        series,
        i,
        rain_days=35,
        rain_mm=(10, 100),
        air=(-2, 3, 14, 22),
        dry_limit=15,
        frost=(3, 0.7),
        heat_step=0.1,
        season=_calendar_season(series, i, 190, 270),
        weights=(0.6, 0.1, 0.1),
    )


def milk_cap(series: Series, i: int) -> IndexResult:
    """Late-summer and autumn milk caps (Lactarius)."""
    return _mushroom_index(
        series,
        i,
        rain_days=35,
        rain_mm=(10, 90),
        air=(1, 7, 15, 22),
        dry_limit=20,
        frost=(2, 0.5),
        heat_step=0.1,
        season=_calendar_season(series, i, 170, 250),
        weights=(0.6, 0.1, 0.1),
    )


def morel(series: Series, i: int) -> IndexResult:
    """Spring morels, timed by degree days: most finds fall at about 60-260 Cd."""
    dd = series.degree_days(i)
    return _mushroom_index(
        series,
        i,
        rain_days=35,
        rain_mm=(10, 90),
        air=(1, 6, 11, 19),
        dry_limit=20,
        frost=(3, 0.7),
        heat_step=0.05,
        season=Factor(dd, trapezoid(dd, 0, 60, 260, 550), "°Cd"),
        weights=(0.6, 0.1, 0.2),
        ends_in_winter=False,
    )


def bilberry(series: Series, i: int) -> IndexResult:
    dd = series.degree_days(i)
    k = series.ripeness_scale
    rain = series.rain(i, 14)
    hot = series.hot_days(i, 7)
    f = {
        "degree_days": Factor(dd, trapezoid(dd / k, 555, 650, 1030, 1150), "°Cd"),
        "rain_14d": Factor(rain, min(1.0, rain / 15), "mm"),
        "hot_days_7d": Factor(hot, max(0.0, 1 - hot / 7)),
    }
    flower_frost = series.frost_during(i, 70 * k, 200 * k)
    f["flowering_frost_nights"] = Factor(flower_frost, max(0.4, 1 - 0.2 * flower_frost))
    gate = 555 < dd / k < 1150 and not series.snow_cover(i)
    raw = 0.7 * f["degree_days"].score + 0.2 * f["rain_14d"].score + 0.1 * f["hot_days_7d"].score
    return IndexResult(_finish(raw, f["flowering_frost_nights"].score, gate), gate, f)


def lingonberry(series: Series, i: int) -> IndexResult:
    dd = series.degree_days(i)
    k = series.ripeness_scale
    rain = series.rain(i, 14)
    f = {
        # Ripe berries stay on the bushes until snow, so ripeness holds past 1130 °Cd.
        "degree_days": Factor(dd, trapezoid(dd / k, 715, 900, INF, INF), "°Cd"),
        "rain_14d": Factor(rain, min(1.0, rain / 10), "mm"),
    }
    flower_frost = series.frost_during(i, 120 * k, 320 * k)
    f["flowering_frost_nights"] = Factor(flower_frost, max(0.4, 1 - 0.2 * flower_frost))
    first_frost = series.frost_during(i, 715 * k, INF) > 0
    winter = series.winter_since(i, 715 * k)
    gate = dd / k > 715 and not series.snow_cover(i) and not winter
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

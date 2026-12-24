"""Data update coordinator for Foraging Conditions."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import DayWeather, OpenMeteoClient, OpenMeteoError
from .climate import ClimateStore
from .const import (
    ALL_GROUPS,
    CONF_DATA_SOURCE,
    CONF_GROUPS,
    CONF_PERSONAL_INDEX,
    DOMAIN,
    SOURCE_AUTO,
    SOURCE_FMI,
    UPDATE_INTERVAL,
)
from .finds import Find, FindLog
from .fmi import FmiClient, FmiDaily, FmiError, in_finland, merge
from .model import (
    CLIMATE_GROUPS,
    MODEL_VERSION,
    BestDay,
    Flush,
    IndexResult,
    Series,
    annual_degree_days,
    best_day,
    compute,
    is_supported_latitude,
    next_flush,
    season_start,
)
from .personal import adjust, anchor

_LOGGER = logging.getLogger(__name__)

CLIMATE_YEARS = 3

type ForagingConfigEntry = ConfigEntry[ForagingCoordinator]


@dataclass(slots=True)
class ForagingData:
    """Everything the sensors need, computed once per update."""

    series: Series
    today_index: int
    base_indexes: dict[str, IndexResult]
    indexes: dict[str, IndexResult]
    best_days: dict[str, BestDay]
    flush: Flush
    supported: bool
    fmi_used: bool = False
    fmi_distances: dict[str, float] | None = None


class ForagingCoordinator(DataUpdateCoordinator[ForagingData]):
    """Fetch Open-Meteo data and compute the indexes."""

    config_entry: ForagingConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ForagingConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.client = OpenMeteoClient(async_get_clientsession(hass))
        self.fmi = FmiClient(async_get_clientsession(hass))
        self.finds = FindLog(hass, entry.entry_id)
        self.climate = ClimateStore(hass, entry.entry_id)
        self._archive: list[DayWeather] = []
        self._archive_key: tuple[date, date] | None = None
        self._fmi: FmiDaily | None = None
        self._fmi_key: tuple[date, date] | None = None

    @property
    def latitude(self) -> float:
        return float(self.config_entry.data[CONF_LATITUDE])

    @property
    def longitude(self) -> float:
        return float(self.config_entry.data[CONF_LONGITUDE])

    @property
    def groups(self) -> list[str]:
        return list(self.config_entry.options.get(CONF_GROUPS, ALL_GROUPS))

    @property
    def use_fmi(self) -> bool:
        source = self.config_entry.options.get(CONF_DATA_SOURCE, SOURCE_AUTO)
        if source == SOURCE_FMI:
            return True
        return source == SOURCE_AUTO and in_finland(self.latitude, self.longitude)

    @property
    def personal_index(self) -> bool:
        return bool(self.config_entry.options.get(CONF_PERSONAL_INDEX, True))

    def _scores(self, series: Series, today_index: int) -> dict[str, Any]:
        """Model scores, and the same scores fitted to the user's own finds."""
        base = {g: compute(g, series, today_index) for g in self.groups}
        best = {g: best_day(g, series, today_index) for g in self.groups}
        indexes = dict(base)
        if self.personal_index:
            for g in self.groups:
                good_from = anchor(f.score for f in self.finds.of_group(g) if f.usable)
                indexes[g] = replace(base[g], score=adjust(base[g].score, good_from))
                best[g] = replace(
                    best[g],
                    score=adjust(best[g].score, good_from),
                    daily={d: adjust(s, good_from) for d, s in best[g].daily.items()},
                    trend={d: adjust(s, good_from) for d, s in best[g].trend.items()},
                )
        return {"base_indexes": base, "indexes": indexes, "best_days": best}

    @staticmethod
    def _score_find(find: Find, series: Series) -> bool:
        """Store the model's score for the day of the find, if its weather is known."""
        i = series.index_of(date.fromisoformat(find.day))
        if i is None:
            return False
        result = compute(find.group, series, i)
        # Without the climate normal a berry score is provisional: score it again later.
        provisional = series.annual_degree_days is None and find.group in CLIMATE_GROUPS
        version = 0 if provisional else MODEL_VERSION
        new = (result.score, result.in_season, version)
        changed = new != (find.score, find.in_season, find.model)
        find.score, find.in_season, find.model = new
        return changed

    async def _async_rescore_finds(self, series: Series) -> None:
        """Score finds again after a model change, or if weather was missing earlier."""
        pending = [f for f in self.finds.finds if f.model != MODEL_VERSION or not f.usable]
        if any([self._score_find(f, series) for f in pending]):
            await self.finds.async_save()

    async def _async_finds_changed(self) -> None:
        await self.finds.async_save()
        self.data = replace(self.data, **self._scores(self.data.series, self.data.today_index))
        self.async_update_listeners()

    async def async_log_find(self, group: str, day: date) -> tuple[Find, bool]:
        """Store a find and refresh the indexes without fetching weather."""
        find, created = self.finds.add(group, day)
        if created:
            self._score_find(find, self.data.series)
            await self._async_finds_changed()
        return find, created

    async def async_remove_find(self, find_id: str) -> bool:
        """Remove a find; False if it does not exist."""
        if not self.finds.remove(find_id):
            return False
        await self._async_finds_changed()
        return True

    async def _async_fmi(self, first_day: date, today: date) -> FmiDaily | None:
        """Measured daily values from FMI stations, cached per day."""
        key = (first_day, today)
        if key == self._fmi_key and self._fmi is not None:
            return self._fmi
        try:
            self._fmi = await self.fmi.async_get_daily(
                self.latitude, self.longitude, first_day, today - timedelta(days=1)
            )
            self._fmi_key = key
        except FmiError as err:
            _LOGGER.warning("FMI open data unavailable, using Open-Meteo only: %s", err)
            return self._fmi
        return self._fmi

    async def _async_archive(self, first_day: date, today: date) -> list[DayWeather]:
        """History from the season start up to the forecast window, cached per day."""
        start = season_start(today, self.latitude)
        end = first_day - timedelta(days=1)
        if start > end:
            return []
        key = (start, end)
        if key != self._archive_key:
            try:
                self._archive = await self.client.async_get_archive(
                    self.latitude, self.longitude, start, end
                )
                self._archive_key = key
            except OpenMeteoError as err:
                # Degree days will be low until the archive answers; log and go on.
                _LOGGER.warning("Open-Meteo archive unavailable: %s", err)
                return self._archive
        return self._archive

    async def _async_climate(self, today: date) -> float | None:
        """Mean yearly degree-day sum of the last full years, refreshed once a year."""
        place = [round(self.latitude, 2), round(self.longitude, 2)]
        if not self.climate.is_current(place, today):
            try:
                days = await self.client.async_get_archive(
                    self.latitude,
                    self.longitude,
                    date(today.year - CLIMATE_YEARS, 1, 1),
                    date(today.year - 1, 12, 31),
                )
            except OpenMeteoError as err:
                _LOGGER.warning("Open-Meteo climate history unavailable: %s", err)
            else:
                value = annual_degree_days(days)
                if value is not None:
                    await self.climate.async_save(value, place, today)
        return self.climate.value(place)

    async def _async_update_data(self) -> ForagingData:
        today = dt_util.now().date()
        try:
            forecast = await self.client.async_get_forecast(self.latitude, self.longitude, today)
        except OpenMeteoError as err:
            raise UpdateFailed(f"Open-Meteo request failed: {err}") from err
        if not forecast:
            raise UpdateFailed("Open-Meteo returned no days")

        fmi_data = await self._async_fmi(forecast[0].day, today) if self.use_fmi else None
        if fmi_data is not None and fmi_data.values:
            forecast = merge(forecast, fmi_data, today)

        archive = await self._async_archive(forecast[0].day, today)
        days = [d for d in archive if d.day < forecast[0].day] + forecast
        series = Series(days, self.latitude, await self._async_climate(today))

        today_index = series.index_of(today)
        if today_index is None:
            # Open-Meteo uses the location's time zone; fall back to the last observed day.
            today_index = max(
                (i for i, d in enumerate(series.days) if d.source != "forecast"),
                default=len(series.days) - 1,
            )

        await self._async_rescore_finds(series)
        return ForagingData(
            series=series,
            today_index=today_index,
            **self._scores(series, today_index),
            flush=next_flush(series, today_index),
            supported=is_supported_latitude(self.latitude),
            fmi_used=bool(fmi_data and fmi_data.values),
            fmi_distances=(
                {k: round(v, 1) for k, v in fmi_data.distances.items()} if fmi_data else None
            ),
        )

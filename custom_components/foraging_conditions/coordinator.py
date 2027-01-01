"""Data update coordinator for Foraging Conditions."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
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
    FMI_EMPTY_UPDATES,
    RETRY_INTERVAL,
    SOURCE_AUTO,
    SOURCE_FMI,
    STARTUP_EXTRA_LIMIT,
    STARTUP_FORECAST_LIMIT,
    UPDATE_INTERVAL,
)
from .finds import Find, FindLog
from .fmi import FmiClient, FmiDaily, FmiError, FmiNoDataError, in_finland, merge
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
from .weather import Weather, WeatherStore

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
    weather_updated: datetime | None = None
    outdated: bool = False  # the stored forecast ended before today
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
        self.weather_store = WeatherStore(hass, entry.entry_id)
        self.weather = Weather(self.place)
        self._fmi_empty = 0  # updates in a row without a single observation
        self._missing: set[str] = set()  # sources that did not answer last time

    @property
    def latitude(self) -> float:
        return float(self.config_entry.data[CONF_LATITUDE])

    @property
    def longitude(self) -> float:
        return float(self.config_entry.data[CONF_LONGITUDE])

    @property
    def place(self) -> list[float]:
        return [round(self.latitude, 4), round(self.longitude, 4)]

    @property
    def _climate_place(self) -> list[float]:
        return [round(self.latitude, 2), round(self.longitude, 2)]

    @property
    def missing(self) -> list[str]:
        """Sources that did not answer last time."""
        return sorted(self._missing)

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

    def _startup_limit(self, seconds: float) -> asyncio.Timeout:
        """Limit a fetch that Home Assistant's start waits for; no extra limit later."""
        return asyncio.timeout(seconds if self.data is None else None)

    async def _async_extra[T](self, name: str, request: Awaitable[T]) -> T | None:
        """Fetch data the indexes can do without; None if it did not arrive."""
        try:
            async with self._startup_limit(STARTUP_EXTRA_LIMIT):
                result = await request
        except (OpenMeteoError, FmiError, TimeoutError) as err:
            # One warning per outage, because the retries are frequent.
            level = logging.DEBUG if name in self._missing else logging.WARNING
            _LOGGER.log(level, "%s unavailable: %s", name, str(err) or type(err).__name__)
            self._missing.add(name)
            return None
        self._missing.discard(name)
        return result

    async def _async_fmi(self, first_day: date, today: date) -> FmiDaily | None:
        """Measured daily values from FMI stations, cached per day."""
        if not self.use_fmi:
            return None
        weather = self.weather
        key = (first_day, today)
        if key != weather.fmi_key:
            fmi = await self._async_extra(
                "FMI open data", self._async_fetch_fmi(first_day, today - timedelta(days=1))
            )
            if fmi is not None:
                weather.fmi_key = key
                # Keep the earlier measurements if today brought none.
                if fmi.values or weather.fmi is None:
                    weather.fmi = fmi
        return weather.fmi

    async def _async_fetch_fmi(self, start: date, end: date) -> FmiDaily:
        """Fetch from FMI; accept "no observations" only after several updates in a row."""
        try:
            fmi = await self.fmi.async_get_daily(self.latitude, self.longitude, start, end)
        except FmiNoDataError:
            self._fmi_empty += 1
            if self._fmi_empty < FMI_EMPTY_UPDATES:
                raise
            # Most likely there is no station nearby: ask again tomorrow.
            fmi = FmiDaily()
        self._fmi_empty = 0
        return fmi

    async def _async_archive(self, first_day: date, today: date) -> list[DayWeather]:
        """History from the season start up to the forecast window, cached per day."""
        start = season_start(today, self.latitude)
        end = first_day - timedelta(days=1)
        if start > end:
            return []
        key = (start, end)
        weather = self.weather
        if key != weather.archive_key:
            # Degree days are low until the archive answers.
            archive = await self._async_extra(
                "Open-Meteo archive",
                self.client.async_get_archive(self.latitude, self.longitude, start, end),
            )
            if archive is not None:
                weather.archive, weather.archive_key = archive, key
        return weather.archive

    async def _async_climate(self, today: date) -> float | None:
        """Mean yearly degree-day sum of the last full years, refreshed once a year."""
        place = self._climate_place
        if not self.climate.is_current(place, today):
            days = await self._async_extra(
                "Open-Meteo climate history",
                self.client.async_get_archive(
                    self.latitude,
                    self.longitude,
                    date(today.year - CLIMATE_YEARS, 1, 1),
                    date(today.year - 1, 12, 31),
                ),
            )
            value = annual_degree_days(days) if days else None
            if value is not None:
                await self.climate.async_save(value, place, today)
        return self.climate.value(place)

    async def _async_forecast(self, today: date) -> list[DayWeather]:
        """A new forecast, or the last one if Open-Meteo does not answer."""
        weather = self.weather
        if weather.forecast:
            request = self.client.async_get_forecast(self.latitude, self.longitude, today)
            forecast = await self._async_extra("Open-Meteo forecast", request)
        else:
            forecast = await self._async_first_forecast(today)
        if forecast:
            weather.forecast, weather.updated = forecast, dt_util.utcnow()
        return weather.forecast

    async def _async_first_forecast(self, today: date) -> list[DayWeather]:
        """Without any earlier weather there is nothing to show, so a failure is an error."""
        try:
            async with self._startup_limit(STARTUP_FORECAST_LIMIT):
                forecast = await self.client.async_get_forecast(
                    self.latitude, self.longitude, today
                )
        except OpenMeteoError as err:
            raise UpdateFailed(f"Open-Meteo request failed: {err}") from err
        except TimeoutError:
            raise UpdateFailed("Open-Meteo request failed: TimeoutError") from None
        if not forecast:
            raise UpdateFailed("Open-Meteo returned no days")
        return forecast

    async def async_restore(self) -> bool:
        """Show the weather stored on disk, so that the start waits for no service."""
        self.weather = await self.weather_store.async_load(self.place)
        if not self.weather.forecast:
            return False
        today = dt_util.now().date()
        fmi = self.weather.fmi if self.use_fmi else None
        annual = self.climate.value(self._climate_place)
        try:
            self.data = await self._async_compute(today, fmi, self.weather.archive, annual)
        except Exception:  # a damaged file must not stop the setup
            _LOGGER.warning("The stored weather cannot be used; fetching it again")
            self.weather = Weather(self.place)
            return False
        return True

    async def _async_update_data(self) -> ForagingData:
        today = dt_util.now().date()
        # Holds if the forecast fails; the full interval returns when everything has answered.
        self.update_interval = RETRY_INTERVAL
        before = replace(self.weather)
        first_day = (await self._async_forecast(today))[0].day
        # Side by side, so that one slow source does not add to the others.
        fmi_data, archive, annual = await asyncio.gather(
            self._async_fmi(first_day, today),
            self._async_archive(first_day, today),
            self._async_climate(today),
        )
        if not self._missing:
            self.update_interval = UPDATE_INTERVAL
        if self.weather != before:
            await self.weather_store.async_save(self.weather)
        return await self._async_compute(today, fmi_data, archive, annual)

    async def _async_compute(
        self,
        today: date,
        fmi_data: FmiDaily | None,
        archive: list[DayWeather],
        annual: float | None,
    ) -> ForagingData:
        """Indexes from the weather at hand."""
        forecast = self.weather.forecast
        first_day = forecast[0].day
        if fmi_data is not None and fmi_data.values:
            forecast = merge(forecast, fmi_data, today)
        days = [d for d in archive if d.day < first_day] + forecast
        series = Series(days, self.latitude, annual)

        today_index = series.index_of(today)
        if today_index is None and today > series.days[-1].day:
            # Weather older than its own 16-day forecast: its last day is the closest.
            today_index = len(series.days) - 1
        elif today_index is None:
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
            weather_updated=self.weather.updated,
            outdated=today > series.days[-1].day,
            fmi_used=bool(fmi_data and fmi_data.values),
            fmi_distances=(
                {k: round(v, 1) for k, v in fmi_data.distances.items()} if fmi_data else None
            ),
        )

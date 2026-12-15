"""Data update coordinator for Foraging Conditions."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import DayWeather, OpenMeteoClient, OpenMeteoError
from .const import (
    ALL_GROUPS,
    CONF_DATA_SOURCE,
    CONF_GROUPS,
    DOMAIN,
    SOURCE_AUTO,
    SOURCE_FMI,
    UPDATE_INTERVAL,
)
from .fmi import FmiClient, FmiDaily, FmiError, in_finland, merge
from .model import (
    BestDay,
    Flush,
    IndexResult,
    Series,
    best_day,
    compute,
    is_supported_latitude,
    next_flush,
    season_start,
)

_LOGGER = logging.getLogger(__name__)

type ForagingConfigEntry = ConfigEntry[ForagingCoordinator]


@dataclass(slots=True)
class ForagingData:
    """Everything the sensors need, computed once per update."""

    series: Series
    today_index: int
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
        series = Series(days, self.latitude)

        today_index = series.index_of(today)
        if today_index is None:
            # Open-Meteo uses the location's time zone; fall back to the last observed day.
            today_index = max(
                (i for i, d in enumerate(series.days) if d.source != "forecast"),
                default=len(series.days) - 1,
            )

        return ForagingData(
            series=series,
            today_index=today_index,
            indexes={g: compute(g, series, today_index) for g in self.groups},
            best_days={g: best_day(g, series, today_index) for g in self.groups},
            flush=next_flush(series, today_index),
            supported=is_supported_latitude(self.latitude),
            fmi_used=bool(fmi_data and fmi_data.values),
            fmi_distances=(
                {k: round(v, 1) for k, v in fmi_data.distances.items()} if fmi_data else None
            ),
        )

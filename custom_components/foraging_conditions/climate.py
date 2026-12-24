"""Local climate normal, stored so that it is fetched only once a year."""

from __future__ import annotations

from datetime import date
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import DOMAIN

STORAGE_VERSION = 1


class ClimateStore:
    """Mean yearly degree-day sum of one forest."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.climate.{entry_id}"
        )
        self._data: dict[str, Any] = {}

    async def async_load(self) -> None:
        self._data = await self._store.async_load() or {}

    async def async_save(self, value: float, place: list[float], today: date) -> None:
        self._data = {"annual_degree_days": value, "place": place, "year": today.year}
        await self._store.async_save(self._data)

    async def async_delete_file(self) -> None:
        await self._store.async_remove()

    def value(self, place: list[float]) -> float | None:
        """The stored sum; None if there is none for this place."""
        return self._data.get("annual_degree_days") if self._data.get("place") == place else None

    def is_current(self, place: list[float], today: date) -> bool:
        return self.value(place) is not None and self._data.get("year") == today.year

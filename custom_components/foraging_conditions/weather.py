"""The last weather answers, kept on disk so that the sensors always have something to show."""

from __future__ import annotations

from dataclasses import astuple, dataclass, field, replace
from datetime import date, datetime
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .api import DayWeather
from .const import DOMAIN
from .fmi import FmiDaily

STORAGE_VERSION = 1

type DayRange = tuple[date, date]


@dataclass(slots=True)
class Weather:
    """Everything fetched for one forest."""

    place: list[float]
    updated: datetime | None = None  # when the forecast last arrived
    forecast: list[DayWeather] = field(default_factory=list)
    archive: list[DayWeather] = field(default_factory=list)
    archive_key: DayRange | None = None
    fmi: FmiDaily | None = None
    fmi_key: DayRange | None = None


def _key_out(key: DayRange | None) -> list[str] | None:
    return [d.isoformat() for d in key] if key else None


def _key_in(key: list[str] | None) -> DayRange | None:
    return (date.fromisoformat(key[0]), date.fromisoformat(key[1])) if key else None


def encode(weather: Weather) -> dict[str, Any]:
    """Plain JSON data. Slow with a whole season of days: run in the executor."""

    def days(items: list[DayWeather]) -> list[list[Any]]:
        return [[d.day.isoformat(), *astuple(d)[1:]] for d in items]

    fmi = weather.fmi
    return {
        "place": weather.place,
        "updated": weather.updated.isoformat() if weather.updated else None,
        "forecast": days(weather.forecast),
        "archive": days(weather.archive),
        "archive_key": _key_out(weather.archive_key),
        "fmi": {
            "values": {d.isoformat(): v for d, v in fmi.values.items()},
            "distances": fmi.distances,
        }
        if fmi
        else None,
        "fmi_key": _key_out(weather.fmi_key),
    }


def decode(data: dict[str, Any], place: list[float]) -> Weather | None:
    """Stored data as Weather; None if it is for another place or cannot be read."""

    def days(items: list[list[Any]]) -> list[DayWeather]:
        return [DayWeather(date.fromisoformat(day), *rest) for day, *rest in items]

    try:
        if data["place"] != place or not data["forecast"]:
            return None
        fmi = data["fmi"]
        return Weather(
            place=place,
            updated=datetime.fromisoformat(data["updated"]),
            forecast=days(data["forecast"]),
            archive=days(data["archive"]),
            archive_key=_key_in(data["archive_key"]),
            fmi=FmiDaily(
                {date.fromisoformat(d): v for d, v in fmi["values"].items()}, fmi["distances"]
            )
            if fmi
            else None,
            fmi_key=_key_in(data["fmi_key"]),
        )
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        return None


class WeatherStore:
    """The stored weather of one forest."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        self._hass = hass
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.weather.{entry_id}"
        )

    async def async_load(self, place: list[float]) -> Weather:
        """The stored weather, or an empty one."""
        data = await self._store.async_load()
        found = await self._hass.async_add_executor_job(decode, data, place) if data else None
        return found or Weather(place)

    async def async_save(self, weather: Weather) -> None:
        # A copy, because the executor must not see a half-changed object.
        data = await self._hass.async_add_executor_job(encode, replace(weather))
        await self._store.async_save(data)

    async def async_delete_file(self) -> None:
        await self._store.async_remove()

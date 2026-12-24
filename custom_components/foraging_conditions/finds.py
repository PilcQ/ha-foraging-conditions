"""The user's own finds, stored locally in Home Assistant."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from typing import Any
from uuid import uuid4

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import DOMAIN

STORAGE_VERSION = 1


@dataclass(slots=True)
class Find:
    """One find, with what the scoring model said about that day."""

    id: str
    day: str
    group: str
    score: int | None = None
    in_season: bool = False
    model: int = 0

    @property
    def usable(self) -> bool:
        """Only days the model scored in season say anything about its scale."""
        return self.in_season and self.score is not None


class FindLog:
    """Finds of one forest. One find per group and day."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.finds.{entry_id}"
        )
        self.finds: list[Find] = []

    async def async_load(self) -> None:
        data = await self._store.async_load()
        self.finds = [Find(**item) for item in (data or {}).get("finds", [])]

    async def async_save(self) -> None:
        await self._store.async_save({"finds": [asdict(f) for f in self.finds]})

    async def async_delete_file(self) -> None:
        await self._store.async_remove()

    def add(self, group: str, day: date) -> tuple[Find, bool]:
        """Return the find and whether it is new; the same day is stored once."""
        iso = day.isoformat()
        for find in self.finds:
            if find.group == group and find.day == iso:
                return find, False
        find = Find(id=uuid4().hex, day=iso, group=group)
        self.finds.append(find)
        return find, True

    def remove(self, find_id: str) -> bool:
        kept = [f for f in self.finds if f.id != find_id]
        removed = len(kept) < len(self.finds)
        self.finds = kept
        return removed

    def of_group(self, group: str) -> list[Find]:
        return [f for f in self.finds if f.group == group]

    def newest_first(self) -> list[Find]:
        # Later entries of the same day come first too.
        return sorted(reversed(self.finds), key=lambda f: f.day, reverse=True)

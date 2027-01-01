"""Actions for logging finds. The dashboard card uses them too."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import ATTR_DEVICE_ID
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.util import dt as dt_util
import voluptuous as vol

from .const import ALL_GROUPS, DOMAIN
from .coordinator import ForagingCoordinator
from .finds import Find

ACTION_LOG_FIND = "log_find"
ACTION_REMOVE_FIND = "remove_find"
ACTION_GET_FINDS = "get_finds"

ATTR_DATE = "date"
ATTR_FIND_ID = "find_id"
ATTR_GROUP = "group"

_DEVICE = {vol.Optional(ATTR_DEVICE_ID): cv.string}
LOG_FIND_SCHEMA = vol.Schema(
    {
        **_DEVICE,
        vol.Required(ATTR_GROUP): vol.In(ALL_GROUPS),
        vol.Optional(ATTR_DATE): cv.date,
    }
)
REMOVE_FIND_SCHEMA = vol.Schema({**_DEVICE, vol.Required(ATTR_FIND_ID): cv.string})
GET_FINDS_SCHEMA = vol.Schema(_DEVICE)


def _error(key: str) -> ServiceValidationError:
    return ServiceValidationError(translation_domain=DOMAIN, translation_key=key)


def _coordinator(call: ServiceCall) -> ForagingCoordinator:
    """The chosen forest. The device can be left out when there is only one."""
    entries = call.hass.config_entries.async_entries(DOMAIN)
    if device_id := call.data.get(ATTR_DEVICE_ID):
        registry = dr.async_get(call.hass)
        entries = [
            entry
            for entry in entries
            if any(
                device.id == device_id
                for device in dr.async_entries_for_config_entry(registry, entry.entry_id)
            )
        ]
    if not entries:
        raise _error("forest_not_found")
    if len(entries) > 1:
        raise _error("choose_forest")
    if entries[0].state is not ConfigEntryState.LOADED:
        raise _error("forest_not_loaded")
    return entries[0].runtime_data


def _as_dict(find: Find, coordinator: ForagingCoordinator) -> dict[str, Any]:
    return {
        "id": find.id,
        "date": find.day,
        "group": find.group,
        "base_score": find.score,
        "affects_index": find.usable and coordinator.personal_index,
    }


async def _log_find(call: ServiceCall) -> ServiceResponse:
    coordinator = _coordinator(call)
    today = dt_util.now().date()
    day = call.data.get(ATTR_DATE, today)
    if day > today:
        raise _error("future_date")
    group = call.data[ATTR_GROUP]
    before = coordinator.data.indexes.get(group)
    find, created = await coordinator.async_log_find(group, day)
    after = coordinator.data.indexes.get(group)
    response = {"find": _as_dict(find, coordinator), "created": created}
    if before and after:
        response["index"] = {"before": before.score, "after": after.score}
    return response


async def _remove_find(call: ServiceCall) -> None:
    if not await _coordinator(call).async_remove_find(call.data[ATTR_FIND_ID]):
        raise _error("find_not_found")


async def _get_finds(call: ServiceCall) -> ServiceResponse:
    coordinator = _coordinator(call)
    return {"finds": [_as_dict(f, coordinator) for f in coordinator.finds.newest_first()]}


@callback
def async_register_actions(hass: HomeAssistant) -> None:
    """Register the actions once, also when no forest is loaded."""
    hass.services.async_register(
        DOMAIN,
        ACTION_LOG_FIND,
        _log_find,
        schema=LOG_FIND_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN, ACTION_REMOVE_FIND, _remove_find, schema=REMOVE_FIND_SCHEMA
    )
    hass.services.async_register(
        DOMAIN,
        ACTION_GET_FINDS,
        _get_finds,
        schema=GET_FINDS_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )

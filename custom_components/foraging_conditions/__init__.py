"""The Foraging Conditions integration."""

from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .actions import async_register_actions
from .climate import ClimateStore
from .const import DOMAIN
from .coordinator import ForagingConfigEntry, ForagingCoordinator
from .finds import FindLog
from .frontend import async_register_card
from .weather import WeatherStore

PLATFORMS: list[Platform] = [Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the actions."""
    async_register_actions(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ForagingConfigEntry) -> bool:
    """Set up Foraging Conditions from a config entry."""
    await async_register_card(hass)
    coordinator = ForagingCoordinator(hass, entry)
    await coordinator.finds.async_load()
    await coordinator.climate.async_load()
    restored = await coordinator.async_restore()
    if not restored:
        await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    if restored:
        # The stored weather is on show; the new one comes when the services answer.
        entry.async_create_background_task(
            hass, coordinator.async_refresh(), f"{DOMAIN} refresh", eager_start=False
        )
    return True


async def _async_reload(hass: HomeAssistant, entry: ForagingConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ForagingConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ForagingConfigEntry) -> None:
    """Delete the finds and the stored weather together with the forest."""
    await FindLog(hass, entry.entry_id).async_delete_file()
    await ClimateStore(hass, entry.entry_id).async_delete_file()
    await WeatherStore(hass, entry.entry_id).async_delete_file()

"""Config flow for Foraging Conditions."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE, CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    LocationSelector,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)
import voluptuous as vol

from .const import (
    ALL_GROUPS,
    CONF_DATA_SOURCE,
    CONF_GROUPS,
    DATA_SOURCES,
    DEFAULT_NAME,
    DOMAIN,
    SOURCE_AUTO,
)
from .coordinator import ForagingConfigEntry


class ForagingConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Foraging Conditions."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Pick a name and a forest location (defaults to home)."""
        if user_input is not None:
            lat = float(user_input[CONF_LOCATION][CONF_LATITUDE])
            lon = float(user_input[CONF_LOCATION][CONF_LONGITUDE])
            await self.async_set_unique_id(f"{lat:.3f}_{lon:.3f}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=user_input[CONF_NAME],
                data={CONF_LATITUDE: lat, CONF_LONGITUDE: lon},
                options={CONF_GROUPS: list(ALL_GROUPS)},
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=DEFAULT_NAME): TextSelector(),
                vol.Required(
                    CONF_LOCATION,
                    default={
                        CONF_LATITUDE: self.hass.config.latitude,
                        CONF_LONGITUDE: self.hass.config.longitude,
                    },
                ): LocationSelector(),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ForagingConfigEntry) -> OptionsFlow:
        """Return the options flow."""
        return ForagingOptionsFlow()


class ForagingOptionsFlow(OptionsFlow):
    """Choose which foraging groups get sensors."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        current = self.config_entry.options.get(CONF_GROUPS, ALL_GROUPS)
        schema = vol.Schema(
            {
                vol.Required(CONF_GROUPS, default=current): SelectSelector(
                    SelectSelectorConfig(
                        options=ALL_GROUPS,
                        multiple=True,
                        mode=SelectSelectorMode.LIST,
                        translation_key=CONF_GROUPS,
                    )
                ),
                vol.Required(
                    CONF_DATA_SOURCE,
                    default=self.config_entry.options.get(CONF_DATA_SOURCE, SOURCE_AUTO),
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=DATA_SOURCES,
                        mode=SelectSelectorMode.DROPDOWN,
                        translation_key=CONF_DATA_SOURCE,
                    )
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)

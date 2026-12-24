"""Config flow for Foraging Conditions."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE, CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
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
    CONF_PERSONAL_INDEX,
    DATA_SOURCES,
    DEFAULT_NAME,
    DOMAIN,
    SOURCE_AUTO,
)
from .coordinator import ForagingConfigEntry


def _location_schema(name: str, latitude: float, longitude: float) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_NAME, default=name): TextSelector(),
            vol.Required(
                CONF_LOCATION,
                default={CONF_LATITUDE: latitude, CONF_LONGITUDE: longitude},
            ): LocationSelector(),
        }
    )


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

        schema = _location_schema(
            DEFAULT_NAME, self.hass.config.latitude, self.hass.config.longitude
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Rename a forest or move its pin. Entities keep their ids and history."""
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            lat = float(user_input[CONF_LOCATION][CONF_LATITUDE])
            lon = float(user_input[CONF_LOCATION][CONF_LONGITUDE])
            unique_id = f"{lat:.3f}_{lon:.3f}"
            await self.async_set_unique_id(unique_id)
            if unique_id != entry.unique_id:
                self._abort_if_unique_id_configured()
            self.hass.config_entries.async_update_entry(
                entry,
                title=user_input[CONF_NAME],
                unique_id=unique_id,
                data={CONF_LATITUDE: lat, CONF_LONGITUDE: lon},
            )
            # A loaded entry reloads through its update listener.
            if not entry.update_listeners:
                self.hass.config_entries.async_schedule_reload(entry.entry_id)
            return self.async_abort(reason="reconfigure_successful")

        schema = _location_schema(
            entry.title, entry.data[CONF_LATITUDE], entry.data[CONF_LONGITUDE]
        )
        return self.async_show_form(step_id="reconfigure", data_schema=schema)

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
                vol.Required(
                    CONF_PERSONAL_INDEX,
                    default=self.config_entry.options.get(CONF_PERSONAL_INDEX, True),
                ): BooleanSelector(),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)

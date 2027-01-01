"""Sensors for Foraging Conditions."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import Any

from homeassistant.components.sensor import (
    DOMAIN as SENSOR_DOMAIN,
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfPrecipitationDepth, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ALL_GROUPS, ATTRIBUTION, ATTRIBUTION_FMI, DOMAIN
from .coordinator import ForagingConfigEntry, ForagingCoordinator, ForagingData
from .frontend import PICTURE_URL

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class WeatherSensorDescription(SensorEntityDescription):
    """A weather history sensor."""

    value_fn: Callable[[ForagingData], float | int | None]


WEATHER_SENSORS: tuple[WeatherSensorDescription, ...] = (
    WeatherSensorDescription(
        key="rain_7d",
        translation_key="rain_7d",
        device_class=SensorDeviceClass.PRECIPITATION,
        native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: round(d.series.rain(d.today_index, 7), 1),
    ),
    WeatherSensorDescription(
        key="rain_14d",
        translation_key="rain_14d",
        device_class=SensorDeviceClass.PRECIPITATION,
        native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: round(d.series.rain(d.today_index, 14), 1),
    ),
    WeatherSensorDescription(
        key="frost_nights_14d",
        translation_key="frost_nights_14d",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.series.frost_nights(d.today_index, 14),
    ),
    WeatherSensorDescription(
        key="soil_temp_7d",
        translation_key="soil_temp_7d",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: (
            round(v, 1) if (v := d.series.mean_soil(d.today_index, 7)) is not None else None
        ),
    ),
    WeatherSensorDescription(
        key="degree_days",
        translation_key="degree_days",
        native_unit_of_measurement="°Cd",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: round(d.series.degree_days(d.today_index)),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ForagingConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up sensors from a config entry."""
    coordinator = entry.runtime_data
    _remove_deselected_groups(hass, coordinator)
    entities: list[SensorEntity] = [
        ForagingIndexSensor(coordinator, group) for group in coordinator.groups
    ]
    entities += [ForagingBestDaySensor(coordinator, group) for group in coordinator.groups]
    entities.append(ForagingFlushSensor(coordinator))
    entities += [ForagingWeatherSensor(coordinator, desc) for desc in WEATHER_SENSORS]
    async_add_entities(entities)


def _remove_deselected_groups(hass: HomeAssistant, coordinator: ForagingCoordinator) -> None:
    """Remove the registry entries of groups no longer selected under Configure."""
    registry = er.async_get(hass)
    entry_id = coordinator.config_entry.entry_id
    for group in set(ALL_GROUPS) - set(coordinator.groups):
        for key in (f"index_{group}", f"best_day_{group}"):
            entity_id = registry.async_get_entity_id(SENSOR_DOMAIN, DOMAIN, f"{entry_id}_{key}")
            if entity_id:
                registry.async_remove(entity_id)


class ForagingEntity(CoordinatorEntity[ForagingCoordinator]):
    """Common base: one service device per configured location."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: ForagingCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="Open-Meteo",
            model="Foraging Conditions",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://open-meteo.com/",
        )

    @property
    def attribution(self) -> str:
        return ATTRIBUTION_FMI if self.coordinator.data.fmi_used else ATTRIBUTION


class ForagingIndexSensor(ForagingEntity, SensorEntity):
    """0-100 index for one foraging group."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _unrecorded_attributes = frozenset({"weather_updated"})

    def __init__(self, coordinator: ForagingCoordinator, group: str) -> None:
        super().__init__(coordinator, f"index_{group}")
        self._group = group
        self._attr_translation_key = f"index_{group}"

    @property
    def entity_picture(self) -> str | None:
        """The species drawing, unless the user has chosen an icon of their own."""
        if self.registry_entry and self.registry_entry.icon:
            return None
        return f"{PICTURE_URL}/{self._group}.svg"

    @property
    def native_value(self) -> int | None:
        result = self.coordinator.data.indexes.get(self._group)
        return result.score if result else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data
        result = data.indexes.get(self._group)
        if result is None:
            return {}
        attrs: dict[str, Any] = {
            "in_season": result.in_season,
            "experimental_location": not data.supported,
            "data_source": "fmi+open_meteo" if data.fmi_used else "open_meteo",
            "base_score": data.base_indexes[self._group].score,
        }
        if data.weather_updated:
            attrs["weather_updated"] = data.weather_updated.isoformat(timespec="seconds")
        finds = self.coordinator.finds.of_group(self._group)
        attrs["finds"] = len(finds)
        if finds:
            attrs["last_find"] = max(f.day for f in finds)
        attrs.update({name: f.as_text() for name, f in result.factors.items()})
        if result.notes:
            attrs["notes"] = result.notes
        return attrs


class ForagingBestDaySensor(ForagingEntity, SensorEntity):
    """Best day in the coming week for one group."""

    _attr_device_class = SensorDeviceClass.DATE

    def __init__(self, coordinator: ForagingCoordinator, group: str) -> None:
        super().__init__(coordinator, f"best_day_{group}")
        self._group = group
        self._attr_translation_key = f"best_day_{group}"

    @property
    def native_value(self) -> date | None:
        best = self.coordinator.data.best_days.get(self._group)
        # A week of zeros has no best day, and a forecast that has run out names no coming one.
        if not best or not best.score or self.coordinator.data.outdated:
            return None
        return best.day

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        best = self.coordinator.data.best_days.get(self._group)
        if best is None:
            return {}
        return {"score": best.score, "daily": best.daily, "trend": best.trend}


class ForagingFlushSensor(ForagingEntity, SensorEntity):
    """Days until the next expected mushroom flush."""

    _attr_translation_key = "next_flush"
    _attr_native_unit_of_measurement = UnitOfTime.DAYS
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: ForagingCoordinator) -> None:
        super().__init__(coordinator, "next_flush")

    @property
    def native_value(self) -> int | None:
        return self.coordinator.data.flush.days_until

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        flush = self.coordinator.data.flush

        def iso(d: date | None) -> str | None:
            return d.isoformat() if d else None

        return {
            "trigger_date": iso(flush.trigger_day),
            "expected_date": iso(flush.expected_day),
            "window_start": iso(flush.window_start),
            "window_end": iso(flush.window_end),
        }


class ForagingWeatherSensor(ForagingEntity, SensorEntity):
    """Rain, frost, soil temperature and degree-day history."""

    entity_description: WeatherSensorDescription

    def __init__(
        self, coordinator: ForagingCoordinator, description: WeatherSensorDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> float | int | None:
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Daily history for charts (rain and ground minimum, last 14 days)."""
        key = self.entity_description.key
        if key not in ("rain_14d", "frost_nights_14d"):
            return None
        data = self.coordinator.data
        days = data.series.window(data.today_index, 14)
        if key == "rain_14d":
            attrs: dict[str, Any] = {
                "daily": {d.day.isoformat(): round(d.precipitation, 1) for d in days}
            }
            if data.fmi_used and data.fmi_distances:
                attrs["fmi_station_distance_km"] = data.fmi_distances
            return attrs
        return {
            "daily_ground_min": {
                d.day.isoformat(): (round(d.ground_min, 1) if d.ground_min is not None else None)
                for d in days
            }
        }

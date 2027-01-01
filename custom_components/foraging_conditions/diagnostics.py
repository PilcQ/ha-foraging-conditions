"""Diagnostics for Foraging Conditions."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import ForagingConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ForagingConfigEntry
) -> dict[str, Any]:
    """Return diagnostics without the forest's location.

    Station distances and the error text are left out, because both can reveal it.
    """
    coordinator = entry.runtime_data
    data = coordinator.data
    days = data.series.days
    error = coordinator.last_exception
    return {
        "options": dict(entry.options),
        "last_update_success": coordinator.last_update_success,
        "last_error_type": type(error).__name__ if error else None,
        "weather_updated": data.weather_updated.isoformat() if data.weather_updated else None,
        "missing_sources": coordinator.missing,
        "supported_latitude": data.supported,
        "ripeness_scale": round(data.series.ripeness_scale, 2),
        "fmi_wanted": coordinator.use_fmi,
        "fmi_used": data.fmi_used,
        "first_day": days[0].day.isoformat() if days else None,
        "last_day": days[-1].day.isoformat() if days else None,
        "today": days[data.today_index].day.isoformat() if days else None,
        "indexes": {
            group: {
                "score": result.score,
                "base_score": data.base_indexes[group].score,
                "finds": len(coordinator.finds.of_group(group)),
                "in_season": result.in_season,
                "factors": {name: f.as_text() for name, f in result.factors.items()},
                "notes": result.notes,
            }
            for group, result in data.indexes.items()
        },
        "best_days": {
            group: {"day": best.day.isoformat(), "score": best.score}
            for group, best in data.best_days.items()
        },
        "days_until_flush": data.flush.days_until,
    }

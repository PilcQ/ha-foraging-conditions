"""Constants for the Foraging Conditions integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "foraging_conditions"

CONF_GROUPS: Final = "groups"

DEFAULT_NAME: Final = "Foraging Conditions"
UPDATE_INTERVAL: Final = timedelta(hours=3)

FORECAST_URL: Final = "https://api.open-meteo.com/v1/forecast"
ARCHIVE_URL: Final = "https://archive-api.open-meteo.com/v1/archive"
PAST_DAYS: Final = 92
FORECAST_DAYS: Final = 16

GROUP_CHANTERELLE: Final = "chanterelle"
GROUP_BOLETE: Final = "bolete"
GROUP_AUTUMN: Final = "autumn_mushrooms"
GROUP_BILBERRY: Final = "bilberry"
GROUP_LINGONBERRY: Final = "lingonberry"
GROUP_CLOUDBERRY: Final = "cloudberry"
GROUP_MOREL: Final = "morel"
GROUP_MILK_CAP: Final = "milk_cap"

ALL_GROUPS: Final = [
    GROUP_CHANTERELLE,
    GROUP_BOLETE,
    GROUP_AUTUMN,
    GROUP_BILBERRY,
    GROUP_LINGONBERRY,
    GROUP_CLOUDBERRY,
    GROUP_MOREL,
    GROUP_MILK_CAP,
]

ATTRIBUTION: Final = "Weather data by Open-Meteo.com (CC BY 4.0)"

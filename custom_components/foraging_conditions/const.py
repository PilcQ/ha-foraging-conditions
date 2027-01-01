"""Constants for the Foraging Conditions integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "foraging_conditions"

CONF_GROUPS: Final = "groups"
CONF_DATA_SOURCE: Final = "data_source"
CONF_PERSONAL_INDEX: Final = "personal_index"

SOURCE_AUTO: Final = "auto"
SOURCE_OPEN_METEO: Final = "open_meteo"
SOURCE_FMI: Final = "fmi"
DATA_SOURCES: Final = [SOURCE_AUTO, SOURCE_OPEN_METEO, SOURCE_FMI]

DEFAULT_NAME: Final = "Foraging Conditions"
UPDATE_INTERVAL: Final = timedelta(hours=3)
# Used until every source has answered again.
RETRY_INTERVAL: Final = timedelta(minutes=15)
# Home Assistant waits for the first fetch when it starts, so that one is kept short (seconds).
# Later fetches run in the background and only have the clients' own timeouts.
STARTUP_FORECAST_LIMIT: Final = 30
STARTUP_EXTRA_LIMIT: Final = 15
# Updates in a row without any FMI observations before asking again only the next day.
FMI_EMPTY_UPDATES: Final = 4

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
ATTRIBUTION_FMI: Final = (
    "Weather data by the Finnish Meteorological Institute and Open-Meteo.com (CC BY 4.0)"
)

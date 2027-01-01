"""Serve and register the bundled Foraging Conditions dashboard card."""

from __future__ import annotations

import logging
from pathlib import Path
import re

from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL, add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

CARD_FILE = "foraging-conditions-card.js"
CARD_URL = f"/foraging_conditions/{CARD_FILE}"
PICTURE_DIR = "pictures"
PICTURE_URL = f"/foraging_conditions/{PICTURE_DIR}"
DATA_REGISTERED = "foraging_conditions_card_registered"


def card_version() -> str:
    """Version of the bundled card, read from the file itself."""
    text = (Path(__file__).parent / CARD_FILE).read_text(encoding="utf-8")
    match = re.search(r'CARD_VERSION = "([^"]+)"', text)
    return match.group(1) if match else "0"


async def async_register_card(hass: HomeAssistant) -> None:
    """Serve the card and add it to every dashboard, once per Home Assistant run."""
    if hass.data.get(DATA_REGISTERED):
        return
    if hass.http is None or DATA_EXTRA_MODULE_URL not in hass.data:
        _LOGGER.debug("Frontend not loaded; dashboard card not registered")
        return
    # Set before the first await: several forests are set up at the same time, and
    # registering the same path twice fails.
    hass.data[DATA_REGISTERED] = True
    folder = Path(__file__).parent
    paths = [
        StaticPathConfig(CARD_URL, str(folder / CARD_FILE), False),
        StaticPathConfig(PICTURE_URL, str(folder / PICTURE_DIR), True),
    ]
    try:
        version = await hass.async_add_executor_job(card_version)
        await hass.http.async_register_static_paths(paths)
    except BaseException:
        hass.data.pop(DATA_REGISTERED)
        raise
    # The version in the query string makes browsers fetch a new card after an update.
    add_extra_js_url(hass, f"{CARD_URL}?v={version}")

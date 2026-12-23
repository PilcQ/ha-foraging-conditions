"""The blueprint loads, notifies when it should and stays quiet otherwise."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import quote

from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.automation.config import AUTOMATION_BLUEPRINT_SCHEMA
from homeassistant.components.blueprint.models import Blueprint
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.entity import entity_sources
from homeassistant.setup import async_setup_component
from homeassistant.util.yaml import load_yaml_dict, substitute
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_capture_events,
    async_fire_time_changed,
)

from custom_components.foraging_conditions.const import DOMAIN

from .test_init import _setup, frozen, mock_api  # noqa: F401

ROOT = Path(__file__).parents[1]
FOLDER = ROOT / "blueprints/automation/foraging_conditions"
FILES = sorted(FOLDER.glob("*.yaml"))


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_blueprint_is_valid_and_documented(path: Path) -> None:
    """Home Assistant accepts it, and the README has its import link."""
    blueprint = Blueprint(
        load_yaml_dict(path), expected_domain="automation", schema=AUTOMATION_BLUEPRINT_SCHEMA
    )
    url = blueprint.metadata["source_url"]
    assert url.endswith(str(path.relative_to(ROOT)))
    assert f"blueprint_url={quote(url, safe='')}" in (ROOT / "README.md").read_text()


async def start(hass: HomeAssistant, name: str, **inputs: Any) -> list:
    """Run the blueprint. An event with the same content replaces the phone."""
    raw = load_yaml_dict(FOLDER / name)
    defaults = {
        key: value["default"]
        for key, value in raw.pop("blueprint")["input"].items()
        if "default" in value
    }
    config = substitute(raw, {**defaults, "notify_device": "phone", **inputs})
    notify = config["actions"][-1]
    assert notify["device_id"] == "phone"
    config["actions"][-1] = {
        "event": "notified",
        "event_data": {"title": notify["title"], "message": notify["message"], **notify["data"]},
    }
    assert await async_setup_component(hass, "automation", {"automation": config})
    await hass.async_block_till_done()
    assert len(hass.states.async_entity_ids("automation")) == 1
    return async_capture_events(hass, "notified")


GOOD = {"in_season": True}


def add_forest(hass: HomeAssistant, title: str) -> Callable[..., str]:
    """Create a forest as the integration does. Returns a function that sets one sensor."""
    entry = MockConfigEntry(domain=DOMAIN, title=title)
    entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={(DOMAIN, entry.entry_id)}, name=title
    )

    def set_sensor(name: str, state: str, attributes: dict[str, Any] | None = None) -> str:
        entity = er.async_get(hass).async_get_or_create(
            "sensor",
            DOMAIN,
            f"{entry.entry_id}_{name}",
            config_entry=entry,
            device_id=device.id,
        )
        entity_sources(hass)[entity.entity_id] = {"domain": DOMAIN}  # as a loaded entity
        hass.states.async_set(
            entity.entity_id, state, {"friendly_name": f"{title} {name}", **(attributes or {})}
        )
        return entity.entity_id

    return set_sensor


async def morning(hass: HomeAssistant, freezer: FrozenDateTimeFactory, day: int) -> None:
    """Move to just after 8 o'clock."""
    freezer.move_to(f"2026-08-{day:02d}T08:00:01+03:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


@pytest.fixture(autouse=True)
async def clean_clock(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    """Start in August, and remove the timer of the next morning at the end."""
    await hass.config.async_set_time_zone("Europe/Helsinki")
    freezer.move_to("2026-08-01T07:00:00+03:00")
    yield
    if hass.services.has_service("automation", "turn_off"):
        await hass.services.async_call(
            "automation", "turn_off", {"entity_id": "all"}, blocking=True
        )


async def test_lists_everything_that_is_good(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Best first, by forest. Out of season, low, missing and other sensors are left out."""
    home = add_forest(hass, "Kotimetsä")
    home("Mustikka-indeksi", "73", GOOD)
    home("Kantarelli-indeksi", "84", GOOD)
    home("Tatti-indeksi", "69", GOOD)
    home("Lakka-indeksi", "90", {"in_season": False})
    home("Puolukka-indeksi", "unavailable")
    home("Lämpösumma", "900")
    add_forest(hass, "Cottage")("Bolete index", "70", GOOD)
    events = await start(hass, "good_conditions.yaml")
    await morning(hass, freezer, 1)
    assert [(e.data["title"], e.data["message"]) for e in events] == [
        ("🍄 Hyvä keli metsässä", "Cottage: Bolete 70\nKotimetsä: Kantarelli 84, Mustikka 73")
    ]


async def test_quiet_when_nothing_is_good(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Only the chosen sensors and the chosen minimum count."""
    home = add_forest(hass, "Kotimetsä")
    home("Kantarelli-indeksi", "84", GOOD)
    chosen = home("Tatti-indeksi", "79", GOOD)
    events = await start(hass, "good_conditions.yaml", index_sensors=[chosen], minimum=80)
    await morning(hass, freezer, 1)
    assert events == []
    home("Tatti-indeksi", "80", GOOD)
    await morning(hass, freezer, 2)
    assert [e.data["message"] for e in events] == ["Kotimetsä: Tatti 80"]


async def test_pause_between_notifications(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """A long good period notifies every fourth day, not every morning."""
    add_forest(hass, "Kotimetsä")("Kantarelli-indeksi", "84", GOOD)
    events = await start(hass, "good_conditions.yaml")
    counts = []
    for day in range(1, 10):
        await morning(hass, freezer, day)
        counts.append(len(events))
    assert counts == [1, 1, 1, 1, 2, 2, 2, 2, 3]


async def test_finds_the_real_sensors(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    frozen,  # noqa: F811
    mock_api,  # noqa: F811
) -> None:
    """With the integration running, its index sensors are found without choosing them."""
    await _setup(hass)
    events = await start(hass, "good_conditions.yaml", notify_time="16:00:00")
    freezer.move_to("2026-08-20T16:00:01+03:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert len(events) == 1
    message = events[0].data["message"]
    score = hass.states.get("sensor.forest_chanterelle_index").state
    assert message.startswith("Forest: ")
    assert f"Chanterelle {score}" in message
    assert "index" not in message and "Morel" not in message


def best(score: Any) -> dict[str, Any]:
    """Attributes of a best-day sensor."""
    return {"score": score, "daily": {"2026-08-02": score}, "trend": {}}


async def evening(hass: HomeAssistant, freezer: FrozenDateTimeFactory, day: int) -> None:
    """Move to just after 18 o'clock."""
    freezer.move_to(f"2026-08-{day:02d}T18:00:01+03:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


async def test_best_day_lists_near_days(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """Nearest day first, then the best score. Everything else is left out."""
    home = add_forest(hass, "Kotimetsä")
    home("Paras päivä mustikoille", "2026-08-03", best(90))
    home("Paras päivä tateille", "2026-08-02", best(70))
    home("Paras päivä kantarelleille", "2026-08-02", best(84))
    home("Paras päivä lakoille", "2026-08-01", best(95))  # today
    home("Paras päivä puolukoille", "2026-08-04", best(95))  # too far
    home("Paras päivä syyssienille", "2026-08-02", best(69))
    home("Paras päivä rouskuille", "unavailable")
    home("Paras päivä huhtasienille", "unknown", best(None))
    home("Kantarelli-indeksi", "84", GOOD)
    events = await start(hass, "best_day_ahead.yaml")
    await evening(hass, freezer, 1)
    assert [(e.data["title"], e.data["message"]) for e in events] == [
        (
            "🧺 Paras keruupäivä lähestyy",
            "Kotimetsä: Paras päivä kantarelleille su 2.8. (84)\n"
            "Kotimetsä: Paras päivä tateille su 2.8. (70)\n"
            "Kotimetsä: Paras päivä mustikoille ma 3.8. (90)",
        )
    ]


@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("Best day for boletes", "Best day for boletes Sun 2 Aug (84)"),
        ("Bästa dag för soppar", "Bästa dag för soppar sön 2/8 (84)"),
        ("Bester Tag für Steinpilze", "Bester Tag für Steinpilze So 2.8. (84)"),
    ],
)
async def test_best_day_date_follows_the_language(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, name: str, text: str
) -> None:
    """The date is written as in the language of the sensor names."""
    add_forest(hass, "Forest")(name, "2026-08-02", best(84))
    events = await start(hass, "best_day_ahead.yaml")
    await evening(hass, freezer, 1)
    assert [e.data["message"] for e in events] == [f"Forest: {text}"]


async def test_best_day_choices_and_pause(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    """The chosen sensor, number of days and pause are followed."""
    home = add_forest(hass, "Kotimetsä")
    home("Paras päivä tateille", "2026-08-02", best(90))
    chosen = home("Paras päivä kantarelleille", "2026-08-06", best(84))
    events = await start(
        hass, "best_day_ahead.yaml", best_day_sensors=[chosen], days_ahead=3, days_between=2
    )
    counts = []
    for day in range(1, 8):
        await evening(hass, freezer, day)
        counts.append(len(events))
    assert counts == [0, 0, 1, 1, 2, 2, 2]


async def test_best_day_finds_the_real_sensors(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    frozen,  # noqa: F811
    mock_api,  # noqa: F811
) -> None:
    """With the integration running, its best-day sensors are found without choosing them."""
    await _setup(hass)
    state = hass.states.get("sensor.forest_best_day_for_chanterelles")
    tomorrow = "2026-08-21"
    hass.states.async_set(state.entity_id, tomorrow, {**state.attributes, "score": 84})
    events = await start(hass, "best_day_ahead.yaml", notify_time="16:00:00")
    freezer.move_to("2026-08-20T16:00:01+03:00")
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert len(events) == 1
    assert "Forest: Best day for chanterelles Fri 21 Aug (84)" in events[0].data["message"]

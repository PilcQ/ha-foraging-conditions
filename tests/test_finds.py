"""Own finds: the personal layer, storage and actions."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
import voluptuous as vol

from custom_components.foraging_conditions import coordinator as coordinator_module
from custom_components.foraging_conditions.const import (
    ALL_GROUPS,
    ARCHIVE_URL,
    CONF_GROUPS,
    CONF_PERSONAL_INDEX,
    DOMAIN,
    FORECAST_URL,
)
from custom_components.foraging_conditions.personal import MIN_ANCHOR, adjust, anchor

from .conftest import archive_payload, forecast_payload

TODAY = date(2026, 8, 20)
INDEX = "sensor.forest_chanterelle_index"
STORE_KEY = "foraging_conditions.finds.{}"


# --- Personal layer ----------------------------------------------------------


def test_without_finds_nothing_changes() -> None:
    assert [adjust(s, anchor([])) for s in range(101)] == list(range(101))


def test_finds_on_good_days_confirm_the_model() -> None:
    assert [adjust(s, anchor([70, 85, 100])) for s in (0, 40, 70, 100)] == [0, 40, 70, 100]


def test_index_adapts_gradually() -> None:
    values = [adjust(40, anchor([40] * n)) for n in range(0, 40)]
    assert values[0] == 40
    assert values[1] == 43  # a single find only nudges
    assert values == sorted(values)
    assert 65 <= values[-1] <= 70


def test_mapping_keeps_order_and_ends() -> None:
    for scores in ([0], [0] * 50, [40] * 5, [69]):
        good_from = anchor(scores)
        assert good_from >= MIN_ANCHOR
        mapped = [adjust(s, good_from) for s in range(101)]
        assert mapped[0] == 0 and mapped[100] == 100
        assert mapped == sorted(mapped)


# --- In Home Assistant -------------------------------------------------------


@pytest.fixture
def api(hass: HomeAssistant, freezer, aioclient_mock):
    """Dry weather outside Finland: chanterelles in season with a middling score."""
    freezer.move_to(datetime(2026, 8, 20, 12, 0, tzinfo=dt_util.UTC))
    aioclient_mock.get(FORECAST_URL, json=forecast_payload(TODAY, rain=1.5))
    aioclient_mock.get(ARCHIVE_URL, json=archive_payload(date(2026, 1, 1), date(2026, 5, 19)))
    return aioclient_mock


async def _setup(hass: HomeAssistant, title: str = "Forest", lat: float = 52.5, **options):
    entry = MockConfigEntry(
        domain=DOMAIN,
        title=title,
        data={CONF_LATITUDE: lat, CONF_LONGITUDE: 13.4},
        options={CONF_GROUPS: ALL_GROUPS, **options},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def _call(hass: HomeAssistant, action: str, response: bool = True, **data):
    return await hass.services.async_call(
        DOMAIN, action, data, blocking=True, return_response=response
    )


async def test_log_adapts_and_remove_restores(hass: HomeAssistant, api, hass_storage) -> None:
    entry = await _setup(hass)
    before = hass.states.get(INDEX)
    base = int(before.state)
    assert 20 < base < 60
    assert before.attributes["finds"] == 0
    requests = api.call_count

    result = await _call(hass, "log_find", group="chanterelle")
    assert result["created"] is True
    assert result["find"]["date"] == TODAY.isoformat()
    assert result["find"]["base_score"] == base
    assert result["index"]["before"] == base
    assert result["index"]["after"] == int(hass.states.get(INDEX).state)
    assert result["find"]["affects_index"] is True
    for back in range(1, 6):
        await _call(hass, "log_find", False, group="chanterelle", date=TODAY - timedelta(days=back))

    after = hass.states.get(INDEX)
    assert int(after.state) > base
    assert after.attributes["base_score"] == base
    assert after.attributes["finds"] == 6
    assert after.attributes["last_find"] == TODAY.isoformat()
    best = hass.states.get("sensor.forest_best_day_for_chanterelles")
    assert best.attributes["daily"][TODAY.isoformat()] == int(after.state)
    # Other groups stay, and no weather was fetched.
    assert hass.states.get("sensor.forest_bolete_index").attributes["finds"] == 0
    assert api.call_count == requests
    assert len(hass_storage[STORE_KEY.format(entry.entry_id)]["data"]["finds"]) == 6

    finds = (await _call(hass, "get_finds"))["finds"]
    assert [f["date"] for f in finds] == sorted((f["date"] for f in finds), reverse=True)
    for find in finds:
        await _call(hass, "remove_find", False, find_id=find["id"])
    assert int(hass.states.get(INDEX).state) == base
    with pytest.raises(ServiceValidationError):
        await _call(hass, "remove_find", False, find_id=finds[0]["id"])


async def test_same_day_is_stored_once(hass: HomeAssistant, api) -> None:
    await _setup(hass)
    first = await _call(hass, "log_find", group="chanterelle")
    again = await _call(hass, "log_find", group="chanterelle")
    assert again["created"] is False
    assert again["find"] == first["find"]
    assert len((await _call(hass, "get_finds"))["finds"]) == 1


async def test_finds_survive_reload_and_go_with_the_forest(
    hass: HomeAssistant, api, hass_storage
) -> None:
    entry = await _setup(hass)
    await _call(hass, "log_find", group="chanterelle")
    adapted = hass.states.get(INDEX).state
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(INDEX).state == adapted
    assert hass.states.get(INDEX).attributes["finds"] == 1

    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert STORE_KEY.format(entry.entry_id) not in hass_storage


async def test_out_of_season_and_old_finds_do_not_change_the_index(
    hass: HomeAssistant, api
) -> None:
    await _setup(hass)
    base = hass.states.get(INDEX).state
    morel = await _call(hass, "log_find", group="morel")
    assert morel["find"]["affects_index"] is False
    assert hass.states.get("sensor.forest_morel_index").state == "0"
    old = await _call(hass, "log_find", group="chanterelle", date="2024-08-01")
    assert old["find"]["base_score"] is None
    assert old["find"]["affects_index"] is False
    assert hass.states.get(INDEX).state == base


async def test_option_turns_the_personal_layer_off(hass: HomeAssistant, api) -> None:
    await _setup(hass, **{CONF_PERSONAL_INDEX: False})
    await _call(hass, "log_find", group="chanterelle")
    state = hass.states.get(INDEX)
    assert int(state.state) == state.attributes["base_score"]
    assert state.attributes["finds"] == 1


async def test_new_model_version_rescores_finds(hass: HomeAssistant, api, monkeypatch) -> None:
    entry = await _setup(hass)
    await _call(hass, "log_find", group="chanterelle")
    find = entry.runtime_data.finds.finds[0]
    find.score = 1
    await entry.runtime_data.async_refresh()
    assert find.score == 1  # same model: the stored score is kept
    monkeypatch.setattr(coordinator_module, "MODEL_VERSION", 99)
    await entry.runtime_data.async_refresh()
    assert find.score == entry.runtime_data.data.base_indexes["chanterelle"].score
    assert find.model == 99


async def test_bad_input(hass: HomeAssistant, api) -> None:
    await _setup(hass)
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "log_find", group="chanterelle", date=TODAY + timedelta(days=1))
    assert err.value.translation_key == "future_date"
    with pytest.raises(vol.Invalid):
        await _call(hass, "log_find", group="fly_agaric")


async def test_several_forests_need_a_choice(hass: HomeAssistant, api) -> None:
    with pytest.raises(ServiceValidationError) as err:
        # Actions exist only after the first forest, so set one up and remove it.
        entry = await _setup(hass)
        await hass.config_entries.async_remove(entry.entry_id)
        await _call(hass, "get_finds")
    assert err.value.translation_key == "forest_not_found"

    await _setup(hass)
    second = await _setup(hass, "Second", 53.5)
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "log_find", group="chanterelle")
    assert err.value.translation_key == "choose_forest"

    [device] = dr.async_entries_for_config_entry(dr.async_get(hass), second.entry_id)
    await _call(hass, "log_find", group="chanterelle", device_id=device.id)
    assert hass.states.get("sensor.second_chanterelle_index").attributes["finds"] == 1
    assert hass.states.get(INDEX).attributes["finds"] == 0

    await hass.config_entries.async_unload(second.entry_id)
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "get_finds", device_id=device.id)
    assert err.value.translation_key == "forest_not_loaded"

"""The last weather is kept on disk and shown until the services answer."""

from __future__ import annotations

import asyncio
from datetime import date, datetime, timedelta
import json

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.foraging_conditions import api
from custom_components.foraging_conditions.const import ARCHIVE_URL, DOMAIN, FORECAST_URL
from custom_components.foraging_conditions.fmi import FMI_WFS_URL, FmiDaily
from custom_components.foraging_conditions.weather import Weather, decode, encode

from .conftest import archive_payload, fmi_xml, forecast_payload, make_days

TODAY = date(2026, 8, 20)
INDEX = "sensor.forest_chanterelle_index"
RAIN = "sensor.forest_rain_last_14_days"
PLACE = {CONF_LATITUDE: 62.0, CONF_LONGITUDE: 25.7}


@pytest.fixture(autouse=True)
def frozen(freezer, monkeypatch: pytest.MonkeyPatch):
    freezer.move_to(datetime(2026, 8, 20, 12, tzinfo=dt_util.UTC))
    monkeypatch.setattr(api, "RETRY_DELAY", 0)
    return freezer


def _answers(mock, today: date = TODAY, rain: float = 3.5) -> None:
    mock.clear_requests()
    mock.get(FORECAST_URL, json=forecast_payload(today, rain=rain))
    mock.get(ARCHIVE_URL, json=archive_payload(date(2023, 1, 1), date(2026, 5, 19)))
    station = [(62.02, 25.7, {"rrday": 10.0})]
    mock.get(FMI_WFS_URL, text=fmi_xml([today - timedelta(days=1)], station))


def _silence(mock, **answer) -> None:
    mock.clear_requests()
    for url in (FORECAST_URL, ARCHIVE_URL, FMI_WFS_URL):
        mock.get(url, **(answer or {"exc": TimeoutError()}))


def _key(entry: MockConfigEntry) -> str:
    return f"{DOMAIN}.weather.{entry.entry_id}"


async def _setup(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, title="Forest", data=PLACE)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    return entry


async def _reload(hass: HomeAssistant, entry: MockConfigEntry, background: bool = True) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=background)


async def test_start_without_the_services_shows_the_last_weather(
    hass: HomeAssistant, aioclient_mock, hass_storage
) -> None:
    _answers(aioclient_mock)
    entry = await _setup(hass)
    before = hass.states.get(INDEX)
    assert before.attributes["weather_updated"] == "2026-08-20T12:00:00+00:00"
    assert _key(entry) in hass_storage

    _silence(aioclient_mock)
    await _reload(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(INDEX).state == before.state
    assert hass.states.get(INDEX).attributes == before.attributes
    assert hass.states.get(RAIN).state == "55.5"  # with FMI's 10 mm


async def test_start_does_not_wait_for_a_hanging_service(
    hass: HomeAssistant, aioclient_mock
) -> None:
    _answers(aioclient_mock)
    entry = await _setup(hass)
    release = asyncio.Event()

    async def hang(method, url, data):
        await release.wait()
        raise TimeoutError

    _silence(aioclient_mock, side_effect=hang)
    async with asyncio.timeout(2):
        await _reload(hass, entry, background=False)
    assert entry.state is ConfigEntryState.LOADED
    assert int(hass.states.get(INDEX).state) >= 90
    release.set()
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_new_weather_replaces_the_stored_one(hass: HomeAssistant, aioclient_mock) -> None:
    _answers(aioclient_mock)
    entry = await _setup(hass)
    _answers(aioclient_mock, rain=1.0)
    await _reload(hass, entry)
    assert hass.states.get(RAIN).state == "23.0"


@pytest.mark.parametrize(("days", "expected"), [(3, 3), (40, 15)])
async def test_old_weather_moves_on_with_the_days(
    hass: HomeAssistant, aioclient_mock, frozen, days: int, expected: int
) -> None:
    _answers(aioclient_mock)
    entry = await _setup(hass)
    _silence(aioclient_mock)
    frozen.tick(timedelta(days=days))
    await _reload(hass, entry)
    data = entry.runtime_data.data
    # The forecast ends 15 days after it was made; after that its last day is shown.
    assert data.series.days[data.today_index].day == TODAY + timedelta(days=expected)
    assert hass.states.get(INDEX).state.isdigit()
    best = hass.states.get("sensor.forest_best_day_for_chanterelles").state
    # A forecast that has run out names no day that has already passed.
    assert (best == "unknown") is (days > 15)
    assert hass.states.get(INDEX).attributes["weather_updated"].startswith("2026-08-20")


async def test_weather_of_another_place_is_not_used(hass: HomeAssistant, aioclient_mock) -> None:
    _answers(aioclient_mock)
    entry = await _setup(hass)
    _silence(aioclient_mock)
    hass.config_entries.async_update_entry(entry, data=PLACE | {CONF_LATITUDE: 52.0})
    await hass.async_block_till_done(wait_background_tasks=True)
    assert entry.state is ConfigEntryState.SETUP_RETRY


@pytest.mark.parametrize("damage", ["forecast", "value"])
async def test_damaged_file_is_fetched_again(
    hass: HomeAssistant, aioclient_mock, hass_storage, damage: str
) -> None:
    _answers(aioclient_mock)
    entry = await _setup(hass)
    data = hass_storage[_key(entry)]["data"]
    if damage == "forecast":
        data["forecast"] = [["not a day"]]
    else:
        data["forecast"][0][4] = "warm"
    await _reload(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(RAIN).state == "55.5"


async def test_file_is_removed_with_the_forest(
    hass: HomeAssistant, aioclient_mock, hass_storage
) -> None:
    _answers(aioclient_mock)
    entry = await _setup(hass)
    # Also when a fetch is still on its way.
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert not [key for key in hass_storage if entry.entry_id in key]


def test_encoding_keeps_everything() -> None:
    place = [62.0, 25.7]
    weather = Weather(
        place,
        datetime(2026, 8, 20, 12, tzinfo=dt_util.UTC),
        make_days(TODAY, 5, soil=None),
        make_days(TODAY - timedelta(days=5), 3),
        (TODAY - timedelta(days=7), TODAY - timedelta(days=5)),
        FmiDaily({TODAY: {"rrday": 2.5}}, {"rrday": 3.1}),
        (TODAY - timedelta(days=4), TODAY),
    )
    assert decode(json.loads(json.dumps(encode(weather))), place) == weather

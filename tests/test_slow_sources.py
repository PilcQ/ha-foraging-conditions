"""A slow or failing weather service must not hold up Home Assistant or the sensors."""

from __future__ import annotations

import asyncio
from datetime import date, datetime, timedelta
import logging
from types import SimpleNamespace

import aiohttp
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.foraging_conditions import api, coordinator, fmi
from custom_components.foraging_conditions.const import (
    ARCHIVE_URL,
    DOMAIN,
    FMI_EMPTY_UPDATES,
    FORECAST_URL,
    RETRY_INTERVAL,
    UPDATE_INTERVAL,
)
from custom_components.foraging_conditions.fmi import FMI_WFS_URL

from .conftest import archive_payload, fmi_xml, forecast_payload

TODAY = date(2026, 8, 20)
INDEX = "sensor.forest_chanterelle_index"


@pytest.fixture(autouse=True)
def quick(monkeypatch: pytest.MonkeyPatch) -> None:
    # Only the integration's date is fixed: a frozen clock would also stop every timeout.
    now = datetime(2026, 8, 20, 12, tzinfo=dt_util.UTC)
    monkeypatch.setattr(
        coordinator, "dt_util", SimpleNamespace(now=lambda: now, utcnow=lambda: now)
    )
    monkeypatch.setattr(api, "RETRY_DELAY", 0)
    monkeypatch.setattr(fmi, "EMPTY_RETRY_DELAY", 0)
    monkeypatch.setattr(coordinator, "STARTUP_FORECAST_LIMIT", 0.2)
    monkeypatch.setattr(coordinator, "STARTUP_EXTRA_LIMIT", 0.2)


async def _hang(method, url, data):
    await asyncio.sleep(3600)


def _answers(mock: AiohttpClientMocker, **changes: dict) -> None:
    """Every source answers, except for the changes."""
    mock.clear_requests()
    history = archive_payload(date(2023, 1, 1), date(2026, 5, 19))
    station = [(62.02, 25.7, {"rrday": 10.0})]
    answers = {
        "forecast": {"json": forecast_payload(TODAY, rain=3.5)},
        "archive": {"json": history},
        "fmi": {"text": fmi_xml([TODAY - timedelta(days=1)], station)},
    } | changes
    mock.get(FORECAST_URL, **answers["forecast"])
    mock.get(ARCHIVE_URL, **answers["archive"])
    mock.get(FMI_WFS_URL, **answers["fmi"])


async def _setup(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN, title="Forest", data={CONF_LATITUDE: 62.0, CONF_LONGITUDE: 25.7}
    )
    entry.add_to_hass(hass)
    async with asyncio.timeout(5):
        await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def _wait(hass: HomeAssistant, time: timedelta) -> None:
    async_fire_time_changed(hass, dt_util.utcnow() + time + timedelta(seconds=2))
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_hanging_forecast_gives_up_and_retries_setup(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    _answers(aioclient_mock, forecast={"side_effect": _hang})
    entry = await _setup(hass)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    assert "TimeoutError" in entry.reason


async def test_hanging_extras_do_not_stop_setup(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    _answers(aioclient_mock, archive={"side_effect": _hang}, fmi={"side_effect": _hang})
    entry = await _setup(hass)
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(INDEX).attributes["data_source"] == "open_meteo"
    assert entry.runtime_data.update_interval == RETRY_INTERVAL
    low = float(hass.states.get("sensor.forest_growing_degree_days").state)

    # The missing data arrives at the quick retry, and the normal pace returns.
    _answers(aioclient_mock)
    await _wait(hass, RETRY_INTERVAL)
    assert hass.states.get(INDEX).attributes["data_source"] == "fmi+open_meteo"
    assert float(hass.states.get("sensor.forest_growing_degree_days").state) > low
    assert entry.runtime_data.update_interval == UPDATE_INTERVAL


async def test_slow_extras_are_fetched_side_by_side(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Archive, climate and FMI must all be waiting at once."""
    monkeypatch.setattr(coordinator, "STARTUP_EXTRA_LIMIT", 3)
    waiting = 0
    all_waiting = asyncio.Event()

    async def wait_for_others(method, url, data):
        nonlocal waiting
        waiting += 1
        if waiting == 3:
            all_waiting.set()
        await all_waiting.wait()
        raise aiohttp.ClientError

    slow = {"side_effect": wait_for_others}
    _answers(aioclient_mock, archive=slow, fmi=slow)
    async with asyncio.timeout(2):
        await _setup(hass)
    assert all_waiting.is_set()


async def test_failed_update_recovers_quickly(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    _answers(aioclient_mock)
    entry = await _setup(hass)
    assert entry.runtime_data.update_interval == UPDATE_INTERVAL

    _answers(aioclient_mock, forecast={"exc": TimeoutError()})
    before = hass.states.get(INDEX)
    await _wait(hass, UPDATE_INTERVAL)
    # The last weather stays on show.
    assert hass.states.get(INDEX).state == before.state != STATE_UNAVAILABLE
    assert entry.runtime_data.missing == ["Open-Meteo forecast"]
    assert entry.runtime_data.update_interval == RETRY_INTERVAL

    _answers(aioclient_mock)
    await _wait(hass, RETRY_INTERVAL)
    assert entry.runtime_data.missing == []
    assert entry.runtime_data.update_interval == UPDATE_INTERVAL


async def test_empty_fmi_answer_is_not_kept_for_the_day(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    empty = {"text": fmi_xml([], [])}
    _answers(aioclient_mock, fmi=empty)
    entry = await _setup(hass)
    assert hass.states.get(INDEX).attributes["data_source"] == "open_meteo"
    assert entry.runtime_data.update_interval == RETRY_INTERVAL

    _answers(aioclient_mock)
    await _wait(hass, RETRY_INTERVAL)
    assert hass.states.get(INDEX).attributes["data_source"] == "fmi+open_meteo"
    assert entry.runtime_data.update_interval == UPDATE_INTERVAL


async def test_place_without_stations_is_not_asked_all_day(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    _answers(aioclient_mock, fmi={"text": fmi_xml([], [])})
    entry = await _setup(hass)
    for _ in range(FMI_EMPTY_UPDATES - 1):
        assert entry.runtime_data.update_interval == RETRY_INTERVAL
        await _wait(hass, RETRY_INTERVAL)
    assert entry.runtime_data.update_interval == UPDATE_INTERVAL
    assert hass.states.get(INDEX).state != STATE_UNAVAILABLE


async def test_outage_is_logged_once(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    caplog: pytest.LogCaptureFixture,
) -> None:
    _answers(aioclient_mock, fmi={"status": 503})
    await _setup(hass)
    await _wait(hass, RETRY_INTERVAL)
    records = [r for r in caplog.records if r.getMessage() == "FMI open data unavailable: HTTP 503"]
    assert [r.levelno for r in records].count(logging.WARNING) == 1
    assert len(records) == 2


async def test_forests_set_up_together_share_the_card(
    hass: HomeAssistant, hass_client, aioclient_mock: AiohttpClientMocker
) -> None:
    """Registering the card twice at the same time used to fail one forest's setup."""
    from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL

    from custom_components.foraging_conditions.frontend import async_register_card

    class Urls(set):
        """Stands in for the frontend's URL manager."""

    assert await async_setup_component(hass, "http", {})
    hass.data[DATA_EXTRA_MODULE_URL] = Urls()
    await asyncio.gather(*(async_register_card(hass) for _ in range(3)))
    assert len(hass.data[DATA_EXTRA_MODULE_URL]) == 1

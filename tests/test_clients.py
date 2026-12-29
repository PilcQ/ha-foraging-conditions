"""The API clients decode off the event loop and keep the location out of errors."""

from __future__ import annotations

import asyncio
from datetime import date
from unittest.mock import patch

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
import pytest
from pytest_homeassistant_custom_component.test_util.aiohttp import (
    AiohttpClientMocker,
    AiohttpClientMockResponse,
)

from custom_components.foraging_conditions import api, fmi

from .conftest import forecast_payload

LAT, LON = 62.0123, 25.7456
TODAY = date(2026, 9, 1)


@pytest.fixture(autouse=True)
def off_event_loop(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail if a response is decoded or parsed in the event loop."""

    async def fail(*args, **kwargs):
        raise AssertionError("Read bytes and decode them outside the event loop")

    monkeypatch.setattr(AiohttpClientMockResponse, "text", fail)
    monkeypatch.setattr(AiohttpClientMockResponse, "json", fail)

    def guard(module, name):
        original = getattr(module, name)

        def wrapper(*args, **kwargs):
            try:
                asyncio.get_running_loop()
            except RuntimeError:
                return original(*args, **kwargs)
            raise AssertionError(f"{name} ran in the event loop")

        monkeypatch.setattr(module, name, wrapper)

    guard(api, "parse_forecast")
    guard(api, "parse_archive")
    guard(fmi, "parse_daily")


async def test_forecast_is_decoded_off_the_loop(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(api.FORECAST_URL, json=forecast_payload(TODAY))
    client = api.OpenMeteoClient(async_get_clientsession(hass))
    days = await client.async_get_forecast(LAT, LON, TODAY)
    assert len(days) == 108


@pytest.mark.parametrize(
    "answer",
    [
        {"status": 400, "text": f"bad latitude {LAT}"},
        {"text": f"<html>{LAT}</html>"},
        {"exc": aiohttp.ClientError(f"https://example.invalid/?latitude={LAT}")},
    ],
)
async def test_open_meteo_errors_hide_the_location(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, answer: dict
) -> None:
    aioclient_mock.get(api.FORECAST_URL, **answer)
    client = api.OpenMeteoClient(async_get_clientsession(hass))
    with patch.object(api, "RETRY_DELAY", 0), pytest.raises(api.OpenMeteoError) as err:
        await client.async_get_forecast(LAT, LON, TODAY)
    assert "62.0" not in str(err.value)


@pytest.mark.parametrize(
    "answer",
    [
        {"status": 400, "text": f"bad bbox {LAT}"},
        {"exc": aiohttp.ClientError(f"https://example.invalid/?bbox={LAT}")},
    ],
)
async def test_fmi_errors_hide_the_location(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, answer: dict
) -> None:
    aioclient_mock.get(fmi.FMI_WFS_URL, **answer)
    client = fmi.FmiClient(async_get_clientsession(hass))
    with pytest.raises(fmi.FmiError) as err:
        await client.async_get_daily(LAT, LON, TODAY, TODAY)
    assert "62.0" not in str(err.value)

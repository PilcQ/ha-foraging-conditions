"""Integration tests: config flow, setup and sensors."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from freezegun.api import FrozenDateTimeFactory
from homeassistant import config_entries
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE, CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.foraging_conditions.const import (
    ALL_GROUPS,
    ARCHIVE_URL,
    CONF_GROUPS,
    DOMAIN,
    FORECAST_URL,
)

from .conftest import archive_payload, fmi_xml, forecast_payload

FMI_URL = "https://opendata.fmi.fi/wfs"

TODAY = date(2026, 8, 20)


@pytest.fixture
def frozen(freezer: FrozenDateTimeFactory, hass: HomeAssistant) -> None:
    freezer.move_to(datetime(2026, 8, 20, 12, 0, tzinfo=dt_util.UTC))


@pytest.fixture
def mock_api(aioclient_mock: AiohttpClientMocker) -> AiohttpClientMocker:
    aioclient_mock.get(FORECAST_URL, json=forecast_payload(TODAY, rain=3.5))
    first = TODAY - timedelta(days=92)
    aioclient_mock.get(
        ARCHIVE_URL, json=archive_payload(date(2026, 1, 1), first - timedelta(days=1))
    )
    # FMI: the station measured 10 mm yesterday instead of Open-Meteo's 3.5 mm.
    yesterday = TODAY - timedelta(days=1)
    aioclient_mock.get(FMI_URL, text=fmi_xml([yesterday], [(62.02, 25.7, {"rrday": 10.0})]))
    return aioclient_mock


async def test_user_flow(hass: HomeAssistant, frozen, mock_api) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_NAME: "Home forest", CONF_LOCATION: {CONF_LATITUDE: 62.0, CONF_LONGITUDE: 25.7}},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Home forest"
    assert result["data"] == {CONF_LATITUDE: 62.0, CONF_LONGITUDE: 25.7}
    assert result["options"][CONF_GROUPS] == ALL_GROUPS
    await hass.async_block_till_done()

    # Same spot again is refused.
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_NAME: "Dup", CONF_LOCATION: {CONF_LATITUDE: 62.0, CONF_LONGITUDE: 25.7}},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def _setup(hass: HomeAssistant, options: dict | None = None) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Forest",
        data={CONF_LATITUDE: 62.0, CONF_LONGITUDE: 25.7},
        options=options or {CONF_GROUPS: ALL_GROUPS},
        unique_id="62.000_25.700",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_sensors(hass: HomeAssistant, frozen, mock_api) -> None:
    await _setup(hass)

    chanterelle = hass.states.get("sensor.forest_chanterelle_index")
    assert chanterelle is not None
    assert int(chanterelle.state) >= 90
    assert chanterelle.attributes["in_season"] is True
    assert "rain_14d" in chanterelle.attributes

    rain = hass.states.get("sensor.forest_rain_last_14_days")
    assert float(rain.state) == pytest.approx(49.0 - 3.5 + 10.0)
    assert len(rain.attributes["daily"]) == 14
    assert rain.attributes["fmi_station_distance_km"]["rrday"] == pytest.approx(2.2, abs=0.2)
    assert "Finnish Meteorological Institute" in rain.attributes["attribution"]
    assert chanterelle.attributes["data_source"] == "fmi+open_meteo"

    # 14 C mean all season = 9 Cd per day since 1 January.
    dd = hass.states.get("sensor.forest_growing_degree_days")
    assert int(dd.state) == (TODAY - date(2026, 1, 1)).days * 9 + 9

    assert hass.states.get("sensor.forest_ground_frost_nights_last_14_days").state == "0"

    best = hass.states.get("sensor.forest_best_day_for_chanterelles")
    assert best.state == TODAY.isoformat()
    assert best.attributes["score"] >= 90
    assert len(best.attributes["daily"]) == 8

    # FMI's 10 mm yesterday makes a 17 mm 3-day soaking rain: flush expected in 9 days.
    assert hass.states.get("sensor.forest_next_mushroom_flush").state == "9"


async def test_options_limit_groups(hass: HomeAssistant, frozen, mock_api) -> None:
    entry = await _setup(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_GROUPS: ["bilberry"], "data_source": "open_meteo"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options[CONF_GROUPS] == ["bilberry"]
    rain = hass.states.get("sensor.forest_rain_last_14_days")
    assert float(rain.state) == pytest.approx(49.0)  # Open-Meteo only now
    assert "fmi_station_distance_km" not in rain.attributes


async def test_fmi_failure_falls_back(
    hass: HomeAssistant, frozen, aioclient_mock: AiohttpClientMocker
) -> None:
    aioclient_mock.get(FORECAST_URL, json=forecast_payload(TODAY, rain=3.5))
    aioclient_mock.get(ARCHIVE_URL, json=archive_payload(date(2026, 1, 1), date(2026, 5, 19)))
    aioclient_mock.get(FMI_URL, status=503, text="busy")
    await _setup(hass)
    rain = hass.states.get("sensor.forest_rain_last_14_days")
    assert float(rain.state) == pytest.approx(49.0)
    assert hass.states.get("sensor.forest_chanterelle_index").attributes["data_source"] == (
        "open_meteo"
    )


async def test_api_failure_retries_setup(
    hass: HomeAssistant, frozen, aioclient_mock: AiohttpClientMocker, monkeypatch
) -> None:
    monkeypatch.setattr("custom_components.foraging_conditions.api.RETRY_DELAY", 0)
    aioclient_mock.get(FORECAST_URL, status=500)
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_LATITUDE: 62.0, CONF_LONGITUDE: 25.7})
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is config_entries.ConfigEntryState.SETUP_RETRY


async def test_card_is_served_and_registered(
    hass: HomeAssistant, hass_client, frozen, mock_api
) -> None:
    from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL

    from custom_components.foraging_conditions.frontend import CARD_URL, card_version

    class Urls(set):
        """Stands in for the frontend's URL manager (the frontend isn't loaded in tests)."""

    hass.data[DATA_EXTRA_MODULE_URL] = Urls()
    await _setup(hass)
    assert f"{CARD_URL}?v={card_version()}" in hass.data[DATA_EXTRA_MODULE_URL]
    client = await hass_client()
    resp = await client.get(CARD_URL)
    assert resp.status == 200
    assert "foraging-conditions-card" in await resp.text()

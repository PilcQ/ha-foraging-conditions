"""Integration tests: config flow, setup and sensors."""

from __future__ import annotations

from datetime import date, datetime, timedelta
import json
from pathlib import Path

from freezegun.api import FrozenDateTimeFactory
from homeassistant import config_entries
from homeassistant.const import (
    CONF_LATITUDE,
    CONF_LOCATION,
    CONF_LONGITUDE,
    CONF_NAME,
    STATE_UNKNOWN,
)
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er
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
from custom_components.foraging_conditions.diagnostics import async_get_config_entry_diagnostics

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
    assert "rain_26d" in chanterelle.attributes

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


async def test_deselected_groups_leave_the_registry(hass: HomeAssistant, frozen, mock_api) -> None:
    entry = await _setup(hass)
    registry = er.async_get(hass)

    def keys() -> set[str]:
        entries = er.async_entries_for_config_entry(registry, entry.entry_id)
        return {e.unique_id.removeprefix(f"{entry.entry_id}_") for e in entries}

    before = keys()
    registry.async_update_entity(
        "sensor.forest_chanterelle_index", new_entity_id="sensor.my_chanterelles"
    )

    hass.config_entries.async_update_entry(entry, options={CONF_GROUPS: ["bilberry"]})
    await hass.async_block_till_done()
    removed = {f"{kind}_{g}" for kind in ("index", "best_day") for g in ALL_GROUPS}
    removed -= {"index_bilberry", "best_day_bilberry"}
    assert keys() == before - removed
    assert hass.states.get("sensor.my_chanterelles") is None

    # Selecting the group again brings the sensor back with the user's own entity ID.
    hass.config_entries.async_update_entry(entry, options={CONF_GROUPS: ALL_GROUPS})
    await hass.async_block_till_done()
    assert keys() == before
    assert hass.states.get("sensor.my_chanterelles") is not None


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


async def test_reconfigure_renames_and_moves(hass: HomeAssistant, frozen, mock_api) -> None:
    entry = await _setup(hass)
    result = await entry.start_reconfigure_flow(hass)
    assert result["step_id"] == "reconfigure"
    # Outside Finland, so the FMI stations are no longer used.
    place = {CONF_LATITUDE: 52.5, CONF_LONGITUDE: 13.4}
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_NAME: "New forest", CONF_LOCATION: place}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert entry.state is config_entries.ConfigEntryState.LOADED
    assert entry.title == "New forest"
    assert entry.unique_id == "52.500_13.400"
    assert entry.data == place
    assert entry.options[CONF_GROUPS] == ALL_GROUPS
    index = hass.states.get("sensor.forest_chanterelle_index")  # the entity id stays
    assert index.attributes["data_source"] == "open_meteo"


async def test_reconfigure_place_taken(hass: HomeAssistant, frozen, mock_api) -> None:
    entry = await _setup(hass)
    MockConfigEntry(domain=DOMAIN, unique_id="52.500_13.400").add_to_hass(hass)
    result = await entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_NAME: "Forest", CONF_LOCATION: {CONF_LATITUDE: 52.5, CONF_LONGITUDE: 13.4}},
    )
    assert result["reason"] == "already_configured"
    assert entry.data[CONF_LATITUDE] == 62.0


async def test_diagnostics_hide_location(hass: HomeAssistant, frozen, mock_api) -> None:
    entry = await _setup(hass)
    entry.runtime_data.last_exception = ValueError("latitude=62.0")
    diag = await async_get_config_entry_diagnostics(hass, entry)
    assert diag["indexes"]["chanterelle"]["in_season"] is True
    assert diag["fmi_used"] is True
    assert diag["last_error_type"] == "ValueError"
    assert diag["today"] == TODAY.isoformat()
    text = json.dumps(diag)
    assert "latitude=" not in text and "distance" not in text and "25.7" not in text


def test_translations_have_the_same_keys() -> None:
    """Every language has every text."""

    def keys(value, prefix=""):
        if not isinstance(value, dict):
            return {prefix}
        return {k for name, item in value.items() for k in keys(item, f"{prefix}.{name}")}

    folder = Path(__file__).parent.parent / "custom_components" / DOMAIN / "translations"
    texts = {p.stem: keys(json.loads(p.read_text(encoding="utf-8"))) for p in folder.glob("*.json")}
    assert len(texts) >= 2
    assert all(found == texts["en"] for found in texts.values())


async def test_climate_normal_is_fetched_once(hass: HomeAssistant, frozen, aioclient_mock) -> None:
    """The three last full years set the berry scale, and a reload does not refetch them."""
    history = archive_payload(date(2023, 1, 1), date(2025, 12, 31), tmean=7.0)
    aioclient_mock.get(FORECAST_URL, json=forecast_payload(TODAY, rain=3.5))
    aioclient_mock.get(ARCHIVE_URL, json=history)
    entry = MockConfigEntry(
        domain=DOMAIN, title="Fell", data={CONF_LATITUDE: 52.0, CONF_LONGITUDE: 13.0}
    )
    entry.add_to_hass(hass)

    def history_requests() -> int:
        return sum(
            call[1].query.get("start_date") == "2023-01-01" for call in aioclient_mock.mock_calls
        )

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    series = entry.runtime_data.data.series
    assert series.annual_degree_days == pytest.approx(730.5)
    assert series.ripeness_scale == pytest.approx(0.676, abs=0.001)
    assert history_requests() == 1

    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data.data.series.annual_degree_days == pytest.approx(730.5)
    assert history_requests() == 1


async def test_missing_climate_history_keeps_published_limits(
    hass: HomeAssistant, frozen, mock_api
) -> None:
    """Without a full year of history the indexes still work."""
    entry = MockConfigEntry(
        domain=DOMAIN, title="Forest", data={CONF_LATITUDE: 52.0, CONF_LONGITUDE: 13.0}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data.data.series.ripeness_scale == 1.0


async def test_index_shows_the_species_unless_the_user_chose_an_icon(
    hass: HomeAssistant, hass_client, frozen, mock_api
) -> None:
    from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL

    class Urls(set):
        """Stands in for the frontend's URL manager."""

    hass.data[DATA_EXTRA_MODULE_URL] = Urls()
    await _setup(hass)
    client = await hass_client()
    for group in ALL_GROUPS:
        resp = await client.get(f"/foraging_conditions/pictures/{group}.svg")
        assert resp.status == 200
        assert resp.content_type == "image/svg+xml"
    index = "sensor.forest_chanterelle_index"
    picture = hass.states.get(index).attributes["entity_picture"]
    assert picture == "/foraging_conditions/pictures/chanterelle.svg"

    er.async_get(hass).async_update_entity(index, icon="mdi:star")
    await hass.async_block_till_done()
    assert "entity_picture" not in hass.states.get(index).attributes


def test_pictures_are_the_card_drawings() -> None:
    folder = Path(__file__).parent.parent / "custom_components" / DOMAIN / "frontend"
    card = (folder / "foraging-conditions-card.js").read_text(encoding="utf-8")
    assert {p.stem for p in (folder / "pictures").glob("*.svg")} == set(ALL_GROUPS)
    for path in (folder / "pictures").glob("*.svg"):
        drawing = path.read_text(encoding="utf-8").strip()
        assert drawing.replace(' xmlns="http://www.w3.org/2000/svg"', "") in card


async def test_a_week_of_zeros_has_no_best_day(
    hass: HomeAssistant, frozen, aioclient_mock: AiohttpClientMocker
) -> None:
    cold = forecast_payload(TODAY, tmean=-5.0, tmin=-9.0, tmax=-1.0, soil=-1.0, ground_min=-9.0)
    aioclient_mock.get(FORECAST_URL, json=cold)
    aioclient_mock.get(ARCHIVE_URL, json=archive_payload(date(2026, 1, 1), date(2026, 5, 19), 0.0))
    aioclient_mock.get(FMI_URL, status=503)
    await _setup(hass)
    best = hass.states.get("sensor.forest_best_day_for_chanterelles")
    assert best.state == STATE_UNKNOWN
    assert best.attributes["score"] == 0
    assert len(best.attributes["daily"]) == 8

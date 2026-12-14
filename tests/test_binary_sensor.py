"""Tests for the TFA.me binary sensor platform."""

from copy import deepcopy
from datetime import timedelta
from unittest.mock import AsyncMock, patch

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import (
    MockConfigEntry,
    async_fire_time_changed,
    snapshot_platform,
)
from syrupy.assertion import SnapshotAssertion

from homeassistant.components.tfa_me.const import DOMAIN, LOCAL_POLL_INTERVAL
from homeassistant.const import (
    STATE_OFF,
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    Platform,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.util import dt as dt_util

from .conftest import STATION_DATA_JSON


async def test_tfa_me_binary_sensor_entities_snapshot(
    hass: HomeAssistant,
    snapshot: SnapshotAssertion,
    entity_registry: er.EntityRegistry,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
) -> None:
    """Snapshot all binary sensor entities."""
    freezer.move_to("2025-11-26 15:12:00+00:00")
    entry = tfa_me_config_entry

    with (
        patch(
            "homeassistant.components.tfa_me.PLATFORMS",
            [Platform.BINARY_SENSOR],
        ),
        patch(
            "homeassistant.components.tfa_me.coordinator.TFAmeClient.async_get_sensors",
            new=AsyncMock(return_value=STATION_DATA_JSON),
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        entity_entries = er.async_entries_for_config_entry(
            entity_registry, entry.entry_id
        )
        assert len(entity_entries) == 1

        state = hass.states.get(entity_entries[0].entity_id)
        assert state is not None
        assert state.state == STATE_OFF

        await snapshot_platform(hass, entity_registry, snapshot, entry.entry_id)


@pytest.mark.parametrize(
    ("value", "expected_state"),
    [
        ("1", STATE_ON),
        ("0", STATE_OFF),
        ("2", STATE_UNKNOWN),
    ],
)
async def test_water_contact_state(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
    value: str,
    expected_state: str,
) -> None:
    """Test water contact state changes."""
    freezer.move_to("2025-11-26 15:12:00+00:00")

    initial_payload = deepcopy(STATION_DATA_JSON)
    updated_payload = deepcopy(STATION_DATA_JSON)

    for sensor in initial_payload["sensors"]:
        if sensor["sensor_id"] == "a7fc0e55b":
            sensor["measurements"]["water_contact"]["value"] = (
                "1" if value == "0" else "0"
            )
            break

    for sensor in updated_payload["sensors"]:
        if sensor["sensor_id"] == "a7fc0e55b":
            sensor["measurements"]["water_contact"]["value"] = value
            break

    mock_tfa_me_client.side_effect = [
        initial_payload,
        updated_payload,
    ]

    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = "binary_sensor.tfa_me_a7f_c0e_55b_05b3e4e44_water_contact"

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == (STATE_ON if value == "0" else STATE_OFF)

    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    updated_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))

    for sensor in updated_payload["sensors"]:
        sensor["ts"] = updated_payload["ts_now"]
        sensor["timestamp"] = dt_util.utcnow().isoformat()

    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == expected_state

    assert mock_tfa_me_client.await_count == 2


@pytest.mark.parametrize(
    ("age", "expected_state"),
    [
        (7200, STATE_OFF),
        (14430, STATE_OFF),
        (14431, STATE_UNAVAILABLE),
    ],
)
async def test_water_contact_freshness(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
    age: int,
    expected_state: str,
) -> None:
    """Test water contact measurement freshness."""
    measurement_ts = 1764169842

    payload = {
        "gateway_id": "05B3E4E44",
        "ts_now": str(measurement_ts + age),
        "sensors": [
            {
                "sensor_id": "a7fc0e55b",
                "name": "A7FC0E55B",
                "timestamp": "2025-11-26T15:10:42Z",
                "ts": str(measurement_ts),
                "measurements": {
                    "water_contact": {"value": "0", "unit": ""},
                },
            },
        ],
    }

    freezer.move_to("2025-11-26 15:10:42+00:00")
    freezer.tick(timedelta(seconds=age))

    mock_tfa_me_client.return_value = payload

    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    state = hass.states.get("binary_sensor.tfa_me_a7f_c0e_55b_05b3e4e44_water_contact")
    assert state is not None
    assert state.state == expected_state


async def test_water_sensor_dynamic_discovery(
    hass: HomeAssistant,
    device_registry: dr.DeviceRegistry,
    entity_registry: er.EntityRegistry,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
) -> None:
    """Test dynamic discovery of a water sensor."""
    freezer.move_to("2025-11-26 15:12:00+00:00")

    initial_payload = deepcopy(STATION_DATA_JSON)
    initial_payload["sensors"] = [
        sensor
        for sensor in initial_payload["sensors"]
        if sensor["sensor_id"] != "a7fc0e55b"
    ]

    updated_payload = deepcopy(STATION_DATA_JSON)

    mock_tfa_me_client.side_effect = [
        initial_payload,
        updated_payload,
        updated_payload,
    ]

    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = "binary_sensor.tfa_me_a7f_c0e_55b_05b3e4e44_water_contact"

    # The water sensor must not exist initially.
    assert hass.states.get(entity_id) is None
    assert (
        device_registry.async_get_device_by_identifier(
            identifier=(DOMAIN, "a7fc0e55b_05b3e4e44"),
            config_entry_id=tfa_me_config_entry.entry_id,
        )
        is None
    )

    # Trigger an update containing the new water sensor.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    updated_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))

    for sensor in updated_payload["sensors"]:
        sensor["ts"] = updated_payload["ts_now"]
        sensor["timestamp"] = dt_util.utcnow().isoformat()

    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    # Verify the binary sensor state.
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == STATE_OFF

    # Verify the water sensor device.
    device = device_registry.async_get_device_by_identifier(
        identifier=(DOMAIN, "a7fc0e55b_05b3e4e44"),
        config_entry_id=tfa_me_config_entry.entry_id,
    )
    assert device is not None
    assert device.model == "Water sensor"

    # Verify the connection to the station.
    station = device_registry.async_get_device_by_identifier(
        identifier=(DOMAIN, "05b3e4e44_05b3e4e44"),
        config_entry_id=tfa_me_config_entry.entry_id,
    )
    assert station is not None
    assert device.via_device_id == station.id

    # All three entities must belong to the same device.
    entities = er.async_entries_for_device(entity_registry, device.id)

    assert {entity.entity_id for entity in entities} == {
        entity_id,
        "sensor.tfa_me_a7f_c0e_55b_05b3e4e44_battery_status",
        "sensor.tfa_me_a7f_c0e_55b_05b3e4e44_rssi",
    }

    entity_ids = {entity.id for entity in entities}
    device_id = device.id

    # Trigger another update with the same sensor.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    updated_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))

    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    # Verify that no duplicate device or entities were created.
    device = device_registry.async_get_device_by_identifier(
        identifier=(DOMAIN, "a7fc0e55b_05b3e4e44"),
        config_entry_id=tfa_me_config_entry.entry_id,
    )
    assert device is not None
    assert device.id == device_id

    assert {
        entity.id for entity in er.async_entries_for_device(entity_registry, device_id)
    } == entity_ids

    assert mock_tfa_me_client.await_count == 3


async def test_water_contact_missing_and_recovery(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
) -> None:
    """Test missing water contact measurement and recovery."""
    freezer.move_to("2025-11-26 15:12:00+00:00")

    initial_payload = deepcopy(STATION_DATA_JSON)

    for sensor in initial_payload["sensors"]:
        if sensor["sensor_id"] == "a7fc0e55b":
            sensor["measurements"]["water_contact"]["value"] = "1"
            break

    missing_payload = deepcopy(initial_payload)
    recovered_payload = deepcopy(initial_payload)

    for sensor in missing_payload["sensors"]:
        if sensor["sensor_id"] == "a7fc0e55b":
            del sensor["measurements"]["water_contact"]
            break

    mock_tfa_me_client.side_effect = [
        initial_payload,
        missing_payload,
        recovered_payload,
    ]

    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = "binary_sensor.tfa_me_a7f_c0e_55b_05b3e4e44_water_contact"
    battery_id = "sensor.tfa_me_a7f_c0e_55b_05b3e4e44_battery_status"
    rssi_id = "sensor.tfa_me_a7f_c0e_55b_05b3e4e44_rssi"

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == STATE_ON

    battery_state = hass.states.get(battery_id)
    rssi_state = hass.states.get(rssi_id)
    assert battery_state is not None
    assert rssi_state is not None
    assert battery_state.state != STATE_UNAVAILABLE
    assert rssi_state.state != STATE_UNAVAILABLE

    registry_entry = entity_registry.async_get(entity_id)
    assert registry_entry is not None
    registry_id = registry_entry.id

    # Trigger an update without the water contact measurement.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    missing_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))

    for sensor in missing_payload["sensors"]:
        sensor["ts"] = missing_payload["ts_now"]
        sensor["timestamp"] = dt_util.utcnow().isoformat()

    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    # A missing measurement must not be interpreted as dry.
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == STATE_UNAVAILABLE

    # Other measurements must remain unaffected.
    state = hass.states.get(battery_id)
    assert state is not None
    assert state.state == battery_state.state

    state = hass.states.get(rssi_id)
    assert state is not None
    assert state.state == rssi_state.state

    # The entity must remain registered.
    registry_entry = entity_registry.async_get(entity_id)
    assert registry_entry is not None
    assert registry_entry.id == registry_id

    # Restore the water contact measurement.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    recovered_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))

    for sensor in recovered_payload["sensors"]:
        sensor["ts"] = recovered_payload["ts_now"]
        sensor["timestamp"] = dt_util.utcnow().isoformat()

    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    # The original water warning must be restored.
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == STATE_ON

    # Verify that the original entity was reused.
    registry_entry = entity_registry.async_get(entity_id)
    assert registry_entry is not None
    assert registry_entry.id == registry_id

    assert mock_tfa_me_client.await_count == 3

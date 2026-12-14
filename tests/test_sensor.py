"""Test the TFA.me integration: test of sensor.py."""

from copy import deepcopy
from datetime import timedelta
import logging
from unittest.mock import AsyncMock, patch

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant.common import (
    MockConfigEntry,
    SnapshotAssertion,
    async_fire_time_changed,
    snapshot_platform,
)
from tfa_me_ha_local.client import TFAmeConnectionError

from homeassistant.components.tfa_me.const import DOMAIN, LOCAL_POLL_INTERVAL
from homeassistant.const import (
    ATTR_UNIT_OF_MEASUREMENT,
    STATE_UNAVAILABLE,
    Platform,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.util import dt as dt_util

from .conftest import STATION_DATA_JSON


async def test_tfa_me_sensor_entities_snapshot(
    hass: HomeAssistant,
    snapshot: SnapshotAssertion,
    entity_registry: er.EntityRegistry,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
) -> None:
    """Snapshot all sensor entities created from a typical TFA.me JSON payload."""
    freezer.move_to("2025-11-26 15:12:00+00:00")
    entry = tfa_me_config_entry

    with (
        patch(
            "homeassistant.components.tfa_me.PLATFORMS",
            [Platform.SENSOR],
        ),
        patch(
            "homeassistant.components.tfa_me.coordinator.TFAmeClient.async_get_sensors",
            new=AsyncMock(return_value=STATION_DATA_JSON),
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    await snapshot_platform(hass, entity_registry, snapshot, entry.entry_id)


@pytest.mark.parametrize(
    ("station_time_offset", "ha_time_offset", "expected_state"),
    [
        (78, 78, "15.1"),
        (150, 150, "15.1"),
        (151, 151, STATE_UNAVAILABLE),
        (78, 3600, "15.1"),
        (78, -3600, "15.1"),
        (600, 78, STATE_UNAVAILABLE),
        (600, -3600, STATE_UNAVAILABLE),
        (600, 3600, STATE_UNAVAILABLE),
    ],
)
async def test_sensor_measurement_freshness(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
    station_time_offset: int,
    ha_time_offset: int,
    expected_state: str,
) -> None:
    """Test measurement freshness using the station timestamp."""
    measurement_ts = 1764169842

    payload = {
        "gateway_id": "05B3E4E44",
        "ts_now": measurement_ts + station_time_offset,
        "sensors": [
            {
                "sensor_id": "a4481290f",
                "name": "A4481290F",
                "timestamp": "2025-11-26T15:10:42Z",
                "ts": str(measurement_ts),
                "measurements": {
                    "temperature": {"value": "15.1", "unit": "°C"},
                },
            },
        ],
    }

    freezer.move_to("2025-11-26 15:10:42+00:00")
    freezer.tick(timedelta(seconds=ha_time_offset))

    mock_tfa_me_client.return_value = payload

    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    temperature_state = hass.states.get(
        "sensor.tfa_me_a44_812_90f_05b3e4e44_temperature"
    )
    assert temperature_state is not None
    assert temperature_state.state == expected_state
    assert (
        temperature_state.attributes[ATTR_UNIT_OF_MEASUREMENT]
        == UnitOfTemperature.CELSIUS
    )


async def test_stale_sensor_value_without_station_timestamp(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
) -> None:
    """Test stale measurements when the station provides no current timestamp."""
    payload = {
        "gateway_id": "05B3E4E44",
        "sensors": [
            {
                "sensor_id": "a4481290f",
                "name": "A4481290F",
                "timestamp": "2025-11-26T15:10:42Z",
                "ts": "1764169842",
                "measurements": {
                    "temperature": {"value": "15.1", "unit": "°C"},
                },
            },
        ],
    }

    # A4 uses the 1-minute timeout class: 150 seconds.
    # Move well beyond that timestamp.
    freezer.move_to("2025-11-26 15:20:00+00:00")

    mock_tfa_me_client.return_value = payload

    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    temperature_state = hass.states.get(
        "sensor.tfa_me_a44_812_90f_05b3e4e44_temperature"
    )
    assert temperature_state is not None
    assert temperature_state.state == "unavailable"


async def test_new_measurement_added_once(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
) -> None:
    """Test a newly discovered measurement is added only once."""
    freezer.move_to("2025-11-26 15:12:00+00:00")

    initial_payload = deepcopy(STATION_DATA_JSON)
    updated_payload = deepcopy(STATION_DATA_JSON)

    updated_payload["sensors"][0]["measurements"]["temperature"] = {
        "value": "15.1",
        "unit": "°C",
    }

    mock_tfa_me_client.side_effect = [
        initial_payload,
        updated_payload,
        updated_payload,
    ]

    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    before = {
        entry.entity_id
        for entry in entity_registry.entities.values()
        if entry.config_entry_id == tfa_me_config_entry.entry_id
    }

    # Trigger the first scheduled coordinator update.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    updated_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    after_first_refresh = {
        entry.entity_id
        for entry in entity_registry.entities.values()
        if entry.config_entry_id == tfa_me_config_entry.entry_id
    }

    assert len(after_first_refresh - before) == 1

    # Trigger another scheduled update with the same data.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    updated_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    after_second_refresh = {
        entry.entity_id
        for entry in entity_registry.entities.values()
        if entry.config_entry_id == tfa_me_config_entry.entry_id
    }

    assert after_second_refresh == after_first_refresh
    assert mock_tfa_me_client.await_count == 3


async def test_sensor_availability_on_connection_error(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Test sensor availability and logging on connection loss and recovery."""
    freezer.move_to("2025-11-26 15:12:00+00:00")
    caplog.set_level(logging.INFO)

    initial_payload = deepcopy(STATION_DATA_JSON)
    recovered_payload = deepcopy(STATION_DATA_JSON)

    mock_tfa_me_client.side_effect = [
        initial_payload,
        TFAmeConnectionError("Connection lost"),
        recovered_payload,
    ]

    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    # Store all initial entity states.
    initial_states = {
        entry.entity_id: hass.states.get(entry.entity_id)
        for entry in entity_registry.entities.values()
        if entry.config_entry_id == tfa_me_config_entry.entry_id
    }

    assert initial_states

    for state in initial_states.values():
        assert state is not None
        assert state.state != STATE_UNAVAILABLE

    caplog.clear()

    # Trigger a coordinator update with a connection error.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    # All entities must now be unavailable.
    for entity_id in initial_states:
        state = hass.states.get(entity_id)
        assert state is not None
        assert state.state == STATE_UNAVAILABLE

    # Verify that the connection error was logged.
    assert "Error fetching" in caplog.text
    caplog.clear()

    # Trigger another coordinator update with a successful response.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    recovered_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))

    # Simulate freshly received sensor measurements.
    for sensor in recovered_payload["sensors"]:
        sensor["ts"] = recovered_payload["ts_now"]
        sensor["timestamp"] = dt_util.utcnow().isoformat()

    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    # All entities must have recovered their original measurement values.
    for entity_id, initial_state in initial_states.items():
        state = hass.states.get(entity_id)
        assert state is not None
        assert initial_state is not None
        assert state.state == initial_state.state

    # Verify that the connection recovery was logged.
    assert "Fetching" in caplog.text
    assert "recovered" in caplog.text

    # Verify that no duplicate entities were created.
    assert {
        entry.entity_id
        for entry in entity_registry.entities.values()
        if entry.config_entry_id == tfa_me_config_entry.entry_id
    } == set(initial_states)

    assert mock_tfa_me_client.await_count == 3


@pytest.mark.parametrize("remove_entire_sensor", [True, False])
async def test_sensor_availability_on_missing_data(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
    remove_entire_sensor: bool,
) -> None:
    """Test sensor availability when a sensor or measurement disappears."""
    freezer.move_to("2025-11-26 15:12:00+00:00")

    initial_payload = deepcopy(STATION_DATA_JSON)
    missing_payload = deepcopy(STATION_DATA_JSON)
    recovered_payload = deepcopy(STATION_DATA_JSON)

    sensor_id = "a4481290f"

    if remove_entire_sensor:
        # Remove the entire sensor from the station response.
        missing_payload["sensors"] = [
            sensor
            for sensor in missing_payload["sensors"]
            if sensor["sensor_id"] != sensor_id
        ]
    else:
        # Remove only the temperature measurement.
        for sensor in missing_payload["sensors"]:
            if sensor["sensor_id"] == sensor_id:
                del sensor["measurements"]["temperature"]
                break

    mock_tfa_me_client.side_effect = [
        initial_payload,
        missing_payload,
        recovered_payload,
    ]

    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    # Store all initial entity states.
    initial_states = {
        entry.entity_id: hass.states.get(entry.entity_id)
        for entry in entity_registry.entities.values()
        if entry.config_entry_id == tfa_me_config_entry.entry_id
    }

    assert initial_states

    for state in initial_states.values():
        assert state is not None
        assert state.state != STATE_UNAVAILABLE

    # Determine which entities are expected to become unavailable.
    if remove_entire_sensor:
        affected_entities = {
            entity_id
            for entity_id in initial_states
            if entity_id.startswith("sensor.tfa_me_a44_812_90f_05b3e4e44_")
        }
        assert len(affected_entities) == 5
    else:
        affected_entities = {"sensor.tfa_me_a44_812_90f_05b3e4e44_temperature"}

    assert affected_entities <= initial_states.keys()

    # Trigger a coordinator update with missing data.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    missing_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))

    # Keep all remaining measurements fresh.
    for sensor in missing_payload["sensors"]:
        sensor["ts"] = missing_payload["ts_now"]
        sensor["timestamp"] = dt_util.utcnow().isoformat()

    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    # Only the affected entities must become unavailable.
    for entity_id, initial_state in initial_states.items():
        state = hass.states.get(entity_id)
        assert state is not None
        assert initial_state is not None

        if entity_id in affected_entities:
            assert state.state == STATE_UNAVAILABLE
        else:
            assert state.state == initial_state.state

    # Verify that no entities were removed from the registry.
    assert {
        entry.entity_id
        for entry in entity_registry.entities.values()
        if entry.config_entry_id == tfa_me_config_entry.entry_id
    } == set(initial_states)

    # Trigger another coordinator update with all measurements restored.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    recovered_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))

    # Simulate freshly received sensor measurements.
    for sensor in recovered_payload["sensors"]:
        sensor["ts"] = recovered_payload["ts_now"]
        sensor["timestamp"] = dt_util.utcnow().isoformat()

    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    # All entities must have recovered their original measurement values.
    for entity_id, initial_state in initial_states.items():
        state = hass.states.get(entity_id)
        assert state is not None
        assert initial_state is not None
        assert state.state == initial_state.state

    # Verify that no duplicate entities were created.
    assert {
        entry.entity_id
        for entry in entity_registry.entities.values()
        if entry.config_entry_id == tfa_me_config_entry.entry_id
    } == set(initial_states)

    assert mock_tfa_me_client.await_count == 3


async def test_sensor_discovery_after_empty_sensor_list(
    hass: HomeAssistant,
    device_registry: dr.DeviceRegistry,
    entity_registry: er.EntityRegistry,
    freezer: FrozenDateTimeFactory,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
) -> None:
    """Test dynamic sensor discovery after an initially empty sensor list."""
    freezer.move_to("2025-11-26 15:12:00+00:00")

    initial_payload = deepcopy(STATION_DATA_JSON)
    initial_payload["sensors"] = []

    updated_payload = deepcopy(STATION_DATA_JSON)

    mock_tfa_me_client.side_effect = [
        initial_payload,
        updated_payload,
        updated_payload,
    ]

    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    # The station must already exist without any sensor entities.
    station = device_registry.async_get_device_by_identifier(
        identifier=(DOMAIN, "05b3e4e44_05b3e4e44"),
        config_entry_id=tfa_me_config_entry.entry_id,
    )
    assert station is not None
    station_device_id = station.id

    assert not er.async_entries_for_config_entry(
        entity_registry, tfa_me_config_entry.entry_id
    )

    assert (
        len(
            dr.async_entries_for_config_entry(
                device_registry, tfa_me_config_entry.entry_id
            )
        )
        == 1
    )

    # Trigger the first update containing sensor measurements.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    updated_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))

    # Simulate freshly received sensor measurements.
    for sensor in updated_payload["sensors"]:
        sensor["ts"] = updated_payload["ts_now"]
        sensor["timestamp"] = dt_util.utcnow().isoformat()

    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    # Sensor entities must now exist.
    entities = er.async_entries_for_config_entry(
        entity_registry, tfa_me_config_entry.entry_id
    )
    assert entities

    for entity in entities:
        state = hass.states.get(entity.entity_id)
        assert state is not None
        assert state.state != STATE_UNAVAILABLE

    # The original station device must still exist.
    station = device_registry.async_get_device_by_identifier(
        identifier=(DOMAIN, "05b3e4e44_05b3e4e44"),
        config_entry_id=tfa_me_config_entry.entry_id,
    )
    assert station is not None
    assert station.id == station_device_id
    assert station.via_device_id is None

    # External sensors must be connected via the station.
    devices = dr.async_entries_for_config_entry(
        device_registry, tfa_me_config_entry.entry_id
    )
    assert len(devices) > 1

    for device in devices:
        if device.id != station_device_id:
            assert device.via_device_id == station_device_id

    # Station measurements must belong to the station itself.
    station_entities = er.async_entries_for_device(entity_registry, station_device_id)
    assert station_entities

    # Verify a specific external sensor and its temperature entity.
    external_device = device_registry.async_get_device_by_identifier(
        identifier=(DOMAIN, "a4481290f_05b3e4e44"),
        config_entry_id=tfa_me_config_entry.entry_id,
    )
    assert external_device is not None
    assert external_device.via_device_id == station_device_id

    temperature_entity = entity_registry.async_get(
        "sensor.tfa_me_a44_812_90f_05b3e4e44_temperature"
    )
    assert temperature_entity is not None
    assert temperature_entity.device_id == external_device.id

    # Store all registered entity and device IDs.
    entity_ids = {entity.id for entity in entities}
    device_ids = {device.id for device in devices}

    # Trigger another update with the same measurements.
    freezer.tick(timedelta(seconds=LOCAL_POLL_INTERVAL))
    updated_payload["ts_now"] = str(int(dt_util.utcnow().timestamp()))

    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    # No duplicate entities or devices must be created.
    assert {
        entity.id
        for entity in er.async_entries_for_config_entry(
            entity_registry, tfa_me_config_entry.entry_id
        )
    } == entity_ids

    assert {
        device.id
        for device in dr.async_entries_for_config_entry(
            device_registry, tfa_me_config_entry.entry_id
        )
    } == device_ids

    assert mock_tfa_me_client.await_count == 3

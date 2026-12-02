"""Tests for TFA.me: test of __init__.py."""

from copy import deepcopy
from unittest.mock import AsyncMock, MagicMock

import pytest
from pytest_homeassistant.common import MockConfigEntry
from tfa_me_ha_local.client import (
    TFAmeConnectionError,
    TFAmeException,
    TFAmeHTTPError,
    TFAmeJSONError,
    TFAmeTimeoutError,
)

from homeassistant.components.tfa_me.const import DOMAIN
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .conftest import STATION_DATA_JSON


async def test_full_entry_setup(
    hass: HomeAssistant,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: MagicMock,
) -> None:
    """Test full setup of the integration."""
    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    assert tfa_me_config_entry.state is ConfigEntryState.LOADED


async def test_async_unload_entry(
    hass: HomeAssistant,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: MagicMock,
) -> None:
    """Test unload of the integration."""
    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    assert tfa_me_config_entry.state is ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    assert tfa_me_config_entry.state is ConfigEntryState.NOT_LOADED


async def test_first_refresh_failure(
    hass: HomeAssistant,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: MagicMock,
) -> None:
    """Test config entry setup retries when the first refresh fails."""
    mock_tfa_me_client.side_effect = TFAmeConnectionError("Connection failed")

    await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    assert tfa_me_config_entry.state is ConfigEntryState.SETUP_RETRY


@pytest.mark.parametrize(
    "exception",
    [
        TFAmeHTTPError("HTTP error"),
        TFAmeJSONError("JSON error"),
        TFAmeTimeoutError("Timeout"),
        TFAmeConnectionError("Connection error"),
        TFAmeException("Client error"),
    ],
    ids=[
        "http_error",
        "json_error",
        "timeout",
        "connection_error",
        "client_error",
    ],
)
async def test_setup_retry_on_client_error(
    hass: HomeAssistant,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: MagicMock,
    exception: TFAmeException,
) -> None:
    """Test setup retries when the station cannot be updated."""
    mock_tfa_me_client.side_effect = exception

    await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    assert tfa_me_config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_setup_with_empty_sensor_list(
    hass: HomeAssistant,
    device_registry: dr.DeviceRegistry,
    entity_registry: er.EntityRegistry,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
) -> None:
    """Test station registration without any sensor measurements."""
    payload = deepcopy(STATION_DATA_JSON)
    payload["sensors"] = []
    payload["gateway_sw"] = "6.1156 / 1"

    mock_tfa_me_client.return_value = payload

    assert await hass.config_entries.async_setup(tfa_me_config_entry.entry_id)
    await hass.async_block_till_done()

    # The station must be registered even without measurements.
    # devices = dr.async_entries_for_config_entry(
    # device_registry, tfa_me_config_entry.entry_id
    # )
    # assert len(devices) == 1, devices
    # assert devices[0].identifiers == {
    # (DOMAIN, "05b3e4e44_05b3e4e44")
    # }

    device = device_registry.async_get_device_by_identifier(
        identifier=(DOMAIN, "05b3e4e44_05b3e4e44"),
        config_entry_id=tfa_me_config_entry.entry_id,
    )

    assert device is not None
    assert device.manufacturer == "TFA/Dostmann"
    assert device.serial_number == "05B-3E4-E44"
    assert device.sw_version == "6.1156 / 1"
    assert device.configuration_url is not None
    assert device.via_device_id is None
    # assert tfa_me_config_entry.entry_id in device.config_entries
    assert device.config_entry_id == tfa_me_config_entry.entry_id

    # Only the station itself must be registered.
    devices = dr.async_entries_for_config_entry(
        device_registry, tfa_me_config_entry.entry_id
    )
    assert len(devices) == 1

    # No sensor entities must exist yet.
    assert not er.async_entries_for_config_entry(
        entity_registry, tfa_me_config_entry.entry_id
    )

    assert mock_tfa_me_client.await_count == 1

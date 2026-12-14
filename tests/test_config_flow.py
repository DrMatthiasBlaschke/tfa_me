"""Test the TFA.me integration: test of config_flow.py."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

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
from homeassistant.config_entries import SOURCE_USER, SOURCE_ZEROCONF
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo

from .conftest import STATION_DATA_JSON


async def test_show_form(hass: HomeAssistant) -> None:
    """Test that the flow starts with the user form."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"


@pytest.mark.parametrize(
    ("exception", "expected_error"),
    [
        (
            TFAmeTimeoutError("timeout"),
            "timeout_connect",
        ),
        (
            TFAmeConnectionError("connection error"),
            "cannot_connect",
        ),
        (
            TFAmeHTTPError("HTTP error"),
            "invalid_response",
        ),
        (
            TFAmeJSONError("JSON error"),
            "invalid_response",
        ),
        (
            TFAmeException("unknown"),
            "unknown",
        ),
        (
            Exception("unexpected error"),
            "unknown",
        ),
    ],
    ids=[
        "timeout_connect",
        "cannot_connect",
        "http_invalid_response",
        "json_invalid_response",
        "unknown",
        "generic_exception",
    ],
)
async def test_config_flow_errors_recover(
    hass: HomeAssistant,
    mock_tfa_me_client: AsyncMock,
    exception: Exception,
    expected_error: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Test config flow error handling and recovery."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
    )

    assert result["type"] is FlowResultType.FORM

    mock_tfa_me_client.side_effect = exception

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        user_input={CONF_HOST: "192.168.0.10"},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": expected_error}

    # Verify that unexpected exceptions are logged.
    if expected_error == "unknown":
        assert "Unexpected exception while validating TFA.me host" in caplog.text

    # Allow the next request to succeed.
    mock_tfa_me_client.side_effect = None
    mock_tfa_me_client.return_value = STATION_DATA_JSON

    with patch(
        "homeassistant.components.tfa_me.async_setup_entry",
        return_value=True,
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={CONF_HOST: "192.168.1.10"},
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "TFA.me Station '05B3E4E44'"
    assert result["data"] == {CONF_HOST: "192.168.1.10"}


async def test_config_flow_duplicate_entry_aborts(
    hass: HomeAssistant,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
) -> None:
    """Test config flow aborts if station is already configured."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
    )

    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        user_input={CONF_HOST: "192.168.1.10"},
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_config_flow_invalid_ip_host(
    hass: HomeAssistant,
    mock_tfa_me_client: AsyncMock,
) -> None:
    """Test config flow recovers from an invalid host."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
    )

    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        user_input={CONF_HOST: "NotIP"},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_HOST: "invalid_ip_host"}

    # Retry with a valid IP address.
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        user_input={CONF_HOST: "192.168.1.10"},
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {CONF_HOST: "192.168.1.10"}


async def test_existing_entry_does_not_update_host(
    hass: HomeAssistant,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
) -> None:
    """Test that an existing entry retains its configured host."""
    identifier = str(STATION_DATA_JSON["gateway_id"]).lower()
    new_host = "192.168.1.42"

    hass.config_entries.async_update_entry(
        tfa_me_config_entry,
        unique_id=identifier,
    )

    old_host = tfa_me_config_entry.data[CONF_HOST]
    assert old_host != new_host

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
    )

    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        user_input={CONF_HOST: new_host},
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    assert tfa_me_config_entry.data[CONF_HOST] == old_host


@pytest.mark.parametrize(
    "station_id",
    ["05B-3E4-E44", " 05B-3E4-E44 "],
)
async def test_user_station_id(
    hass: HomeAssistant,
    mock_tfa_me_client: AsyncMock,
    station_id: str,
) -> None:
    """Test setup using a station ID."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
    )

    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        user_input={CONF_HOST: station_id},
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].unique_id == "05b3e4e44"
    assert result["data"] == {CONF_HOST: "tfa-me-05b-3e4-e44.local"}


@pytest.mark.parametrize(
    ("address", "expected_host"),
    [
        ("192.168.1.42", "192.168.1.42"),
        ("05B-3E4-E44", "tfa-me-05b-3e4-e44.local"),
    ],
)
async def test_zeroconf_discovery(
    hass: HomeAssistant,
    mock_tfa_me_client: AsyncMock,
    zeroconf_discovery_info: ZeroconfServiceInfo,
    address: str,
    expected_host: str,
) -> None:
    """Test setup of a station discovered via Zeroconf."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_ZEROCONF},
        data=zeroconf_discovery_info,
    )

    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    # Discovery must not connect to the station before confirmation.
    mock_tfa_me_client.assert_not_awaited()

    with patch(
        "homeassistant.components.tfa_me.async_setup_entry",
        return_value=True,
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={CONF_HOST: address},
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "TFA.me Station '05B3E4E44'"
    assert result["result"].unique_id == "05b3e4e44"
    assert result["data"] == {CONF_HOST: expected_host}

    mock_tfa_me_client.assert_awaited_once()


async def test_zeroconf_already_configured(
    hass: HomeAssistant,
    tfa_me_config_entry: MockConfigEntry,
    mock_tfa_me_client: AsyncMock,
    zeroconf_discovery_info: ZeroconfServiceInfo,
) -> None:
    """Test discovery of an already configured station."""
    hass.config_entries.async_update_entry(
        tfa_me_config_entry,
        unique_id="05b3e4e44",
    )

    old_host = tfa_me_config_entry.data[CONF_HOST]
    assert old_host != zeroconf_discovery_info.host

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_ZEROCONF},
        data=zeroconf_discovery_info,
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    assert tfa_me_config_entry.data[CONF_HOST] == old_host

    mock_tfa_me_client.assert_not_awaited()


@pytest.mark.parametrize(
    "station_id",
    [None, "", "123", "INVALIDID"],
)
async def test_zeroconf_invalid_station_id(
    hass: HomeAssistant,
    mock_tfa_me_client: AsyncMock,
    zeroconf_discovery_info: ZeroconfServiceInfo,
    station_id: str | None,
) -> None:
    """Test discovery with a missing or invalid station ID."""
    if station_id is None:
        zeroconf_discovery_info.properties.pop("id")
    else:
        zeroconf_discovery_info.properties["id"] = station_id

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_ZEROCONF},
        data=zeroconf_discovery_info,
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "invalid_discovery_info"

    mock_tfa_me_client.assert_not_awaited()

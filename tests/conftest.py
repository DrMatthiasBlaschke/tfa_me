"""Test the TFA.me integration: conftest.py."""

from collections.abc import Generator
from ipaddress import ip_address
from unittest.mock import AsyncMock, patch

import pytest
from pytest_homeassistant.common import MockConfigEntry, load_json_object_fixture

from homeassistant.components.tfa_me.const import DOMAIN
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo


@pytest.fixture
def tfa_me_config_entry(hass: HomeAssistant) -> MockConfigEntry:
    """Return a default TFA.me config entry."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_HOST: "192.168.1.10"},
        unique_id="05b3e4e44",
        title="TFA.me Station '05B3E4E44'",
    )
    entry.add_to_hass(hass)
    return entry


@pytest.fixture
def mock_tfa_me_client() -> Generator[AsyncMock]:
    """Mock the TFA.me client network request."""
    with patch(
        "homeassistant.components.tfa_me.coordinator.TFAmeClient.async_get_sensors",
        new_callable=AsyncMock,
    ) as mock_get_sensors:
        mock_get_sensors.return_value = STATION_DATA_JSON
        yield mock_get_sensors


# Original JSON data from a TFA.me station for snapshot testing
STATION_DATA_JSON = load_json_object_fixture("station_data.json", DOMAIN)


@pytest.fixture
def zeroconf_discovery_info() -> ZeroconfServiceInfo:
    """Return Zeroconf discovery information for a TFA.me station."""
    return ZeroconfServiceInfo(
        ip_address=ip_address("192.168.1.42"),
        ip_addresses=[ip_address("192.168.1.42")],
        hostname="tfa-me-05b-3e4-e44.local.",
        name="tfa-me-05b-3e4-e44._tfa_me._tcp.local.",
        port=80,
        type="_tfa_me._tcp.local.",
        properties={
            "api": "local",
            "fw": "6.1158",
            "manufacturer": "TFA/Dostmann",
            "model": "TFA.me station type 05",
            "id": "05B3E4E44",
        },
    )

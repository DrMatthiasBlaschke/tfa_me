"""TFA.me station integration: __init__.py."""

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN
from .coordinator import TFAmeConfigEntry, TFAmeUpdateCoordinator

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: TFAmeConfigEntry) -> None:
    """Set up a TFA.me station."""

    entry.runtime_data = coordinator = TFAmeUpdateCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()

    gateway_id = coordinator.data.gateway_id
    serial = (
        f"{gateway_id[:3].upper()}-{gateway_id[3:6].upper()}-{gateway_id[6:].upper()}"
    )

    # Register the station independently of its own measurements.
    device_registry = dr.async_get(hass)
    device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, f"{gateway_id}_{gateway_id}")},
        name=f"TFA.me {serial} ({gateway_id.upper()})",
        manufacturer="TFA/Dostmann",
        model=coordinator.get_device_description(gateway_id),
        serial_number=serial,
        sw_version=coordinator.data.gateway_sw,
        configuration_url=f"http://{coordinator.host}/ha_menu",
    )
    coordinator.gateway_device_id = device.id

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)


async def async_unload_entry(hass: HomeAssistant, entry: TFAmeConfigEntry) -> None:
    """Unload a config entry."""

    await hass.config_entries.async_unload_platforms_or_raise(entry, PLATFORMS)

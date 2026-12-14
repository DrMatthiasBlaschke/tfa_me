"""Common entities for the TFA.me station integration."""

from typing import Any, override

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CLOCK_SKEW_ALLOWANCE, DOMAIN
from .coordinator import TFAmeUpdateCoordinator


def extract_sensor_id(unique_id: str) -> str:
    """Parse TFA.me library unique ID to get sensor ID."""
    _, sensor_id, _ = unique_id.split("_", 2)
    return sensor_id


class TFAmeEntity(CoordinatorEntity[TFAmeUpdateCoordinator]):
    """Common TFA.me entity."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: TFAmeUpdateCoordinator,
        sensor_id: str,
        unique_id: str,
    ) -> None:
        """Initialize TFA.me entity."""

        super().__init__(coordinator)

        self._attr_unique_id = unique_id
        self.uid: str = unique_id
        self.gateway_id = self.coordinator.data.gateway_id
        self.sensor_id = sensor_id

        ids_str = f"{sensor_id}_{self.gateway_id}"

        if sensor_id == self.gateway_id:
            # Station measurements belong to the registered station device.
            self._attr_device_info = DeviceInfo(
                identifiers={(DOMAIN, ids_str)},
            )
        else:
            # External radio sensors are connected via the station.
            self._attr_device_info = DeviceInfo(
                identifiers={(DOMAIN, ids_str)},
                name=self.format_string_tfa_id(self.sensor_id, self.gateway_id),
                manufacturer="TFA/Dostmann",
                model=self.coordinator.get_device_description(sensor_id),
                serial_number=self.format_string_tfa_id_only(sensor_id),
                via_device_id=coordinator.gateway_device_id,
            )

    def format_string_tfa_id(self, serial: str, gateway_id: str) -> str:
        """Format a TFA.me serial number including the gateway ID."""
        return (
            f"TFA.me {serial[:3].upper()}-{serial[3:6].upper()}-"
            f"{serial[6:].upper()} ({gateway_id.upper()})"
        )

    def format_string_tfa_id_only(self, serial: str) -> str:
        """Format a TFA.me serial number."""
        return f"{serial[:3].upper()}-{serial[3:6].upper()}-{serial[6:].upper()}"

    @property
    @override
    def available(self) -> bool:
        """Return whether the entity is available."""
        if not super().available:
            return False

        if (data := self.coordinator.data.entities.get(self.uid)) is None:
            return False

        return self._is_measurement_fresh(data)

    def _is_measurement_fresh(self, data: dict[str, Any]) -> bool:
        """Return whether the measurement is still fresh."""
        last_update_ts = int(data["ts"])
        station_now_ts = self.coordinator.data.ts_now
        timeout = self.coordinator.get_device_timeout(self.sensor_id)
        age = station_now_ts - last_update_ts

        return -CLOCK_SKEW_ALLOWANCE <= age <= timeout

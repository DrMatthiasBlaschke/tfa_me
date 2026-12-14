"""Binary sensors for the TFA.me station integration."""

from typing import override

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import TFAmeConfigEntry, TFAmeUpdateCoordinator
from .entity import TFAmeEntity, extract_sensor_id

PARALLEL_UPDATES = 0

TFA_ME_BINARY_SENSOR_DESCRIPTIONS = {
    "water_contact": BinarySensorEntityDescription(
        key="water_contact",
        translation_key="water_contact",
        device_class=BinarySensorDeviceClass.MOISTURE,
    ),
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: TFAmeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up TFA.me binary sensors."""
    coordinator = entry.runtime_data

    @callback
    def async_add_new_entities() -> None:
        """Add new binary sensor entities from coordinator data."""
        if coordinator.data is None:
            return

        new_entities: list[TFAmeBinarySensorEntity] = []

        for unique_id in coordinator.data.entities:
            if unique_id in coordinator.sensor_entity_list:
                continue

            try:
                sensor_id = extract_sensor_id(unique_id)
                measure_name = unique_id.split("_", 2)[2]
            except ValueError, IndexError:
                continue

            description = TFA_ME_BINARY_SENSOR_DESCRIPTIONS.get(measure_name)
            if description is None:
                continue

            new_entities.append(
                TFAmeBinarySensorEntity(
                    coordinator,
                    sensor_id,
                    unique_id,
                    description,
                )
            )
            coordinator.sensor_entity_list.append(unique_id)

        if new_entities:
            async_add_entities(new_entities)

    async_add_new_entities()

    entry.async_on_unload(coordinator.async_add_listener(async_add_new_entities))


class TFAmeBinarySensorEntity(TFAmeEntity, BinarySensorEntity):
    """TFA.me binary sensor entity."""

    entity_description: BinarySensorEntityDescription

    def __init__(
        self,
        coordinator: TFAmeUpdateCoordinator,
        sensor_id: str,
        unique_id: str,
        description: BinarySensorEntityDescription,
    ) -> None:
        """Initialize binary sensor entity."""
        super().__init__(coordinator, sensor_id, unique_id)
        self.entity_description = description

    @property
    @override
    def is_on(self) -> bool | None:
        """Return whether water contact is detected."""
        if (data := self.coordinator.data.entities.get(self.uid)) is None:
            return None
        if not self._is_measurement_fresh(data):
            return None
        return {"0": False, "1": True}.get(str(data.get("value")))

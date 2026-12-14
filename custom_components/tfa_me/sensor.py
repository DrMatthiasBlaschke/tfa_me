"""TFA.me station integration: sensor.py."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, override

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    DEGREE,
    PERCENTAGE,
    EntityCategory,
    UnitOfPrecipitationDepth,
    UnitOfPressure,
    UnitOfRatio,
    UnitOfSpeed,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import TFAmeConfigEntry, TFAmeUpdateCoordinator
from .entity import TFAmeEntity, extract_sensor_id
from .helper import TFAmeBatteryState, TFAmeWindDirection, battery_state, wind_direction

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class TFAmeSensorEntityDescription(SensorEntityDescription):
    """Entity description for TFA.me sensor entity."""

    value_fn: (
        Callable[
            [TFAmeSensorEntity, dict[str, Any]],
            float | int | str | None,
        ]
        | None
    ) = None


TFA_ME_ENTITY_DESCRIPTIONS: dict[str, TFAmeSensorEntityDescription] = {
    # Temperature, icon depends on the measured value.
    "temperature": TFAmeSensorEntityDescription(
        key="temperature",
        translation_key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        value_fn=lambda entity, data: float(data["value"]),
    ),
    # Temperature probe, icon depends on the measured value.
    "temperature_probe": TFAmeSensorEntityDescription(
        key="temperature_probe",
        translation_key="temperature_probe",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        value_fn=lambda entity, data: float(data["value"]),
    ),
    # Relative humidity, icon depends on the measured value.
    "humidity": TFAmeSensorEntityDescription(
        key="humidity",
        translation_key="humidity",
        device_class=SensorDeviceClass.HUMIDITY,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
        suggested_display_precision=0,
        value_fn=lambda entity, data: float(data["value"]),
    ),
    # CO2 (Air quality)
    "co2": TFAmeSensorEntityDescription(
        key="co2",
        device_class=SensorDeviceClass.CO2,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfRatio.PARTS_PER_MILLION,
        suggested_display_precision=0,
        value_fn=lambda entity, data: float(data["value"]),
    ),
    # Barometric pressure
    "barometric_pressure": TFAmeSensorEntityDescription(
        key="barometric_pressure",
        translation_key="barometric_pressure",
        device_class=SensorDeviceClass.ATMOSPHERIC_PRESSURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfPressure.HPA,
        suggested_display_precision=1,
        value_fn=lambda entity, data: float(data["value"]),
    ),
    # RSSI, 868 MHz signal strength, (not dB/dBm, value range: 0..255)
    # Icon depends on the measured value.
    "rssi": TFAmeSensorEntityDescription(
        key="rssi",
        translation_key="rssi",
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=lambda entity, data: int(data["value"]),
    ),
    # Low battery warning states: 0...3
    # Icon depends on the measured value.
    "lowbatt": TFAmeSensorEntityDescription(
        key="lowbatt",
        translation_key="lowbatt",
        device_class=SensorDeviceClass.ENUM,
        options=list(TFAmeBatteryState),
        value_fn=lambda entity, data: battery_state(data["value"]),
    ),
    # Wind direction (Index 0..15 -> to string N, NNE, ...), icon depends on the measured value.
    "wind_direction": TFAmeSensorEntityDescription(
        key="wind_direction",
        translation_key="wind_direction",
        device_class=SensorDeviceClass.ENUM,
        options=list(TFAmeWindDirection),
        value_fn=lambda entity, data: wind_direction(data["value"]),
    ),
    # Wind direction in degrees, provided by the station, icon depends on the measured value.
    "wind_direction_deg": TFAmeSensorEntityDescription(
        key="wind_direction_deg",
        translation_key="wind_direction_deg",
        device_class=SensorDeviceClass.WIND_DIRECTION,
        state_class=SensorStateClass.MEASUREMENT_ANGLE,
        native_unit_of_measurement=DEGREE,
        suggested_display_precision=1,
        value_fn=lambda entity, data: float(data["value"]),
    ),
    # Wind speed & gust
    "wind_speed": TFAmeSensorEntityDescription(
        key="wind_speed",
        device_class=SensorDeviceClass.WIND_SPEED,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfSpeed.METERS_PER_SECOND,
        suggested_display_precision=1,
        value_fn=lambda entity, data: float(data["value"]),
    ),
    "wind_gust": TFAmeSensorEntityDescription(
        key="wind_gust",
        translation_key="wind_gust",
        device_class=SensorDeviceClass.WIND_SPEED,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfSpeed.METERS_PER_SECOND,
        suggested_display_precision=1,
        value_fn=lambda entity, data: float(data["value"]),
    ),
    # Absolute rain gauge (since installation)
    "rain": TFAmeSensorEntityDescription(
        key="rain",
        device_class=SensorDeviceClass.PRECIPITATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS,
        suggested_display_precision=1,
        value_fn=lambda entity, data: float(data["value"]),
    ),
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: TFAmeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up TFA.me as Sensor."""
    coordinator = entry.runtime_data

    @callback
    def async_add_new_entities() -> None:
        """Add new sensor entities from coordinator data."""
        if coordinator.data is None:
            return

        new_entities: list[TFAmeSensorEntity] = []

        for unique_id in coordinator.data.entities:
            if unique_id in coordinator.sensor_entity_list:
                continue

            try:
                sensor_id = extract_sensor_id(unique_id)
                measure_name = unique_id.split("_", 2)[2]
            except ValueError, IndexError:
                continue

            description = TFA_ME_ENTITY_DESCRIPTIONS.get(measure_name)
            if description is None:
                continue

            new_entities.append(
                TFAmeSensorEntity(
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


class TFAmeSensorEntity(TFAmeEntity, SensorEntity):
    """TFA.me sensor entity, represents in HA a single measurement value of a sensor."""

    # Narrow the type of entity_description for this entity class
    entity_description: TFAmeSensorEntityDescription

    def __init__(
        self,
        coordinator: TFAmeUpdateCoordinator,
        sensor_id: str,
        unique_id: str,
        description: TFAmeSensorEntityDescription,
    ) -> None:
        """Initialize sensor entity."""

        super().__init__(coordinator, sensor_id, unique_id)
        self.entity_description = description

    @property
    @override
    def native_value(self) -> float | int | str | None:
        """Return the measurement value."""
        if (data := self.coordinator.data.entities.get(self.uid)) is None:
            return None

        if not self._is_measurement_fresh(data):
            return None

        desc = self.entity_description

        if desc.value_fn is not None:
            return desc.value_fn(self, data)

        return data.get("value")

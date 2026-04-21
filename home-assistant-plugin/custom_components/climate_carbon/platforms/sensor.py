from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfMass
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.entity import EntityCategory
from homeassistant.util.dt import utc_now

from .const import DOMAIN
from .coordinator import ClimateCarbonCoordinator

_LOGGER = logging.getLogger(__name__)

SENSOR_DESCRIPTIONS = (
    SensorEntityDescription(
        key="device_count",
        name="Device Count",
        icon="mdi:devices",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorEntityDescription(
        key="total_embodied_carbon",
        name="Total Embodied Carbon",
        icon="mdi:leaf",
        native_unit_of_measurement="kg CO2 eq",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorEntityDescription(
        key="devices_with_emissions",
        name="Devices with Emissions",
        icon="mdi:check-circle",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorEntityDescription(
        key="devices_missing_emissions",
        name="Devices Missing Emissions",
        icon="mdi:alert-circle",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Climate Carbon sensors from a config entry."""
    coordinator: ClimateCarbonCoordinator = hass.data[DOMAIN][entry.entry_id][
        "coordinator"
    ]

    entities = [
        ClimateCarbonSensor(coordinator, entry, description)
        for description in SENSOR_DESCRIPTIONS
    ]

    async_add_entities(entities)


class ClimateCarbonSensor(SensorEntity):
    """Representation of a Climate Carbon sensor."""

    entity_description: SensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: ClimateCarbonCoordinator,
        entry: ConfigEntry,
        description: SensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""
        self.coordinator = coordinator
        self.entry = entry
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Climate Carbon",
            "manufacturer": "Climate Carbon",
            "model": "Device Manager",
        }

    @property
    def native_value(self) -> Any:
        """Return the state value."""
        if self.entity_description.key == "device_count":
            return self._get_device_count()
        elif self.entity_description.key == "total_embodied_carbon":
            return self._get_total_embodied_carbon()
        elif self.entity_description.key == "devices_with_emissions":
            return self._get_devices_with_emissions()
        elif self.entity_description.key == "devices_missing_emissions":
            return self._get_devices_missing_emissions()
        return None

    def _get_device_count(self) -> int:
        """Get total number of devices."""
        try:
            devices = self.coordinator.data.get("devices", {})
            return len(devices)
        except (AttributeError, TypeError):
            return 0

    def _get_total_embodied_carbon(self) -> float:
        """Get total embodied carbon across all devices."""
        try:
            devices = self.coordinator.data.get("devices", {})
            total = 0.0
            for device in devices.values():
                embodied_carbon = device.get("embodied_carbon")
                if embodied_carbon is not None:
                    total += float(embodied_carbon)
            return round(total, 2)
        except (AttributeError, TypeError, ValueError):
            return 0.0

    def _get_devices_with_emissions(self) -> int:
        """Get count of devices with embodied carbon data."""
        try:
            devices = self.coordinator.data.get("devices", {})
            count = 0
            for device in devices.values():
                if device.get("embodied_carbon") is not None:
                    count += 1
            return count
        except (AttributeError, TypeError):
            return 0

    def _get_devices_missing_emissions(self) -> int:
        """Get count of devices missing embodied carbon data."""
        try:
            devices = self.coordinator.data.get("devices", {})
            count = 0
            for device in devices.values():
                if device.get("embodied_carbon") is None:
                    count += 1
            return count
        except (AttributeError, TypeError):
            return 0

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        """When entity is added to hass."""
        self.async_on_remove(
            self.coordinator.async_add_listener(self._handle_coordinator_update)
        )

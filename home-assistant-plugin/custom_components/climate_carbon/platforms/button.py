from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.entity import EntityCategory
from homeassistant.exceptions import ServiceError

from .const import DOMAIN
from .coordinator import ClimateCarbonCoordinator

_LOGGER = logging.getLogger(__name__)

BUTTON_DESCRIPTIONS = (
    ButtonEntityDescription(
        key="import_devices_csv",
        name="Import Devices CSV",
        icon="mdi:upload",
        entity_category=EntityCategory.CONFIG,
    ),
    ButtonEntityDescription(
        key="fetch_embodied_emissions",
        name="Fetch Embodied Emissions",
        icon="mdi:refresh",
        entity_category=EntityCategory.CONFIG,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Climate Carbon buttons from a config entry."""
    coordinator: ClimateCarbonCoordinator = hass.data[DOMAIN][entry.entry_id][
        "coordinator"
    ]

    entities = [
        ClimateCarbonButton(coordinator, entry, description)
        for description in BUTTON_DESCRIPTIONS
    ]

    async_add_entities(entities)


class ClimateCarbonButton(ButtonEntity):
    """Representation of a Climate Carbon button."""

    entity_description: ButtonEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: ClimateCarbonCoordinator,
        entry: ConfigEntry,
        description: ButtonEntityDescription,
    ) -> None:
        """Initialize the button."""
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

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        """When entity is added to hass."""
        self.async_on_remove(
            self.coordinator.async_add_listener(self._handle_coordinator_update)
        )

    async def async_press(self) -> None:
        """Handle the button press."""
        try:
            if self.entity_description.key == "import_devices_csv":
                await self._handle_import_devices()
            elif self.entity_description.key == "fetch_embodied_emissions":
                await self._handle_fetch_emissions()
        except ServiceError as err:
            _LOGGER.error("Error pressing button: %s", err)
            raise

    async def _handle_import_devices(self) -> None:
        """Handle import devices button press."""
        _LOGGER.info("Import devices button pressed")
        await self.hass.services.async_call(
            DOMAIN,
            "import_devices_csv",
            {"csv_file": "/config/devices.csv"},
        )

    async def _handle_fetch_emissions(self) -> None:
        """Handle fetch emissions button press."""
        _LOGGER.info("Fetch embodied emissions button pressed")
        await self.hass.services.async_call(
            DOMAIN,
            "fetch_embodied_emissions",
            {},
        )

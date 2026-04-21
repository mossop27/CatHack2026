"""Home Assistant services for Climate Carbon integration."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceError

from .const import (
    DOMAIN,
    EVENT_IMPORT_COMPLETE,
    EVENT_DEVICE_UPDATED,
    EVENT_EMISSIONS_FETCHED,
    SERVICE_IMPORT_CSV,
    SERVICE_UPDATE_DEVICE,
    SERVICE_FETCH_EMISSIONS,
)
from .coordinator import ClimateCarbonCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_services(hass: HomeAssistant) -> None:
    """Set up services for Climate Carbon."""

    async def handle_import_csv(call: ServiceCall) -> None:
        """Handle import devices from CSV service call."""
        try:
            csv_path = call.data.get("csv_file")
            if not csv_path:
                raise ServiceError("csv_file parameter is required")

            coordinator: ClimateCarbonCoordinator = hass.data[DOMAIN].get("coordinator")
            if not coordinator:
                raise ServiceError("Climate Carbon coordinator not initialized")

            result = await coordinator.import_devices_from_csv(csv_path)
            
            _LOGGER.info(
                f"Imported {len(result['imported'])} devices, "
                f"{len(result['errors'])} errors"
            )
            
            # Fire event with results
            hass.bus.async_fire(
                EVENT_IMPORT_COMPLETE,
                {
                    "imported": result["imported"],
                    "errors": result["errors"],
                    "warnings": result["warnings"],
                    "total": result["total"],
                },
            )

        except ServiceError as e:
            _LOGGER.error(f"Service error in import_devices_csv: {e}")
            raise
        except Exception as e:
            _LOGGER.error(f"Unexpected error in import_devices_csv: {e}")
            raise ServiceError(f"Failed to import devices: {e}")

    async def handle_update_device(call: ServiceCall) -> None:
        """Handle update device service call."""
        try:
            device_id = call.data.get("device_id")
            if not device_id:
                raise ServiceError("device_id parameter is required")

            coordinator: ClimateCarbonCoordinator = hass.data[DOMAIN].get("coordinator")
            if not coordinator:
                raise ServiceError("Climate Carbon coordinator not initialized")

            # Extract update parameters
            updates = {}
            if "device_weight" in call.data:
                updates["device_weight"] = float(call.data["device_weight"])
            if "proxy_term" in call.data:
                updates["proxy_term"] = str(call.data["proxy_term"])
            if "standby_power" in call.data:
                updates["standby_power"] = float(call.data["standby_power"])
            if "active_power" in call.data:
                updates["active_power"] = float(call.data["active_power"])

            success = await coordinator.update_device(device_id, **updates)
            
            if not success:
                raise ServiceError(f"Device {device_id} not found")

            _LOGGER.info(f"Updated device {device_id}: {updates}")
            
            # Fire event
            hass.bus.async_fire(
                EVENT_DEVICE_UPDATED,
                {
                    "device_id": device_id,
                    "updates": updates,
                },
            )

        except ServiceError as e:
            _LOGGER.error(f"Service error in update_device: {e}")
            raise
        except Exception as e:
            _LOGGER.error(f"Unexpected error in update_device: {e}")
            raise ServiceError(f"Failed to update device: {e}")

    async def handle_fetch_emissions(call: ServiceCall) -> None:
        """Handle fetch embodied emissions service call."""
        try:
            coordinator: ClimateCarbonCoordinator = hass.data[DOMAIN].get("coordinator")
            if not coordinator:
                raise ServiceError("Climate Carbon coordinator not initialized")

            result = await coordinator.fetch_embodied_emissions()
            
            _LOGGER.info(
                f"Fetched emissions for {len(result['successful'])} devices, "
                f"{len(result['failed'])} failures"
            )
            
            # Fire event with results
            hass.bus.async_fire(
                EVENT_EMISSIONS_FETCHED,
                {
                    "successful": result["successful"],
                    "failed": result["failed"],
                    "errors": result["errors"],
                    "total": result["total"],
                },
            )

        except ServiceError as e:
            _LOGGER.error(f"Service error in fetch_embodied_emissions: {e}")
            raise
        except Exception as e:
            _LOGGER.error(f"Unexpected error in fetch_embodied_emissions: {e}")
            raise ServiceError(f"Failed to fetch emissions: {e}")

    # Register services
    hass.services.async_register(
        DOMAIN,
        SERVICE_IMPORT_CSV,
        handle_import_csv,
        description="Import devices from a CSV file",
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_UPDATE_DEVICE,
        handle_update_device,
        description="Update device properties",
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_FETCH_EMISSIONS,
        handle_fetch_emissions,
        description="Fetch embodied emissions for all devices from Ecoinvent",
    )

    _LOGGER.debug("Climate Carbon services registered")


async def async_unload_services(hass: HomeAssistant) -> None:
    """Unload services."""
    hass.services.async_remove(DOMAIN, SERVICE_IMPORT_CSV)
    hass.services.async_remove(DOMAIN, SERVICE_UPDATE_DEVICE)
    hass.services.async_remove(DOMAIN, SERVICE_FETCH_EMISSIONS)
    _LOGGER.debug("Climate Carbon services unloaded")

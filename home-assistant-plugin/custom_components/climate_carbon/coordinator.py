"""Data coordinator for managing device inventory and emissions calculations."""

from __future__ import annotations

import asyncio
import logging
from typing import Optional
from datetime import datetime, timedelta
from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.const import CONF_DOMAIN

_LOGGER = logging.getLogger(__name__)

# We'll use Home Assistant storage to persist device data
STORAGE_VERSION = 1
STORAGE_KEY = "climate_carbon_devices"


class ClimateCarbonCoordinator(DataUpdateCoordinator):
    """Coordinator for Climate Carbon device and emissions data."""

    def __init__(self, hass: HomeAssistant, entry_id: str):
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name="Climate Carbon",
            update_interval=timedelta(hours=24),  # Update emissions data daily
        )
        self.entry_id = entry_id
        self.devices: dict = {}
        self._ecoinvent_client = None
        
        # Bind to storage
        self.store = hass.helpers.storage.Store(
            hass, STORAGE_VERSION, f"{STORAGE_KEY}_{entry_id}"
        )

    async def async_config_entry_first_refresh(self) -> None:
        """Perform first refresh and load persisted device data."""
        await self._load_devices()
        await super().async_config_entry_first_refresh()

    async def _load_devices(self) -> None:
        """Load devices from storage."""
        try:
            data = await self.store.async_load()
            if data:
                self.devices = data.get("devices", {})
                _LOGGER.debug(f"Loaded {len(self.devices)} devices from storage")
        except Exception as e:
            _LOGGER.error(f"Error loading devices from storage: {e}")

    async def _save_devices(self) -> None:
        """Save devices to storage."""
        try:
            await self.store.async_save({"devices": self.devices})
        except Exception as e:
            _LOGGER.error(f"Error saving devices to storage: {e}")

    async def _async_update_data(self) -> dict:
        """Update emissions data for all devices."""
        try:
            # This will be called periodically to refresh emissions data
            # For now, just return current device state
            return self.devices
        except Exception as err:
            raise UpdateFailed(f"Error updating emissions data: {err}")

    async def import_devices_from_csv(self, csv_path: str) -> dict:
        """
        Import devices from a CSV file.
        
        Args:
            csv_path: Path to CSV file with device data
            
        Returns:
            Dictionary with import results: {imported: [], errors: [], warnings: []}
        """
        try:
            # This will call the data-processing module to load CSV
            # For now, return stub implementation
            return {
                "imported": [],
                "errors": [],
                "warnings": [],
                "total": 0,
            }
        except Exception as e:
            _LOGGER.error(f"Error importing CSV: {e}")
            return {
                "imported": [],
                "errors": [str(e)],
                "warnings": [],
                "total": 0,
            }

    async def update_device(self, device_id: str, **updates) -> bool:
        """
        Update device properties (e.g., weight, proxy_term).
        
        Args:
            device_id: Unique device identifier
            **updates: Fields to update (device_weight, proxy_term, etc.)
            
        Returns:
            True if successful
        """
        try:
            if device_id not in self.devices:
                _LOGGER.error(f"Device {device_id} not found")
                return False
            
            # Update device fields
            for key, value in updates.items():
                if key in ["device_weight", "proxy_term", "standby_power", "active_power"]:
                    self.devices[device_id][key] = value
            
            # Save changes
            await self._save_devices()
            self.async_set_updated_data(self.devices)
            return True
        except Exception as e:
            _LOGGER.error(f"Error updating device {device_id}: {e}")
            return False

    async def fetch_embodied_emissions(self) -> dict:
        """
        Fetch embodied emissions for all devices from Ecoinvent API.
        
        Returns:
            Dictionary with results: {
                successful: [device_ids],
                failed: [device_ids],
                errors: {device_id: error_message}
            }
        """
        try:
            # Initialize Ecoinvent client if needed
            if not self._ecoinvent_client:
                self._ecoinvent_client = await self._init_ecoinvent_client()
            
            results = {
                "successful": [],
                "failed": [],
                "errors": {},
                "total": len(self.devices),
            }
            
            # Fetch emissions for each device
            for device_id, device_data in self.devices.items():
                try:
                    co2e_per_kg = await self._ecoinvent_client.get_co2e_per_kg(
                        device_data.get("proxy_term")
                    )
                    
                    if co2e_per_kg is not None:
                        # Calculate embodied carbon
                        weight = device_data.get("device_weight", 0)
                        embodied_carbon = weight * co2e_per_kg
                        
                        # Update device
                        device_data["co2e_per_kg"] = co2e_per_kg
                        device_data["embodied_carbon"] = embodied_carbon
                        device_data["last_updated"] = datetime.now().isoformat()
                        
                        results["successful"].append(device_id)
                    else:
                        results["failed"].append(device_id)
                        results["errors"][device_id] = "No data found for proxy term"
                        
                except Exception as e:
                    results["failed"].append(device_id)
                    results["errors"][device_id] = str(e)
                    _LOGGER.error(f"Error fetching emissions for {device_id}: {e}")
            
            # Save updated devices
            await self._save_devices()
            self.async_set_updated_data(self.devices)
            
            return results
            
        except Exception as e:
            _LOGGER.error(f"Error in fetch_embodied_emissions: {e}")
            return {
                "successful": [],
                "failed": list(self.devices.keys()),
                "errors": {device_id: str(e) for device_id in self.devices},
                "total": len(self.devices),
            }

    async def _init_ecoinvent_client(self):
        """Initialize Ecoinvent API client with stored credentials."""
        # This will be implemented to use credentials stored in Home Assistant
        pass

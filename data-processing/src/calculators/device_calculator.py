"""Device carbon calculator."""

from __future__ import annotations

import logging
from typing import List, Optional

from src.models import Device
from src.calculators.ecoinvent_client import EcoinventAPIClient, EcoinventAPIError

_LOGGER = logging.getLogger(__name__)


class DeviceCalculator:
    """Calculate embodied carbon for devices using Ecoinvent API."""

    def __init__(self, api_client: EcoinventAPIClient):
        """
        Initialize calculator with API client.
        
        Args:
            api_client: Ecoinvent API client instance
        """
        self.api_client = api_client

    async def calculate_device_embodied_carbon(self, device: Device) -> bool:
        """
        Calculate embodied carbon for a single device.
        
        Queries Ecoinvent API using proxy_term and weight to get CO2e per kg,
        then calculates total embodied carbon.
        
        Args:
            device: Device to calculate embodied carbon for
            
        Returns:
            True if calculation successful, False if error occurred
        """
        # Validate device is ready for calculation
        if not device.is_ready_for_calculation():
            error_msg = "Device missing required fields: weight or proxy_term"
            device.mark_api_error(error_msg)
            return False

        try:
            _LOGGER.info(f"Calculating embodied carbon for: {device.name}")
            
            # Query Ecoinvent API
            co2e_per_kg = await self.api_client.get_co2e_per_kg(device.proxy_term)
            
            if co2e_per_kg is None:
                error_msg = f"No CO2e data found for proxy term: {device.proxy_term}"
                device.mark_api_error(error_msg)
                return False
            
            # Calculate and set embodied carbon
            device.set_embodied_carbon(co2e_per_kg)
            _LOGGER.info(
                f"Calculated embodied carbon for {device.name}: "
                f"{device.embodied_carbon:.2f} kg CO2e "
                f"({device.device_weight} kg × {co2e_per_kg:.4f} kg CO2e/kg)"
            )
            return True
            
        except EcoinventAPIError as e:
            error_msg = f"Ecoinvent API error: {str(e)}"
            device.mark_api_error(error_msg)
            return False
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            device.mark_api_error(error_msg)
            _LOGGER.exception(f"Error calculating embodied carbon for {device.name}")
            return False

    async def calculate_devices_embodied_carbon(self, devices: List[Device]) -> dict:
        """
        Calculate embodied carbon for multiple devices.
        
        Processes all devices, logging errors for failed calculations
        and skipping to the next device.
        
        Args:
            devices: List of devices to process
            
        Returns:
            Dictionary with calculation statistics
        """
        stats = {
            "total_devices": len(devices),
            "successful": 0,
            "failed": 0,
            "total_embodied_carbon": 0.0,
            "devices_with_errors": [],
        }

        for device in devices:
            success = await self.calculate_device_embodied_carbon(device)
            
            if success:
                stats["successful"] += 1
                if device.embodied_carbon is not None:
                    stats["total_embodied_carbon"] += device.embodied_carbon
            else:
                stats["failed"] += 1
                stats["devices_with_errors"].append({
                    "name": device.name,
                    "error": device.api_error,
                })

        return stats

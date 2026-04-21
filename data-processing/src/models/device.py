"""Device data model and validation."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional
import logging

_LOGGER = logging.getLogger(__name__)


@dataclass
class Device:
    """
    Represents a smart home device with environmental impact data.
    
    Attributes:
        name: Device name (e.g., "Living Room Smart Hub")
        device_manufacturer: Manufacturer name (e.g., "Philips")
        device_mode: Device mode/model (e.g., "Hue Bridge")
        device_weight: Weight in kilograms
        proxy_term: Ecoinvent activity type (e.g., "market for communication router")
        device_purchase_date: Date the device was purchased
        standby_power: Power consumption in watts when idle
        active_power: Power consumption in watts when actively used
        embodied_carbon: Calculated embodied carbon in kg CO2e (optional, calculated)
    """

    name: str
    device_manufacturer: str
    device_mode: str
    device_weight: float
    proxy_term: str
    device_purchase_date: date
    standby_power: float
    active_power: float
    embodied_carbon: Optional[float] = None
    
    # Internal tracking
    co2e_per_kg: Optional[float] = field(default=None, repr=False)
    api_error: Optional[str] = field(default=None, repr=False)

    def __post_init__(self):
        """Validate device data after initialization."""
        self.validate()

    def validate(self) -> None:
        """
        Validate device data for required constraints.
        
        Raises:
            ValueError: If validation fails
        """
        # Validate weight
        if self.device_weight <= 0:
            raise ValueError(f"Device weight must be positive, got {self.device_weight}")
        
        # Validate power values
        if self.standby_power < 0:
            raise ValueError(f"Standby power cannot be negative, got {self.standby_power}")
        
        if self.active_power < 0:
            raise ValueError(f"Active power cannot be negative, got {self.active_power}")
        
        # Validate required fields are non-empty
        if not self.name or not self.name.strip():
            raise ValueError("Device name cannot be empty")
        
        if not self.proxy_term or not self.proxy_term.strip():
            raise ValueError("Proxy term cannot be empty")
        
        if not self.device_manufacturer or not self.device_manufacturer.strip():
            raise ValueError("Device manufacturer cannot be empty")
        
        if not self.device_mode or not self.device_mode.strip():
            raise ValueError("Device mode cannot be empty")
        
        # Validate date
        if not isinstance(self.device_purchase_date, date):
            raise ValueError(f"Purchase date must be a date object, got {type(self.device_purchase_date)}")

    def set_embodied_carbon(self, co2e_per_kg: float) -> None:
        """
        Calculate and set embodied carbon based on weight and CO2e per kg.
        
        Args:
            co2e_per_kg: kg CO2e per kilogram from Ecoinvent
            
        Raises:
            ValueError: If co2e_per_kg is negative
        """
        if co2e_per_kg < 0:
            raise ValueError(f"CO2e per kg cannot be negative, got {co2e_per_kg}")
        
        self.co2e_per_kg = co2e_per_kg
        self.embodied_carbon = self.device_weight * co2e_per_kg

    def mark_api_error(self, error: str) -> None:
        """
        Mark device as having an API error during lookup.
        
        Args:
            error: Error message
        """
        self.api_error = error
        _LOGGER.error(f"Device {self.name}: {error}")

    def has_embodied_carbon(self) -> bool:
        """Check if embodied carbon has been calculated."""
        return self.embodied_carbon is not None

    def is_ready_for_calculation(self) -> bool:
        """Check if device has required fields for API lookup."""
        return bool(self.device_weight and self.proxy_term)

    def to_dict(self) -> dict:
        """Convert device to dictionary for CSV export in the standard column order."""
        # Column order: name, device_manufacturer, purchase_date, device_weight, standby_power,
        # active_power, device_mode, proxy_term, co2e_per_kg, embodied_carbon
        return {
            "name": self.name,
            "device_manufacturer": self.device_manufacturer,
            "device_purchase_date": self.device_purchase_date.isoformat() if self.device_purchase_date else "",
            "device_weight": self.device_weight,
            "standby_power": self.standby_power,
            "active_power": self.active_power,
            "device_mode": self.device_mode,
            "proxy_term": self.proxy_term,
            "co2e_per_kg": self.co2e_per_kg,
            "embodied_carbon": self.embodied_carbon,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Device":
        """
        Create a Device from a dictionary.
        
        Args:
            data: Dictionary with device data
            
        Returns:
            Device instance
            
        Raises:
            ValueError: If required fields are missing or invalid
        """
        # Parse date if it's a string
        purchase_date = data.get("device_purchase_date")
        if isinstance(purchase_date, str):
            purchase_date = date.fromisoformat(purchase_date)
        
        return cls(
            name=data.get("name", ""),
            device_manufacturer=data.get("device_manufacturer", ""),
            device_mode=data.get("device_mode", ""),
            device_weight=float(data.get("device_weight", 0)),
            proxy_term=data.get("proxy_term", ""),
            device_purchase_date=purchase_date,
            standby_power=float(data.get("standby_power", 0)),
            active_power=float(data.get("active_power", 0)),
            embodied_carbon=float(data.get("embodied_carbon")) if data.get("embodied_carbon") else None,
        )

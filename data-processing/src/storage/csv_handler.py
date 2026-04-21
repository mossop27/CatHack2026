"""CSV storage handler for device inventory."""

from __future__ import annotations

import csv
import logging
from datetime import date
from pathlib import Path
from typing import List

from src.models import Device

_LOGGER = logging.getLogger(__name__)

# Expected CSV columns in standard order
# This order should be used consistently for all device data exports
STANDARD_COLUMN_ORDER = [
    "name",
    "device_manufacturer",
    "device_purchase_date",
    "device_weight",
    "standby_power",
    "active_power",
    "device_mode",
    "proxy_term",
    "co2e_per_kg",
    "embodied_carbon",
]

REQUIRED_COLUMNS = {
    "name",
    "device_manufacturer",
    "device_mode",
    "device_weight",
    "proxy_term",
    "device_purchase_date",
    "standby_power",
    "active_power",
}

OPTIONAL_COLUMNS = {
    "embodied_carbon",
    "co2e_per_kg",
}

ALL_COLUMNS = STANDARD_COLUMN_ORDER


class CSVStorageError(Exception):
    """Raised when CSV operation fails."""
    pass


class CSVHandler:
    """Handle loading and saving device data in CSV format."""

    @staticmethod
    def load_devices(csv_file: Path) -> List[Device]:
        """
        Load devices from CSV file.
        
        Expected columns:
        - name: Device name
        - device_manufacturer: Manufacturer
        - device_mode: Model/mode
        - device_weight: Weight in kg (float)
        - proxy_term: Ecoinvent activity type
        - device_purchase_date: Purchase date (YYYY-MM-DD format)
        - standby_power: Standby power in watts (float)
        - active_power: Active power in watts (float)
        
        Optional columns:
        - embodied_carbon: Pre-calculated embodied carbon
        - co2e_per_kg: Pre-calculated CO2e per kg
        
        Args:
            csv_file: Path to CSV file
            
        Returns:
            List of Device objects
            
        Raises:
            CSVStorageError: If file not found or data is invalid
        """
        if not csv_file.exists():
            raise CSVStorageError(f"CSV file not found: {csv_file}")

        devices = []
        errors = []

        try:
            with open(csv_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                
                if reader.fieldnames is None:
                    raise CSVStorageError("CSV file is empty")
                
                # Validate headers
                csv_headers = set(reader.fieldnames)
                missing_headers = REQUIRED_COLUMNS - csv_headers
                if missing_headers:
                    raise CSVStorageError(
                        f"Missing required columns: {missing_headers}"
                    )
                
                # Read rows
                for row_num, row in enumerate(reader, start=2):  # Start at 2 (after header)
                    try:
                        device = CSVHandler._parse_device_row(row)
                        devices.append(device)
                        _LOGGER.debug(f"Loaded device: {device.name}")
                    except ValueError as e:
                        error_msg = f"Row {row_num}: {str(e)}"
                        errors.append(error_msg)
                        _LOGGER.error(error_msg)

        except csv.Error as e:
            raise CSVStorageError(f"CSV parsing error: {e}")
        except Exception as e:
            raise CSVStorageError(f"Error reading CSV file: {e}")

        if errors:
            _LOGGER.warning(f"Loaded {len(devices)} devices with {len(errors)} errors")
        else:
            _LOGGER.info(f"Loaded {len(devices)} devices from {csv_file.name}")

        return devices

    @staticmethod
    def _parse_device_row(row: dict) -> Device:
        """
        Parse a CSV row into a Device object.
        
        Args:
            row: Dictionary from CSV reader
            
        Returns:
            Device object
            
        Raises:
            ValueError: If row data is invalid
        """
        try:
            # Parse date
            date_str = row.get("device_purchase_date", "").strip()
            try:
                purchase_date = date.fromisoformat(date_str)
            except ValueError:
                raise ValueError(f"Invalid date format '{date_str}', use YYYY-MM-DD")
            
            # Create device
            device = Device(
                name=row.get("name", "").strip(),
                device_manufacturer=row.get("device_manufacturer", "").strip(),
                device_mode=row.get("device_mode", "").strip(),
                device_weight=float(row.get("device_weight", 0)),
                proxy_term=row.get("proxy_term", "").strip(),
                device_purchase_date=purchase_date,
                standby_power=float(row.get("standby_power", 0)),
                active_power=float(row.get("active_power", 0)),
            )
            
            # Optional: load pre-calculated embodied carbon if available
            if embodied_carbon_str := row.get("embodied_carbon", "").strip():
                try:
                    embodied_carbon = float(embodied_carbon_str)
                    device.embodied_carbon = embodied_carbon
                except ValueError:
                    _LOGGER.warning(f"Invalid embodied_carbon value: {embodied_carbon_str}")
            
            return device
            
        except ValueError as e:
            raise ValueError(str(e))
        except Exception as e:
            raise ValueError(f"Error parsing row: {e}")

    @staticmethod
    def save_devices(csv_file: Path, devices: List[Device]) -> None:
        """
        Save devices to CSV file.
        
        Args:
            csv_file: Path to CSV file (will be created/overwritten)
            devices: List of Device objects
            
        Raises:
            CSVStorageError: If writing fails
        """
        try:
            # Ensure directory exists
            csv_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(csv_file, "w", encoding="utf-8", newline="") as f:
                # Prepare data
                rows = []
                for device in devices:
                    row = device.to_dict()
                    rows.append(row)
                
                # Write CSV with standard column order
                writer = csv.DictWriter(f, fieldnames=STANDARD_COLUMN_ORDER)
                writer.writeheader()
                writer.writerows(rows)
            
            _LOGGER.info(f"Saved {len(devices)} devices to {csv_file.name}")
            
        except Exception as e:
            raise CSVStorageError(f"Error writing CSV file: {e}")

    @staticmethod
    def validate_csv(csv_file: Path) -> tuple[bool, List[str]]:
        """
        Validate a CSV file structure without loading all data.
        
        Args:
            csv_file: Path to CSV file
            
        Returns:
            Tuple of (is_valid, error_list)
        """
        errors = []
        
        try:
            with open(csv_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                
                if reader.fieldnames is None:
                    return False, ["CSV file is empty"]
                
                # Check headers
                csv_headers = set(reader.fieldnames)
                missing_headers = REQUIRED_COLUMNS - csv_headers
                if missing_headers:
                    errors.append(f"Missing required columns: {missing_headers}")
                
                # Check first few rows for data issues
                for row_num, row in enumerate(reader, start=2):
                    if row_num > 10:  # Only check first 10 rows
                        break
                    
                    try:
                        CSVHandler._parse_device_row(row)
                    except ValueError as e:
                        errors.append(f"Row {row_num}: {str(e)}")
                
        except Exception as e:
            errors.append(f"Error reading file: {e}")
        
        return len(errors) == 0, errors

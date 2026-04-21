"""Unit tests for Climate Carbon Coordinator."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.storage import Store


@pytest.fixture
def hass_mock() -> HomeAssistant:
    """Create a mock Home Assistant instance."""
    hass = MagicMock(spec=HomeAssistant)
    hass.config = MagicMock()
    hass.config.path.return_value = "/tmp/test"
    hass.data = {}
    return hass


@pytest.fixture
def config_entry_mock() -> ConfigEntry:
    """Create a mock config entry."""
    entry = MagicMock(spec=ConfigEntry)
    entry.entry_id = "test_entry_123"
    entry.data = {
        "ecoinvent_client_id": "test_id",
        "ecoinvent_client_secret": "test_secret",
    }
    return entry


@pytest.mark.asyncio
async def test_coordinator_init(hass_mock, config_entry_mock):
    """Test coordinator initialization."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)

    assert coordinator.hass == hass_mock
    assert coordinator.config_entry == config_entry_mock
    assert coordinator.data == {"devices": {}}


@pytest.mark.asyncio
async def test_load_devices_empty(hass_mock, config_entry_mock):
    """Test loading devices when storage is empty."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)

    # Mock the store
    with patch.object(coordinator, "store", new_callable=AsyncMock) as store_mock:
        store_mock.async_load.return_value = None

        await coordinator._load_devices()

        assert coordinator.data == {"devices": {}}


@pytest.mark.asyncio
async def test_load_devices_with_data(hass_mock, config_entry_mock):
    """Test loading devices from storage."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)

    device_data = {
        "devices": {
            "device1": {
                "name": "Test Device",
                "device_weight": 0.15,
                "embodied_carbon": 10.5,
            }
        }
    }

    # Mock the store
    with patch.object(coordinator, "store", new_callable=AsyncMock) as store_mock:
        store_mock.async_load.return_value = device_data

        await coordinator._load_devices()

        assert len(coordinator.data["devices"]) == 1
        assert coordinator.data["devices"]["device1"]["name"] == "Test Device"


@pytest.mark.asyncio
async def test_save_devices(hass_mock, config_entry_mock):
    """Test saving devices to storage."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)
    coordinator.data = {
        "devices": {
            "device1": {
                "name": "Test Device",
                "device_weight": 0.15,
            }
        }
    }

    # Mock the store
    with patch.object(coordinator, "store", new_callable=AsyncMock) as store_mock:
        await coordinator._save_devices()

        store_mock.async_save.assert_called_once()


@pytest.mark.asyncio
async def test_import_devices_valid_csv(hass_mock, config_entry_mock, tmp_path):
    """Test importing valid CSV file."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    # Create a test CSV
    csv_file = tmp_path / "devices.csv"
    csv_file.write_text(
        """name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
Test Hub,Philips,2023-01-15,0.15,0.5,2.0,Hub,market for communication router"""
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)

    with patch.object(coordinator, "_save_devices", new_callable=AsyncMock):
        result = await coordinator.import_devices_from_csv(str(csv_file))

    assert result["total"] == 1
    assert len(result["imported"]) == 1
    assert len(result["errors"]) == 0
    assert result["imported"][0] is not None


@pytest.mark.asyncio
async def test_import_devices_invalid_csv(hass_mock, config_entry_mock, tmp_path):
    """Test importing invalid CSV file."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    # Create a CSV with missing columns
    csv_file = tmp_path / "devices.csv"
    csv_file.write_text("""name,device_manufacturer
Test Hub,Philips""")

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)

    result = await coordinator.import_devices_from_csv(str(csv_file))

    assert result["total"] == 0
    assert len(result["errors"]) > 0


@pytest.mark.asyncio
async def test_import_devices_file_not_found(hass_mock, config_entry_mock):
    """Test importing non-existent file."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)

    result = await coordinator.import_devices_from_csv("/nonexistent/file.csv")

    assert result["total"] == 0
    assert len(result["errors"]) > 0


@pytest.mark.asyncio
async def test_update_device_success(hass_mock, config_entry_mock):
    """Test updating device properties."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)
    coordinator.data = {
        "devices": {
            "device1": {
                "name": "Test Device",
                "device_weight": 0.15,
                "proxy_term": "market for router",
            }
        }
    }

    with patch.object(coordinator, "_save_devices", new_callable=AsyncMock):
        success = await coordinator.update_device("device1", device_weight=0.20)

    assert success is True
    assert coordinator.data["devices"]["device1"]["device_weight"] == 0.20


@pytest.mark.asyncio
async def test_update_device_not_found(hass_mock, config_entry_mock):
    """Test updating non-existent device."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)
    coordinator.data = {"devices": {}}

    success = await coordinator.update_device("nonexistent", device_weight=0.20)

    assert success is False


@pytest.mark.asyncio
async def test_fetch_embodied_emissions_success(hass_mock, config_entry_mock):
    """Test fetching embodied emissions."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)
    coordinator.data = {
        "devices": {
            "device1": {
                "name": "Test Device",
                "device_weight": 0.15,
                "proxy_term": "market for communication router",
            }
        }
    }

    # Mock the device calculator
    mock_result = {"device1": {"embodied_carbon": 10.5, "co2e_per_kg": 70.0}}

    with patch(
        "home_assistant_plugin.custom_components.climate_carbon.coordinator.calculate_embodied_emissions",
        new_callable=AsyncMock,
    ) as calc_mock:
        calc_mock.return_value = mock_result

        with patch.object(coordinator, "_save_devices", new_callable=AsyncMock):
            result = await coordinator.fetch_embodied_emissions()

    assert result["total"] == 1
    assert result["successful"] == 1


@pytest.mark.asyncio
async def test_fetch_embodied_emissions_partial_failure(hass_mock, config_entry_mock):
    """Test fetch with partial failures."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)
    coordinator.data = {
        "devices": {
            "device1": {
                "name": "Device 1",
                "device_weight": 0.15,
                "proxy_term": "market for router",
            },
            "device2": {
                "name": "Device 2",
                "device_weight": 0.20,
                "proxy_term": "invalid_term",
            },
        }
    }

    # Mock partial failure
    mock_result = {
        "device1": {"embodied_carbon": 10.5, "co2e_per_kg": 70.0},
        "device2": {"error": "Not found"},
    }

    with patch(
        "home_assistant_plugin.custom_components.climate_carbon.coordinator.calculate_embodied_emissions",
        new_callable=AsyncMock,
    ) as calc_mock:
        calc_mock.return_value = mock_result

        with patch.object(coordinator, "_save_devices", new_callable=AsyncMock):
            result = await coordinator.fetch_embodied_emissions()

    assert result["total"] == 2
    assert result["successful"] == 1
    assert result["failed"] == 1

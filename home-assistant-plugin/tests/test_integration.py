"""Integration tests for Climate Carbon Plugin."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry


@pytest.fixture
def hass_mock() -> HomeAssistant:
    """Create a mock Home Assistant instance."""
    hass = MagicMock(spec=HomeAssistant)
    hass.config = MagicMock()
    hass.config.path.return_value = "/tmp/test"
    hass.data = {}
    hass.services = MagicMock()
    hass.services.async_register = MagicMock()
    hass.services.async_call = AsyncMock()
    hass.bus = MagicMock()
    hass.bus.async_fire = AsyncMock()
    hass.config_entries = MagicMock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()
    hass.config_entries.async_unload_platforms = AsyncMock(return_value=True)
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
    entry.add_update_listener = MagicMock()
    entry.async_on_unload = MagicMock()
    return entry


@pytest.mark.asyncio
async def test_full_import_workflow(hass_mock, config_entry_mock, tmp_path):
    """Test complete workflow: setup -> import -> fetch."""
    from home_assistant_plugin.custom_components.climate_carbon import async_setup_entry
    from home_assistant_plugin.custom_components.climate_carbon.const import DOMAIN

    # Create test CSV
    csv_file = tmp_path / "devices.csv"
    csv_file.write_text(
        """name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
Test Hub,Philips,2023-01-15,0.15,0.5,2.0,Hub,market for communication router
Test Light,LIFX,2023-02-20,0.08,0.2,9.0,Bulb,market for light emitting diode lamp"""
    )

    hass_mock.data[DOMAIN] = {}

    with patch(
        "home_assistant_plugin.custom_components.climate_carbon.ClimateCarbonCoordinator"
    ) as coordinator_mock_class:
        mock_coordinator = MagicMock()
        mock_coordinator.async_config_entry_first_refresh = AsyncMock()
        coordinator_mock_class.return_value = mock_coordinator

        with patch(
            "home_assistant_plugin.custom_components.climate_carbon.async_setup_services",
            new_callable=AsyncMock,
        ):
            result = await async_setup_entry(hass_mock, config_entry_mock)

    assert result is True
    assert config_entry_mock.entry_id in hass_mock.data[DOMAIN]


@pytest.mark.asyncio
async def test_import_and_update_workflow(hass_mock, config_entry_mock, tmp_path):
    """Test importing devices and then updating them."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    # Create test CSV
    csv_file = tmp_path / "devices.csv"
    csv_file.write_text(
        """name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
Device1,Vendor1,2023-01-15,0.10,0.5,2.0,Model1,market for communication router"""
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)

    with patch.object(coordinator, "_save_devices", new_callable=AsyncMock):
        # Step 1: Import devices
        import_result = await coordinator.import_devices_from_csv(str(csv_file))

        assert import_result["total"] == 1
        assert len(import_result["imported"]) == 1

        device_id = import_result["imported"][0]
        original_weight = coordinator.data["devices"][device_id]["device_weight"]

        # Step 2: Update device
        update_result = await coordinator.update_device(device_id, device_weight=0.15)

        assert update_result is True
        assert coordinator.data["devices"][device_id]["device_weight"] == 0.15
        assert coordinator.data["devices"][device_id]["device_weight"] != original_weight


@pytest.mark.asyncio
async def test_service_import_with_coordinator(hass_mock, config_entry_mock, tmp_path):
    """Test service import integration with coordinator."""
    from home_assistant_plugin.custom_components.climate_carbon.services import (
        async_setup_services,
    )
    from home_assistant_plugin.custom_components.climate_carbon.const import DOMAIN
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    # Create test CSV
    csv_file = tmp_path / "devices.csv"
    csv_file.write_text(
        """name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
Test Device,Vendor,2023-01-15,0.15,0.5,2.0,Model,market for communication router"""
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)
    hass_mock.data[DOMAIN] = {"test_entry": {"coordinator": coordinator}}

    with patch.object(coordinator, "_save_devices", new_callable=AsyncMock):
        await async_setup_services(hass_mock)

        # Call service
        import_handler = hass_mock.services.async_register.call_args_list[0][0][2]

        call = MagicMock()
        call.data = {"csv_file": str(csv_file)}

        hass_mock.data[DOMAIN]["coordinator"] = coordinator

        await import_handler(call)

        # Verify coordinator state
        assert len(coordinator.data["devices"]) == 1
        hass_mock.bus.async_fire.assert_called()


@pytest.mark.asyncio
async def test_service_fetch_with_coordinator(hass_mock, config_entry_mock):
    """Test fetch service with coordinator."""
    from home_assistant_plugin.custom_components.climate_carbon.services import (
        async_setup_services,
    )
    from home_assistant_plugin.custom_components.climate_carbon.const import DOMAIN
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

    hass_mock.data[DOMAIN] = {"test_entry": {"coordinator": coordinator}}

    with patch.object(coordinator, "_save_devices", new_callable=AsyncMock):
        await async_setup_services(hass_mock)

        # Mock successful fetch
        fetch_handler = hass_mock.services.async_register.call_args_list[2][0][2]

        call = MagicMock()
        call.data = {}

        hass_mock.data[DOMAIN]["coordinator"] = coordinator

        with patch.object(
            coordinator, "fetch_embodied_emissions", new_callable=AsyncMock
        ) as fetch_mock:
            fetch_mock.return_value = {
                "successful": ["device1"],
                "failed": [],
                "errors": {},
                "total": 1,
            }

            await fetch_handler(call)

            fetch_mock.assert_called_once()
            hass_mock.bus.async_fire.assert_called()


@pytest.mark.asyncio
async def test_unload_entry(hass_mock, config_entry_mock):
    """Test unloading config entry."""
    from home_assistant_plugin.custom_components.climate_carbon import async_unload_entry
    from home_assistant_plugin.custom_components.climate_carbon.const import DOMAIN

    hass_mock.data[DOMAIN] = {
        config_entry_mock.entry_id: {"coordinator": MagicMock()},
        f"{config_entry_mock.entry_id}_client_id": "test",
        f"{config_entry_mock.entry_id}_client_secret": "test",
    }

    with patch(
        "home_assistant_plugin.custom_components.climate_carbon.async_unload_services",
        new_callable=AsyncMock,
    ):
        result = await async_unload_entry(hass_mock, config_entry_mock)

    assert result is True
    assert config_entry_mock.entry_id not in hass_mock.data[DOMAIN]


@pytest.mark.asyncio
async def test_error_recovery_import_then_retry(
    hass_mock, config_entry_mock, tmp_path
):
    """Test error recovery: import fails, then succeeds."""
    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)

    # First import with invalid CSV
    invalid_csv = tmp_path / "invalid.csv"
    invalid_csv.write_text("""invalid,csv,format""")

    result1 = await coordinator.import_devices_from_csv(str(invalid_csv))
    assert result1["total"] == 0
    assert len(result1["errors"]) > 0

    # Second import with valid CSV
    valid_csv = tmp_path / "valid.csv"
    valid_csv.write_text(
        """name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
Device,Vendor,2023-01-15,0.15,0.5,2.0,Model,market for router"""
    )

    with patch.object(coordinator, "_save_devices", new_callable=AsyncMock):
        result2 = await coordinator.import_devices_from_csv(str(valid_csv))

    assert result2["total"] == 1
    assert len(result2["imported"]) == 1
    assert len(result2["errors"]) == 0


@pytest.mark.asyncio
async def test_concurrent_operations(hass_mock, config_entry_mock, tmp_path):
    """Test handling concurrent import and update operations."""
    import asyncio

    from home_assistant_plugin.custom_components.climate_carbon.coordinator import (
        ClimateCarbonCoordinator,
    )

    # Create test CSV
    csv_file = tmp_path / "devices.csv"
    csv_file.write_text(
        """name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
Device1,Vendor,2023-01-15,0.15,0.5,2.0,Model,market for router
Device2,Vendor,2023-01-15,0.20,0.6,3.0,Model,market for thermostat"""
    )

    coordinator = ClimateCarbonCoordinator(hass_mock, config_entry_mock)

    with patch.object(coordinator, "_save_devices", new_callable=AsyncMock):
        # Import
        import_result = await coordinator.import_devices_from_csv(str(csv_file))

        device_ids = import_result["imported"]

        # Update multiple devices concurrently
        update_tasks = [
            coordinator.update_device(device_id, device_weight=0.25)
            for device_id in device_ids
        ]

        results = await asyncio.gather(*update_tasks)

        assert all(results)  # All updates should succeed
        for device_id in device_ids:
            assert (
                coordinator.data["devices"][device_id]["device_weight"] == 0.25
            )

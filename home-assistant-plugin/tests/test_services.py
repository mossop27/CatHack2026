"""Unit tests for Climate Carbon Services."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceError


@pytest.fixture
def hass_mock() -> HomeAssistant:
    """Create a mock Home Assistant instance."""
    hass = MagicMock(spec=HomeAssistant)
    hass.data = {"climate_carbon": {}}
    hass.services = MagicMock()
    hass.services.async_register = MagicMock()
    hass.bus = MagicMock()
    hass.bus.async_fire = AsyncMock()
    return hass


@pytest.fixture
def coordinator_mock():
    """Create a mock coordinator."""
    coordinator = MagicMock()
    coordinator.import_devices_from_csv = AsyncMock()
    coordinator.update_device = AsyncMock()
    coordinator.fetch_embodied_emissions = AsyncMock()
    return coordinator


@pytest.mark.asyncio
async def test_setup_services(hass_mock, coordinator_mock):
    """Test service setup."""
    from home_assistant_plugin.custom_components.climate_carbon.services import (
        async_setup_services,
    )

    hass_mock.data["climate_carbon"]["test_entry"] = {"coordinator": coordinator_mock}

    await async_setup_services(hass_mock)

    assert hass_mock.services.async_register.call_count == 3


@pytest.mark.asyncio
async def test_import_csv_service_success(hass_mock, coordinator_mock):
    """Test import CSV service call."""
    from home_assistant_plugin.custom_components.climate_carbon.services import (
        async_setup_services,
    )
    from home_assistant_plugin.custom_components.climate_carbon.const import DOMAIN

    hass_mock.data[DOMAIN]["test_entry"] = {"coordinator": coordinator_mock}

    coordinator_mock.import_devices_from_csv.return_value = {
        "imported": ["device1", "device2"],
        "errors": [],
        "warnings": [],
        "total": 2,
    }

    await async_setup_services(hass_mock)

    # Get the registered service handler
    import_handler = hass_mock.services.async_register.call_args_list[0][0][2]

    # Create a mock service call
    call = MagicMock(spec=ServiceCall)
    call.data = {"csv_file": "/config/devices.csv"}

    # Set coordinator in hass.data to be accessible
    hass_mock.data[DOMAIN]["coordinator"] = coordinator_mock

    await import_handler(call)

    coordinator_mock.import_devices_from_csv.assert_called_once_with("/config/devices.csv")
    hass_mock.bus.async_fire.assert_called()


@pytest.mark.asyncio
async def test_import_csv_missing_parameter(hass_mock, coordinator_mock):
    """Test import CSV service with missing parameter."""
    from home_assistant_plugin.custom_components.climate_carbon.services import (
        async_setup_services,
    )
    from home_assistant_plugin.custom_components.climate_carbon.const import DOMAIN

    hass_mock.data[DOMAIN]["test_entry"] = {"coordinator": coordinator_mock}

    await async_setup_services(hass_mock)

    import_handler = hass_mock.services.async_register.call_args_list[0][0][2]

    call = MagicMock(spec=ServiceCall)
    call.data = {}  # Missing csv_file

    hass_mock.data[DOMAIN]["coordinator"] = coordinator_mock

    with pytest.raises(ServiceError):
        await import_handler(call)


@pytest.mark.asyncio
async def test_update_device_service_success(hass_mock, coordinator_mock):
    """Test update device service call."""
    from home_assistant_plugin.custom_components.climate_carbon.services import (
        async_setup_services,
    )
    from home_assistant_plugin.custom_components.climate_carbon.const import DOMAIN

    hass_mock.data[DOMAIN]["test_entry"] = {"coordinator": coordinator_mock}

    coordinator_mock.update_device.return_value = True

    await async_setup_services(hass_mock)

    # Get update device handler (second service)
    update_handler = hass_mock.services.async_register.call_args_list[1][0][2]

    call = MagicMock(spec=ServiceCall)
    call.data = {
        "device_id": "device1",
        "device_weight": 0.15,
        "proxy_term": "market for router",
    }

    hass_mock.data[DOMAIN]["coordinator"] = coordinator_mock

    await update_handler(call)

    coordinator_mock.update_device.assert_called_once()
    hass_mock.bus.async_fire.assert_called()


@pytest.mark.asyncio
async def test_update_device_missing_id(hass_mock, coordinator_mock):
    """Test update device service with missing device_id."""
    from home_assistant_plugin.custom_components.climate_carbon.services import (
        async_setup_services,
    )
    from home_assistant_plugin.custom_components.climate_carbon.const import DOMAIN

    hass_mock.data[DOMAIN]["test_entry"] = {"coordinator": coordinator_mock}

    await async_setup_services(hass_mock)

    update_handler = hass_mock.services.async_register.call_args_list[1][0][2]

    call = MagicMock(spec=ServiceCall)
    call.data = {"device_weight": 0.15}  # Missing device_id

    hass_mock.data[DOMAIN]["coordinator"] = coordinator_mock

    with pytest.raises(ServiceError):
        await update_handler(call)


@pytest.mark.asyncio
async def test_update_device_not_found(hass_mock, coordinator_mock):
    """Test update device when device not found."""
    from home_assistant_plugin.custom_components.climate_carbon.services import (
        async_setup_services,
    )
    from home_assistant_plugin.custom_components.climate_carbon.const import DOMAIN

    hass_mock.data[DOMAIN]["test_entry"] = {"coordinator": coordinator_mock}

    coordinator_mock.update_device.return_value = False

    await async_setup_services(hass_mock)

    update_handler = hass_mock.services.async_register.call_args_list[1][0][2]

    call = MagicMock(spec=ServiceCall)
    call.data = {"device_id": "nonexistent", "device_weight": 0.15}

    hass_mock.data[DOMAIN]["coordinator"] = coordinator_mock

    with pytest.raises(ServiceError):
        await update_handler(call)


@pytest.mark.asyncio
async def test_fetch_emissions_service_success(hass_mock, coordinator_mock):
    """Test fetch emissions service call."""
    from home_assistant_plugin.custom_components.climate_carbon.services import (
        async_setup_services,
    )
    from home_assistant_plugin.custom_components.climate_carbon.const import DOMAIN

    hass_mock.data[DOMAIN]["test_entry"] = {"coordinator": coordinator_mock}

    coordinator_mock.fetch_embodied_emissions.return_value = {
        "successful": ["device1", "device2"],
        "failed": [],
        "errors": {},
        "total": 2,
    }

    await async_setup_services(hass_mock)

    # Get fetch emissions handler (third service)
    fetch_handler = hass_mock.services.async_register.call_args_list[2][0][2]

    call = MagicMock(spec=ServiceCall)
    call.data = {}

    hass_mock.data[DOMAIN]["coordinator"] = coordinator_mock

    await fetch_handler(call)

    coordinator_mock.fetch_embodied_emissions.assert_called_once()
    hass_mock.bus.async_fire.assert_called()


@pytest.mark.asyncio
async def test_fetch_emissions_partial_failure(hass_mock, coordinator_mock):
    """Test fetch emissions with partial failure."""
    from home_assistant_plugin.custom_components.climate_carbon.services import (
        async_setup_services,
    )
    from home_assistant_plugin.custom_components.climate_carbon.const import DOMAIN

    hass_mock.data[DOMAIN]["test_entry"] = {"coordinator": coordinator_mock}

    coordinator_mock.fetch_embodied_emissions.return_value = {
        "successful": ["device1"],
        "failed": ["device2"],
        "errors": {"device2": "No data found"},
        "total": 2,
    }

    await async_setup_services(hass_mock)

    fetch_handler = hass_mock.services.async_register.call_args_list[2][0][2]

    call = MagicMock(spec=ServiceCall)
    call.data = {}

    hass_mock.data[DOMAIN]["coordinator"] = coordinator_mock

    await fetch_handler(call)

    # Should still fire event with results
    hass_mock.bus.async_fire.assert_called()
    call_args = hass_mock.bus.async_fire.call_args
    assert call_args[0][1]["successful"] == ["device1"]
    assert call_args[0][1]["failed"] == ["device2"]


@pytest.mark.asyncio
async def test_unload_services(hass_mock):
    """Test service unloading."""
    from home_assistant_plugin.custom_components.climate_carbon.services import (
        async_unload_services,
    )

    hass_mock.services.async_remove = MagicMock()

    await async_unload_services(hass_mock)

    assert hass_mock.services.async_remove.call_count == 3

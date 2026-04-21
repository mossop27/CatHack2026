"""Home Assistant Custom Component - Climate Carbon Integration."""

import logging
from typing import Final

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .coordinator import ClimateCarbonCoordinator
from .services import async_setup_services, async_unload_services

_LOGGER = logging.getLogger(__name__)

__version__ = "0.1.0"

PLATFORMS: Final = [Platform.BUTTON, Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Climate Carbon from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    # Initialize coordinator
    coordinator = ClimateCarbonCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = {
        "coordinator": coordinator,
        "entry_data": entry.data,
    }

    # Store Ecoinvent credentials securely
    client_id = entry.data.get("ecoinvent_client_id")
    client_secret = entry.data.get("ecoinvent_client_secret")
    if client_id and client_secret:
        hass.data[DOMAIN][f"{entry.entry_id}_client_id"] = client_id
        hass.data[DOMAIN][f"{entry.entry_id}_client_secret"] = client_secret
        _LOGGER.debug("Ecoinvent OAuth2 credentials configured for Climate Carbon")

    # Setup services
    await async_setup_services(hass)

    # Forward entry setup to platforms
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_update_entry))

    return True


async def async_update_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Update listener, called when .async_step_init runs."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    # Unload services
    await async_unload_services(hass)

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
        hass.data[DOMAIN].pop(f"{entry.entry_id}_client_id", None)
        hass.data[DOMAIN].pop(f"{entry.entry_id}_client_secret", None)

    return unload_ok

"""Config flow for Climate Carbon integration."""

import logging
from typing import Any, Dict, Optional

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult

from . import DOMAIN

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required("name", default="Climate Carbon"): str,
        vol.Required("ecoinvent_client_id"): str,
        vol.Required("ecoinvent_client_secret"): str,
    }
)


class ClimateCardonConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Climate Carbon."""

    VERSION = 1
    CONNECTION_CLASS = config_entries.CONN_CLASS_LOCAL_POLL

    async def async_step_user(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: Dict[str, str] = {}

        if user_input is not None:
            try:
                # Validate credentials
                client_id = user_input.get("ecoinvent_client_id", "").strip()
                client_secret = user_input.get("ecoinvent_client_secret", "").strip()
                
                if not client_id or len(client_id) < 5:
                    errors["ecoinvent_client_id"] = "invalid_client_id"
                elif not client_secret or len(client_secret) < 5:
                    errors["ecoinvent_client_secret"] = "invalid_client_secret"
                else:
                    # Check if entry already exists
                    await self.async_set_unique_id(user_input["name"])
                    self._abort_if_unique_id_configured()

                    return self.async_create_entry(
                        title=user_input["name"],
                        data=user_input,
                    )

            except Exception as err:
                _LOGGER.error("Error during config: %s", err)
                errors["base"] = "unknown"

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
            description_placeholders={
                "learn_more": "https://www.ecoinvent.org/",
            },
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> "ClimateCardonOptionsFlow":
        """Return the options flow."""
        return ClimateCardonOptionsFlow(config_entry)


class ClimateCardonOptionsFlow(config_entries.OptionsFlow):
    """Handle options for Climate Carbon."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        options_schema = vol.Schema(
            {
                vol.Optional(
                    "ecoinvent_client_id",
                    default=self.config_entry.data.get("ecoinvent_client_id", ""),
                ): str,
                vol.Optional(
                    "ecoinvent_client_secret",
                    default=self.config_entry.data.get("ecoinvent_client_secret", ""),
                ): str,
                vol.Optional(
                    "cache_ttl_hours",
                    default=self.config_entry.options.get("cache_ttl_hours", 24),
                ): vol.All(vol.Coerce(int), vol.Range(min=1, max=720)),
            }
        )

        return self.async_show_form(step_id="init", data_schema=options_schema)

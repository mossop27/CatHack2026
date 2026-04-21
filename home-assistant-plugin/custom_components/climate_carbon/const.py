"""Constants for Climate Carbon integration."""

from typing import Final

DOMAIN: Final = "climate_carbon"

# Configuration
CONF_ECOINVENT_CLIENT_ID: Final = "ecoinvent_client_id"
CONF_ECOINVENT_CLIENT_SECRET: Final = "ecoinvent_client_secret"
CONF_LOCATION: Final = "location"

# Data keys
DATA_COORDINATOR: Final = "coordinator"
DATA_UNSUB_LISTENER: Final = "unsub_listener"

# Storage
STORAGE_VERSION: Final = 1
STORAGE_KEY: Final = "climate_carbon_devices"

# Service names
SERVICE_IMPORT_CSV: Final = "import_devices_csv"
SERVICE_UPDATE_DEVICE: Final = "update_device"
SERVICE_FETCH_EMISSIONS: Final = "fetch_embodied_emissions"

# Service parameters
PARAM_CSV_FILE: Final = "csv_file"
PARAM_DEVICE_ID: Final = "device_id"
PARAM_DEVICE_WEIGHT: Final = "device_weight"
PARAM_PROXY_TERM: Final = "proxy_term"
PARAM_STANDBY_POWER: Final = "standby_power"
PARAM_ACTIVE_POWER: Final = "active_power"

# Event names
EVENT_IMPORT_COMPLETE: Final = "climate_carbon_import_complete"
EVENT_DEVICE_UPDATED: Final = "climate_carbon_device_updated"
EVENT_EMISSIONS_FETCHED: Final = "climate_carbon_emissions_fetched"

# Default values
DEFAULT_LOCATION: Final = "Switzerland"
DEFAULT_CSV_PATH: Final = "/config/devices.csv"

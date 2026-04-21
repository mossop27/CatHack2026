"""Configuration utilities for Ecoinvent API."""

from __future__ import annotations

import logging
import os
from typing import Optional, Tuple
from pathlib import Path
from dotenv import load_dotenv

_LOGGER = logging.getLogger(__name__)

# Load .env file at module import time
_env_path = Path(__file__).parent.parent.parent / ".env"
if _env_path.exists():
    load_dotenv(_env_path)
    _LOGGER.debug(f"Loaded .env from {_env_path}")
else:
    _LOGGER.debug(f"No .env file found at {_env_path}")


def get_ecoinvent_credentials() -> Tuple[Optional[str], Optional[str]]:
    """
    Get Ecoinvent OAuth2 credentials from environment variables.
    
    Checks for:
    1. ECOINVENT_CLIENT_ID and ECOINVENT_CLIENT_SECRET environment variables
    2. Falls back to .env file if available
    
    Returns:
        Tuple of (client_id, client_secret) or (None, None) if not found.
    """
    client_id = os.getenv("ECOINVENT_CLIENT_ID")
    client_secret = os.getenv("ECOINVENT_CLIENT_SECRET")
    
    if not client_id or not client_secret:
        _LOGGER.warning(
            "Ecoinvent credentials not found in environment variables. "
            "Please set ECOINVENT_CLIENT_ID and ECOINVENT_CLIENT_SECRET."
        )
        return None, None
    
    return client_id, client_secret


def validate_ecoinvent_credentials(
    client_id: Optional[str], client_secret: Optional[str]
) -> bool:
    """
    Validate Ecoinvent OAuth2 credentials format.
    
    Args:
        client_id: OAuth2 client ID
        client_secret: OAuth2 client secret
        
    Returns:
        True if both credentials are valid, False otherwise.
    """
    if not client_id or not isinstance(client_id, str):
        _LOGGER.error("Invalid client ID")
        return False
    
    if not client_secret or not isinstance(client_secret, str):
        _LOGGER.error("Invalid client secret")
        return False
    
    # Basic validation: both should be non-empty after stripping whitespace
    return bool(client_id.strip() and client_secret.strip())


# Backward compatibility alias (deprecated)
def get_ecoinvent_api_key() -> Optional[str]:
    """
    Deprecated: Use get_ecoinvent_credentials() instead.
    
    Returns:
        Client ID for compatibility, None otherwise.
    """
    client_id, _ = get_ecoinvent_credentials()
    return client_id

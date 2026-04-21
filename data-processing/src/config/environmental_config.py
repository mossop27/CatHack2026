"""Configuration for environmental impact calculations and Ecoinvent API parameters."""

from __future__ import annotations

import logging
from enum import Enum

_LOGGER = logging.getLogger(__name__)


class EmissionsScope(Enum):
    """Emissions scope for lifecycle assessment calculations."""
    
    CRADLE_TO_GATE = "cutoff"  # Ecoinvent system model name: "cutoff"
    # CRADLE_TO_GRAVE = "apos"   # Future: Allocation at point of substitution
    # CONSEQUENTIAL = "consequential"  # Future: Consequential modeling


class Geography:
    """Geographic locations available in Ecoinvent database."""
    
    SWITZERLAND = "CH"
    GLOBAL = "GLO"
    # Add more as needed for future expansion


class EnvironmentalImpactConfig:
    """
    Configuration for environmental impact calculations.
    
    This class defines system-wide parameters for lifecycle assessment:
    - Emissions scope (cradle-to-gate, cradle-to-grave, consequential)
    - Geographic location for embodied carbon data
    - Ecoinvent database version to use
    
    The scope is a system-level parameter that should typically be configured
    by system administrators. The geography can be configured per home owner.
    """
    
    # SYSTEM-LEVEL PARAMETERS (configured by administrator)
    EMISSIONS_SCOPE: EmissionsScope = EmissionsScope.CRADLE_TO_GATE
    """
    System scope for all embodied carbon calculations.
    
    MVP: Uses "cradle-to-gate" (cutoff system model)
    - Includes: extraction, manufacturing, transportation to product gate
    - Excludes: use phase, end-of-life
    
    Future features:
    - Allow system admin to switch between scopes
    - Support "cradle-to-grave" (apos) for full lifecycle analysis
    - Support "consequential" modeling for economic allocation
    """
    
    # HOME-OWNER CONFIGURABLE PARAMETERS
    DEFAULT_GEOGRAPHY: str = Geography.SWITZERLAND
    """
    Default geographic location for embodied carbon calculations.
    
    MVP: Switzerland (CH) - used for all calculations
    
    Future features:
    - Auto-detect country based on Home Assistant location settings
    - Allow home owner to override via UI settings
    - Cache country preference in Home Assistant storage
    - Update CO2e values if country changes
    """
    
    # API PARAMETERS
    ECOINVENT_VERSION: str = "latest"
    """
    Ecoinvent database version to use for API queries.
    
    - "latest": Uses the most recent stable version
    - Specific version: e.g., "3.10", "3.11", "3.12"
    """
    
    @staticmethod
    def get_system_model_name() -> str:
        """
        Get the Ecoinvent system model name for the configured scope.
        
        Returns:
            System model name as expected by Ecoinvent API (e.g., "cutoff")
        """
        return EnvironmentalImpactConfig.EMISSIONS_SCOPE.value
    
    @staticmethod
    def get_api_parameters(geography: str | None = None) -> dict:
        """
        Get parameters for Ecoinvent API queries.
        
        Args:
            geography: Geographic location code (e.g., "CH", "GLO").
                      Uses default if not provided.
        
        Returns:
            Dictionary with API query parameters:
            {
                "version": "latest",
                "system_model": "cutoff",
                "geography": "CH"
            }
        """
        if geography is None:
            geography = EnvironmentalImpactConfig.DEFAULT_GEOGRAPHY
        
        return {
            "version": EnvironmentalImpactConfig.ECOINVENT_VERSION,
            "system_model": EnvironmentalImpactConfig.get_system_model_name(),
            "geography": geography,
        }

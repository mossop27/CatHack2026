"""Ecoinvent API client for retrieving LCA data."""

from __future__ import annotations

import aiohttp
import logging
from typing import Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
import json
from pathlib import Path

from src.config.environmental_config import EnvironmentalImpactConfig

_LOGGER = logging.getLogger(__name__)


class EcoinventAuthError(Exception):
    """Raised when authentication fails."""
    pass


class EcoinventAPIError(Exception):
    """Raised when API call fails."""
    pass


class EcoinventAPIClient:
    """
    Client for interacting with the Ecoinvent API.
    
    Handles OAuth2 authentication and dataset queries.
    Workflow: Search datasets → Get indicators → Retrieve dataset with impact scores
    """

    # API endpoints
    AUTH_URL = "https://sso.ecoinvent.org/realms/ecoinvent/protocol/openid-connect/token"
    API_BASE = "https://api.ecoinvent.org"
    
    def __init__(self, client_id: str, client_secret: str, cache_dir: Optional[Path] = None, user_id: Optional[str] = None, geography: Optional[str] = None):
        """
        Initialize Ecoinvent API client.
        
        Args:
            client_id: OAuth2 client ID
            client_secret: OAuth2 client secret
            cache_dir: Directory for caching results (default: ./.ecoinvent_cache)
            user_id: User ID for API requests (required for dataset retrieval).
                     If not provided, uses client_id as fallback.
            geography: Geographic location code (e.g., "CH", "GLO").
                      Uses default from EnvironmentalImpactConfig if not provided.
        """
        self.client_id = client_id
        self.client_secret = client_secret
        # Use provided user_id, fallback to client_id for API requests
        self.user_id = user_id or client_id
        self.geography = geography or EnvironmentalImpactConfig.DEFAULT_GEOGRAPHY
        self.access_token: Optional[str] = None
        self.token_expires_at: Optional[datetime] = None
        self.climate_indicator_id: Optional[int] = None  # Cache the climate change indicator ID
        
        # Setup cache
        self.cache_dir = cache_dir or Path("./.ecoinvent_cache")
        self.cache_dir.mkdir(exist_ok=True)
        self.cache_file = self.cache_dir / "co2e_cache.json"
        self._load_cache()

    def _load_cache(self) -> None:
        """Load cache from file."""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, "r") as f:
                    self._cache = json.load(f)
                _LOGGER.debug(f"Loaded cache with {len(self._cache)} entries")
            except Exception as e:
                _LOGGER.warning(f"Failed to load cache: {e}")
                self._cache = {}
        else:
            self._cache = {}

    def _save_cache(self) -> None:
        """Save cache to file."""
        try:
            with open(self.cache_file, "w") as f:
                json.dump(self._cache, f, indent=2)
            _LOGGER.debug("Cache saved")
        except Exception as e:
            _LOGGER.warning(f"Failed to save cache: {e}")

    async def _authenticate(self) -> None:
        """
        Authenticate with Ecoinvent OAuth2.
        
        Supports two authentication methods:
        1. HTTP Basic Auth (preferred): credentials in Authorization header
        2. Form data: credentials in request body
        
        Raises:
            EcoinventAuthError: If authentication fails
        """
        try:
            async with aiohttp.ClientSession() as session:
                data = {
                    "grant_type": "client_credentials",
                }
                
                # Use HTTP Basic Authentication (preferred method)
                auth = aiohttp.BasicAuth(self.client_id, self.client_secret)
                
                _LOGGER.debug(f"Authenticating with Ecoinvent at {self.AUTH_URL}")
                _LOGGER.debug(f"Client ID: {self.client_id[:20]}..." if len(self.client_id) > 20 else f"Client ID: {self.client_id}")
                
                async with session.post(self.AUTH_URL, data=data, auth=auth) as resp:
                    response_text = await resp.text()
                    
                    _LOGGER.debug(f"Authentication response status: {resp.status}")
                    
                    if resp.status != 200:
                        _LOGGER.error(f"Authentication failed with status {resp.status}")
                        _LOGGER.error(f"Response: {response_text}")
                        raise EcoinventAuthError(
                            f"Authentication failed: {resp.status} - {response_text}"
                        )
                    
                    try:
                        token_data = await resp.json()
                    except Exception as e:
                        _LOGGER.error(f"Failed to parse JSON response: {response_text}")
                        raise EcoinventAuthError(f"Failed to parse auth response: {e}")
                    
                    if "access_token" not in token_data:
                        _LOGGER.error(f"No access_token in response: {token_data}")
                        raise EcoinventAuthError("No access_token in authentication response")
                    
                    self.access_token = token_data["access_token"]
                    expires_in = token_data.get("expires_in", 3600)
                    self.token_expires_at = datetime.now() + timedelta(seconds=expires_in - 60)
                    
                    _LOGGER.info("Successfully authenticated with Ecoinvent API")
                    _LOGGER.debug(f"Token expires in {expires_in} seconds")
                    
        except aiohttp.ClientError as e:
            _LOGGER.error(f"Network error during authentication: {e}")
            raise EcoinventAuthError(f"Network error during authentication: {e}")
        except EcoinventAuthError:
            raise
        except Exception as e:
            _LOGGER.error(f"Unexpected error during authentication: {e}")
            raise EcoinventAuthError(f"Unexpected authentication error: {e}")

    async def _ensure_authenticated(self) -> None:
        """Ensure we have a valid access token."""
        if (
            self.access_token is None
            or self.token_expires_at is None
            or datetime.now() >= self.token_expires_at
        ):
            await self._authenticate()

    async def get_co2e_per_kg(self, proxy_term: str) -> Optional[float]:
        """
        Get kg CO2e per kg for a product by proxy term (activity type).
        
        Args:
            proxy_term: Ecoinvent activity type (e.g., "market for communication router")
            
        Returns:
            kg CO2e per kg, or None if not found
            
        Raises:
            EcoinventAPIError: If API call fails
        """
        # Check cache first
        if proxy_term in self._cache:
            _LOGGER.debug(f"Cache hit for {proxy_term}")
            return self._cache[proxy_term]
        
        _LOGGER.debug(f"Querying Ecoinvent for: {proxy_term}")
        
        try:
            await self._ensure_authenticated()
            
            # Query for datasets with this activity name
            datasets = await self._search_datasets(proxy_term)
            
            if not datasets:
                _LOGGER.warning(f"No datasets found for: {proxy_term}")
                return None
            
            # Get the first dataset and retrieve its indicators
            dataset = datasets[0]
            co2e = await self._get_dataset_indicators(dataset)
            
            if co2e is not None:
                # Cache the result
                self._cache[proxy_term] = co2e
                self._save_cache()
                _LOGGER.debug(f"Cached CO2e for {proxy_term}: {co2e} kg CO2e/kg")
            
            return co2e
            
        except Exception as e:
            _LOGGER.error(f"Error querying Ecoinvent for {proxy_term}: {e}")
            raise EcoinventAPIError(f"Failed to query {proxy_term}: {e}")

    async def _search_datasets(self, activity_type: str) -> list:
        """
        Search for datasets by activity type.
        
        Uses the v0 API /datasets endpoint with query parameter.
        Filters results by geography (e.g., Switzerland, Global).
        
        Args:
            activity_type: Activity description (e.g., "market for communication router")
            
        Returns:
            List of matching datasets from the API response
        """
        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.access_token}",
                    "X-User-Id": self.user_id
                }
                
                # Query the v0 datasets endpoint with search query and filters
                url = f"{self.API_BASE}/v0/datasets"
                params = {
                    "query": activity_type,
                    "limit": 10,  # Get top 10 results
                    "geography": self.geography,  # Filter by location (e.g., "CH" for Switzerland)
                    "system_model": EnvironmentalImpactConfig.get_system_model_name(),  # e.g., "cutoff"
                    "version": EnvironmentalImpactConfig.ECOINVENT_VERSION,  # e.g., "latest"
                }
                
                _LOGGER.debug(f"Searching datasets with query: {activity_type} (geography: {self.geography})")
                
                async with session.get(url, headers=headers, params=params) as resp:
                    if resp.status != 200:
                        error_text = await resp.text()
                        _LOGGER.error(f"Dataset search failed: {resp.status} - {error_text}")
                        return []
                    
                    data = await resp.json()
                    # Return results list (v0 API uses "results" key, not "data")
                    results = data.get("results", [])
                    _LOGGER.debug(f"Found {len(results)} datasets for: {activity_type} (geography: {self.geography})")
                    return results
                    
        except aiohttp.ClientError as e:
            _LOGGER.error(f"Network error searching datasets: {e}")
            return []

    async def _get_dataset_indicators(self, dataset: Dict[str, Any]) -> Optional[float]:
        """
        Get environmental impact indicators (CO2e) for a dataset.
        
        Retrieves the dataset with impact scores using the climate change indicator.
        
        Args:
            dataset: Dataset information from search results (must have 'id' field)
            
        Returns:
            kg CO2e per unit, or None if not found
        """
        try:
            # Extract dataset ID
            dataset_id = dataset.get("id")
            if not dataset_id:
                _LOGGER.warning(f"No ID in dataset: {dataset}")
                return None
            
            # Get climate change indicator ID if not cached
            if self.climate_indicator_id is None:
                self.climate_indicator_id = await self._get_climate_indicator_id()
                if self.climate_indicator_id is None:
                    _LOGGER.warning("Could not find climate change indicator")
                    return None
            
            # Query for the dataset with impact scores
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.access_token}",
                    "X-User-Id": self.user_id
                }
                
                # Use GET /v0/datasets/{id}?indicator_ids=...&version=...&system_model=...
                url = f"{self.API_BASE}/v0/datasets/{dataset_id}"
                params = {
                    "indicator_ids": str(self.climate_indicator_id),
                    "version": EnvironmentalImpactConfig.ECOINVENT_VERSION,
                    "system_model": EnvironmentalImpactConfig.get_system_model_name(),
                }
                
                _LOGGER.debug(f"Retrieving dataset {dataset_id} with climate indicator {self.climate_indicator_id} (scope: {EnvironmentalImpactConfig.get_system_model_name()})")
                
                async with session.get(url, headers=headers, params=params) as resp:
                    if resp.status != 200:
                        error_text = await resp.text()
                        _LOGGER.warning(f"Failed to get dataset {dataset_id}: {resp.status} - {error_text}")
                        return None
                    
                    data = await resp.json()
                    
                    # Extract impact scores
                    impact_scores = data.get("impact_scores", [])
                    
                    if not impact_scores:
                        _LOGGER.debug(f"No impact scores found for {dataset_id}")
                        return None
                    
                    # Get the first (and should be only) impact score for climate change
                    score = impact_scores[0].get("score")
                    if score is not None:
                        _LOGGER.debug(f"Found CO2e for dataset {dataset_id}: {score} kg CO2 eq")
                        return float(score)
                    
                    return None
                    
        except aiohttp.ClientError as e:
            _LOGGER.error(f"Network error getting indicators: {e}")
            return None
    
    async def _get_climate_indicator_id(self) -> Optional[int]:
        """
        Find the climate change indicator ID from available indicators.
        
        Returns:
            Indicator ID for climate change, or None if not found
        """
        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    "Authorization": f"Bearer {self.access_token}",
                    "X-User-Id": self.user_id
                }
                
                # Get all available indicators
                url = f"{self.API_BASE}/v0/indicators"
                
                _LOGGER.debug("Fetching available indicators...")
                
                async with session.get(url, headers=headers) as resp:
                    if resp.status != 200:
                        _LOGGER.warning(f"Failed to get indicators: {resp.status}")
                        return None
                    
                    data = await resp.json()
                    results = data.get("results", [])
                    
                    # Look for climate change indicator
                    # Prioritize: IPCC 2021, then global warming potential, then climate change
                    for indicator in results:
                        method = indicator.get("method", "").lower()
                        category = indicator.get("category", "").lower()
                        
                        # Prefer IPCC 2021 climate change
                        if "ipcc 2021" in method and "climate change" in category:
                            ind_id = indicator.get("id")
                            _LOGGER.debug(f"Found climate indicator: {indicator.get('indicator')} (ID: {ind_id})")
                            return ind_id
                    
                    # Fallback: any climate change indicator
                    for indicator in results:
                        category = indicator.get("category", "").lower()
                        if "climate change" in category or "global warming" in category:
                            ind_id = indicator.get("id")
                            _LOGGER.debug(f"Found climate indicator (fallback): {indicator.get('indicator')} (ID: {ind_id})")
                            return ind_id
                    
                    _LOGGER.warning("No climate change indicator found")
                    return None
                    
        except aiohttp.ClientError as e:
            _LOGGER.error(f"Network error getting indicators: {e}")
            return None

    def clear_cache(self) -> None:
        """Clear all cached data."""
        self._cache = {}
        if self.cache_file.exists():
            self.cache_file.unlink()
        _LOGGER.info("Cache cleared")

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            "cached_items": len(self._cache),
            "cache_file": str(self.cache_file),
            "cache_exists": self.cache_file.exists(),
        }

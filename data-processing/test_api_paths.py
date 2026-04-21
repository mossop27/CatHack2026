#!/usr/bin/env python3
"""Test different API paths and versions."""

import asyncio
import aiohttp
import json
import logging
from src.config.ecoinvent_config import get_ecoinvent_credentials

logging.basicConfig(level=logging.DEBUG, format='%(message)s')
_LOGGER = logging.getLogger(__name__)

async def test_api_paths():
    """Test different API paths to find the correct one."""
    
    client_id, client_secret = get_ecoinvent_credentials()
    
    # First authenticate
    AUTH_URL = "https://sso.ecoinvent.org/realms/ecoinvent/protocol/openid-connect/token"
    async with aiohttp.ClientSession() as session:
        auth = aiohttp.BasicAuth(client_id, client_secret)
        data = {"grant_type": "client_credentials"}
        
        async with session.post(AUTH_URL, data=data, auth=auth) as resp:
            token_data = await resp.json()
            access_token = token_data["access_token"]
    
    API_BASE = "https://api.ecoinvent.org"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # Test various endpoints to find the structure
    paths_to_test = [
        "/versions",
        "/v1/versions",
        "/v3/versions",
        "/",  # Root
        "/datasets",
        "/v1/datasets",
        "/v3.0/datasets",
        "/v3.1/datasets",
    ]
    
    _LOGGER.info("=" * 70)
    _LOGGER.info("Testing API paths to find correct endpoint structure...")
    _LOGGER.info("=" * 70)
    
    async with aiohttp.ClientSession() as session:
        for path in paths_to_test:
            url = f"{API_BASE}{path}"
            try:
                async with session.get(url, headers=headers) as resp:
                    _LOGGER.info(f"\n📍 {path}")
                    _LOGGER.info(f"   URL: {url}")
                    _LOGGER.info(f"   Status: {resp.status}")
                    
                    if resp.status == 200:
                        data = await resp.json()
                        _LOGGER.info(f"   ✓ SUCCESS!")
                        _LOGGER.info(f"   Response: {json.dumps(data, indent=2)[:500]}")
                    elif resp.status in [400, 401, 403, 404, 405]:
                        text = await resp.text()
                        _LOGGER.info(f"   Response: {text[:300]}")
                    else:
                        _LOGGER.info(f"   (Other status)")
                        
            except Exception as e:
                _LOGGER.error(f"   Exception: {e}")

if __name__ == "__main__":
    asyncio.run(test_api_paths())

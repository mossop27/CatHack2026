#!/usr/bin/env python3
"""Test with correct v0 API endpoint."""

import asyncio
import aiohttp
import json
import logging
from src.config.ecoinvent_config import get_ecoinvent_credentials

logging.basicConfig(level=logging.INFO, format='%(message)s')
_LOGGER = logging.getLogger(__name__)

async def test_v0_endpoints():
    """Test v0 API endpoints."""
    
    client_id, client_secret = get_ecoinvent_credentials()
    
    # First authenticate
    AUTH_URL = "https://sso.ecoinvent.org/realms/ecoinvent/protocol/openid-connect/token"
    async with aiohttp.ClientSession() as session:
        auth = aiohttp.BasicAuth(client_id, client_secret)
        data = {"grant_type": "client_credentials"}
        
        async with session.post(AUTH_URL, data=data, auth=auth) as resp:
            token_data = await resp.json()
            access_token = token_data["access_token"]
            _LOGGER.info("✓ Authentication successful")
    
    API_BASE = "https://api.ecoinvent.org"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # Test v0 endpoints
    paths_to_test = [
        "/v0/versions",
        "/v0/datasets",
        "/v0/datasets/search",
    ]
    
    _LOGGER.info("\n" + "=" * 70)
    _LOGGER.info("Testing v0 API endpoints...")
    _LOGGER.info("=" * 70)
    
    async with aiohttp.ClientSession() as session:
        for path in paths_to_test:
            url = f"{API_BASE}{path}"
            try:
                async with session.get(url, headers=headers) as resp:
                    _LOGGER.info(f"\n📍 {path}")
                    _LOGGER.info(f"   Status: {resp.status}")
                    
                    if resp.status == 200:
                        data = await resp.json()
                        _LOGGER.info(f"   ✓ SUCCESS!")
                        _LOGGER.info(f"   Response: {json.dumps(data, indent=2)[:1000]}")
                    else:
                        text = await resp.text()
                        _LOGGER.info(f"   ✗ Error: {text[:300]}")
                        
            except Exception as e:
                _LOGGER.error(f"   Exception: {e}")

if __name__ == "__main__":
    asyncio.run(test_v0_endpoints())

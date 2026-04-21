#!/usr/bin/env python3
"""Debug script to test Ecoinvent API endpoints."""

import asyncio
import aiohttp
import json
import logging
from src.config.ecoinvent_config import get_ecoinvent_credentials

logging.basicConfig(level=logging.DEBUG)
_LOGGER = logging.getLogger(__name__)

async def test_endpoints():
    """Test different API endpoints to find the correct search format."""
    
    client_id, client_secret = get_ecoinvent_credentials()
    
    # First authenticate
    AUTH_URL = "https://sso.ecoinvent.org/realms/ecoinvent/protocol/openid-connect/token"
    async with aiohttp.ClientSession() as session:
        auth = aiohttp.BasicAuth(client_id, client_secret)
        data = {"grant_type": "client_credentials"}
        
        async with session.post(AUTH_URL, data=data, auth=auth) as resp:
            token_data = await resp.json()
            access_token = token_data["access_token"]
            _LOGGER.info(f"✓ Authentication successful")
    
    # Now test different endpoints
    API_BASE = "https://api.ecoinvent.org"
    headers = {"Authorization": f"Bearer {access_token}"}
    proxy_term = "market for communication router"
    
    test_cases = [
        # Test 1: Original endpoint with activity parameter
        {
            "name": "GET /v3/datasets with activity param",
            "method": "GET",
            "url": f"{API_BASE}/v3/datasets",
            "params": {"activity": proxy_term}
        },
        # Test 2: Search endpoint (POST) with name
        {
            "name": "POST /v3/datasets/search with name",
            "method": "POST",
            "url": f"{API_BASE}/v3/datasets/search",
            "params": None,
            "json": {"name": proxy_term}
        },
        # Test 3: Search endpoint (POST) with query
        {
            "name": "POST /v3/datasets/search with query",
            "method": "POST",
            "url": f"{API_BASE}/v3/datasets/search",
            "params": None,
            "json": {"query": proxy_term}
        },
        # Test 4: Search endpoint (GET) with query param
        {
            "name": "GET /v3/datasets/search with query param",
            "method": "GET",
            "url": f"{API_BASE}/v3/datasets/search",
            "params": {"query": proxy_term}
        },
        # Test 5: List datasets endpoint (no search)
        {
            "name": "GET /v3/datasets (no params)",
            "method": "GET",
            "url": f"{API_BASE}/v3/datasets",
            "params": None
        },
    ]
    
    async with aiohttp.ClientSession() as session:
        for test in test_cases:
            try:
                _LOGGER.info(f"\n📋 Testing: {test['name']}")
                _LOGGER.info(f"   URL: {test['url']}")
                if test.get('params'):
                    _LOGGER.info(f"   Params: {test['params']}")
                if test.get('json'):
                    _LOGGER.info(f"   JSON: {test['json']}")
                
                if test['method'] == 'GET':
                    async with session.get(test['url'], headers=headers, params=test.get('params')) as resp:
                        _LOGGER.info(f"   Status: {resp.status}")
                        if resp.status == 200:
                            data = await resp.json()
                            _LOGGER.info(f"   ✓ Success! Response keys: {list(data.keys())}")
                            if "data" in data:
                                _LOGGER.info(f"   Items returned: {len(data.get('data', []))}")
                                if data.get('data'):
                                    _LOGGER.info(f"   First item: {json.dumps(data['data'][0], indent=2)[:200]}")
                        else:
                            text = await resp.text()
                            _LOGGER.info(f"   ✗ Error: {text[:200]}")
                
                elif test['method'] == 'POST':
                    async with session.post(test['url'], headers=headers, json=test.get('json')) as resp:
                        _LOGGER.info(f"   Status: {resp.status}")
                        if resp.status == 200:
                            data = await resp.json()
                            _LOGGER.info(f"   ✓ Success! Response keys: {list(data.keys())}")
                            if "data" in data:
                                _LOGGER.info(f"   Items returned: {len(data.get('data', []))}")
                                if data.get('data'):
                                    _LOGGER.info(f"   First item: {json.dumps(data['data'][0], indent=2)[:200]}")
                        else:
                            text = await resp.text()
                            _LOGGER.info(f"   ✗ Error: {text[:200]}")
                        
            except Exception as e:
                _LOGGER.error(f"   ✗ Exception: {e}")

if __name__ == "__main__":
    asyncio.run(test_endpoints())

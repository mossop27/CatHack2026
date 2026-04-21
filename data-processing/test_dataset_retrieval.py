#!/usr/bin/env python3
"""Test dataset retrieval with indicator_ids parameter."""

import asyncio
import aiohttp
import json
import logging
from src.config.ecoinvent_config import get_ecoinvent_credentials

logging.basicConfig(level=logging.INFO, format='%(message)s')
_LOGGER = logging.getLogger(__name__)

async def test_dataset_retrieval():
    """Test different formats for indicator_ids parameter."""
    
    client_id, client_secret = get_ecoinvent_credentials()
    
    # Authenticate
    AUTH_URL = "https://sso.ecoinvent.org/realms/ecoinvent/protocol/openid-connect/token"
    async with aiohttp.ClientSession() as session:
        auth = aiohttp.BasicAuth(client_id, client_secret)
        data = {"grant_type": "client_credentials"}
        
        async with session.post(AUTH_URL, data=data, auth=auth) as resp:
            token_data = await resp.json()
            access_token = token_data["access_token"]
    
    API_BASE = "https://api.ecoinvent.org"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # Get a sample dataset ID
    _LOGGER.info("Searching for a sample dataset...")
    async with aiohttp.ClientSession() as session:
        url = f"{API_BASE}/v0/datasets"
        params = {"query": "market for router", "limit": 1}
        
        async with session.get(url, headers=headers, params=params) as resp:
            search_data = await resp.json()
            dataset_id = search_data.get('results', [{}])[0].get('id')
            
            if not dataset_id:
                _LOGGER.error("Could not find a dataset")
                return
            
            _LOGGER.info(f"Found dataset ID: {dataset_id}")
    
    # Get the climate indicator ID
    _LOGGER.info("\nGetting climate indicator...")
    indicator_id = 694  # From previous test, but let's verify
    
    # Test different ways to pass indicator_ids
    test_cases = [
        {
            "name": "indicator_ids as integer",
            "params": {"indicator_ids": 694}
        },
        {
            "name": "indicator_ids as string",
            "params": {"indicator_ids": "694"}
        },
        {
            "name": "indicator_ids as comma-separated",
            "params": {"indicator_ids": "694"}
        },
        {
            "name": "repeated indicator_ids param",
            # Will test with special handling
            "params": None
        },
    ]
    
    _LOGGER.info(f"\nTesting dataset retrieval for dataset {dataset_id}...")
    
    async with aiohttp.ClientSession() as session:
        for test in test_cases:
            _LOGGER.info(f"\n📝 Test: {test['name']}")
            
            url = f"{API_BASE}/v0/datasets/{dataset_id}"
            
            if test['name'] == "repeated indicator_ids param":
                # For repeated params, we need to construct the URL manually
                url_with_params = f"{url}?indicator_ids=694"
                _LOGGER.info(f"   URL: {url_with_params}")
                async with session.get(url_with_params, headers=headers) as resp:
                    _LOGGER.info(f"   Status: {resp.status}")
                    if resp.status != 200:
                        text = await resp.text()
                        _LOGGER.info(f"   Error: {text[:300]}")
                    else:
                        data = await resp.json()
                        _LOGGER.info(f"   ✓ Success!")
            else:
                _LOGGER.info(f"   Params: {test['params']}")
                async with session.get(url, headers=headers, params=test['params']) as resp:
                    _LOGGER.info(f"   Status: {resp.status}")
                    if resp.status != 200:
                        text = await resp.text()
                        _LOGGER.info(f"   Error: {text[:300]}")
                    else:
                        data = await resp.json()
                        _LOGGER.info(f"   ✓ Success!")
                        if "impact_scores" in data:
                            _LOGGER.info(f"   Impact scores: {data['impact_scores']}")

if __name__ == "__main__":
    asyncio.run(test_dataset_retrieval())

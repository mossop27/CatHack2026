#!/usr/bin/env python3
"""Test dataset search and indicators endpoints."""

import asyncio
import aiohttp
import json
import logging
from src.config.ecoinvent_config import get_ecoinvent_credentials

logging.basicConfig(level=logging.INFO, format='%(message)s')
_LOGGER = logging.getLogger(__name__)

async def test_search_and_indicators():
    """Test searching for datasets and getting their indicators."""
    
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
    
    # Test search
    query = "market for communication router"
    _LOGGER.info(f"\n🔍 Searching for: '{query}'")
    
    async with aiohttp.ClientSession() as session:
        url = f"{API_BASE}/v0/datasets"
        params = {"query": query, "limit": 5}
        
        async with session.get(url, headers=headers, params=params) as resp:
            search_data = await resp.json()
            _LOGGER.info(f"✓ Search response status: {resp.status}")
            _LOGGER.info(f"  Total results: {search_data.get('total')}")
            _LOGGER.info(f"  Returned results: {len(search_data.get('results', []))}")
            
            results = search_data.get('results', [])
            if results:
                dataset = results[0]
                _LOGGER.info(f"\n📊 First result:")
                _LOGGER.info(f"  ID: {dataset.get('id')}")
                _LOGGER.info(f"  Activity: {dataset.get('activity')}")
                _LOGGER.info(f"  Product: {dataset.get('product')}")
                _LOGGER.info(f"  Geography: {dataset.get('geography')}")
                _LOGGER.info(f"  Version: {dataset.get('version')}")
                _LOGGER.info(f"  System model: {dataset.get('system_model')}")
                
                # Now try to get indicators for this dataset
                dataset_id = dataset.get('id')
                _LOGGER.info(f"\n📈 Getting indicators for dataset {dataset_id}...")
                
                # Try different indicator endpoint paths
                test_paths = [
                    f"/v0/datasets/{dataset_id}/indicators",
                    f"/v0/indicators",
                ]
                
                for path in test_paths:
                    url = f"{API_BASE}{path}"
                    _LOGGER.info(f"\n  Trying: {path}")
                    
                    params_for_indicators = {}
                    if "indicators" in path and "{dataset_id}" not in path:
                        params_for_indicators = {"dataset": dataset_id}
                    
                    async with session.get(url, headers=headers, params=params_for_indicators) as resp:
                        _LOGGER.info(f"    Status: {resp.status}")
                        if resp.status == 200:
                            ind_data = await resp.json()
                            _LOGGER.info(f"    ✓ SUCCESS!")
                            _LOGGER.info(f"    Response keys: {list(ind_data.keys())}")
                            if "results" in ind_data:
                                _LOGGER.info(f"    Results: {ind_data['results'][:200]}")
                            else:
                                _LOGGER.info(f"    Data: {json.dumps(ind_data, indent=2)[:500]}")
                        else:
                            text = await resp.text()
                            _LOGGER.info(f"    Error: {text[:200]}")

if __name__ == "__main__":
    asyncio.run(test_search_and_indicators())

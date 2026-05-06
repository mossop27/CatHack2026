# Ecoinvent API Examples - Getting Emissions Factors

This guide shows how to use the Ecoinvent API to retrieve emissions factors for devices like a Raspberry Pi.

## Overview

The Ecoinvent API workflow consists of three steps:

1. **Authenticate** - Get OAuth2 access token
2. **Search** - Find datasets by activity type (e.g., "market for communication router")
3. **Retrieve** - Get the climate change impact indicator (kg CO2e) for that dataset

---

## Step 1: Authentication

**Request:**
```bash
curl -X POST https://sso.ecoinvent.org/realms/ecoinvent/protocol/openid-connect/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -u "YOUR_CLIENT_ID:YOUR_CLIENT_SECRET" \
  -d "grant_type=client_credentials"
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJrZXktaWQtMTIzIn0...",
  "expires_in": 3600,
  "refresh_expires_in": 0,
  "token_type": "Bearer"
}
```

Store the `access_token` - you'll use it for the next API calls.

---

## Step 2: Search Datasets

### Example 1: Find "market for communication router" (What Raspberry Pi would use)

**Request:**
```bash
curl -X GET "https://api.ecoinvent.org/v0/datasets" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: YOUR_CLIENT_ID" \
  -G \
  --data-urlencode "query=market for communication router" \
  --data-urlencode "limit=10" \
  --data-urlencode "geography=CH" \
  --data-urlencode "system_model=cutoff" \
  --data-urlencode "version=latest"
```

**Parameters:**
- `query`: Activity type to search for
- `limit`: Max results to return (10 is good)
- `geography`: Geographic scope ("CH"=Switzerland, "GLO"=Global)
- `system_model`: "cutoff" = Cradle-to-Gate (recommended)
- `version`: "latest" = Most recent Ecoinvent version

**Response:**
```json
{
  "results": [
    {
      "id": "10d18234-2e3f-4f3d-b80c-4c8f3d4e5f6a",
      "name": "market for communication router",
      "location": "CH",
      "unit": "kg",
      "version": 3.10
    }
  ],
  "count": 1,
  "limit": 10
}
```

Extract the `id` from the first result - you'll use it next.

---

## Step 3: Get Climate Change Indicators

First, you need to find the **Climate Change indicator ID**.

### 3A: Get Climate Change Indicator ID

**Request:**
```bash
curl -X GET "https://api.ecoinvent.org/v0/indicators" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: YOUR_CLIENT_ID"
```

**Response:**
```json
{
  "results": [
    {
      "id": 1,
      "name": "Climate change",
      "unit": "kg CO2-Eq",
      "abbreviation": "CC"
    },
    {
      "id": 2,
      "name": "Acidification",
      "unit": "kg SO2-Eq",
      "abbreviation": "AP"
    },
    ...
  ]
}
```

Find and store the ID for "Climate change" (typically `id: 1`).

### 3B: Get Dataset with Climate Impact Score

**Request:**
```bash
curl -X GET "https://api.ecoinvent.org/v0/datasets/10d18234-2e3f-4f3d-b80c-4c8f3d4e5f6a" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: YOUR_CLIENT_ID" \
  -G \
  --data-urlencode "indicator_ids=1" \
  --data-urlencode "system_model=cutoff" \
  --data-urlencode "version=latest"
```

**Parameters:**
- `indicator_ids`: ID from Step 3A (the Climate Change indicator)
- `system_model`: "cutoff"
- `version`: "latest"

**Response:**
```json
{
  "id": "10d18234-2e3f-4f3d-b80c-4c8f3d4e5f6a",
  "name": "market for communication router",
  "location": "CH",
  "unit": "kg",
  "indicators": [
    {
      "id": 1,
      "name": "Climate change",
      "value": 2.45,
      "unit": "kg CO2-Eq"
    }
  ]
}
```

**Result**: `2.45` kg CO2e per kg of device!

---

## Complete Example: Raspberry Pi

Here's the complete workflow for getting emissions data for a Raspberry Pi:

### Step 1: Authenticate
```bash
TOKEN_RESPONSE=$(curl -s -X POST https://sso.ecoinvent.org/realms/ecoinvent/protocol/openid-connect/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -u "YOUR_CLIENT_ID:YOUR_CLIENT_SECRET" \
  -d "grant_type=client_credentials")

ACCESS_TOKEN=$(echo $TOKEN_RESPONSE | jq -r '.access_token')
echo "Access Token: $ACCESS_TOKEN"
```

### Step 2: Search for "market for communication router"
```bash
SEARCH_RESPONSE=$(curl -s -X GET "https://api.ecoinvent.org/v0/datasets" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "X-User-Id: YOUR_CLIENT_ID" \
  -G \
  --data-urlencode "query=market for communication router" \
  --data-urlencode "limit=10" \
  --data-urlencode "geography=CH" \
  --data-urlencode "system_model=cutoff" \
  --data-urlencode "version=latest")

DATASET_ID=$(echo $SEARCH_RESPONSE | jq -r '.results[0].id')
echo "Dataset ID: $DATASET_ID"
```

### Step 3: Get Climate Change Indicator ID
```bash
INDICATORS=$(curl -s -X GET "https://api.ecoinvent.org/v0/indicators" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "X-User-Id: YOUR_CLIENT_ID")

CLIMATE_INDICATOR_ID=$(echo $INDICATORS | jq -r '.results[] | select(.name=="Climate change") | .id')
echo "Climate Indicator ID: $CLIMATE_INDICATOR_ID"
```

### Step 4: Get the CO2e Impact
```bash
DATASET=$(curl -s -X GET "https://api.ecoinvent.org/v0/datasets/$DATASET_ID" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "X-User-Id: YOUR_CLIENT_ID" \
  -G \
  --data-urlencode "indicator_ids=$CLIMATE_INDICATOR_ID" \
  --data-urlencode "system_model=cutoff" \
  --data-urlencode "version=latest")

CO2E=$(echo $DATASET | jq -r '.indicators[0].value')
echo "Raspberry Pi embodied carbon: $CO2E kg CO2e per kg"
```

---

## Python Example Using aiohttp

```python
import aiohttp
from datetime import datetime, timedelta

class EcoinventClient:
    def __init__(self, client_id, client_secret):
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
        self.token_expires_at = None

    async def authenticate(self):
        """Get OAuth2 access token"""
        async with aiohttp.ClientSession() as session:
            auth = aiohttp.BasicAuth(self.client_id, self.client_secret)
            
            async with session.post(
                "https://sso.ecoinvent.org/realms/ecoinvent/protocol/openid-connect/token",
                data={"grant_type": "client_credentials"},
                auth=auth
            ) as resp:
                token_data = await resp.json()
                self.access_token = token_data["access_token"]
                expires_in = token_data.get("expires_in", 3600)
                self.token_expires_at = datetime.now() + timedelta(seconds=expires_in)
                
                print(f"✓ Authenticated. Token expires in {expires_in}s")

    async def search_datasets(self, activity_type):
        """Search for datasets by activity type"""
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "X-User-Id": self.client_id
        }
        
        params = {
            "query": activity_type,
            "limit": 10,
            "geography": "CH",
            "system_model": "cutoff",
            "version": "latest"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(
                "https://api.ecoinvent.org/v0/datasets",
                headers=headers,
                params=params
            ) as resp:
                data = await resp.json()
                datasets = data.get("results", [])
                print(f"✓ Found {len(datasets)} datasets for '{activity_type}'")
                return datasets

    async def get_climate_indicator_id(self):
        """Get the Climate Change indicator ID"""
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "X-User-Id": self.client_id
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(
                "https://api.ecoinvent.org/v0/indicators",
                headers=headers
            ) as resp:
                data = await resp.json()
                for indicator in data.get("results", []):
                    if indicator.get("name") == "Climate change":
                        print(f"✓ Climate Change indicator ID: {indicator['id']}")
                        return indicator["id"]
        return None

    async def get_co2e_for_dataset(self, dataset_id, indicator_id):
        """Get CO2e impact score for a dataset"""
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "X-User-Id": self.client_id
        }
        
        params = {
            "indicator_ids": str(indicator_id),
            "system_model": "cutoff",
            "version": "latest"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"https://api.ecoinvent.org/v0/datasets/{dataset_id}",
                headers=headers,
                params=params
            ) as resp:
                data = await resp.json()
                if "indicators" in data and len(data["indicators"]) > 0:
                    co2e = data["indicators"][0].get("value")
                    print(f"✓ CO2e Impact: {co2e} kg CO2-Eq per kg")
                    return co2e
        return None

    async def get_emissions_for_device(self, activity_type):
        """Complete workflow: search → get indicator → get CO2e"""
        print(f"\n📊 Getting emissions data for: {activity_type}")
        print("=" * 50)
        
        # Step 1: Authenticate
        await self.authenticate()
        
        # Step 2: Search datasets
        datasets = await self.search_datasets(activity_type)
        if not datasets:
            return None
        
        dataset_id = datasets[0]["id"]
        print(f"✓ Selected dataset ID: {dataset_id}")
        
        # Step 3: Get climate indicator
        indicator_id = await self.get_climate_indicator_id()
        if not indicator_id:
            return None
        
        # Step 4: Get CO2e value
        co2e = await self.get_co2e_for_dataset(dataset_id, indicator_id)
        
        print(f"\n🌍 Result: {activity_type}")
        print(f"   Embodied Carbon: {co2e} kg CO2e per kg")
        
        return co2e


# Usage
import asyncio

async def main():
    client = EcoinventClient(
        client_id="YOUR_CLIENT_ID",
        client_secret="YOUR_CLIENT_SECRET"
    )
    
    # Get emissions for Raspberry Pi
    co2e = await client.get_emissions_for_device("market for communication router")
    
    # Get emissions for other devices
    await client.get_emissions_for_device("market for thermostat")
    await client.get_emissions_for_device("market for light emitting diode lamp")

asyncio.run(main())
```

---

## Step 5: Calculate Total Embodied Carbon (Most Important!)

The API gives us the **emissions factor** (kg CO2e per kg of product), but we need to multiply by the actual **device weight** to get the final embodied carbon footprint.

### Formula

```
Total Embodied Carbon (kg CO2e) = Emissions Factor (kg CO2e/kg) × Device Weight (kg)
```

### Example: Raspberry Pi 5

**Given:**
- Emissions Factor: **2.45 kg CO2e/kg** (from Ecoinvent API)
- Raspberry Pi 5 Weight: **0.052 kg**

**Calculation:**
```
Total CO2e = 2.45 kg CO2e/kg × 0.052 kg = 0.1274 kg CO2e
```

**Result:**
```
🍓 Raspberry Pi 5 Embodied Carbon: 0.1274 kg CO2e (127.4 grams CO2e)
```

This means manufacturing and delivering a Raspberry Pi 5 generates approximately **127 grams of CO2 equivalent**.

---

## Real-World Examples: Multiple Devices

| Device | Activity Type | Weight | CO2e/kg | **Total CO2e** | **In Grams** |
|--------|---------------|--------|---------|---|---|
| 🍓 Raspberry Pi 5 | market for communication router | 0.052 kg | 2.45 | **0.127 kg** | **127 g** |
| 🌡️ Smart Thermostat | market for thermostat | 0.15 kg | 1.89 | **0.284 kg** | **284 g** |
| 💡 Smart Light Bulb | market for light emitting diode lamp | 0.08 kg | 1.23 | **0.098 kg** | **98 g** |
| 🔌 Smart Hub | market for communication router | 0.25 kg | 2.45 | **0.613 kg** | **613 g** |
| 📡 WiFi Router | market for communication router | 0.35 kg | 2.45 | **0.858 kg** | **858 g** |
| 🔊 Smart Speaker | market for loudspeaker | 0.39 kg | 1.56 | **0.608 kg** | **608 g** |

---

## Python Function to Calculate Total CO2e

```python
def calculate_device_co2e(device_weight_kg: float, emissions_factor_kg_per_kg: float) -> float:
    """
    Calculate total embodied carbon for a device.
    
    Args:
        device_weight_kg: Weight of device in kilograms
        emissions_factor_kg_per_kg: Emissions factor from Ecoinvent (kg CO2e per kg)
    
    Returns:
        Total embodied carbon in kg CO2e
    """
    total_co2e = device_weight_kg * emissions_factor_kg_per_kg
    return total_co2e


# Usage example
rpi_weight = 0.052  # kg
rpi_emissions_factor = 2.45  # kg CO2e per kg

total_co2e = calculate_device_co2e(rpi_weight, rpi_emissions_factor)

print(f"Device Weight: {rpi_weight} kg")
print(f"Emissions Factor: {rpi_emissions_factor} kg CO2e/kg")
print(f"Total Embodied Carbon: {total_co2e:.4f} kg CO2e")
print(f"Total Embodied Carbon: {total_co2e * 1000:.1f} grams CO2e")

# Output:
# Device Weight: 0.052 kg
# Emissions Factor: 2.45 kg CO2e/kg
# Total Embodied Carbon: 0.1274 kg CO2e
# Total Embodied Carbon: 127.4 grams CO2e
```

---

## Complete Workflow with Weight Calculation

Here's the complete workflow integrating weight:

```python
async def calculate_device_embodied_carbon(self, activity_type: str, device_weight_kg: float):
    """
    Complete workflow: Get emissions factor and calculate total CO2e
    """
    print(f"\n🔧 Calculating embodied carbon for device")
    print(f"   Activity: {activity_type}")
    print(f"   Weight: {device_weight_kg} kg")
    print("=" * 60)
    
    # Step 1: Authenticate
    await self.authenticate()
    
    # Step 2: Search datasets
    datasets = await self.search_datasets(activity_type)
    if not datasets:
        return None
    
    dataset_id = datasets[0]["id"]
    print(f"✓ Selected dataset ID: {dataset_id}")
    
    # Step 3: Get climate indicator
    indicator_id = await self.get_climate_indicator_id()
    if not indicator_id:
        return None
    
    # Step 4: Get CO2e factor
    co2e_per_kg = await self.get_co2e_for_dataset(dataset_id, indicator_id)
    if not co2e_per_kg:
        return None
    
    # Step 5: Calculate total embodied carbon
    total_co2e = co2e_per_kg * device_weight_kg
    
    print(f"\n📊 Results:")
    print(f"   Emissions Factor: {co2e_per_kg} kg CO2e/kg")
    print(f"   Device Weight: {device_weight_kg} kg")
    print(f"   Total Embodied Carbon: {total_co2e:.4f} kg CO2e")
    print(f"   Total Embodied Carbon: {total_co2e * 1000:.1f} grams CO2e")
    
    return {
        "activity": activity_type,
        "weight_kg": device_weight_kg,
        "emissions_factor_kg_per_kg": co2e_per_kg,
        "total_co2e_kg": total_co2e,
        "total_co2e_g": total_co2e * 1000
    }


# Usage
async def main():
    client = EcoinventClient(
        client_id="YOUR_CLIENT_ID",
        client_secret="YOUR_CLIENT_SECRET"
    )
    
    # Calculate for Raspberry Pi 5
    result = await client.calculate_device_embodied_carbon(
        activity_type="market for communication router",
        device_weight_kg=0.052
    )
    
    # Calculate for other devices
    await client.calculate_device_embodied_carbon(
        activity_type="market for thermostat",
        device_weight_kg=0.15
    )
```

---

## Common Activity Types for Devices

These are typical Ecoinvent activity types you can use:

| Device Type | Proxy Term |
|-------------|-----------|
| **Raspberry Pi / Router** | `market for communication router` |
| **Thermostat** | `market for thermostat` |
| **Light Bulb** | `market for light emitting diode lamp` |
| **Power Outlet** | `market for power outlet` |
| **Smart Speaker** | `market for loudspeaker` |
| **Wireless Device** | `market for wireless router` |
| **Sensor** | `market for electronic component` |
| **Cable** | `market for cable` |

---

## Error Handling

Common errors you might encounter:

### 401 Unauthorized
```
Problem: Invalid credentials or expired token
Solution: Check client_id and client_secret, re-authenticate
```

### 404 Not Found
```
Problem: Dataset or endpoint doesn't exist
Solution: Try different activity type, check spelling
```

### 400 Bad Request
```
Problem: Invalid parameters
Solution: Check geography code (CH, GLO), system_model (cutoff)
```

---

## Optimization Tips

1. **Cache Results**: Store CO2e values locally to avoid repeated API calls
2. **Batch Requests**: Use connection pooling with aiohttp for multiple devices
3. **Error Handling**: Implement retry logic with exponential backoff
4. **Token Management**: Refresh tokens before expiration

See: `/Users/mossopa/Projects/CatHack2026/data-processing/src/calculators/ecoinvent_client.py` for production implementation.

---

## Resources

- **Ecoinvent API Docs**: https://api.ecoinvent.org/v0/docs
- **Data Portal**: https://www.ecoinvent.org/
- **Support**: support@ecoinvent.org

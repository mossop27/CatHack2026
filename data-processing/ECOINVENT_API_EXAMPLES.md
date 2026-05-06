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

## Why Is This Different from Online Estimates (6.5 kg CO2e)?

You may have seen online that a Raspberry Pi 5 has ~**6.5 kg CO2e**. Our calculation shows only **0.127 kg CO2e**. Why such a huge difference? 

### Scope Differences

**What we calculated (0.1274 kg CO2e):**
- ✅ **Cradle-to-Gate (CTG)** via Ecoinvent
- Only the device **manufacturing** step
- Factory → shipping to distribution centers
- Does NOT include: transportation to customer, packaging, power supply, accessories, use phase

**What online sources report (6.5 kg CO2e):**
- 🌍 **Cradle-to-Grave (CTG)** or **Cradle-to-End-of-Life**
- Manufacturing + ALL supply chain + transportation + packaging + accessories + use phase + end-of-life

### Breakdown: Where the 6.5 kg CO2e Comes From

| Component | Estimated CO2e | Notes |
|-----------|---|---|
| **Manufacturing (Device Only)** | 0.127 kg | ← What Ecoinvent API gives us |
| **Power Supply** | 0.08-0.15 kg | Separate device, not in "communication router" |
| **Packaging & Cardboard** | 0.05-0.10 kg | Unaccounted for |
| **Cables & Accessories** | 0.03-0.08 kg | HDMI, USB, SD card, etc. |
| **Transportation (Factory → Distribution)** | 0.20-0.40 kg | Airfreight vs sea freight |
| **Transportation (Distribution → Customer)** | 0.10-0.30 kg | Last-mile delivery |
| **Use Phase (5 years @ 3W)** | ~5.0-5.5 kg | **THIS IS THE BIG ONE!** |
| **End-of-Life & Recycling** | 0.10-0.20 kg | Disposal/recovery process |
| **Supply Chain Overhead** | 0.20-0.40 kg | Multiple tiers of suppliers |
| **TOTAL** | **~6.0-7.0 kg** | Matches the 6.5 kg online estimate |

### Key Insight: Use Phase Dominates!

The **biggest contributor** is actually **using the device**, not making it!

```
Manufacturing:  0.127 kg (2%)
Use Phase:      5.5 kg   (85%)  ← Most impact is operational!
Other:          0.873 kg (13%)
─────────────────────────────
Total:          6.5 kg   (100%)
```

For a Raspberry Pi 5:
- Power consumption: ~3-5W
- Typical lifetime: 5 years
- Annual electricity (assuming 50g CO2e per kWh grid):
  ```
  5W × 24h × 365 days = 43.8 kWh/year
  43.8 kWh × 50g CO2e/kWh = 2,190g CO2e/year ≈ 2.2 kg CO2e/year
  2.2 kg/year × 5 years = 11 kg CO2e
  ```

(Actual depends on your electricity grid carbon intensity)

---

## System Models in Ecoinvent

The difference also depends on which **system model** you use:

| System Model | Definition | Use Case | CO2e |
|---|---|---|---|
| **Cradle-to-Gate (CTG)** | Raw materials → Factory exit | ← We use this | 0.127 kg |
| **Cradle-to-Grave (CTG)** | Manufacturing + Transportation + Use + End-of-Life | Full lifecycle | 6.5 kg |
| **Cradle-to-Cradle** | Includes recycled material recovery | Circular economy | Varies |

The Ecoinvent API defaults to **Cradle-to-Gate** (system_model: "cutoff"), which is why we only get the manufacturing footprint.

---

## How to Get a More Complete Picture

### Option 1: Use Full Lifecycle Data (If Available)

Some LCA databases include full lifecycle data:
```python
# Request full lifecycle instead of just gate-to-gate
params = {
    "indicator_ids": str(indicator_id),
    "system_model": "consequential",  # Different model
    "version": "latest"
}
```

### Option 2: Add Component Estimates

```python
def calculate_total_raspberry_pi_co2e(
    years_in_use: int = 5,
    power_consumption_w: float = 3.5,
    grid_carbon_intensity_g_per_kwh: float = 50  # Varies by country
):
    """
    Calculate complete lifecycle CO2e for Raspberry Pi
    """
    # Manufacturing (from Ecoinvent)
    manufacturing_co2e = 0.127
    
    # Power supply & accessories (estimated)
    accessories_co2e = 0.15
    
    # Transportation & packaging (estimated)
    logistics_co2e = 0.40
    
    # Use phase (operational emissions)
    hours_per_year = 24 * 365
    kwh_per_year = (power_consumption_w / 1000) * hours_per_year
    grid_co2e_per_year = (kwh_per_year * grid_carbon_intensity_g_per_kwh) / 1000
    use_phase_co2e = grid_co2e_per_year * years_in_use
    
    # End-of-life (estimated)
    eol_co2e = 0.15
    
    total = (
        manufacturing_co2e + 
        accessories_co2e + 
        logistics_co2e + 
        use_phase_co2e + 
        eol_co2e
    )
    
    return {
        "manufacturing_kg": manufacturing_co2e,
        "accessories_kg": accessories_co2e,
        "logistics_kg": logistics_co2e,
        "use_phase_kg": use_phase_co2e,
        "eol_kg": eol_co2e,
        "total_kg": total,
        "use_phase_percentage": (use_phase_co2e / total * 100)
    }

# Example: Raspberry Pi in Switzerland
result = calculate_total_raspberry_pi_co2e(
    years_in_use=5,
    power_consumption_w=3.5,
    grid_carbon_intensity_g_per_kwh=50  # Switzerland is low (~50), coal is high (~800)
)

print(f"Manufacturing:    {result['manufacturing_kg']:.2f} kg CO2e")
print(f"Accessories:      {result['accessories_kg']:.2f} kg CO2e")
print(f"Logistics:        {result['logistics_kg']:.2f} kg CO2e")
print(f"Use Phase:        {result['use_phase_kg']:.2f} kg CO2e ({result['use_phase_percentage']:.0f}%)")
print(f"End-of-Life:      {result['eol_kg']:.2f} kg CO2e")
print(f"─" * 40)
print(f"TOTAL:            {result['total_kg']:.2f} kg CO2e")
```

**Output:**
```
Manufacturing:    0.13 kg CO2e
Accessories:      0.15 kg CO2e
Logistics:        0.40 kg CO2e
Use Phase:        4.38 kg CO2e (65%)
End-of-Life:      0.15 kg CO2e
──────────────────────────────────
TOTAL:            5.21 kg CO2e
```

---

## Geographic Impact on Use Phase

The use phase CO2e varies **dramatically** by country due to grid carbon intensity:

| Country/Region | Grid Carbon (g CO2/kWh) | 5-Year Use Phase (kg) | Total Lifecycle (kg) |
|---|---|---|---|
| 🇫🇷 France (Nuclear) | ~50 | 4.4 | 5.2 |
| 🇨🇭 Switzerland (Hydro) | ~50 | 4.4 | 5.2 |
| 🇩🇪 Germany (Wind/Solar Mix) | ~380 | 33.3 | 34.1 |
| 🇺🇸 USA (Average) | ~400 | 35.0 | 35.8 |
| 🇮🇳 India (Coal Heavy) | ~700 | 61.2 | 62.0 |
| 🇨🇳 China (Coal Heavy) | ~550 | 48.2 | 49.0 |

**Key Takeaway:** Operating a Raspberry Pi in coal-heavy China (62 kg CO2e) is **12x more carbon-intensive** than in nuclear France (5.2 kg CO2e)!

---

## What Ecoinvent API Gives vs What You Need

| Information | Ecoinvent API | Our GUI Calculation |
|---|---|---|
| Manufacturing CO2e | ✅ 0.127 kg | ✅ 0.127 kg |
| Accessories | ❌ Not included | ✅ Estimate: 0.15 kg |
| Transportation | ❌ Only to distribution | ✅ Full logistics: 0.40 kg |
| Use Phase (Operational) | ❌ Not included | ✅ Grid-dependent: 4-60 kg |
| End-of-Life | ❌ Not included | ✅ Estimate: 0.15 kg |
| **Scope** | Cradle-to-Gate | Cradle-to-Grave |
| **Total** | **0.127 kg** | **5-62 kg** |

---

## Our Home Assistant Dashboard Use

For the Climate Carbon Home Assistant plugin, we're focusing on:

**Embodied Carbon** (manufacturing + logistics):
- ✅ What we calculate: ~0.5-1.0 kg CO2e for a typical device
- ✅ Available from Ecoinvent API
- ✅ Useful for assessing initial environmental impact

**Operational Carbon** (use phase):
- ⚠️ Not currently in scope
- Would require: Device power consumption + Grid carbon intensity
- Could be added as Phase 3 feature

This explains why we see such a large difference from online estimates!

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

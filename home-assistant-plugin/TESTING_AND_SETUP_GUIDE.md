# Climate Carbon Phase 2 - Testing & Setup Guide

## Quick Start

### Prerequisites

- Home Assistant running (Docker or bare metal)
- Python 3.9+
- Ecoinvent API credentials
- Devices CSV file

### Installation Steps

#### Step 1: Copy Component to Home Assistant

```bash
# Copy the custom component
cp -r /Users/mossopa/Projects/CatHack2026/home-assistant-plugin/custom_components/climate_carbon \
  ~/.homeassistant/custom_components/

# Or if using Docker:
docker cp climate_carbon homeassistant:/config/custom_components/
```

#### Step 2: Configure Credentials

In Home Assistant, go to **Settings → Devices & Services → Create Integration**

Search for "Climate Carbon" and follow the setup wizard:
1. Enter Ecoinvent Client ID
2. Enter Ecoinvent Client Secret
3. (Optional) Set location (default: Switzerland)

Or manually in `configuration.yaml`:
```yaml
climate_carbon:
  name: "My Home Carbon"
  location: "Switzerland"
```

And in `secrets.yaml`:
```yaml
ecoinvent_client_id: "your-client-id"
ecoinvent_client_secret: "your-client-secret"
```

#### Step 3: Restart Home Assistant

```bash
# If Docker:
docker restart homeassistant

# Or in UI: Settings → System → Restart Home Assistant
```

#### Step 4: Create Dashboard

1. Go to **Dashboards**
2. Click **Create Dashboard**
3. Name it "Climate Carbon"
4. Click **Create**
5. Click **Edit Dashboard** (pencil icon)
6. Click **Raw Configuration Editor**
7. Paste content from [lovelace-dashboard.yaml](lovelace-dashboard.yaml)
8. Click **Save**

---

## Running Tests

### Setup Test Environment

```bash
cd /Users/mossopa/Projects/CatHack2026/home-assistant-plugin

# Create virtual environment
python -m venv venv

# Activate
source venv/bin/activate

# Install test dependencies
pip install pytest pytest-asyncio pytest-mock homeassistant
```

### Run All Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=custom_components/climate_carbon tests/

# Run specific test file
pytest tests/test_coordinator.py -v

# Run specific test
pytest tests/test_coordinator.py::test_coordinator_init -v
```

### Run Unit Tests Only

```bash
# Coordinator tests
pytest tests/test_coordinator.py -v

# Services tests
pytest tests/test_services.py -v
```

### Run Integration Tests

```bash
pytest tests/test_integration.py -v
```

### Run with Markers

```bash
# Run only async tests
pytest -m asyncio -v

# Run all except slow tests
pytest -m "not slow" -v
```

---

## Manual Testing

### Test 1: Verify Installation

1. Open Home Assistant
2. Go to **Settings → Devices & Services**
3. Look for "Climate Carbon" in the list
4. Verify integration is enabled

### Test 2: Verify Dashboard

1. Go to **Dashboards**
2. Open "Climate Carbon" dashboard
3. Verify you see 4 cards:
   - Total Devices
   - Total Embodied CO₂
   - With Data
   - Missing Data
4. Verify buttons appear:
   - 📥 Import Devices
   - 🔄 Fetch Emissions

### Test 3: Import Devices

1. Create `/config/devices.csv`:
   ```csv
   name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
   Living Room Hub,Philips,2023-01-15,0.15,0.5,2.0,Hue Bridge,market for communication router
   Bedroom Thermostat,Nest,2022-06-20,0.2,1.0,5.0,Learning Thermostat,market for thermostat
   ```

2. On Dashboard, click **📥 Import Devices**

3. Check notification:
   - ✅ Should see "Imported 2 devices"
   - Metrics should update to show "Total Devices: 2"

4. Verify in Developer Tools:
   - Go to **Settings → Developer Tools → States**
   - Search for `sensor.climate_carbon_device_count`
   - Should show value: 2

### Test 4: Fetch Emissions

1. On Dashboard, click **🔄 Fetch Emissions**

2. Wait for 30 seconds to 2 minutes

3. Check notification:
   - ✅ Should see "Fetched emissions for 2 devices: X.XX kg CO2e total"

4. Verify sensors updated:
   - **Settings → Developer Tools → States**
   - `sensor.climate_carbon_total_embodied_carbon` should show value
   - `sensor.climate_carbon_devices_with_emissions` should show 2

### Test 5: Edit Device

1. Use **Developer Tools → Services**

2. Service: `climate_carbon.update_device`
   ```yaml
   service: climate_carbon.update_device
   data:
     device_id: device_1  # Use actual device ID
     device_weight: 0.20
   ```

3. Click **Call Service**

4. Check notification:
   - ✅ Should see "Updated device..."

### Test 6: Persistence

1. Restart Home Assistant:
   - **Settings → System → Restart Home Assistant**

2. After restart, devices should still be there:
   - Go to Dashboard
   - Verify "Total Devices" still shows correct count

### Test 7: Error Handling

1. Create invalid CSV:
   ```csv
   name,device_manufacturer
   Hub,Philips
   ```

2. Import with invalid CSV

3. Should see error notification:
   - "Missing required columns: device_weight, proxy_term..."

4. Create valid CSV and import successfully

---

## Testing via API

### Using cURL

#### Test Import Service

```bash
curl -X POST http://localhost:8123/api/services/climate_carbon/import_devices_csv \
  -H "Authorization: Bearer YOUR_LONG_LIVED_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "csv_file": "/config/devices.csv"
  }'
```

#### Test Update Service

```bash
curl -X POST http://localhost:8123/api/services/climate_carbon/update_device \
  -H "Authorization: Bearer YOUR_LONG_LIVED_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "device_1",
    "device_weight": 0.20
  }'
```

#### Test Fetch Service

```bash
curl -X POST http://localhost:8123/api/services/climate_carbon/fetch_embodied_emissions \
  -H "Authorization: Bearer YOUR_LONG_LIVED_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

#### Get Long-Lived Token

1. Go to **Settings → Developer Tools → Long-Lived Access Tokens**
2. Click **Create Token**
3. Name it "Testing"
4. Copy token and use in above commands

---

## Automation Testing

### Test Automation Trigger

Create an automation in **Settings → Automations & Scenes → Create Automation**:

```yaml
alias: "Climate Carbon - Test Event"
description: "Test that import event fires"
trigger:
  - platform: event
    event_type: climate_carbon_import_complete
action:
  - service: notify.notify
    data:
      title: "Climate Carbon Event"
      message: "Import complete: {{ trigger.event.data.imported|length }} devices"
```

1. Import devices (triggers the automation)
2. Check notifications

---

## Troubleshooting

### Issue: Component not found

**Solution:**
```bash
# Verify file exists
ls -la ~/.homeassistant/custom_components/climate_carbon/

# Verify __init__.py exists
ls -la ~/.homeassistant/custom_components/climate_carbon/__init__.py

# Restart Home Assistant
```

### Issue: Services not registered

**Solution:**
```bash
# Check logs for errors
docker logs homeassistant | grep "climate_carbon"

# Or in UI: Settings → System → Logs
```

### Issue: Import fails with "File not found"

**Solution:**
```bash
# Verify CSV path
ls -la /config/devices.csv

# Use absolute path: /config/devices.csv
# Not: devices.csv or ~/devices.csv
```

### Issue: Fetch fails with "No data found"

**Solution:**
- Verify proxy_term is correct
- Use one of these standard terms:
  - "market for communication router"
  - "market for thermostat"
  - "market for light emitting diode lamp"
  - "market for power outlet"
  - "market for loudspeaker"

### Issue: 401 Unauthorized

**Solution:**
- Verify Ecoinvent credentials
- Check credentials at: https://accounts.ecoinvent.org/api
- Try regenerating credentials

---

## Performance Testing

### Simulate Many Devices

Create CSV with many devices:

```bash
# Generate 50-device CSV
{
  echo "name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term"
  for i in {1..50}; do
    echo "Device$i,Vendor$i,2023-01-15,0.15,0.5,2.0,Model,market for communication router"
  done
} > /config/devices_large.csv
```

Then test:
1. Import (should complete in <30 seconds)
2. Fetch (should complete in <5 minutes for 50 devices)

Expected performance:
- Import: ~10 devices/second
- Fetch: ~1 device/10 seconds (API rate limited)

---

## Test Coverage Report

To generate coverage report:

```bash
# Install coverage
pip install pytest-cov

# Run tests with coverage
pytest --cov=custom_components/climate_carbon --cov-report=html tests/

# Open report
open htmlcov/index.html
```

Expected coverage targets:
- Coordinator: >80%
- Services: >80%
- Overall: >75%

---

## Continuous Integration (CI)

For automated testing, add to `.github/workflows/test.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: |
          pip install -r home-assistant-plugin/requirements-test.txt
      - name: Run tests
        run: |
          cd home-assistant-plugin
          pytest --cov=custom_components/climate_carbon tests/
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

---

## Next Steps After Testing

✅ **MVP Complete**: Import → Edit → Fetch Workflow

🔄 **Phase 2.5 (Next)**:
- [ ] Device editor UI
- [ ] Progress indicators
- [ ] Better error display
- [ ] CSV template download

🚀 **Phase 3 (Future)**:
- [ ] Auto-location detection
- [ ] Weight estimation
- [ ] Visualizations
- [ ] Recommendations

---

## Support

For issues or questions:
1. Check [PHASE_2_UI_GUIDE.md](PHASE_2_UI_GUIDE.md) for architecture
2. Check [PHASE_2_EXAMPLES.md](PHASE_2_EXAMPLES.md) for usage examples
3. Review test files for implementation details
4. Check Home Assistant logs: **Settings → System → Logs**

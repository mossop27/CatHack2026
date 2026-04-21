# Climate Carbon Phase 2 - Quick Manual Testing & Access Guide

## 🚀 Quick Start - Testing the UI in 5 Minutes

### Step 1: Prepare Your Environment

```bash
# Navigate to the project
cd /Users/mossopa/Projects/CatHack2026

# The component is already built at:
# home-assistant-plugin/custom_components/climate_carbon/
```

### Step 2: Access Home Assistant

1. **Open Home Assistant**
   - URL: `http://homeassistant.local:8123` (or `http://localhost:8123`)
   - If not running, see "Running Home Assistant" section below

2. **Login** with your credentials

### Step 3: Find Climate Carbon Dashboard

1. Click **Dashboards** (left sidebar)
2. Look for "Climate Carbon" dashboard
3. If not there, create it:
   - Click **Create Dashboard**
   - Name: "Climate Carbon"
   - Click **Create**

### Step 4: View the Dashboard

You should see:

```
🌍 Climate Carbon Tracker

┌─────────┬──────────────┬───────────┬──────────────┐
│ Devices │ Total CO₂    │ With Data │ Missing Data │
│    0    │  0 kg CO2e   │     0     │      0       │
└─────────┴──────────────┴───────────┴──────────────┘

┌───────────────────────────────────────────────────┐
│           📥 Import Devices    🔄 Fetch Emissions │
└───────────────────────────────────────────────────┘
```

---

## 📋 Manual Testing Workflow

### Test Scenario 1: Complete End-to-End Workflow

**Duration**: ~3 minutes

#### Setup: Create Test CSV

1. **Create file**: `/config/devices.csv`
   
   On macOS, run in terminal:
   ```bash
   cat > ~/.homeassistant/devices.csv << 'EOF'
   name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
   Living Room Hub,Philips,2023-01-15,0.15,0.5,2.0,Hue Bridge,market for communication router
   Bedroom Thermostat,Nest,2022-06-20,0.2,1.0,5.0,Learning Thermostat,market for thermostat
   Study Light,LIFX,2023-03-10,0.08,0.2,9.0,A19 Bulb,market for light emitting diode lamp
   EOF
   ```

   Or create via Home Assistant file editor:
   - **Settings → System → File Editor**
   - Click **+** to create file
   - Path: `devices.csv`
   - Paste content above

#### Phase 1: Import (30 seconds)

1. On Climate Carbon dashboard, click **📥 Import Devices**
2. **Look for notification** (top right):
   - ✅ "Imported 3 devices" → **Success!**
   - ❌ "File not found" → Check `/config/devices.csv` exists
   - ❌ "Missing columns" → Check CSV header matches exactly

3. **Verify metrics updated**:
   - "Total Devices" should now show: **3**
   - "With Data" should show: **0** (not fetched yet)

#### Phase 2: Fetch Emissions (1-2 minutes)

1. Click **🔄 Fetch Emissions**
2. **Wait** for 30 seconds to 2 minutes
3. **Look for notification**:
   - ✅ "Fetched emissions for 3 devices: ~X.XX kg CO2e" → **Success!**
   - ⏳ Still processing → Wait more
   - ❌ Error with device names → Check proxy_term spelling

4. **Verify metrics updated**:
   - "Total Embodied CO₂" should now show value like **24.5 kg CO2e**
   - "With Data" should show: **3**
   - "Missing Data" should show: **0**

#### Phase 3: Verify Persistence

1. In Home Assistant: **Settings → System → Restart Home Assistant**
2. **Wait** for restart (~30 seconds)
3. **Open Dashboard** again
4. **Verify devices still there**:
   - "Total Devices" = 3
   - "Total CO₂" = same value

---

### Test Scenario 2: Update Device Property

**Duration**: ~1 minute

#### Prerequisites
- Complete "Test Scenario 1" first

#### Test Steps

1. Go to **Settings → Developer Tools → Services**

2. In the service dropdown, select: `climate_carbon.update_device`

3. In the YAML editor, enter:
   ```yaml
   device_id: device_1
   device_weight: 0.18
   ```

4. Click **Call Service**

5. **Look for notification**: "Updated device..."

6. **Verify**: Device weight changed

---

### Test Scenario 3: Error Handling

**Duration**: ~2 minutes

#### Test 3A: Invalid CSV

1. Create `/config/invalid.csv`:
   ```bash
   cat > ~/.homeassistant/invalid.csv << 'EOF'
   name,device_manufacturer
   Hub,Philips
   EOF
   ```

2. Dashboard → **📥 Import Devices** (manually edit to use `invalid.csv`)

3. **Expected**: Error notification about missing columns

#### Test 3B: Invalid Proxy Term

1. Create `/config/test2.csv`:
   ```bash
   cat > ~/.homeassistant/test2.csv << 'EOF'
   name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
   BadDevice,Vendor,2023-01-15,0.15,0.5,2.0,Model,invalid_term_xyz
   EOF
   ```

2. Import the file
3. **Fetch emissions**
4. **Expected**: "No data found for proxy_term" error

---

## 🔧 Running Home Assistant (Local Setup)

### Option A: Docker (Recommended)

```bash
# Start Home Assistant container
docker run -d \
  --name homeassistant \
  --privileged \
  --restart=unless-stopped \
  -e TZ=America/Los_Angeles \
  -v ~/.homeassistant:/config \
  -p 8123:8123 \
  ghcr.io/home-assistant/home-assistant:latest

# View logs
docker logs -f homeassistant

# Stop
docker stop homeassistant

# Start again
docker start homeassistant
```

### Option B: Bare Metal (Python venv)

```bash
# Create venv
python -m venv ~/homeassistant-venv

# Activate
source ~/homeassistant-venv/bin/activate

# Install
pip install homeassistant

# Run
hass -c ~/.homeassistant

# Access at http://localhost:8123
```

---

## 📊 Sensor Metrics Reference

After successfully fetching emissions, you'll see these sensors:

| Sensor | Description | Example Value |
|--------|-------------|----------------|
| `sensor.climate_carbon_device_count` | Total devices imported | `3` |
| `sensor.climate_carbon_total_embodied_carbon` | Sum of all CO₂ | `24.5 kg CO2e` |
| `sensor.climate_carbon_devices_with_emissions` | Devices with data | `3` |
| `sensor.climate_carbon_devices_missing_emissions` | Devices needing fetch | `0` |

**View in Home Assistant**:
1. **Settings → Developer Tools → States**
2. Search: `sensor.climate_carbon`
3. All 4 sensors listed

---

## 🎛️ Button Reference

| Button | Action | Result |
|--------|--------|--------|
| **📥 Import CSV** | Reads `/config/devices.csv` | Devices loaded into Home Assistant |
| **🔄 Fetch Emissions** | Queries Ecoinvent API | Embodied carbon calculated for each device |

---

## ✅ Verification Checklist

After setup, verify each item:

- [ ] Climate Carbon dashboard exists and is accessible
- [ ] 4 metric cards display (Devices, CO₂, With Data, Missing Data)
- [ ] Import button works and loads devices
- [ ] Sensors update after import
- [ ] Fetch button works and queries API
- [ ] Embodied carbon values appear
- [ ] Data persists after restart
- [ ] Update service modifies device properties
- [ ] Error messages are clear and helpful

---

## 🐛 Common Issues & Quick Fixes

### Dashboard not showing

**Fix**:
```bash
# Restart Home Assistant
docker restart homeassistant
# Wait 30 seconds
# Refresh browser: Cmd+Shift+R
```

### Import says "File not found"

**Fix**:
- File must be at: `/config/devices.csv`
- Check in file editor: **Settings → System → File Editor**
- Click folder icon to navigate to `/config/`
- Verify `devices.csv` exists

### Fetch fails with API error

**Fix**:
- Check Ecoinvent credentials: **Settings → Devices & Services → Climate Carbon → Configure**
- Verify credentials at: https://accounts.ecoinvent.org/api
- If expired, regenerate and reconfigure

### Metrics not updating

**Fix**:
```bash
# Restart integration
# Settings → Devices & Services → Climate Carbon → 3 dots → Reload

# Or full restart
docker restart homeassistant
```

---

## 📱 Access Dashboard from Mobile

1. **On home network**:
   - Open Home Assistant app
   - Navigate to Climate Carbon dashboard

2. **Outside network**:
   - Set up Home Assistant remote access
   - **Settings → Companion → Manage**
   - Verify you can access remotely
   - Dashboard works same as on network

---

## 🧪 Running Automated Tests

See [TESTING_AND_SETUP_GUIDE.md](TESTING_AND_SETUP_GUIDE.md) for detailed test instructions.

Quick version:
```bash
cd /Users/mossopa/Projects/CatHack2026/home-assistant-plugin

# Install test deps
pip install -r requirements-test.txt

# Run all tests
pytest

# Run specific test
pytest tests/test_coordinator.py -v
```

---

## 📈 Next Steps

After manual testing:

1. **Phase 2.5 Improvements**:
   - Auto-location detection
   - Better error messages
   - Progress indicators

2. **Phase 3 Features**:
   - Device weight estimation
   - Usage-phase emissions
   - Carbon recommendations
   - Data visualizations

3. **Integration**:
   - Publish to HACS (Home Assistant Community Store)
   - Add to Home Assistant official add-on store
   - Create mobile app widgets

---

## 📞 Support Resources

- **Home Assistant Docs**: https://www.home-assistant.io/
- **Ecoinvent API Docs**: https://www.ecoinvent.org/
- **Project GitHub**: [Your repo URL]
- **Issue Tracker**: [Your issues URL]

---

## 💡 Tips for Better Testing

1. **Use consistent device names** (no special characters)
2. **Verify CSV encoding** is UTF-8
3. **Check Home Assistant logs** for detailed errors
4. **Use Developer Tools → Services** to test API calls
5. **Monitor network traffic** with browser DevTools if things seem slow

---

**Happy Testing! 🎉**

For detailed documentation, see:
- [PHASE_2_UI_GUIDE.md](PHASE_2_UI_GUIDE.md) - Architecture
- [PHASE_2_EXAMPLES.md](PHASE_2_EXAMPLES.md) - Usage Examples
- [PHASE_2_IMPLEMENTATION.md](PHASE_2_IMPLEMENTATION.md) - Technical Details

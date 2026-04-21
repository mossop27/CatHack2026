# Climate Carbon - Phase 2 UI Implementation Examples

## Quick Start - Copy & Paste Examples

### Option A: Minimal Button Setup (Easiest)

1. In Home Assistant, go to **Settings → Dashboards → Create Tab**
2. Name it "Climate Carbon"
3. Add Manual Card and paste:

```yaml
type: vertical-stack
cards:
  - type: markdown
    content: |
      # 🌍 Climate Carbon Tracker
      Manage your smart home's environmental impact
  
  - type: button
    name: "📥 Import Devices from CSV"
    icon: mdi:upload
    tap_action:
      action: call-service
      service: climate_carbon.import_devices_csv
      service_data:
        csv_file: /config/devices.csv

  - type: button
    name: "✏️ Edit Device Properties"
    icon: mdi:pencil
    tap_action:
      action: navigate
      navigation_path: /lovelace/climate_carbon_editor

  - type: button
    name: "🔄 Fetch Embodied Emissions"
    icon: mdi:refresh
    tap_action:
      action: call-service
      service: climate_carbon.fetch_embodied_emissions
```

---

## Step-by-Step: Home Owner Guide

### Prerequisites
- Home Assistant running with Climate Carbon integration installed
- Ecoinvent API credentials configured
- Device inventory in CSV file

### Step 1: Prepare Your CSV File

Create a file called `devices.csv` in your Home Assistant config folder (`/config/`):

**Using the template:**
```csv
name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
Living Room Hub,Philips,2023-01-15,0.15,0.5,2.0,Hue Bridge,market for communication router
Bedroom Thermostat,Nest,2022-06-20,0.2,1.0,5.0,Learning Thermostat,market for thermostat
Study Light,LIFX,2023-03-10,0.08,0.2,9.0,A19 Bulb,market for light emitting diode lamp
Hallway Plug,TP-Link,2023-07-05,0.05,0.8,15.0,Kasa Smart Plug,market for power outlet
Kitchen Speaker,Amazon,2023-02-14,0.16,1.0,4.0,Echo Dot,market for loudspeaker
```

**Tips:**
- Keep device names descriptive (e.g., "Living Room Hub" not just "Hub")
- Device purchase date format: YYYY-MM-DD
- All weights in kilograms
- All power values in watts

### Step 2: Import Devices

1. Open Home Assistant dashboard
2. Go to Climate Carbon card
3. Click **📥 Import Devices from CSV**
4. Check notification for result:
   - ✅ "Imported 5 devices"
   - ⚠️ Check errors if any

### Step 3: Review & Edit (If Needed)

If any devices failed or you want to modify data:

1. Click **✏️ Edit Device Properties**
2. Select device to edit
3. Update: weight, proxy_term, or power values
4. Click Save

**Common edits:**
- Device weight was estimated, now update with actual weight
- Proxy term needs correction (try searching proxy_term_list.txt)

### Step 4: Fetch Emissions

1. Click **🔄 Fetch Embodied Emissions**
2. Wait for notification (30 seconds - 2 minutes depending on device count)
3. View results:
   - ✅ "Fetched emissions for 5 devices: 40.16 kg CO2e total"

**If any devices failed:**
- Check errors in notification
- Ensure proxy_term is correct
- Try fetching again (might be temporary API issue)

### Step 5: View Your Carbon Footprint

Home Assistant will show:
- **Total Embodied Carbon**: 40.16 kg CO2e
- **Device Breakdown**: Which devices contribute most
- **Import History**: Track changes over time

---

## API Service Calls - Developer Reference

### Service 1: Import CSV

```
Service: climate_carbon.import_devices_csv
```

**YAML Example:**
```yaml
service: climate_carbon.import_devices_csv
data:
  csv_file: /config/devices.csv
```

**Response Event:**
```
Event: climate_carbon_import_complete
Data:
  imported: ["device1", "device2", ...]
  errors: []
  warnings: []
  total: 5
```

---

### Service 2: Update Device

```
Service: climate_carbon.update_device
```

**YAML Examples:**

Update weight only:
```yaml
service: climate_carbon.update_device
data:
  device_id: "living_room_hub"
  device_weight: 0.16
```

Update proxy term only:
```yaml
service: climate_carbon.update_device
data:
  device_id: "bedroom_thermostat"
  proxy_term: "market for thermostat"
```

Update multiple properties:
```yaml
service: climate_carbon.update_device
data:
  device_id: "kitchen_speaker"
  device_weight: 0.17
  proxy_term: "market for loudspeaker"
  active_power: 4.5
```

**Response Event:**
```
Event: climate_carbon_device_updated
Data:
  device_id: "living_room_hub"
  updates:
    device_weight: 0.16
```

---

### Service 3: Fetch Emissions

```
Service: climate_carbon.fetch_embodied_emissions
```

**YAML Example:**
```yaml
service: climate_carbon.fetch_embodied_emissions
```

**Response Event:**
```
Event: climate_carbon_emissions_fetched
Data:
  successful: 5
  failed: 0
  errors: {}
  total: 5
```

---

## Advanced: Automation Examples

### Automation 1: Import on Schedule

```yaml
automation:
  alias: "Climate Carbon - Weekly Import"
  description: "Import device updates every Monday"
  trigger:
    platform: time
    at: "09:00:00"
    days: ["mon"]
  action:
    - service: climate_carbon.import_devices_csv
      data:
        csv_file: /config/devices.csv
    - service: notify.notify
      data:
        title: "Climate Carbon"
        message: "Weekly device import started"
```

### Automation 2: Import then Fetch

```yaml
automation:
  alias: "Climate Carbon - Full Refresh"
  description: "Import devices then fetch emissions"
  trigger:
    webhook:
      webhook_id: climate_carbon_refresh
  action:
    - service: climate_carbon.import_devices_csv
      data:
        csv_file: /config/devices.csv
    
    # Wait for import to complete
    - wait_for_trigger:
        trigger:
          event:
            event_type: climate_carbon_import_complete
      timeout:
        minutes: 5
    
    # Then fetch emissions
    - service: climate_carbon.fetch_embodied_emissions
    
    # Notify completion
    - service: notify.notify
      data:
        title: "Climate Carbon"
        message: "Device refresh complete! Total: {{ state_attr('sensor.climate_carbon_total_emissions', 'value') }} kg CO2e"
```

Trigger via webhook:
```bash
curl -X POST http://homeassistant.local:8123/api/webhook/climate_carbon_refresh
```

### Automation 3: Error Notifications

```yaml
automation:
  alias: "Climate Carbon - Error Alert"
  description: "Notify on import or emissions errors"
  trigger:
    - event_type: climate_carbon_import_complete
      platform: event
      condition: "{{ trigger.event.data.errors|length > 0 }}"
    - event_type: climate_carbon_emissions_fetched
      platform: event
      condition: "{{ trigger.event.data.failed > 0 }}"
  action:
    - service: notify.mobile_app_iphone
      data:
        title: "⚠️ Climate Carbon Error"
        message: |
          {{ trigger.event.data.errors|join('\n') }}
          
          Failed devices: {{ trigger.event.data.failed }}
        data:
          importance: high
```

---

## Testing - Verify Everything Works

### Test 1: Can you import?

1. Create test CSV with 1 device
2. Click Import button
3. Check notification → Should say "Imported 1 device"

### Test 2: Can you update?

1. Click Edit button
2. Change device_weight
3. Save
4. Verify notification confirms update

### Test 3: Can you fetch emissions?

1. Click Fetch Emissions button
2. Wait 30 seconds to 2 minutes
3. Check notification → Should show successful count

### Test 4: Check data persisted

Restart Home Assistant:
1. Settings → System → Restart
2. Wait for restart
3. Open Climate Carbon card
4. Devices should still be there (persisted to storage)

---

## Troubleshooting

### Import Says "File Not Found"

**Issue**: `csv_file: /config/devices.csv` but file not found

**Solution**:
1. Verify file location: `Settings → System → File Editor`
2. Navigate to `/config/`
3. Check if `devices.csv` exists
4. Exact path must be `/config/devices.csv`

### Import Says "Missing Columns"

**Issue**: Error message lists missing columns

**Solution**:
1. Open CSV file in text editor (not Excel/Sheets)
2. Check first line (header) has exactly these columns:
   ```
   name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
   ```
3. Verify no extra spaces or typos in column names

### Fetch Returns "No Data Found"

**Issue**: One or more devices show "No data found for proxy term"

**Solution**:
1. Check proxy_term spelling
2. Use one of these standard terms:
   - "market for communication router"
   - "market for thermostat"
   - "market for light emitting diode lamp"
   - "market for power outlet"
   - "market for loudspeaker"
3. If still not found, try searching Ecoinvent website

### All Services Return "Not Found"

**Issue**: Service calls fail with "Service not found"

**Solution**:
1. Verify Climate Carbon integration is installed
2. Check that Ecoinvent credentials are configured
3. Restart Home Assistant: `Settings → System → Restart`

---

## Summary of What You Can Do Now

✅ **Phase 2 MVP Features:**

1. **Import** - Load device CSV → 5 devices in ~5 seconds
2. **Edit** - Modify weight/proxy_term for any device → 1 second
3. **Fetch** - Get emissions for all devices → 30 seconds to 2 minutes
4. **View** - See total carbon footprint in dashboard
5. **Persist** - Data saved to Home Assistant storage
6. **Automate** - Create automations to run on schedule or webhook

**Not yet (Phase 3+):**
- Auto-detect location
- Weight estimation from model name
- Visual graphs and comparisons
- Device recommendations
- Use-phase emissions calculation


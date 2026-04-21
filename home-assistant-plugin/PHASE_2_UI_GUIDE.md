# Climate Carbon UI - Phase 2 Implementation Guide

## Overview

The Phase 2 UI provides home owners with an intuitive interface to:
1. **Import devices from CSV** - Bulk load smart home inventory
2. **Edit device properties** - Modify weight and proxy terms manually
3. **Fetch emissions** - Auto-populate embodied carbon data from Ecoinvent with one button

## Architecture

### Home Assistant Integration Components

```
┌─────────────────────────────────────────┐
│   Home Assistant Frontend (UI)          │
│   - Lovelace Cards                      │
│   - Service Call Buttons                │
└────────────────┬────────────────────────┘
                 │
                 ├─── SERVICE: import_devices_csv
                 ├─── SERVICE: update_device  
                 └─── SERVICE: fetch_embodied_emissions
                 │
┌────────────────▼────────────────────────┐
│   Climate Carbon Services               │
│   (custom_components/services.py)       │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│   Data Coordinator                      │
│   (custom_components/coordinator.py)    │
│   - Manages device data                 │
│   - Persists to Home Assistant storage  │
│   - Communicates with API               │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│   External Systems                      │
│   - CSV File Import                     │
│   - Ecoinvent API Client                │
│   - Home Assistant Storage              │
└─────────────────────────────────────────┘
```

## Services

### 1. `climate_carbon.import_devices_csv`

**Purpose**: Import devices from a CSV file into Home Assistant storage

**Parameters**:
```yaml
csv_file: "/path/to/devices.csv"
```

**Required CSV Columns** (in order):
```
name, device_manufacturer, device_purchase_date, device_weight, standby_power,
active_power, device_mode, proxy_term
```

**Response Event**: `climate_carbon_import_complete`
```yaml
imported: [device_ids...]      # Successfully imported
errors: [error_messages...]    # Import errors
warnings: [warning_messages...]# Non-critical warnings
total: 5                        # Total attempted
```

**Error Handling**:
- Invalid CSV format → Error message with details
- Missing required columns → Listed in errors
- Invalid data types → Row number and field reported
- Duplicate device IDs → Warning (second overwrites first)

**Example Usage**:

```yaml
# In an automation
service: climate_carbon.import_devices_csv
data:
  csv_file: /config/devices.csv

# Or via Developer Tools > Services
```

---

### 2. `climate_carbon.update_device`

**Purpose**: Manually update device properties (weight, proxy_term, power values)

**Parameters**:
```yaml
device_id: "smart_hub_living_room"    # Required
device_weight: 0.15                   # Optional (kg)
proxy_term: "market for router"       # Optional (Ecoinvent term)
standby_power: 0.5                    # Optional (watts)
active_power: 2.0                     # Optional (watts)
```

**Response Event**: `climate_carbon_device_updated`
```yaml
device_id: "smart_hub_living_room"
updates:
  device_weight: 0.15
  proxy_term: "market for router"
```

**Error Handling**:
- Device not found → ServiceError
- Invalid data types → Conversion attempted, error if fails
- Missing device_id → ServiceError

**Example Usage**:

```yaml
# Correct the weight for a device
service: climate_carbon.update_device
data:
  device_id: "smart_hub_living_room"
  device_weight: 0.16  # Corrected from 0.15

# Update proxy term
service: climate_carbon.update_device
data:
  device_id: "smart_thermostat"
  proxy_term: "market for thermostat"
```

---

### 3. `climate_carbon.fetch_embodied_emissions`

**Purpose**: Query Ecoinvent API and populate embodied carbon for all devices

**Parameters**: None

**Response Event**: `climate_carbon_emissions_fetched`
```yaml
successful: 5                                      # Count of successful
failed: 0                                          # Count of failures
errors:                                            # Details of errors
  device_1: "No data found for proxy term"
  device_2: "API error: 401 Unauthorized"
total: 5                                           # Total attempted
```

**Processing**:
1. For each device:
   - Look up proxy_term in Ecoinvent
   - Retrieve climate change indicator (kg CO2e/kg)
   - Calculate: embodied_carbon = weight × CO2e_per_kg
2. Update all device records in storage
3. Fire completion event with results

**Error Handling**:
- Partial failures: Continues processing other devices
- API errors: Device marked as failed, error recorded
- Invalid proxy term: Recorded as "No data found"
- Network issues: All devices marked as failed

**Example Usage**:

```yaml
# In an automation (triggered after import)
service: climate_carbon.fetch_embodied_emissions

# Or with automation trigger
automation:
  trigger:
    service: climate_carbon.import_devices_csv
  action:
    - service: climate_carbon.fetch_embodied_emissions
```

---

## Frontend UI - Lovelace Card Design

### Option 1: Simple Button Card (Minimal)

```yaml
type: vertical-stack
cards:
  - type: markdown
    content: |
      # Climate Carbon - Device Inventory
      
      Manage your smart home device inventory and carbon footprint.

  - type: button
    name: "1. Import Devices"
    icon: mdi:upload
    entity_id: sensor.climate_carbon_device_count
    tap_action:
      action: call-service
      service: climate_carbon.import_devices_csv
      service_data:
        csv_file: /config/devices.csv

  - type: button
    name: "2. Update Device Properties"
    icon: mdi:pencil
    tap_action:
      action: navigate
      navigation_path: climate_carbon/edit

  - type: button
    name: "3. Fetch Emissions Data"
    icon: mdi:refresh
    tap_action:
      action: call-service
      service: climate_carbon.fetch_embodied_emissions

  - type: entities
    title: "Device Summary"
    entities:
      - sensor.climate_carbon_device_count
      - sensor.climate_carbon_total_emissions
      - sensor.climate_carbon_last_updated
```

### Option 2: Advanced Card with Editor (Custom Card)

```yaml
type: custom:climate-carbon-editor
title: "Device Inventory Manager"
show_import: true
show_editor: true
show_fetch_button: true

# This would require custom frontend component
# (Future: develop custom React/Vue component)
```

---

## Automations - Example Workflows

### Workflow 1: One-Click Setup

Trigger this automation to import devices and immediately fetch emissions:

```yaml
automation:
  alias: "Climate Carbon - Full Setup"
  trigger:
    platform: webhook
    webhook_id: climate_carbon_setup_webhook
  action:
    - service: climate_carbon.import_devices_csv
      data:
        csv_file: /config/devices.csv
    
    - wait_for_trigger:
        trigger:
          platform: event
          event_type: climate_carbon_import_complete
    
    - service: climate_carbon.fetch_embodied_emissions
```

Trigger via: 
```bash
# Call webhook to start setup
curl -X POST http://homeassistant.local:8123/api/webhook/climate_carbon_setup_webhook
```

### Workflow 2: Periodic Refresh

Update emissions data daily:

```yaml
automation:
  alias: "Climate Carbon - Daily Emissions Refresh"
  trigger:
    platform: time
    at: "02:00:00"  # 2 AM daily
  condition:
    - condition: state
      entity_id: binary_sensor.climate_carbon_connected
      state: "on"
  action:
    - service: climate_carbon.fetch_embodied_emissions
```

### Workflow 3: Import and Notify

Import devices and send notification with results:

```yaml
automation:
  alias: "Climate Carbon - Import Notification"
  trigger:
    platform: event
    event_type: climate_carbon_import_complete
  action:
    - service: notify.mobile_app_iphone
      data:
        title: "Climate Carbon"
        message: "Imported {{ trigger.event.data.imported|length }} devices, {{ trigger.event.data.errors|length }} errors"
```

---

## Configuration Example

Add to `configuration.yaml`:

```yaml
# Import custom component
homeassistant:
  packages:
    climate_carbon: !include climate_carbon.yaml

# Configure Ecoinvent credentials (via UI or secrets.yaml)
climate_carbon:
  name: "Home Carbon Footprint"
  ecoinvent_client_id: !secret ecoinvent_client_id
  ecoinvent_client_secret: !secret ecoinvent_client_secret
  location: "Switzerland"  # Will be configurable in future
```

Add to `secrets.yaml`:
```yaml
ecoinvent_client_id: "your-client-id"
ecoinvent_client_secret: "your-client-secret"
```

---

## Data Flow - User Perspective

### Step 1: Prepare CSV

Home owner exports device inventory from Google Sheets or manually creates CSV:

```csv
name,device_manufacturer,device_purchase_date,device_weight,standby_power,active_power,device_mode,proxy_term
Smart Hub,Philips,2023-01-15,0.15,0.5,2.0,Hue Bridge,market for communication router
Smart Thermostat,Nest,2022-06-20,0.2,1.0,5.0,Learning Thermostat,market for thermostat
```

### Step 2: Import

Home owner:
1. Places CSV file in Home Assistant config folder
2. Opens Home Assistant → Settings → Climate Carbon
3. Clicks "Import Devices" button
4. Receives notification: "Imported 2 devices"

### Step 3: Review & Edit

Home owner can:
1. View imported device list
2. Click device to edit (weight, proxy_term, power values)
3. Search for correct proxy term if not found

### Step 4: Fetch Emissions

Home owner:
1. Clicks "Fetch Emissions" button
2. System queries Ecoinvent for each device
3. Receives notification: "Fetched emissions for 2 devices: 40.16 kg CO2e total"

### Step 5: View Results

Home owner sees:
- Device list with embodied carbon values
- Total home emissions: 40.16 kg CO2e
- Break-down by device
- Graph of emissions over time (if multiple imports)

---

## Error Scenarios & Solutions

### Scenario 1: Invalid CSV Format

**Error**: "Missing required columns: device_weight, proxy_term"

**Solution**: 
- Verify CSV has all 8 required columns
- Check spelling of column headers
- Ensure columns are in correct order

### Scenario 2: Device Not Found by Proxy Term

**Error**: "No data found for proxy term: 'my custom device type'"

**Solution**:
- Use standard Ecoinvent terms (see list below)
- Edit device and use one of:
  - "market for communication router"
  - "market for thermostat"
  - "market for light emitting diode lamp"
  - "market for power outlet"
  - "market for loudspeaker"

### Scenario 3: API Authentication Fails

**Error**: "401 Unauthorized - Invalid client credentials"

**Solution**:
- Verify Ecoinvent credentials in secrets.yaml
- Check credentials on Ecoinvent website: https://accounts.ecoinvent.org/api
- Regenerate credentials if needed

---

## Future UI Enhancements (Phase 3+)

### 1. CSV Editor Widget
- Inline CSV editing in Home Assistant UI
- Drag-and-drop to upload
- Real-time validation

### 2. Device Search
- Search Ecoinvent for correct proxy terms
- Show suggestions with CO2e values
- Auto-select common devices

### 3. Visualizations
- Bar chart: emissions by device
- Timeline: emissions over import history
- Comparison: this device vs. similar devices

### 4. Bulk Actions
- Select multiple devices
- Batch edit proxy term
- Batch update weight

### 5. Recommendations
- "This device has high standby power"
- "Consider replacing: X kg CO2e savings"
- "Use these devices together: efficiency bonus"


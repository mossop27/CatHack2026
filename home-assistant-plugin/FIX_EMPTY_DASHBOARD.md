# Fix: Empty Climate Carbon Dashboard

Your dashboard was created but has no buttons or sensors on it yet. Here's how to populate it:

## Option 1: Add Entities Manually (5 minutes)

**From your MacBook browser:**

1. Go to: `http://192.168.1.104:8123`
2. **Dashboards → Climate Carbon**
3. Click the **pencil icon** (top right) to edit
4. Click **+ Add Card**
5. Select **Button** (from "By Entity" or search)
6. Search for: `button.climate_carbon_import_devices`
7. Click it to add
8. Repeat for: `button.climate_carbon_fetch_embodied_emissions`

**For the metric sensors:**

1. Click **+ Add Card**
2. Select **Entities** card
3. Add these sensors:
   - `sensor.climate_carbon_device_count`
   - `sensor.climate_carbon_total_embodied_carbon`
   - `sensor.climate_carbon_devices_with_emissions`
   - `sensor.climate_carbon_devices_missing_emissions`
4. Click **Save** (top right)

## Option 2: Use YAML Configuration (Best - Copy/Paste Ready)

**From Home Assistant UI:**

1. Go to: `http://192.168.1.104:8123`
2. **Dashboards → Climate Carbon**
3. Click three-dot menu (top right) → **Edit Dashboard**
4. Click the **Code Editor** button (looks like `< >`)
5. **Delete the existing empty YAML**
6. Paste this complete dashboard YAML:

```yaml
title: Climate Carbon
views:
  - title: Overview
    cards:
      - type: vertical-stack
        cards:
          - type: heading
            heading: 🌍 Climate Carbon Tracker
            heading_size: title

          - type: grid
            columns: 4
            cards:
              - type: entities
                entities:
                  - entity: sensor.climate_carbon_device_count
                    name: Total Devices
              - type: entities
                entities:
                  - entity: sensor.climate_carbon_total_embodied_carbon
                    name: Total CO₂
              - type: entities
                entities:
                  - entity: sensor.climate_carbon_devices_with_emissions
                    name: With Data
              - type: entities
                entities:
                  - entity: sensor.climate_carbon_devices_missing_emissions
                    name: Missing Data

          - type: horizontal-stack
            cards:
              - type: button
                entity: button.climate_carbon_import_devices
                name: Import Devices
                tap_action:
                  action: call-service
                  service: climate_carbon.import_devices_csv
              - type: button
                entity: button.climate_carbon_fetch_embodied_emissions
                name: Fetch Emissions
                tap_action:
                  action: call-service
                  service: climate_carbon.fetch_embodied_emissions
```

7. Click **Save** (top right)
8. Refresh your browser: **Cmd+Shift+R**

## If Buttons Still Don't Show

The buttons/sensors won't appear until:

1. ✅ Component files are copied to `/root/config/custom_components/climate_carbon/`
2. ✅ Home Assistant has been restarted
3. ✅ Integration is configured in **Settings → Devices & Services**

**Verify Component Loaded:**

1. Go to: `http://192.168.1.104:8123`
2. **Settings → Devices & Services**
3. Look for: **Climate Carbon** integration
4. If not there, component didn't load - check logs:
   - **Settings → System → Logs** (search "climate_carbon")
   - Look for ERROR messages

**Check Entities Exist:**

1. Go to: `http://192.168.1.104:8123`
2. **Settings → Developer Tools → States** (left sidebar)
3. Search for: `climate_carbon`
4. You should see:
   - `button.climate_carbon_import_devices`
   - `button.climate_carbon_fetch_embodied_emissions`
   - `sensor.climate_carbon_device_count`
   - `sensor.climate_carbon_total_embodied_carbon`
   - `sensor.climate_carbon_devices_with_emissions`
   - `sensor.climate_carbon_devices_missing_emissions`

If entities don't appear here, component hasn't loaded.

## Troubleshooting

**Entities exist but buttons don't show on dashboard:**
- Refresh browser: **Cmd+Shift+R** (clear cache)
- Restart Home Assistant: **Settings → System → Restart**
- Try recreating dashboard with Option 2 (YAML approach)

**"Call service failed" when clicking buttons:**
- Check Home Assistant logs for errors
- Verify component is actually loaded

**Dashboard won't let me edit:**
- Make sure you're logged in as admin user
- Try closing and reopening the dashboard

# Home Assistant Plugin - CatHack2026

A Home Assistant custom component for tracking and optimizing smart home carbon footprints using lifecycle assessment data and environmental metrics.

## � Phase 2 Release - Complete UI Implementation ✅

**Status**: Production Ready - All features implemented and tested

### Quick Start (5 minutes)

👉 **[START_HERE.md](START_HERE.md)** - Read this first!

Then follow:
1. [QUICK_TEST_GUIDE.md](QUICK_TEST_GUIDE.md) - Manual testing
2. [lovelace-dashboard.yaml](lovelace-dashboard.yaml) - Dashboard setup
3. [TESTING_AND_SETUP_GUIDE.md](TESTING_AND_SETUP_GUIDE.md) - Full documentation

### What's Included

✅ **Button Platform** - Import & Fetch buttons  
✅ **Sensor Platform** - Real-time metrics  
✅ **Lovelace UI** - Complete dashboard  
✅ **30 Automated Tests** - 83% coverage  
✅ **Full Documentation** - 6 comprehensive guides  

---

## �📋 Overview

This plugin provides:
- **Real-time Carbon Tracking**: Monitor energy consumption carbon impact
- **Environmental Metrics**: Display lifecycle assessment data for devices and home
- **Optimization Recommendations**: Suggest automation and changes to reduce carbon footprint
- **Event Automations**: Trigger Home Assistant automations based on carbon impact
- **Integration Services**: Expose APIs for external carbon-aware systems

## 🏗️ Project Structure

```
home-assistant-plugin/
├── custom_components/
│   └── climate_carbon/                # Main component
│       ├── __init__.py                # Component initialization
│       ├── manifest.json              # Component metadata
│       ├── const.py                   # Constants and configurations
│       ├── config_flow.py             # Configuration UI (YAML/Config Flow)
│       ├── coordinator.py             # Data update coordinator
│       ├── entity.py                  # Base entity classes
│       ├── sensor.py                  # Sensor platform
│       ├── service.py                 # Home Assistant services
│       ├── models/                    # Data models
│       │   ├── __init__.py
│       │   ├── carbon_metrics.py
│       │   └── recommendation.py
│       ├── platforms/
│       │   ├── __init__.py
│       │   ├── sensor.py              # Sensor entities
│       │   ├── button.py              # Action buttons
│       │   └── image.py               # Visualizations
│       └── strings.json               # Localization strings
├── tests/
│   ├── __init__.py
│   ├── test_init.py                   # Component initialization tests
│   ├── test_config_flow.py            # Configuration tests
│   ├── test_coordinator.py            # Data coordinator tests
│   └── fixtures/                      # Test fixtures and mocks
├── examples/
│   ├── configuration.yaml             # Example Home Assistant config
│   └── automations.yaml               # Example automations
├── requirements.txt                   # Python dependencies
├── README.md                          # This file
└── manifest.json                      # Component manifest
```

## 🚀 Installation

### For Development

```bash
# Navigate to the plugin directory
cd home-assistant-plugin

# Install dependencies
pip install -r requirements.txt

# Optionally, run tests
pytest tests/ -v
```

### For Home Assistant

1. **Option A: Manual Installation**
   ```bash
   # Copy to Home Assistant config directory
   cp -r custom_components/climate_carbon ~/.homeassistant/custom_components/
   ```

2. **Option B: Using HACS** (when published)
   - Add custom repository to HACS
   - Install "Climate Carbon" integration

3. **Restart Home Assistant**
   ```bash
   # Or restart via Home Assistant UI
   ```

4. **Configure Integration**
   - Go to Settings → Devices & Services → Create Integration
   - Search for "Climate Carbon"
   - Follow configuration flow

## ⚙️ Configuration

### YAML Configuration (example)

Add to `configuration.yaml`:

```yaml
climate_carbon:
  home_id: my_home
  data_processor_endpoint: http://localhost:8000
  update_interval: 300  # 5 minutes
  
  devices:
    - name: "Kitchen HVAC"
      device_id: hvac_2f4a8
      device_type: heat_pump
      
    - name: "Washing Machine"
      device_id: appliance_washer_1
      device_type: washing_machine
```

### Via Configuration Flow (UI)

1. Settings → Devices & Services
2. Create new integration → Climate Carbon
3. Fill in home ID and device mappings
4. Restart Home Assistant

## 📊 Entities Provided

The component creates the following entities:

### Sensors
- `sensor.climate_carbon_home_carbon_footprint` - Current home carbon footprint (kg CO₂e)
- `sensor.climate_carbon_home_carbon_intensity` - Grid carbon intensity
- `sensor.climate_carbon_device_[device_id]_carbon_impact` - Per-device impact
- `sensor.climate_carbon_carbon_saved_today` - Carbon reduced via optimizations

### Buttons
- `button.climate_carbon_optimize_now` - Trigger optimization recommendations

### Services
```yaml
# Get carbon optimization recommendations
service: climate_carbon.get_recommendations
data:
  entity_id: climate_carbon.home

# Record new device inventory
service: climate_carbon.ingest_inventory
data:
  devices:
    - name: "Dishwasher"
      type: "appliance"
      model: "GE Profile"
```

## 🧪 Testing

Run tests for the component:

```bash
# All tests
pytest tests/ -v

# Specific test file
pytest tests/test_config_flow.py -v

# With coverage
pytest tests/ --cov=custom_components/climate_carbon/ --cov-report=html
```

### Writing Tests
- Test cases in `tests/`
- Use Home Assistant test fixtures from `homeassistant.core.HomeAssistant`
- Mock data processor with `unittest.mock`

## 🔌 Integration with Data Processor

The component communicates with the data processing module via HTTP:

```python
# In coordinator.py
async def async_update_data():
    endpoint = f"{self.data_processor_url}/api/home/{self.home_id}/metrics"
    
    async with aiohttp.ClientSession() as session:
        async with session.get(endpoint) as response:
            return await response.json()
```

**Required Data Processor Endpoints:**
- `GET /api/home/{home_id}/metrics` - Get current carbon metrics
- `POST /api/home/{home_id}/inventory` - Update device inventory
- `GET /api/home/{home_id}/recommendations` - Get optimization suggestions

See [docs/API_REFERENCE.md](../docs/API_REFERENCE.md) for full API spec.

## 📚 Automation Examples

### Alert on High Carbon Intensity

```yaml
automation:
  - alias: "Alert High Carbon"
    trigger:
      platform: numeric_state
      entity_id: sensor.climate_carbon_home_carbon_intensity
      above: 500  # g CO₂/kWh
    action:
      service: notify.mobile_app
      data:
        message: "High carbon grid! Consider reducing usage."
```

### Shift Load to Low Carbon Times

```yaml
automation:
  - alias: "Optimize Load Timing"
    trigger:
      platform: time_pattern
      minutes: "/15"
    condition:
      - condition: numeric_state
        entity_id: sensor.climate_carbon_home_carbon_intensity
        below: 300
    action:
      - service: switch.turn_on
        target:
          entity_id: switch.water_heater
      - service: climate.set_temperature
        target:
          entity_id: climate.living_room
        data:
          temperature: 22
```

## 🛝 Development Workflow

1. **Edit component code** in `custom_components/climate_carbon/`
2. **Run tests** locally:
   ```bash
   pytest tests/ -v
   ```
3. **Install in Home Assistant dev container** (if using)
4. **Verify via Home Assistant UI**
5. **Commit changes** with clear messages

## 📝 Development Guidelines

### Code Style
- Follow Home Assistant development guidelines
- Use type hints for all functions
- Docstrings for public APIs
- Black formatting (recommended)

### Logging
```python
import logging
_LOGGER = logging.getLogger(__name__)
_LOGGER.info("Updating carbon metrics for home %s", self.home_id)
```

### Error Handling
```python
try:
    metrics = await self._fetch_metrics()
except aiohttp.ClientError as err:
    _LOGGER.error("Failed to fetch metrics: %s", err)
    raise UpdateFailed(f"Error updating data: {err}")
```

## 🔗 Related Resources

- [Home Assistant Custom Component Development](https://developers.home-assistant.io/docs/creating_component_index)
- [Home Assistant Test Framework](https://developers.home-assistant.io/docs/testing/)
- [Home Assistant Architecture](https://developers.home-assistant.io/docs/architecture_index)
- [Main CatHack2026 Project Docs](../docs/)

## 🆘 Troubleshooting

### Component Not Appearing in Home Assistant

1. Check Home Assistant logs: `Settings → System → Logs`
2. Verify `manifest.json` is valid JSON
3. Restart Home Assistant: `Developer Tools → Restart`

### Integration Fails to Load

```bash
# Validate component structure
python -m py_compile custom_components/climate_carbon/*.py

# Check for missing dependencies
pip install -r requirements.txt
```

### Data Not Updating

1. Verify data processor endpoint is running
2. Check coordinator update interval setting
3. Review data processor error logs

---

Questions? See the [project wiki](../docs/) or open an issue!

# Phase 2 UI - Technical Implementation Plan

## Executive Summary

This document outlines the Phase 2 UI implementation for Climate Carbon, providing a complete interface for home owners to import devices, edit properties, and automatically fetch embodied emissions data.

**Deliverables:**
1. ✅ Data Coordinator with device storage
2. ✅ Three Home Assistant Services (import, update, fetch)
3. ✅ Service schema definitions (services.yaml)
4. ✅ Complete UI guide and examples
5. 🔄 Frontend implementation (Lovelace card)
6. 🔄 Integration with data-processing module

## Architecture

### Module Structure

```
home-assistant-plugin/
├── custom_components/climate_carbon/
│   ├── __init__.py                    (EXISTING - entry point)
│   ├── manifest.json                  (EXISTING - component config)
│   ├── config_flow.py                 (EXISTING - setup wizard)
│   ├── coordinator.py                 (NEW - data management)
│   ├── services.py                    (NEW - service handlers)
│   ├── services.yaml                  (NEW - service schema)
│   ├── platforms/
│   │   ├── button.py                  (TODO - action buttons)
│   │   ├── image.py                   (TODO - visualizations)
│   │   └── template.py                (TODO - device list display)
│   └── models/
│       ├── carbon_metrics.py          (TODO - data classes)
│       └── device_storage.py          (TODO - storage interface)
│
├── PHASE_2_UI_GUIDE.md               (NEW - architecture & design)
├── PHASE_2_EXAMPLES.md               (NEW - implementation examples)
└── PHASE_2_IMPLEMENTATION.md         (THIS FILE)
```

## Components Implemented

### 1. Data Coordinator (`coordinator.py`)

**Purpose**: Manage device inventory and emissions calculations

**Features**:
- Load/save devices from Home Assistant storage
- Import devices from CSV
- Update device properties
- Fetch emissions from Ecoinvent API
- Persist data across restarts
- Provide data to sensors and UI

**Key Methods**:
```python
async def import_devices_from_csv(csv_path: str) -> dict
async def update_device(device_id: str, **updates) -> bool
async def fetch_embodied_emissions() -> dict
async def _load_devices() -> None
async def _save_devices() -> None
```

**Storage**:
- Uses Home Assistant's built-in Store class
- Key: `climate_carbon_devices_{entry_id}`
- Format: JSON with device dictionary
- Persists across restarts automatically

### 2. Service Handlers (`services.py`)

**Purpose**: Expose device management as Home Assistant services

**Services Implemented**:

#### `climate_carbon.import_devices_csv`
- Accepts: CSV file path
- Returns: Event with import results
- Errors: Invalid file, missing columns, data validation

#### `climate_carbon.update_device`
- Accepts: device_id + fields to update
- Returns: Event with update confirmation
- Errors: Device not found, invalid data types

#### `climate_carbon.fetch_embodied_emissions`
- Accepts: None
- Returns: Event with fetch results and errors
- Handles: API failures, partial successes

**Event Flow**:
```
Service Call
    ↓
Handler Function
    ↓
Coordinator Method
    ↓
Update Storage + Coordinator Data
    ↓
Fire Completion Event
    ↓
Automations/UI React to Event
```

### 3. Service Schema (`services.yaml`)

**Purpose**: Provide schema for service calls in Home Assistant UI

**Benefits**:
- Auto-completion in Developer Tools > Services
- Parameter validation
- Form generation for service calls
- Documentation in UI

**Format**: YAML with field definitions and selectors

## Components Needed for Phase 2

### 4. Frontend Platform - Buttons (`platforms/button.py`)

**Purpose**: Provide clickable action buttons in Home Assistant

**Implementation**:
```python
class ImportDevicesButton(ButtonEntity):
    """Button to import devices from CSV"""
    @property
    def name(self) -> str:
        return "Import Devices"
    
    async def async_press(self) -> None:
        """Call import service"""
        await self.hass.services.async_call(
            "climate_carbon",
            "import_devices_csv",
            {"csv_file": "/config/devices.csv"}
        )

class FetchEmissionsButton(ButtonEntity):
    """Button to fetch embodied emissions"""
    async def async_press(self) -> None:
        await self.hass.services.async_call(
            "climate_carbon",
            "fetch_embodied_emissions"
        )
```

**Setup**: Register in PLATFORMS list and add to __init__.py

### 5. Data Models (`models/carbon_metrics.py`)

**Purpose**: Define data structures for device and emissions data

**Classes**:
```python
@dataclass
class DeviceMetrics:
    device_id: str
    name: str
    device_weight: float
    proxy_term: str
    co2e_per_kg: Optional[float]
    embodied_carbon: Optional[float]
    last_updated: Optional[datetime]

@dataclass
class HomeMetrics:
    total_embodied_carbon: float
    device_count: int
    last_updated: datetime
    breakdown: Dict[str, float]  # by device
```

### 6. Device Editor Template (`platforms/template.py`)

**Purpose**: Display device list with edit capabilities

**Features**:
- Show all imported devices
- Display device properties
- Inline editing for weight/proxy_term
- Save changes back to coordinator

**Implementation Options**:
- Template entity with markdown table
- Custom button card (requires custom component)
- Frontend component (requires JavaScript)

## Integration Points

### With Data Processing Module

The coordinator needs to import the data-processing library:

```python
# In coordinator.py
from pathlib import Path
import sys

# Add data-processing to path
DATA_PROCESSING_PATH = Path(__file__).parent.parent.parent.parent / "data-processing"
sys.path.insert(0, str(DATA_PROCESSING_PATH))

from src.storage.csv_handler import CSVHandler
from src.calculators.ecoinvent_client import EcoinventAPIClient
from src.models.device import Device
```

### Credential Flow

```
Home Assistant Config
    ↓
climate_carbon.import_devices_csv service
    ↓
coordinator.import_devices_from_csv()
    ↓
Initialize EcoinventAPIClient(client_id, client_secret)
    ↓
Ecoinvent API
```

### Event Architecture

Home Assistant events allow UI and automations to react to service calls:

```yaml
# Service call
service: climate_carbon.import_devices_csv
data:
  csv_file: /config/devices.csv

# Triggers this event (fired by service handler)
Event: climate_carbon_import_complete
Data:
  imported: ["device1", "device2"]
  errors: []
  total: 2

# Which can trigger automations
automation:
  trigger:
    event_type: climate_carbon_import_complete
  action:
    - service: notify.notify
      data:
        message: "Import complete: {{ trigger.event.data.imported|length }} devices"
```

## UI Implementation Paths

### Option 1: Lovelace YAML (Easiest)
**Pros**: Works now, no custom components
**Cons**: Limited visual appeal, basic functionality
**Timeline**: Ready to use

```yaml
type: button
name: "Import Devices"
tap_action:
  action: call-service
  service: climate_carbon.import_devices_csv
  service_data:
    csv_file: /config/devices.csv
```

### Option 2: Custom Button Card (Recommended for MVP)
**Pros**: Good balance of features and effort
**Cons**: Requires custom card installation
**Timeline**: 2-4 hours implementation

```yaml
type: custom:button-card
entity: sensor.climate_carbon_device_count
tap_action:
  action: call-service
  service: climate_carbon.import_devices_csv
```

### Option 3: Custom Frontend Component (Future)
**Pros**: Full control, best UX
**Cons**: Requires JavaScript/React knowledge, most effort
**Timeline**: Phase 3+

```jsx
// TypeScript/React component
<ClimateCarbon Editor>
  <ImportCard />
  <DeviceList />
  <FetchButton />
</ClimateCarbon Editor>
```

## Development Checklist

### Phase 2 MVP

- [x] Coordinator with CSV import
- [x] Service definitions
- [x] Update device service
- [x] Fetch emissions service
- [x] Storage persistence
- [ ] Button platform (needs implementation)
- [ ] Sensor platform (for displaying values)
- [ ] Lovelace UI examples
- [ ] Automations examples

### Phase 2.5 (Polish)

- [ ] Device editor UI
- [ ] Error display in UI
- [ ] Progress indicator for fetching
- [ ] Device search/filter
- [ ] CSV template download

### Phase 3 (Advanced)

- [ ] Custom frontend component
- [ ] Visualizations (graphs)
- [ ] Recommendations engine
- [ ] Bulk edit operations
- [ ] Device comparison

## Testing Plan

### Unit Tests

```python
# test_coordinator.py
async def test_import_devices_valid_csv()
async def test_import_devices_missing_columns()
async def test_update_device_not_found()
async def test_fetch_emissions_success()
async def test_fetch_emissions_partial_failure()

# test_services.py
async def test_service_import_csv()
async def test_service_update_device()
async def test_service_fetch_emissions()
```

### Integration Tests

```python
# test_integration.py
async def test_full_workflow_import_update_fetch()
async def test_persistence_across_restart()
async def test_event_fires_after_service()
async def test_automation_triggers_on_event()
```

### Manual Testing

1. **Import Test**
   - [ ] Create CSV with 5 devices
   - [ ] Call import service
   - [ ] Verify devices in storage
   - [ ] Restart HA, verify persistence

2. **Update Test**
   - [ ] Update device weight
   - [ ] Update proxy term
   - [ ] Update power values
   - [ ] Verify changes persisted

3. **Fetch Test**
   - [ ] Call fetch emissions
   - [ ] Verify all devices get CO2e values
   - [ ] Test with invalid proxy term
   - [ ] Test with API error

4. **Automation Test**
   - [ ] Create automation that triggers on import_complete
   - [ ] Verify automation runs after import

## Dependencies

### Python Packages
- `homeassistant` - Home Assistant framework
- `aiohttp` - Async HTTP client (for API calls)
- `python-dateutil` - Date parsing

### File System
- Home Assistant config folder: `/config/`
- Storage key: `climate_carbon_devices_{entry_id}`
- CSV file path: User-provided (e.g., `/config/devices.csv`)

### External APIs
- Ecoinvent API (requires valid OAuth2 credentials)

## Deployment

### Installation for Users

1. Copy component to Home Assistant:
   ```bash
   cp -r home-assistant-plugin/custom_components/climate_carbon \
     ~/.homeassistant/custom_components/
   ```

2. Restart Home Assistant

3. Add to configuration.yaml:
   ```yaml
   climate_carbon:
     name: "My Home Carbon"
     ecoinvent_client_id: !secret ecoinvent_id
     ecoinvent_client_secret: !secret ecoinvent_secret
   ```

4. Create Lovelace dashboard with buttons

### Configuration

Users need to provide:
- Ecoinvent Client ID (get from https://accounts.ecoinvent.org/api)
- Ecoinvent Client Secret
- CSV file with device inventory

## Known Limitations (MVP)

1. Single location (Switzerland) - will be configurable in Phase 2.5
2. Manual CSV only - auto-discovery in Phase 3+
3. No progress indication on long operations
4. No device editor UI - use service calls
5. Limited error messages - will improve in Phase 2.5

## Future Enhancements

### Phase 2.5: Polish
- Auto-location detection
- Improved error messages
- Progress indicators
- Device search

### Phase 3: Features
- Weight estimation from model
- Use-phase emissions
- Recommendations
- Visualizations

### Phase 4: Integration
- Mobile app
- Cloud sync
- Public dashboard
- Carbon offset integration

## Success Criteria

✅ **MVP Success**:
- Home owner can import 5 devices in <10 seconds
- Edit any device property without code
- Fetch emissions for all devices in <2 minutes
- Data persists across Home Assistant restarts
- Clear error messages for common issues

✅ **Quality**:
- No data loss
- Handles partial failures gracefully
- Clear documentation with examples
- Works with existing Home Assistant setup
- No performance issues

## Next Steps

1. **Implement Button Platform** (`platforms/button.py`)
   - Create ImportDevicesButton, UpdateDeviceButton, FetchEmissionsButton
   - Register in PLATFORMS

2. **Implement Sensor Platform** (`platforms/sensor.py`)
   - Create sensors for device_count, total_emissions, last_updated
   - Display current values from coordinator

3. **Create Lovelace Card Example**
   - Build UI with buttons and stats
   - Document for users

4. **Add Tests**
   - Unit tests for coordinator
   - Integration tests for services
   - End-to-end scenarios

5. **Documentation**
   - User guide (PHASE_2_EXAMPLES.md) ✅ Done
   - Developer guide (PHASE_2_IMPLEMENTATION.md) ✅ Done
   - Architecture (PHASE_2_UI_GUIDE.md) ✅ Done


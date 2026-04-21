# MVP Configuration and Design Documentation

## Device Data Model

### Device Fields Explanation

#### Required Fields
- **name**: Unique device identifier name (e.g., "Living Room Smart Hub", "Master Bedroom Thermostat")
- **device_manufacturer**: Brand/manufacturer name (e.g., "Philips", "Nest", "Amazon")
- **device_mode**: Device model/type number (e.g., "Hue Bridge", "Learning Thermostat", "Echo Dot")
  - This field helps identify the specific product model for documentation and future weight estimation features
- **device_weight**: Total device weight in kilograms (float)
- **proxy_term**: Ecoinvent activity type used to look up environmental impact data (e.g., "market for communication router")
  - This is a free-text search term that finds matching products in the Ecoinvent database
- **device_purchase_date**: Date device was purchased in ISO format (YYYY-MM-DD)
- **standby_power**: Power consumption in watts when device is idle/standby mode (float)
- **active_power**: Power consumption in watts when device is actively in use (float)

#### Calculated Fields
- **co2e_per_kg**: kg CO2e per kilogram from Ecoinvent database (calculated via API)
- **embodied_carbon**: Total embodied carbon = device_weight × co2e_per_kg (kg CO2e)

## CSV Column Standard Order

All device data exports MUST use this column order to ensure consistency across the project:

```
name | device_manufacturer | device_purchase_date | device_weight | standby_power | 
active_power | device_mode | proxy_term | co2e_per_kg | embodied_carbon
```

**Why this order?**
- **Left section** (name, manufacturer, date, weight): Device identification and basic specs
- **Middle section** (power specs): Operational characteristics  
- **Right section** (proxy, CO2e): LCA and calculation data

This order is enforced by:
- [csv_handler.py](src/storage/csv_handler.py): `STANDARD_COLUMN_ORDER` constant
- [device.py](src/models/device.py): `to_dict()` method uses this order
- All CSV exports automatically use this order

**For developers**: When adding new fields, update `STANDARD_COLUMN_ORDER` in csv_handler.py and maintain alphabetical-logical grouping.

## Environmental Impact Configuration

### Current MVP Configuration

All calculations use the following system-wide settings:

**Emissions Scope**: Cradle-to-Gate (Ecoinvent "cutoff" system model)
- Includes: Resource extraction, manufacturing, transportation to product gate
- Excludes: Use phase, end-of-life, recycling
- Why: Most relevant for understanding manufacturing impact of smart home devices

**Geographic Location**: Switzerland (CH)
- Default location for all embodied carbon lookups
- Reflects Swiss electricity grid and transportation patterns
- Other countries available: Global (GLO), and location-specific data as available in Ecoinvent

**Configuration source**: [environmental_config.py](src/config/environmental_config.py)

### How Configuration is Used

The API client automatically applies these parameters:

```python
# Example API call with configuration parameters
GET /v0/datasets?query=market+for+router&geography=CH&system_model=cutoff&version=latest
```

When home owners later get location overrides, they can pass different geography:
```python
client = EcoinventAPIClient(client_id, client_secret, geography="DE")  # Germany
```

## Future Features (Phase 2+)

### 1. Auto-Detect Home Location
**Description**: Automatically determine home location from Home Assistant configuration

**Implementation**:
- Read Home Assistant location settings during plugin initialization
- Convert lat/long to country code
- Map country code to Ecoinvent geography code
- Store result in Home Assistant storage (avoid re-detection on each restart)

**Timeline**: Phase 2

### 2. Home Owner Can Override Location
**Description**: Allow home owners to manually override the detected location

**Implementation**:
- Add location parameter to Home Assistant custom component settings UI
- Validate country code against available Ecoinvent geographies
- Cache selected value in Home Assistant storage
- Trigger recalculation of all devices when location changes

**User experience**: 
- Settings > Climate Carbon > Location: [Select Country] dropdown
- Message: "Detected: Switzerland | Override: [Germany ▼]"

**Timeline**: Phase 2

### 3. Admin Can Change Emissions Scope
**Description**: Allow system administrators to change emissions scope (cradle-to-gate vs cradle-to-grave)

**Implementation**:
- Add system-level configuration parameter in environmental_config.py
- Update `EmissionsScope` enum with additional options: CRADLE_TO_GRAVE (apos), CONSEQUENTIAL
- Provide admin UI to change scope
- Trigger full recalculation when scope changes
- Document impact of each scope in UI help text

**Scopes**:
- **Cradle-to-Gate (cutoff)**: Current MVP - manufacturing only
- **Cradle-to-Grave (apos)**: Add end-of-life impacts
- **Consequential**: Economic allocation method

**Timeline**: Phase 2-3

### 4. Automatic Device Weight Estimation
**Description**: Estimate device weight from manufacturer specs when actual weight not provided

**Implementation**:
- Build weight database: model → typical weight (from manufacturer specs, reviews)
- Use device_mode field to look up typical weight
- Fall back to manual entry if model not found
- Track which weights are estimated vs. measured for transparency

**Example**:
```
device_mode: "Echo Dot 5th Gen" → estimated weight: 0.164 kg
```

**Timeline**: Phase 2

### 5. Integrated Recommendations Engine
**Description**: Show CO2e reduction recommendations based on device lifecycle data

**Recommendations**:
- Devices approaching end-of-life: "Replace with more efficient model: X kg CO2e savings"
- High standby power: "Enable power-down: X kg CO2e annual use-phase savings"
- Bulk replacements: "Group replacements to reduce transportation emissions"

**Timeline**: Phase 3

### 6. Use-Phase Emissions Tracking
**Description**: Calculate use-phase emissions based on power consumption and local grid carbon intensity

**Implementation**:
- Add local grid carbon intensity (g CO2e/kWh) from public data sources
- Calculate annual use-phase: active_power × usage_hours × grid_intensity
- Show embodied vs use-phase emissions breakdown
- Identify high-impact devices for optimization

**Example**:
```
Smart Hub embodied: 16.2 kg CO2e (one-time)
Smart Hub use-phase: 8.76 kg CO2e/year (5W × 8760h × 0.2 kg CO2e/kWh)
```

**Timeline**: Phase 3

## API Implementation Details

### Ecoinvent API Workflow

1. **Search Phase**: Find relevant datasets
   ```
   GET /v0/datasets?query=market+for+router&geography=CH&system_model=cutoff
   ```

2. **Lookup Phase**: Find climate change indicator
   ```
   GET /v0/indicators
   → Find: IPCC 2021 climate change indicator ID (e.g., 694)
   ```

3. **Retrieve Phase**: Get impact scores for specific dataset
   ```
   GET /v0/datasets/{id}?indicator_ids=694&system_model=cutoff&geography=CH
   → Returns: impact_scores[{score: 16.21, unit: "kg CO2 eq", ...}]
   ```

### Required Headers
- `Authorization`: Bearer {access_token} (OAuth2)
- `X-User-Id`: {client_id} (required for datasets endpoint)

### Caching Strategy
- Cache CO2e per kg values in `.ecoinvent_cache/co2e_cache.json`
- Cache persists across runs to reduce API calls
- Use `--clear-cache` flag to reset if needed

## Development Guidelines

### When Adding New Configuration
1. Add to `environmental_config.py` with clear documentation
2. Update this file to document purpose and future plans
3. Add to `GETTING_STARTED.md` if affects users
4. Link configuration to API calls with debug logging

### When Modifying CSV Columns
1. Update `STANDARD_COLUMN_ORDER` in csv_handler.py
2. Update Device.to_dict() to match order
3. Update this documentation
4. Update example_devices.csv
5. Verify tests pass

### Testing Configuration Changes
```bash
# Test with different geography
python main.py --input devices.csv --geography DE

# Test with different scope (future)
python main.py --input devices.csv --scope cradle-to-grave

# Verify column order
cat example_devices_with_carbon.csv | head -1
```


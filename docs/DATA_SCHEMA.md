# Data Schema and Models

## Overview

This document describes the data structures and schemas used across the CatHack2026 project.

## Smart Device Model

### Device Schema

All smart devices follow this base schema:

```json
{
  "device_id": "string (unique identifier)",
  "name": "string (user-friendly name)",
  "device_type": "string (appliance|hvac|renewable|other)",
  "location": "string (room or area)",
  "manufacturer": "string",
  "model": "string",
  "year_installed": "integer",
  "status": "string (active|inactive|error)",
  "power_rating_kw": "number",
  "metadata": {
    "key": "any (device-specific metadata)"
  }
}
```

### Device Types and Specific Fields

#### HVAC (Heat Pump, Furnace, AC)
```json
{
  "device_type": "heat_pump",
  "location": "attic",
  "capacity_kw": 5.0,
  "efficiency_rating": "HSPF:8.5",
  "fuel_type": "electric",
  "metadata": {
    "refrigerant": "R-410A",
    "var_speed": true
  }
}
```

#### Appliances (Washer, Dryer, Dishwasher)
```json
{
  "device_type": "washing_machine",
  "location": "laundry_room",
  "capacity_kg": 5.5,
  "efficiency_tiers": "ENERGY_STAR",
  "water_usage_liters": 45,
  "metadata": {
    "cycles": ["normal", "eco", "quick"]
  }
}
```

#### Renewable Energy (Solar, Wind)
```json
{
  "device_type": "solar_pv",
  "location": "roof",
  "capacity_kw": 6.0,
  "orientation": "south",
  "tilt_angle": 35,
  "efficiency_percent": 18.5,
  "metadata": {
    "panel_count": 20,
    "inverter_type": "string"
  }
}
```

#### Water Heating
```json
{
  "device_type": "water_heater",
  "location": "basement",
  "capacity_liters": 80,
  "fuel_type": "electric|gas|solar",
  "efficiency_rating": "EF:0.95",
  "metadata": {
    "insulation_r_value": 12.5
  }
}
```

## Home Inventory Model

```json
{
  "home_id": "string (unique identifier)",
  "name": "string (home address or name)",
  "square_feet": "number",
  "year_built": "integer",
  "climate_zone": "string (e.g., 'cold', 'temperate', 'hot')",
  "residents": "integer (number of people)",
  "devices": [Device],
  "metadata": {
    "utility_company": "string",
    "grid_operator": "string",
    "renewable_percent": "number"
  }
}
```

## Carbon Metrics Model

### Device-Level Metrics
```json
{
  "device_id": "string",
  "metric_type": "string (operational|embodied|total)",
  "timestamp": "ISO 8601 datetime",
  "carbon_kg": "number (kg CO₂e)",
  "carbon_intensity": "number (g CO₂e/kWh)",
  "energy_consumption_kwh": "number",
  "efficiency_rating": "number (0-100, higher = better)",
  "period": "string (hourly|daily|monthly)",
  "metadata": {
    "grid_source": "string",
    "renewable_percent": "number"
  }
}
```

### Home-Level Metrics
```json
{
  "home_id": "string",
  "timestamp": "ISO 8601 datetime",
  "total_carbon_kg": "number (kg CO₂e)",
  "embodied_carbon_kg": "number (kg CO₂e from manufacturing)",
  "operational_carbon_kg": "number (kg CO₂e from use)",
  "energy_consumption_kwh": "number",
  "renewable_generation_kwh": "number",
  "net_carbon_emissions": "number (total - renewable offset)",
  "carbon_per_capita": "number (kg CO₂e per resident)",
  "period": "string (hourly|daily|monthly)",
  "comparison": {
    "vs_previous_period": "number (percent change)",
    "vs_regional_average": "number (kg CO₂e difference)"
  }
}
```

## LCA (Lifecycle Assessment) Data

### ecoinvent Dataset Map
```json
{
  "device_type": "string",
  "ecoinvent_dataset_id": "string (UUID)",
  "name": "string (LCA name)",
  "embodied_carbon_kg": "number (per unit)",
  "manufacturing_carbon_kg": "number",
  "transportation_carbon_kg": "number",
  "end_of_life_carbon_kg": "number (negative if recycled)",
  "lifespan_years": "integer",
  "annual_operational_carbon": "number",
  "metadata": {
    "data_quality": "string (high|medium|low)",
    "last_updated": "ISO 8601 date",
    "source": "string"
  }
}
```

## Recommendations Model

```json
{
  "recommendation_id": "string (UUID)",
  "home_id": "string",
  "type": "string (action|automation|replacement)",
  "title": "string",
  "description": "string",
  "device_id": "string (optional, target device)",
  "estimated_carbon_savings_kg": "number",
  "estimated_cost_usd": "number (optional)",
  "payback_period_years": "number (optional)",
  "priority": "string (low|medium|high)",
  "implementation": {
    "steps": ["string"],
    "automation_yaml": "string (optional)"
  },
  "created_at": "ISO 8601 datetime",
  "expires_at": "ISO 8601 datetime"
}
```

### Recommendation Types

#### Action Recommendation
```json
{
  "type": "action",
  "title": "Install programmable thermostat",
  "estimated_carbon_savings_kg": 500,
  "estimated_cost_usd": 200,
  "payback_period_years": 2.5
}
```

#### Automation Recommendation
```json
{
  "type": "automation",
  "title": "Shift load to low carbon times",
  "implementation": {
    "automation_yaml": "..."
  }
}
```

#### Replacement Recommendation
```json
{
  "type": "replacement",
  "title": "Replace old furnace with heat pump",
  "device_id": "hvac_furnace_1",
  "estimated_carbon_savings_kg": 2000,
  "payback_period_years": 7
}
```

## API Request/Response Models

### Get Home Metrics Request
```json
{
  "home_id": "string",
  "period": "string (hourly|daily|monthly|yearly)",
  "start_date": "ISO 8601 date",
  "end_date": "ISO 8601 date"
}
```

### Get Home Metrics Response
```json
{
  "home_id": "string",
  "metrics": [CarbonMetrics],
  "devices": [Device],
  "summary": {
    "total_carbon_kg": "number",
    "average_carbon_daily": "number",
    "trend": "string (increasing|stable|decreasing)"
  }
}
```

### Ingest Inventory Request
```json
{
  "home_id": "string",
  "devices": [Device],
  "metadata": {
    "source": "string (ha|manual|api)",
    "timestamp": "ISO 8601 datetime"
  }
}
```

### Ingest Inventory Response
```json
{
  "success": "boolean",
  "devices_processed": "integer",
  "devices_with_errors": "integer",
  "errors": [
    {
      "device_id": "string",
      "error": "string"
    }
  ]
}
```

## Time Series Data

### Metric Historical Data
```json
{
  "device_id": "string",
  "metric_type": "string",
  "time_series": [
    {
      "timestamp": "ISO 8601 datetime",
      "value": "number",
      "unit": "string (kg|g|kwh)"
    }
  ]
}
```

## Configuration Schemas

### Data Source Configuration
```yaml
ecoinvent:
  api_url: "https://api.ecoinvent.org"
  username: "${ECOINVENT_USERNAME}"
  password: "${ECOINVENT_PASSWORD}"
  cache_ttl_hours: 24

public_data:
  grid_carbon:
    api_url: "https://api.electricitymap.org"
    api_key: "${GRID_API_KEY}"
  weather:
    api_url: "https://api.openweathermap.org"
    api_key: "${WEATHER_API_KEY}"

storage:
  type: "sqlite|postgresql"
  connection_string: "${DB_CONNECTION_STRING}"
```

---

All timestamps use ISO 8601 format (YYYY-MM-DDTHH:MM:SSZ).
All carbon values in kg CO₂ equivalent unless otherwise noted.
All monetary values in USD unless otherwise specified.

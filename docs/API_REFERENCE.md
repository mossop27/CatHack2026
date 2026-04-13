# API Reference - Data Processing Module

## Overview

The Data Processing Module exposes a REST API for the Home Assistant plugin and other clients to interact with carbon metrics and recommendations.

**Base URL**: `/api/v1`

## Authentication

Currently, no authentication is implemented (intended for internal use within hackathon). Add authentication layers before production deployment.

## Endpoints

### Home Metrics

#### Get Current Home Carbon Metrics
Get real-time carbon metrics for a home.

```
GET /api/v1/home/{home_id}/metrics
```

**Parameters:**
- `home_id` (path): Unique home identifier
- `period` (query, optional): `hourly|daily|monthly|yearly` (default: daily)

**Response (200 OK):**
```json
{
  "home_id": "my_home",
  "timestamp": "2026-04-13T12:30:00Z",
  "total_carbon_kg": 45.3,
  "embodied_carbon_kg": 1.2,
  "operational_carbon_kg": 44.1,
  "energy_consumption_kwh": 52.4,
  "renewable_generation_kwh": 8.5,
  "net_emissions_kg": 36.8,
  "carbon_per_capita": 12.1,
  "period": "daily",
  "devices": {
    "hvac_living_room": {
      "carbon_kg": 15.3,
      "energy_kwh": 18.2
    },
    "water_heater": {
      "carbon_kg": 8.1,
      "energy_kwh": 9.5
    }
  },
  "comparison": {
    "vs_previous_day": -5.2,
    "vs_regional_avg": -12.1
  }
}
```

**Error (404 Not Found):**
```json
{
  "error": "Home not found",
  "home_id": "my_home"
}
```

#### Get Historical Metrics
Get historical carbon metrics for analysis and charts.

```
GET /api/v1/home/{home_id}/metrics/history
```

**Parameters:**
- `home_id` (path): Unique home identifier
- `start_date` (query): ISO 8601 date (required)
- `end_date` (query): ISO 8601 date (required)
- `granularity` (query): `hourly|daily|monthly` (default: daily)

**Response (200 OK):**
```json
{
  "home_id": "my_home",
  "start_date": "2026-04-01",
  "end_date": "2026-04-13",
  "granularity": "daily",
  "data_points": [
    {
      "date": "2026-04-01",
      "total_carbon_kg": 42.1,
      "operational_carbon_kg": 41.2,
      "renewable_generation_kwh": 5.2
    },
    {
      "date": "2026-04-02",
      "total_carbon_kg": 45.3,
      "operational_carbon_kg": 44.1,
      "renewable_generation_kwh": 8.5
    }
  ],
  "aggregate": {
    "total_avg": 43.7,
    "max": 48.2,
    "min": 38.1,
    "trend": "stable"
  }
}
```

### Device Management

#### Ingest Smart Home Inventory
Add or update device inventory for a home.

```
POST /api/v1/home/{home_id}/inventory
```

**Request Body:**
```json
{
  "devices": [
    {
      "device_id": "hvac_living_room",
      "name": "Living Room HVAC",
      "device_type": "heat_pump",
      "location": "living_room",
      "capacity_kw": 5.0,
      "year_installed": 2022
    },
    {
      "device_id": "water_heater",
      "name": "Water Heater",
      "device_type": "water_heater",
      "capacity_liters": 80,
      "fuel_type": "electric"
    }
  ],
  "metadata": {
    "source": "home_assistant",
    "timestamp": "2026-04-13T12:30:00Z"
  }
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "home_id": "my_home",
  "devices_processed": 2,
  "devices_with_errors": 0,
  "timestamp": "2026-04-13T12:30:00Z"
}
```

**Error (400 Bad Request):**
```json
{
  "success": false,
  "error": "Validation error",
  "devices_with_errors": 1,
  "errors": [
    {
      "device_id": "hvac_invalid",
      "field": "capacity_kw",
      "error": "Invalid capacity: must be positive number"
    }
  ]
}
```

#### Get Home Inventory
Retrieve current device inventory.

```
GET /api/v1/home/{home_id}/inventory
```

**Response (200 OK):**
```json
{
  "home_id": "my_home",
  "total_devices": 5,
  "devices": [
    {
      "device_id": "hvac_living_room",
      "name": "Living Room HVAC",
      "device_type": "heat_pump",
      "status": "active"
    }
  ]
}
```

#### Get Device Metrics
Get detailed metrics for a specific device.

```
GET /api/v1/home/{home_id}/devices/{device_id}/metrics
```

**Parameters:**
- `home_id` (path): Unique home identifier
- `device_id` (path): Unique device identifier
- `period` (query): `hourly|daily|monthly|yearly` (default: daily)

**Response (200 OK):**
```json
{
  "device_id": "hvac_living_room",
  "name": "Living Room HVAC",
  "type": "heat_pump",
  "timestamp": "2026-04-13T12:30:00Z",
  "carbon_kg": 15.3,
  "carbon_intensity": 292,
  "energy_consumption_kwh": 18.2,
  "efficiency_rating": 85,
  "period": "daily",
  "embodied_carbon_annual": 0.5
}
```

### Recommendations

#### Get Optimization Recommendations
Get suggestions to reduce carbon footprint.

```
GET /api/v1/home/{home_id}/recommendations
```

**Parameters:**
- `home_id` (path): Unique home identifier
- `priority` (query): `all|high|medium|low` (default: all)
- `type` (query): `all|action|automation|replacement` (default: all)

**Response (200 OK):**
```json
{
  "home_id": "my_home",
  "timestamp": "2026-04-13T12:30:00Z",
  "total_recommendations": 3,
  "recommendations": [
    {
      "recommendation_id": "rec_001",
      "type": "automation",
      "title": "Shift laundry to low-carbon hours",
      "description": "Run dishwasher when grid carbon is lowest",
      "priority": "high",
      "estimated_savings_kg": 120,
      "implementation": {
        "automation_name": "low_carbon_dishwasher",
        "yaml": "automation:\n  - alias: Low Carbon Dishwasher..."
      },
      "created_at": "2026-04-13T10:00:00Z"
    },
    {
      "recommendation_id": "rec_002",
      "type": "replacement",
      "title": "Replace furnace with heat pump",
      "device_id": "hvac_furnace_old",
      "priority": "medium",
      "estimated_savings_kg": 2000,
      "estimated_cost": 5000,
      "payback_years": 5.2,
      "created_at": "2026-04-10T09:00:00Z"
    }
  ]
}
```

#### Mark Recommendation as Implemented
Record that a recommendation has been acted upon.

```
POST /api/v1/home/{home_id}/recommendations/{recommendation_id}/implement
```

**Request Body:**
```json
{
  "implementation_date": "2026-04-13T15:00:00Z",
  "notes": "Automation created successfully"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "recommendation_id": "rec_001",
  "status": "implemented"
}
```

### Data Sources and Configuration

#### Get Supported Device Types
List all recognized device types and their LCA mappings.

```
GET /api/v1/config/device-types
```

**Response (200 OK):**
```json
{
  "device_types": [
    {
      "type": "heat_pump",
      "category": "hvac",
      "description": "Air-source or ground-source heat pump",
      "fields": [
        {
          "name": "capacity_kw",
          "type": "number",
          "required": true
        }
      ],
      "lca_data": {
        "embodied_carbon_kg": 450,
        "lifespan_years": 15,
        "efficiency_rating": "HSPF 8.5+"
      }
    }
  ]
}
```

#### Update Configuration
Update data source configurations (admin only).

```
POST /api/v1/config/update
```

**Request Body:**
```json
{
  "grid_carbon_api_key": "new_key",
  "ecoinvent_update_interval_hours": 12
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Configuration updated"
}
```

### Health and Status

#### Health Check
Check if API is running.

```
GET /api/v1/health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "timestamp": "2026-04-13T12:30:00Z",
  "dependencies": {
    "database": "ok",
    "ecoinvent": "ok",
    "grid_data_api": "ok"
  }
}
```

## Error Responses

All endpoints use standard HTTP status codes and error responses:

### 400 Bad Request
```json
{
  "error": "Invalid request",
  "details": "home_id is required",
  "request_id": "req_12345"
}
```

### 404 Not Found
```json
{
  "error": "Resource not found",
  "resource": "home",
  "id": "my_home"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error",
  "message": "Database connection failed",
  "request_id": "req_12345"
}
```

## Rate Limiting

Current limits (subject to change):
- 1000 requests per hour per client
- 100 requests per minute for write operations

Rate limit headers:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1681904400
```

## Pagination

List endpoints support pagination:

```
GET /api/v1/home/{home_id}/metrics/history?page=2&per_page=50
```

**Response:**
```json
{
  "data": [...],
  "pagination": {
    "page": 2,
    "per_page": 50,
    "total": 250,
    "total_pages": 5
  }
}
```

## WebSocket (Future)

Real-time metrics via WebSocket:
```
ws://localhost:8000/api/v1/ws/home/{home_id}
```

Messages:
```json
{
  "type": "metric_update",
  "data": {
    "carbon_kg": 45.3,
    "timestamp": "2026-04-13T12:30:00Z"
  }
}
```

---

**API Version**: 1.0  
**Last Updated**: 2026-04-13  
**Feedback**: Report issues in GitHub Issues

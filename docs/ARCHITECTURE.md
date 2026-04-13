# CatHack2026 System Architecture

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                       Home Assistant (UI)                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │          Climate Carbon Custom Component                 │   │
│  │  - Sensors, automations, user interface                  │   │
│  └────────────────────┬─────────────────────────────────────┘   │
└─────────────────────┼──────────────────────────────────────────┘
                      │ (HTTP REST API)
    ┌─────────────────▼──────────────────┐
    │  Data Processing Module            │
    │  (Python backend)                  │
    │                                    │
    │  ├── Inventory Ingestors           │
    │  ├── Data Validators               │
    │  ├── Processors & Transformers     │
    │  ├── Carbon Calculators            │
    │  └── Recommendation Engine         │
    └──┬─────────┬─────────┬─────────────┘
       │         │         │
       ▼         ▼         ▼
    ┌──────┐ ┌──────────┐ ┌──────────┐
    │Smart │ │ecoinvent │ │ Public   │
    │Home  │ │Database  │ │ Data APIs│
    │APIs  │ │          │ │          │
    └──────┘ └──────────┘ └──────────┘
```

## Component Details

### 1. Home Assistant Component (home-assistant-plugin/)

**Purpose**: User interface and Home Assistant integration

**Key Features**:
- Sensor entities for carbon metrics
- Service calls for data ingestion and recommendations
- Automations based on carbon intensity
- Configuration flow for setup

**Key Files**:
- `__init__.py` - Component initialization
- `coordinator.py` - Handles periodic data updates
- `sensor.py` - Sensor platform definitions
- `service.py` - Service handlers

**Data Flow**:
1. User configures devices in Home Assistant
2. Coordinator periodically queries data processor
3. Sensors update with latest carbon metrics
4. Automations trigger based on thresholds

### 2. Data Processing Module (data-processing/)

**Purpose**: Calculate carbon footprint and provide insights

**Components**:

#### 2.1 Ingestors
- **SmartInventoryIngestor**: Parse device data from HA
- **EcoinventIngestor**: Fetch LCA data from ecoinvent
- **PublicDataIngestor**: Get grid carbon, weather data

#### 2.2 Processors
- **DataValidator**: Ensure data quality
- **DataTransformer**: Normalize formats and units
- **DataAggregator**: Combine data from multiple sources

#### 2.3 Calculators
- **DeviceCalculator**: Per-device carbon impact
- **HomeCalculator**: Aggregate household metrics
- **ImpactMetrics**: LCA calculations

#### 2.4 Models
- **Device**: Smart device representation
- **Inventory**: Collection of devices
- **CarbonMetrics**: Environmental impact data

#### 2.5 Storage
- **Repository**: Persist data (database/files)

### 3. External Data Sources

#### 3.1 Smart Home APIs
- Device inventory and current state
- Energy consumption data
- Device metadata

#### 3.2 ecoinvent Database
- Lifecycle assessment data
- Environmental impact metrics per device type
- Energy mix and manufacturing data

#### 3.3 Public Data APIs
- Grid carbon intensity (varies by region/time)
- Weather and renewable generation
- Energy pricing

## Data Flow Diagrams

### Device Ingestion Flow
```
Smart Home Device
       │
       ▼
SmartInventoryIngestor
       │
       ▼
DataValidator (schema check)
       │
       ▼
DataTransformer (normalize units)
       │
       ▼
Repository (store)
       │
       ▼
Carbon Calculation Service
```

### Carbon Calculation Flow
```
Device Data from Repository
       │
       ▼
Match with ecoinvent LCA data
       │
       ▼
Load grid carbon intensity
       │
       ▼
DeviceCalculator (per-device impact)
       │
       ▼
HomeCalculator (aggregate)
       │
       ▼
Generate Recommendations
       │
       ▼
Return to Home Assistant
```

### Real-time Update Flow
```
Home Assistant (periodic)
       │
       ▼ GET /api/home/{id}/metrics
       │
Data Processor API
       │
       ▼ Query Repository
       │
Repository (cached data)
       │
       ▼ Recalculate metrics
       │
Carbon Calculation Engine
       │
       ▼ Return JSON
       │
Home Assistant
       │
       ▼ Update Sensors
       │
User Interface
```

## Design Principles

### 1. Separation of Concerns
- **Data Processing**: Independent of UI, testable
- **Home Assistant**: Lightweight wrapper, focus on UX
- **Calculation Logic**: Reusable, documented algorithms

### 2. Modularity
- Each ingestor handles one data source
- Each calculator handles one type of computation
- Easy to add new data sources or calculation types

### 3. Data Validation
- Input validation at ingestor boundaries
- Schema validation in processors
- Type hints throughout

### 4. Extensibility
- Plugin architecture for new calculators
- Configuration-driven data mappings
- API versioning for compatibility

### 5. Performance
- Caching of LCA data
- Batch processing where possible
- Async updates to Home Assistant

## Integration Points

### Home Assistant ↔ Data Processor
```
REST API Endpoints:
- GET /api/home/{home_id}/metrics
  Returns: {carbon_footprint, intensity, per_device_metrics}

- POST /api/home/{home_id}/inventory
  Accepts: {devices: [...]}

- GET /api/home/{home_id}/recommendations
  Returns: [{action, impact, savings}]
```

### Data Processor ↔ External Sources
```
ecoinvent API:
- Query LCA datasets by device type

Public Data APIs:
- Grid carbon intensity by region
- Weather and renewable generation
- Energy market prices
```

## Scalability Considerations

### Multi-Home Support
- Separate home_id for each household
- Repository designed for multi-tenant queries
- API endpoints parameterized by home_id

### Data Growth
- Archival of old metrics to cold storage
- Aggregation of historical data
- Batch processing for reporting

### Concurrency
- Async data fetching from external APIs
- Coordinator handles HA update concurrency
- Database connection pooling

## Error Handling

### Data Processor Level
- API timeouts → return cached data
- Invalid device data → log warning, skip device
- Missing LCA data → use defaults, raise alert

### Home Assistant Level
- API unavailable → keep previous sensor state
- Stale data warning when update fails
- User notifications for critical errors

## Future Enhancements

1. **GraphQL API** for more flexible queries
2. **Machine Learning** for predictive optimization
3. **Blockchain** for carbon credits tracking
4. **Mobile App** for homeowner engagement
5. **Integration** with utility provider APIs

---

For implementation details, see module-specific README files.

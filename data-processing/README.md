# Data Processing Module - CatHack2026

The data processing module is responsible for calculating embodied and operational carbon footprints for smart home devices using Ecoinvent LCA data.

## 📋 Overview

This module provides:
- **Smart Home Inventory Ingestion**: CSV import for device inventory management
- **Ecoinvent Integration**: OAuth2 authentication and LCA data queries
- **Carbon Footprint Calculation**: Compute embodied carbon from device weight and LCA data
- **Data Validation**: Ensure data quality and consistency
- **CSV Storage**: Import/export device data with calculated metrics

## 🚀 Quick Start - MVP Usage

### 1. Setup

```bash
# Navigate to data-processing directory
cd data-processing

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Ecoinvent Credentials

Edit `.env` file with your Ecoinvent OAuth2 credentials:
```
ECOINVENT_CLIENT_ID=your-client-id
ECOINVENT_CLIENT_SECRET=your-client-secret
```

See [API_KEY_SETUP.md](../docs/API_KEY_SETUP.md) for detailed instructions.

### 3. Prepare Device Data

Create a CSV file with your smart home device inventory. See `example_devices.csv` for the format.

**Required columns:**
- `name` - Device name
- `device_manufacturer` - Manufacturer
- `device_mode` - Model name
- `device_weight` - Weight in kg
- `proxy_term` - Ecoinvent activity type (e.g., "market for communication router")
- `device_purchase_date` - Purchase date (YYYY-MM-DD)
- `standby_power` - Standby power in watts
- `active_power` - Active power in watts

**Example CSV:**
```csv
name,device_manufacturer,device_mode,device_weight,proxy_term,device_purchase_date,standby_power,active_power
Smart Hub,Philips,Hue Bridge,0.15,market for communication router,2023-01-15,0.5,2.0
Smart Thermostat,Nest,Learning Thermostat,0.2,market for thermostat,2022-06-20,1.0,5.0
```

### 4. Run Calculation

```bash
# Basic usage
python main.py --input devices.csv

# Save to specific output file
python main.py --input devices.csv --output results_with_carbon.csv

# Enable debug logging
python main.py --input devices.csv --debug

# Clear API cache before calculating
python main.py --input devices.csv --clear-cache

# Validate CSV without calculating
python main.py --input devices.csv --validate-only
```

### 5. View Results

The output CSV will include all input columns plus calculated values:
- `embodied_carbon` - Total kg CO₂e for the device
- `co2e_per_kg` - kg CO₂e per kg from Ecoinvent

## 📊 Architecture

```
┌─────────────────────────────────────────┐
│      CLI Entry Point (main.py)          │
├─────────────────────────────────────────┤
│  ┌─────────────────────────────────────┐│
│  │  CSV Storage (csv_handler.py)       ││
│  │  - Load from CSV                    ││
│  │  - Save to CSV                      ││
│  └──────────────┬──────────────────────┘│
│                 │                        │
│  ┌──────────────▼──────────────────────┐│
│  │  Device Calculator                   ││
│  │  - Calculate embodied_carbon         ││
│  │  - Uses: weight × CO2e/kg            ││
│  └──────────────┬──────────────────────┘│
│                 │                        │
│  ┌──────────────▼──────────────────────┐│
│  │  Ecoinvent API Client                ││
│  │  - OAuth2 authentication             ││
│  │  - Query datasets by activity_type   ││
│  │  - Get impact indicators             ││
│  │  - Response caching                  ││
│  └──────────────┬──────────────────────┘│
│                 │                        │
│  ┌──────────────▼──────────────────────┐│
│  │  Device Data Model                   ││
│  │  - Data validation                   ││
│  │  - Field constraints                 ││
│  └────────────────────────────────────┘│
└─────────────────────────────────────────┘
```

## 🏗️ Project Structure

```
data-processing/
├── src/
│   ├── __init__.py
│   ├── config/
│   │   ├── __init__.py
│   │   ├── ecoinvent_config.py      # Credentials management
│   │   └── data_sources.yaml
│   ├── calculators/
│   │   ├── __init__.py
│   │   ├── ecoinvent_client.py      # ⭐ Ecoinvent API client (OAuth2)
│   │   └── device_calculator.py     # Device carbon calculator
│   ├── models/
│   │   ├── __init__.py
│   │   └── device.py                # Device data model with validation
│   ├── storage/
│   │   ├── __init__.py
│   │   └── csv_handler.py           # CSV import/export
│   ├── ingestors/                   # (Future: network discovery, etc.)
│   ├── processors/                  # (Future: data transformation)
│   └── api.py                       # (Future: Home Assistant API)
├── tests/
│   ├── __init__.py
│   ├── unit/                        # Unit tests
│   ├── integration/                 # Integration tests
│   └── fixtures/                    # Test data
├── config/
│   ├── data_sources.yaml
│   └── ecoinvent_mapping.json
├── main.py                          # ⭐ CLI entry point
├── example_devices.csv              # Example device inventory
├── requirements.txt                 # Dependencies
├── requirements-dev.txt             # Dev dependencies
├── .env                             # Credentials (not in git)
├── pytest.ini                       # Pytest configuration
└── README.md                        # This file
├── config/
│   ├── data_sources.yaml
│   └── ecoinvent_mapping.json
├── requirements.txt               # Python dependencies
├── requirements-dev.txt           # Development dependencies
├── setup.py                       # Package setup
├── pytest.ini                     # Testing configuration
└── README.md                      # This file
```

## 🚀 Quick Start

### Installation

```bash
# Clone and navigate to the module
cd data-processing

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # For development
```

### First Steps

1. **Configure data sources** in `config/data_sources.yaml`
2. **Update ecoinvent mappings** in `config/ecoinvent_mapping.json`
3. **Run tests** to verify setup:
   ```bash
   pytest tests/ -v
   ```

## 📦 Module Descriptions

### Ingestors (`src/ingestors/`)
Handle data ingestion from various sources:
- **`smart_inventory.py`**: Parse smart device data (appliances, HVAC, renewable energy systems)
- **`ecoinvent.py`**: Query ecoinvent database, fetch LCA datasets
- **`public_data.py`**: Integrate grid carbon intensity, energy prices, weather data

### Processors (`src/processors/`)
Transform and validate raw data:
- **`validator.py`**: Schema validation, data quality checks
- **`transformer.py`**: Normalize data formats, unit conversions
- **`aggregator.py`**: Combine data from multiple sources

### Calculators (`src/calculators/`)
Compute environmental impact metrics:
- **`device_calculator.py`**: Per-device carbon footprint and impact scores
- **`home_calculator.py`**: Aggregate household metrics
- **`impact_metrics.py`**: Lifecycle assessment and embodied carbon calculations

### Models (`src/models/`)
Define data structures:
- **`device.py`**: Smart device schemas (appliance, HVAC, renewable)
- **`inventory.py`**: Home inventory collections
- **`carbon_metrics.py`**: Carbon footprint and impact data structures

### Storage (`src/storage/`)
Persistent data access:
- **`repository.py`**: Database or file-based storage interface

### API (`src/api.py`)
Public functions for Home Assistant plugin integration. Key exports:
```python
def ingest_smart_inventory(home_id: str, devices: List[Device]) -> InventoryResult
def calculate_home_footprint(home_id: str) -> CarbonMetrics
def get_optimization_recommendations(home_id: str) -> List[Recommendation]
```

## 🧪 Testing

Run tests with pytest:

```bash
# All tests
pytest tests/ -v

# Unit tests only
pytest tests/unit/ -v

# Integration tests
pytest tests/integration/ -v

# With coverage
pytest tests/ --cov=src/ --cov-report=html
```

### Writing Tests
- Place unit tests in `tests/unit/`
- Place integration tests in `tests/integration/`
- Use fixtures in `tests/fixtures/` for common test data
- Aim for 80%+ code coverage

## 📊 Configuration

### `config/data_sources.yaml`
Defines external data source credentials and endpoints:
```yaml
ecoinvent:
  username: ${ECOINVENT_USERNAME}
  password: ${ECOINVENT_PASSWORD}
  api_url: https://api.ecoinvent.org

public_data:
  grid_carbon_api: https://api.electricitymap.org
  weather_api: https://api.openweathermap.org
```

### `config/ecoinvent_mapping.json`
Maps device types to ecoinvent datasets:
```json
{
  "heat_pump": "7635e4d5-9d3a-3b2f-a1c2-4d5f6e7a8b9c",
  "washing_machine": "3a1b2c3d-4e5f-6a7b-8c9d-0e1f2a3b4c5d"
}
```

## 🔌 API Interface (for Home Assistant Plugin)

Key functions exposed via `src/api.py`:

```python
# Ingest home inventory
ingest_smart_inventory(home_id: str, devices: List[Device]) -> InventoryResult

# Get current carbon footprint
calculate_home_footprint(home_id: str) -> CarbonMetrics

# Get optimization suggestions
get_optimization_recommendations(home_id: str) -> List[Recommendation]

# Query historical data
get_historical_metrics(home_id: str, start: datetime, end: datetime) -> List[CarbonMetrics]
```

See [docs/API_REFERENCE.md](../docs/API_REFERENCE.md) for full API specification.

## 📝 Development Guidelines

### Code Style
- Follow PEP 8 with Black formatter
- Use type hints for all functions
- Write docstrings (Google style) for public APIs

### Logging
```python
import logging
logger = logging.getLogger(__name__)
logger.info("Processing %d devices", len(devices))
```

### Error Handling
- Define custom exceptions in module init
- Raise specific exceptions (not generic `Exception`)
- Handle external API failures gracefully

### Adding Dependencies
```bash
pip install new-package
pip freeze > requirements.txt
```

## 🔗 Integration Points

The data processing module interfaces with:

1. **Home Assistant Plugin**: Provides carbon footprint calculations and recommendations
2. **Smart Home Systems**: Ingests device inventory and current state
3. **ecoinvent Database**: Fetches environmental impact data
4. **Public Data APIs**: Grid carbon intensity, weather, etc.

See [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) for detailed system design.

## 📚 Additional Resources

- [Python Best Practices](https://pep8.org/)
- [pytest Documentation](https://docs.pytest.org/)
- [ecoinvent API Docs](https://www.ecoinvent.org/)
- [Type Hints Guide](https://docs.python.org/3/library/typing.html)

## 🆘 Troubleshooting

**Import errors?** Make sure the virtual environment is activated and dependencies installed:
```bash
pip install -r requirements.txt
```

**Tests failing?** Check test fixtures and mock configurations are correct:
```bash
pytest tests/ -v --tb=long
```

**Configuration issues?** Verify `config/data_sources.yaml` has correct credentials:
```bash
python -m src.config.loader  # Test config loading
```

---

Need help? Check the project wiki or open an issue!

# Data Processing Module - CatHack2026

The data processing module is responsible for ingesting, validating, and analyzing data from multiple sources to calculate the carbon footprint of smart homes.

## 📋 Overview

This module provides:
- **Smart Home Inventory Ingestion**: Parse and validate device inventories from smart home systems
- **ecoinvent Integration**: Query and process lifecycle assessment (LCA) data
- **Public Data Integration**: Aggregate environmental and climate data from public sources
- **Carbon Footprint Calculation**: Compute environmental impact metrics
- **Data Validation**: Ensure data quality and consistency

## 🏗️ Project Structure

```
data-processing/
├── src/
│   ├── __init__.py
│   ├── config/                    # Configuration management
│   │   └── data_sources.yaml
│   ├── ingestors/                 # Data ingestion modules
│   │   ├── __init__.py
│   │   ├── smart_inventory.py
│   │   ├── ecoinvent.py
│   │   └── public_data.py
│   ├── processors/                # Data processing logic
│   │   ├── __init__.py
│   │   ├── validator.py
│   │   ├── transformer.py
│   │   └── aggregator.py
│   ├── calculators/               # Carbon footprint calculations
│   │   ├── __init__.py
│   │   ├── device_calculator.py
│   │   ├── home_calculator.py
│   │   └── impact_metrics.py
│   ├── models/                    # Data models and schemas
│   │   ├── __init__.py
│   │   ├── device.py
│   │   ├── inventory.py
│   │   └── carbon_metrics.py
│   ├── storage/                   # Data persistence
│   │   ├── __init__.py
│   │   └── repository.py
│   └── api.py                     # Public API for Home Assistant plugin
├── tests/
│   ├── __init__.py
│   ├── unit/                      # Unit tests
│   ├── integration/               # Integration tests
│   └── fixtures/                  # Test data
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

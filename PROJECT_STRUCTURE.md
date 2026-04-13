# CatHack2026 Project Structure

## Complete Directory Tree

```
CatHack2026/
├── .github/
│   └── copilot-instructions.md         # GitHub Copilot instructions for developers
│
├── data-processing/                     # ETL and Analytics Module
│   ├── src/                             # Core Python modules
│   │   ├── __init__.py
│   │   ├── api.py                       # Public REST API interface
│   │   ├── config/                      # Configuration loading
│   │   │   └── __init__.py
│   │   ├── ingestors/                   # Data ingestion adapters
│   │   │   └── __init__.py
│   │   │       ├── smart_inventory.py   # Smart home device data
│   │   │       ├── ecoinvent.py         # LCA database integration
│   │   │       └── public_data.py       # Grid & environmental data
│   │   ├── processors/                  # Data processing pipeline
│   │   │   └── __init__.py
│   │   │       ├── validator.py         # Data validation
│   │   │       ├── transformer.py       # Data normalization
│   │   │       └── aggregator.py        # Data aggregation
│   │   ├── calculators/                 # Carbon calculation engines
│   │   │   └── __init__.py
│   │   │       ├── device_calculator.py # Per-device metrics
│   │   │       ├── home_calculator.py   # Household aggregation
│   │   │       └── impact_metrics.py    # LCA calculations
│   │   ├── models/                      # Data models and schemas
│   │   │   ├── __init__.py
│   │   │   ├── device.py                # Device model
│   │   │   ├── inventory.py             # Inventory collection
│   │   │   └── carbon_metrics.py        # Carbon data structures
│   │   └── storage/                     # Data persistence layer
│   │       └── __init__.py
│   │           └── repository.py        # Database abstraction
│   ├── tests/                           # Test Suite
│   │   ├── __init__.py
│   │   ├── unit/                        # Unit tests
│   │   │   └── __init__.py
│   │   │       └── [unit tests]
│   │   ├── integration/                 # Integration tests
│   │   │   └── __init__.py
│   │   │       └── [integration tests]
│   │   └── fixtures/                    # Test data/mocks
│   │       └── __init__.py
│   ├── config/                          # Configuration files
│   │   ├── data_sources.yaml            # Data source credentials
│   │   └── ecoinvent_mapping.json       # LCA data mappings
│   ├── requirements.txt                 # Production dependencies
│   ├── requirements-dev.txt             # Development dependencies
│   ├── pytest.ini                       # Test configuration
│   ├── setup.py                         # Package setup (optional)
│   └── README.md                        # Module-specific documentation
│
├── home-assistant-plugin/               # Home Assistant Custom Component
│   ├── custom_components/
│   │   └── climate_carbon/              # Main component
│   │       ├── __init__.py              # Component initialization
│   │       ├── manifest.json            # Component metadata
│   │       ├── const.py                 # Constants
│   │       ├── config_flow.py           # Configuration UI
│   │       ├── coordinator.py           # Data coordinator
│   │       ├── entity.py                # Base entities
│   │       ├── service.py               # Service handlers
│   │       ├── models/                  # Data models
│   │       │   ├── __init__.py
│   │       │   ├── carbon_metrics.py
│   │       │   └── recommendation.py
│   │       ├── platforms/               # Platform integrations
│   │       │   ├── __init__.py
│   │       │   ├── sensor.py            # Sensor platform
│   │       │   ├── button.py            # Button platform
│   │       │   └── image.py             # Image platform
│   │       └── strings.json             # Localization strings
│   ├── tests/                           # Component tests
│   │   ├── __init__.py
│   │   ├── test_init.py
│   │   ├── test_config_flow.py
│   │   ├── test_coordinator.py
│   │   └── fixtures/
│   ├── examples/                        # Configuration examples
│   │   ├── configuration.yaml           # HA config template
│   │   └── automations.yaml             # Automation examples
│   ├── requirements.txt                 # Dependencies
│   └── README.md                        # Module-specific documentation
│
├── docs/                                # Project Documentation
│   ├── ARCHITECTURE.md                  # System design and diagrams
│   ├── API_REFERENCE.md                 # REST API specification
│   ├── DATA_SCHEMA.md                   # Data models and schemas
│   └── DEPLOYMENT.md                    # Production deployment guide
│
├── scripts/                             # Development Scripts
│   ├── setup-dev.sh                     # Development environment setup
│   └── run-tests.sh                     # Run test suite
│
├── README.md                            # Project overview
├── QUICK_START.md                       # Quick reference guide
├── CONTRIBUTING.md                      # Development guidelines
└── LICENSE                              # Project license (optional)
```

## File Descriptions

### Root Level
- **README.md** - Project overview and team organization
- **QUICK_START.md** - Quick reference guide for developers
- **CONTRIBUTING.md** - Development workflow and standards
- **.github/copilot-instructions.md** - GitHub Copilot configuration for the AI assistant

### Data Processing Module (`data-processing/`)
Responsible for ETL pipelines, data validation, and carbon calculations.

**Key subdirectories:**
- **src/** - Core application code
- **tests/** - Unit and integration tests
- **config/** - Configuration files and data mappings

**Key files:**
- **requirements.txt** - Python dependencies
- **pytest.ini** - Test configuration
- **src/api.py** - Public REST API interface

### Home Assistant Plugin (`home-assistant-plugin/`)
Home Assistant custom component for displaying carbon metrics and triggering automations.

**Key subdirectories:**
- **custom_components/climate_carbon/** - Main component code
- **tests/** - Component tests
- **examples/** - Configuration examples

**Key files:**
- **manifest.json** - Component metadata
- **requirements.txt** - Dependencies

### Documentation (`docs/`)
- **ARCHITECTURE.md** - System design with diagrams
- **API_REFERENCE.md** - REST API endpoints and schemas
- **DATA_SCHEMA.md** - Data models used throughout the system
- **DEPLOYMENT.md** - Production deployment procedures

### Scripts (`scripts/`)
- **setup-dev.sh** - Automated development environment setup
- **run-tests.sh** - Run all tests with coverage reporting

---

## Module Responsibilities

### Data Processing Team
- Ingest smart home device data
- Query ecoinvent LCA database
- Fetch grid carbon intensity and weather
- Validate and transform data
- Calculate carbon footprint metrics
- Generate optimization recommendations
- Expose REST API

### Home Assistant Team
- Build configuration flow for setup
- Create sensor entities for metrics
- Implement service handlers
- Develop automation using carbon metrics
- Handle errors and edge cases
- Test component integration

---

## Key Integration Points

1. **Data Processor ↔ ecoinvent DB**
   - Query LCA datasets
   - Match device types to environmental impact data

2. **Data Processor ↔ Public APIs**
   - Grid carbon intensity
   - Weather forecasts
   - Energy pricing data

3. **HA Plugin ↔ Data Processor**
   - GET metrics (every 5 minutes)
   - POST device inventory (on update)
   - GET recommendations (hourly)

---

## Getting Started

1. **Review documentation** in this order:
   - [README.md](README.md)
   - [QUICK_START.md](QUICK_START.md)
   - [CONTRIBUTING.md](CONTRIBUTING.md)

2. **Choose your team:**
   - Data Processing: See [data-processing/README.md](data-processing/README.md)
   - Home Assistant: See [home-assistant-plugin/README.md](home-assistant-plugin/README.md)

3. **Setup environment:**
   ```bash
   chmod +x scripts/setup-dev.sh
   ./scripts/setup-dev.sh
   ```

4. **Read system design:**
   - See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

5. **Start coding:**
   - Pick an issue from GitHub Issues
   - Create a feature branch
   - Write tests + code
   - Submit pull request

---

For detailed information, see the [docs/](docs/) directory.

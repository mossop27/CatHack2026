# Contributing to CatHack2026

## Code of Conduct

This project is part of the CatHack2026 hackathon. Please treat all collaborators with respect and maintain a positive, inclusive environment.

## Getting Started

### Setup Development Environment

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_ORG/CatHack2026.git
   cd CatHack2026
   ```

2. **Choose your module**
   - Data Processing: `cd data-processing`
   - Home Assistant Plugin: `cd home-assistant-plugin`

3. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

## Development Workflow

### 1. Create a Feature Branch
```bash
git checkout -b feature/short-description
```

Branch naming:
- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation updates
- `refactor/` - Code refactoring
- `test/` - Test additions

### 2. Make Your Changes

Follow the coding guidelines below.

### 3. Test Your Changes

#### Data Processing Module
```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/unit/test_calculator.py -v

# Run with coverage
pytest tests/ --cov=src/ --cov-report=html
```

#### Home Assistant Plugin
```bash
# Run component tests
pytest tests/ -v

# Validate component loads
python -m custom_components.climate_carbon
```

### 4. Commit with Clear Messages

```bash
git commit -m "feat: add carbon intensity calculation

- Implement DeviceCalculator for per-device metrics
- Add unit tests with 95% coverage
- Update API documentation"
```

Commit message format:
```
<type>: <subject>

<body (optional)>

<footer (optional)>
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

### 5. Push and Create Pull Request

```bash
git push origin feature/short-description
```

Create pull request on GitHub with:
- Clear description of changes
- Links to related issues
- Screenshots or demos if applicable

### 6. Code Review

- Request review from team leads
- Address feedback with new commits
- Get approval before merging

## Coding Guidelines

### Python Style

**PEP 8 with Black**:
```bash
# Format code
black src/
isort src/  # Sort imports

# Check style
pylint src/
mypy src/  # Type checking
```

**Type Hints** (required for public APIs):
```python
def calculate_carbon_footprint(
    devices: List[Device],
    grid_intensity: float
) -> CarbonMetrics:
    """Calculate total carbon footprint.
    
    Args:
        devices: List of smart devices
        grid_intensity: g CO₂e/kWh for current grid
        
    Returns:
        Aggregated carbon metrics for all devices
    """
    pass
```

**Docstrings** (Google style):
```python
class CarbonCalculator:
    """Computes carbon impact for smart home devices.
    
    This class handles lifecycle assessment calculations and
    operational carbon accounting for various device types.
    
    Attributes:
        lca_database: Mapping of device types to LCA data
        grid_intensity: Current grid carbon intensity
    """
```

**Error Handling**:
```python
try:
    metrics = processor.calculate(device_data)
except ValueError as e:
    logger.error("Invalid device data: %s", e)
    raise ProcessingError(f"Cannot process device: {e}")
except Exception as e:
    logger.exception("Unexpected error in calculation")
    raise
```

**Logging**:
```python
import logging
logger = logging.getLogger(__name__)

logger.debug("Processing %d devices", len(devices))
logger.info("Carbon calculation completed: %.2f kg CO₂e", total)
logger.warning("Missing LCA data for device type: %s", device_type)
logger.error("Failed to fetch grid intensity data")
```

### Home Assistant Component Code

Follow [Home Assistant Development Guidelines](https://developers.home-assistant.io/):

```python
"""Climate Carbon Home Assistant Component."""
from __future__ import annotations

from typing import Any

from .const import DOMAIN, PLATFORMS

async def async_setup(hass, config):
    """Set up the Climate Carbon integration."""
    hass.data.setdefault(DOMAIN, {})
    return True

async def async_setup_entry(hass, entry):
    """Set up Climate Carbon from a config entry."""
    # Implementation
    return True
```

## Testing Requirements

### Test Coverage
- Target 80%+ coverage for data processing
- Target 85%+ coverage for HA component
- All public APIs must have tests

### Test Structure
```
tests/
├── unit/                    # Fast, isolated tests
│   ├── test_calculator.py
│   └── test_validator.py
├── integration/             # End-to-end workflows
│   ├── test_inventory_ingestion.py
│   └── test_api_flow.py
└── fixtures/               # Shared test data
    └── sample_devices.json
```

### Test Examples

**Unit Test** (data processing):
```python
import pytest
from src.calculators import DeviceCalculator

@pytest.fixture
def calculator():
    return DeviceCalculator(lca_database={...})

def test_heat_pump_carbon_calculation(calculator):
    """Test carbon calculation for heat pump."""
    device = Device(type="heat_pump", power_rating=5.0)
    result = calculator.calculate(device, grid_intensity=300)
    
    assert result.carbon_kg > 0
    assert result.energy_kwh == pytest.approx(5.0 * 24)
```

**HA Component Test**:
```python
import pytest
from homeassistant.core import HomeAssistant
from .const import DOMAIN

@pytest.mark.asyncio
async def test_component_setup(hass: HomeAssistant):
    """Test component setup."""
    result = await async_setup(hass, {DOMAIN: {...}})
    assert result is True
    assert DOMAIN in hass.data
```

## Documentation

### README Updates
When adding features, update relevant README files:
- Root [README.md](README.md)
- Module-specific READMEs
- Inline code comments

### API Changes
Update [docs/API_REFERENCE.md](docs/API_REFERENCE.md) with:
- New endpoint specifications
- Request/response schemas
- Error codes

### Architecture Changes
Update [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) with:
- System diagram changes
- New component descriptions
- Integration flow updates

## Common Tasks

### Adding a New Data Source Ingestor

1. Create file `src/ingestors/my_source.py`
2. Implement `BaseIngestor` interface
3. Add configuration to `config/data_sources.yaml`
4. Write unit tests in `tests/unit/test_my_ingestor.py`
5. Update README documentation

### Adding a New Device Type

1. Add schema to `docs/DATA_SCHEMA.md`
2. Create device model in `src/models/device.py`
3. Add LCA mapping in `config/ecoinvent_mapping.json`
4. Update calculator logic in `src/calculators/`
5. Write tests validating calculation

### Adding a HA Sensor Entity

1. Implement in `custom_components/climate_carbon/sensor.py`
2. Define platform constants
3. Add to `PLATFORMS` in `__init__.py`
4. Write tests in `tests/test_sensor.py`
5. Update `strings.json` for localization

## Code Review Checklist

Before submitting a PR, ensure:

- [ ] Code follows PEP 8 / HA guidelines
- [ ] All tests pass locally (`pytest` or `./scripts/run-tests.sh`)
- [ ] New tests added for new functionality
- [ ] Test coverage meets minimum threshold
- [ ] Type hints added for all public APIs
- [ ] Docstrings written (Google style)
- [ ] Error handling implemented
- [ ] Logging added for debugging
- [ ] README or docs updated if needed
- [ ] No debug code or console.log left in
- [ ] Commits have clear messages
- [ ] Related issues mentioned in PR

## Reporting Issues

Found a bug? Please report it with:

1. **Clear title** - What's broken?
2. **Description** - Steps to reproduce
3. **Expected behavior** - What should happen
4. **Actual behavior** - What actually happens
5. **Environment** - OS, Python version, etc.
6. **Logs** - Error messages and stack traces
7. **Screenshots** - If applicable

## Getting Help

- Check existing issues for similar problems
- Review documentation in `docs/`
- Ask in GitHub Discussions
- Reach out to team leads

## Merging Guidelines

PRs are merged by team leads after:
- ✅ All tests pass
- ✅ Code review approved
- ✅ No merge conflicts
- ✅ At least one approval

## Versioning

This project uses [Semantic Versioning](https://semver.org/):
- **MAJOR** - Breaking changes
- **MINOR** - New features (backward compatible)
- **PATCH** - Bug fixes

---

Thank you for contributing! 🚀

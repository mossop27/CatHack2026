# Quick Reference Guide - CatHack2026 Smart Homes Challenge

## 📚 Project Overview

**Goal**: Track and optimize smart home carbon footprint using lifecycle assessment data and environmental metrics.

**Teams**: Data Processing + Home Assistant Integration

---

## 🏗️ Project Structure

```
CatHack2026/
├── data-processing/          # ETL and calculations team
│   ├── src/                  # Core modules
│   │   ├── ingestors/        # Data ingestion
│   │   ├── processors/       # Data validation & transformation
│   │   ├── calculators/      # Carbon calculations
│   │   ├── models/           # Data structures
│   │   └── api.py            # Public API
│   └── tests/                # Test suite
├── home-assistant-plugin/    # Home Assistant integration team
│   ├── custom_components/climate_carbon/
│   ├── tests/
│   └── examples/
├── docs/                     # Documentation
│   ├── ARCHITECTURE.md       # System design
│   ├── API_REFERENCE.md      # API endpoints
│   └── DATA_SCHEMA.md        # Data models
└── scripts/                  # Setup and utilities
```

---

## 🚀 Quick Start

### 1. Setup Development Environment

```bash
# Make setup script executable
chmod +x scripts/setup-dev.sh

# Run setup
./scripts/setup-dev.sh
```

### 2. Activate Your Module

**Data Processing:**
```bash
cd data-processing
source venv/bin/activate  # macOS/Linux
# or: venv\Scripts\activate  # Windows
```

**Home Assistant:**
```bash
cd home-assistant-plugin
source venv_ha/bin/activate
```

### 3. Run Tests

```bash
# Data Processing
cd data-processing && pytest tests/ -v

# Home Assistant
cd home-assistant-plugin && pytest tests/ -v
```

---

## 📊 Data Processing Team

**Focus**: Ingest data, calculate carbon, provide APIs

### Key Components

| Component | Purpose |
|-----------|---------|
| **Ingestors** | Pull data from smart homes, ecoinvent, public APIs |
| **Processors** | Validate, transform, aggregate data |
| **Calculators** | Compute carbon footprint metrics |
| **Storage** | Persist and query data |
| **API** | REST endpoints for Home Assistant plugin |

### Main API Endpoints

```bash
# Get home carbon metrics
GET /api/v1/home/{home_id}/metrics

# Submit device inventory
POST /api/v1/home/{home_id}/inventory

# Get recommendations
GET /api/v1/home/{home_id}/recommendations
```

See [docs/API_REFERENCE.md](docs/API_REFERENCE.md) for full specification.

### Writing Code

```python
# Always add type hints
def calculate_device_carbon(
    device: Device,
    grid_intensity: float
) -> float:
    """Calculate carbon impact.
    
    Args:
        device: Smart device with usage data
        grid_intensity: g CO₂e/kWh from current grid
        
    Returns:
        Carbon impact in kg CO₂e
    """
    pass

# Test your code
pytest tests/unit/test_calculator.py -v
```

### Key Information

- **Data Formats**: See [docs/DATA_SCHEMA.md](docs/DATA_SCHEMA.md)
- **LCA Mappings**: See `config/ecoinvent_mapping.json`
- **Configuration**: See `config/data_sources.yaml`

---

## 🏠 Home Assistant Team

**Focus**: Build HA custom component, create sensors and automations

### Key Components

| Component | Purpose |
|-----------|---------|
| **Config Flow** | Setup wizard in HA UI |
| **Coordinator** | Fetch periodic updates from processor |
| **Sensors** | Create carbon metric entities |
| **Services** | Handle data ingestion calls |
| **Automations** | Enable carbon-aware rules |

### Creating Sensors

```python
# custom_components/climate_carbon/sensor.py
async def async_setup_entry(hass, entry, async_add_entities):
    """Set up sensors."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    
    async_add_entities([
        CarbonFootprintSensor(coordinator),
        CarbonIntensitySensor(coordinator),
    ])
```

### Configuration Example

```yaml
# In Home Assistant configuration.yaml
climate_carbon:
  home_id: my_home
  data_processor_endpoint: http://localhost:8000
  devices:
    - name: "HVAC System"
      device_id: hvac_123
      device_type: heat_pump
```

### Testing

```bash
pytest tests/ -v
# Or in HA: Settings → Developer Tools → Check YAML
```

---

## 🔗 Team Coordination

### Shared Interface

The connection between teams uses HTTP REST API:

**Data Processor** (http://localhost:8000)
```
GET /api/v1/home/{id}/metrics → CarbonMetrics JSON
POST /api/v1/home/{id}/inventory → {devices}
GET /api/v1/home/{id}/recommendations → [Recommendation]
```

**Important**: Document breaking changes before implementing!

### Key Data Contracts

See [docs/DATA_SCHEMA.md](docs/DATA_SCHEMA.md) for:
- Device model schema
- Metrics response format
- Recommendation format
- Error response format

### Communication

- **Issues**: Use GitHub Issues for bugs and features
- **PRs**: Discuss breaking API changes in PR
- **Wiki**: Document decisions and learnings
- **Discussions**: Ask questions in GitHub Discussions

---

## 📋 Common Tasks

### Adding a New Device Type

1. Define schema in `DATA_SCHEMA.md`
2. Add LCA data in `config/ecoinvent_mapping.json`
3. Update calculator logic
4. Write tests
5. Document in README

### Adding a New Recommendation Type

1. Add to recommendation models
2. Implement logic to generate it
3. Add API endpoint if needed
4. Create HA service to trigger

### Deploying to Production

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for:
- Security checklist
- Database setup
- Backup procedures
- Monitoring setup

---

## 🧪 Testing Standards

- Target 80%+ code coverage
- Unit tests: Fast, isolated, mocked
- Integration tests: Real workflows
- All public APIs must have tests

```bash
# Run with coverage
pytest tests/ --cov=src/ --cov-report=html
```

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | Project overview |
| `CONTRIBUTING.md` | Development workflow |
| `docs/ARCHITECTURE.md` | System design diagrams |
| `docs/API_REFERENCE.md` | REST API spec |
| `docs/DATA_SCHEMA.md` | Data models |
| `docs/DEPLOYMENT.md` | Production setup |
| `data-processing/README.md` | Data module guide |
| `home-assistant-plugin/README.md` | HA plugin guide |

---

## ✨ Development Checklist

- [ ] Read project README and chosen module's README
- [ ] Run `./scripts/setup-dev.sh` to setup environment
- [ ] Run tests to verify setup works
- [ ] Read `docs/ARCHITECTURE.md` to understand system
- [ ] Review `CONTRIBUTING.md` for coding standards
- [ ] Pick an issue or feature from GitHub Issues
- [ ] Create feature branch: `git checkout -b feature/your-name`
- [ ] Write code + tests
- [ ] Run tests locally: `pytest tests/ -v`
- [ ] Commit with clear messages
- [ ] Push and create pull request
- [ ] Request review from team lead
- [ ] Address feedback
- [ ] Celebrate when merged! 🎉

---

## 🆘 Troubleshooting

**Setup failed?**
```bash
# Try manually:
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Tests failing?**
```bash
# Check dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run with verbose output
pytest tests/ -v --tb=long
```

**Import errors?**
```bash
# Make sure virtual env is activated
source venv/bin/activate

# Verify dependencies
pip list | grep -E "pytest|homeassistant|requests"
```

---

## 🎯 Hackathon Tips

1. **Start small**: Pick a single feature, not the whole system
2. **Test early**: Write tests as you code
3. **Document as you go**: Future you will thank you
4. **Ask questions**: Check docs or GitHub Issues first
5. **Communicate changes**: Especially breaking API changes
6. **Celebrate progress**: Every feature matters!

---

**Happy hacking!** 🚀

For questions: Check GitHub Issues or Discussions
For more details: See full documentation in `docs/`

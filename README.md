# CatHack2026: Climate Carbon Smart Home Challenge

Welcome to the Climate and Technology Smart Homes Challenge! This project aims to build an integrated system for tracking and optimizing the carbon footprint of smart homes during the CatHack2026 hackathon.

## 🌍 Challenge Overview

Smart homes generate vast amounts of operational data. By combining this data with lifecycle assessment (LCA) metrics from ecoinvent and other environmental datasets, we can:
- quantify the environmental impact of home energy consumption
- identify optimization opportunities
- provide actionable recommendations to homeowners
- automate systems for carbon-efficient operation

## 🏗️ Project Structure

```
├── data-processing/          # ETL pipelines and analytics
│   ├── src/                  # Core processing modules
│   ├── tests/                # Unit and integration tests
│   └── config/               # Data source configurations
├── home-assistant-plugin/    # Home Assistant custom component
│   ├── custom_components/    # HA integration code
│   ├── tests/                # Component tests
│   └── examples/             # Configuration examples
├── docs/                     # Architecture and design docs
├── scripts/                  # Setup and utility scripts
├── tests/                    # End-to-end tests
└── .github/                  # GitHub workflows and templates
    └── copilot-instructions.md
```

## ⚙️ Quick Start

### Prerequisites
- Python 3.9+
- Home Assistant 2024.1+
- Git

### Data Processing Module
```bash
cd data-processing
pip install -r requirements.txt
python -m pytest tests/
```

### Home Assistant Plugin
```bash
cd home-assistant-plugin
# Copy to Home Assistant config directory
# Set configuration in Home Assistant UI
```

See [data-processing/README.md](data-processing/README.md) and [home-assistant-plugin/README.md](home-assistant-plugin/README.md) for detailed setup instructions.

## 📚 Documentation

- **[Architecture Overview](docs/ARCHITECTURE.md)** - System design and component interactions
- **[Data Schema](docs/DATA_SCHEMA.md)** - Data models and integrations
- **[API Reference](docs/API_REFERENCE.md)** - Integration interfaces
- **[Contributing Guide](CONTRIBUTING.md)** - Development workflow and standards

## 🤝 Team Organization

Working on this project? Here's what to know:

### Data Processing Team
Focus on ETL pipelines, data validation, and carbon footprint calculations. See [data-processing/README.md](data-processing/README.md).

### Home Assistant Integration Team
Work on the HA component, user interfaces, and automations. See [home-assistant-plugin/README.md](home-assistant-plugin/README.md).

### Coordinating Between Teams
The **shared interface** between modules is critical:
- Data format contracts in `docs/DATA_SCHEMA.md`
- API endpoints in `docs/API_REFERENCE.md`
- Discuss breaking changes before implementation

## 🔑 Key Features (Planned)

- ✅ Smart device inventory ingestion
- ✅ ecoinvent LCA data integration
- ✅ Carbon footprint calculation engine
- ⏳ Home Assistant custom component
- ⏳ Real-time monitoring dashboards
- ⏳ Optimization recommendations engine
- ⏳ Automated optimization automations

## 🛠️ Development

### Getting Started
1. Fork/clone the repository
2. Choose your team (data-processing or home-assistant-plugin)
3. Read the module-specific README
4. Start working on assigned issues

### Development Workflow
1. Create a feature branch from `main`
2. Make changes and write tests
3. Submit a pull request with description
4. Request review from team leads

### Code Quality
- Python: Black, isort, pylint
- Tests: pytest with coverage
- Type hints: required for all public APIs
- Documentation: docstrings and comments for complex logic

## 📋 Common Links

- **GitHub Issues**: [Issue tracker](https://github.com/YOUR_ORG/CatHack2026/issues)
- **Project Board**: [Kanban board](https://github.com/YOUR_ORG/CatHack2026/projects)
- **Wiki**: [Team documentation](https://github.com/YOUR_ORG/CatHack2026/wiki)
- **Discussions**: [Team chat](https://github.com/YOUR_ORG/CatHack2026/discussions)

## 🚀 Deployment

Development and staging:
```bash
./scripts/setup-dev.sh
./scripts/run-tests.sh
```

For deployment details, see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## 📝 License

This project is part of CatHack2026. See LICENSE file for details.

---

Questions? Check the documentation or ask in GitHub Discussions!

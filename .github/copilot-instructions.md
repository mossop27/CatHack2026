# Climate Carbon Home Assistant Hackathon Project

## Project Overview
CatHack2026 is a hackathon project focused on building an integrated system to track and optimize the carbon footprint of smart homes. The project combines smart home inventory data, environmental lifecycle data from ecoinvent, and other publicly available climate data to provide actionable insights via a Home Assistant integration.

## Project Goals
- Ingest and process smart home device inventory (appliances, HVAC systems, renewable energy sources)
- Integrate lifecycle assessment (LCA) data from ecoinvent database
- Calculate environmental impact and carbon footprint for home energy consumption
- Provide real-time insights and recommendations via Home Assistant plugin
- Enable automated optimization of home systems based on carbon impact

## Key Technologies
- **Home Assistant**: Open-source home automation platform (custom component)
- **Python**: Primary language for data processing and integrations
- **ecoinvent**: LCA database for environmental impact metrics
- **Data Processing**: ETL pipelines for smart inventory and environmental data
- **APIs**: Integration with various smart home and environmental data sources

## Code Structure Overview

### Data Processing Module (`data-processing/`)
The data processing module contains ETL pipelines and utilities for:
- Smart home inventory ingestion and validation
- ecoinvent database queries and LCA calculations
- Environmental data aggregation from public sources
- Carbon footprint calculations and analytics

**Key directories:**
- `src/` - Core processing logic (inventory ingestion, LCA calculations, data validation)
- `tests/` - Unit and integration tests
- `config/` - Data source configurations and mapping files

### Home Assistant Plugin (`home-assistant-plugin/`)
A Home Assistant custom component that:
- Integrates with the data processing module
- Provides climate carbon tracking entities and services
- Surfaces recommendations to users
- Enables automation rule creation based on carbon impact

**Key directories:**
- `custom_components/climate_carbon/` - Home Assistant component code
- `tests/` - Component testing and integration tests
- `examples/` - Configuration examples and use cases

## Development Guidelines

### Naming Conventions
- Use snake_case for Python functions, variables, and module names
- Use PascalCase for class names
- Use UPPER_SNAKE_CASE for constants
- Use descriptive names that reflect purpose (e.g., `calculate_device_carbon_footprint()`)

### Code Organization Best Practices
- Keep modules focused on single responsibilities
- Use type hints in all function signatures for clarity
- Add docstrings to all public functions and classes
- Separate concerns: data access, business logic, and presentation

### Testing Requirements
- Write unit tests for data processing functions (target 80%+ coverage)
- Include integration tests for end-to-end workflows
- Test data validation and error handling
- Mock external API calls in unit tests

### Documentation
- Update README files when adding new features
- Document new data sources and their schemas
- Include code comments for complex algorithms
- Maintain API documentation for integrations

## Getting Started
1. Review the project README.md in the root directory
2. See `data-processing/README.md` for data pipeline setup
3. See `home-assistant-plugin/README.md` for Home Assistant component setup
4. Check `docs/` directory for architecture and design documents

## Communication
- Work within your assigned module (data processing or Home Assistant)
- Coordinate on the shared data contract/interface between modules
- Document assumptions about data formats and API responses
- Discuss breaking changes with the team before implementation

## Common Tasks Assistance
When helping with code in this project, prioritize:
1. **Module independence**: Ensure changes don't break the interface between data processing and HA plugin
2. **Data validation**: All external data should be validated before processing
3. **Error handling**: Include appropriate error handling and logging
4. **Testing**: Write tests for new functionality
5. **Documentation**: Update docs to reflect changes

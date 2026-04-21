# Feature Requirements

This document outlines the functional and non-functional requirements for the CatHack2026 Climate Carbon Home Assistant project.

## Overview

The **Home-Decarbonizer-System** is a custom Home Assistant integration designed to automate the tracking of embodied carbon ($CO_2e$) and operational energy consumption. By bridging local network discovery with the **ecoinvent** database, the system provides users with a comprehensive view of their home’s environmental footprint.

---


---
## Functional Requirements

### Core Features

#### 1. Smart Home Device Inventory Management
- **FR-1.1**: System shall ingest smart home device inventory (appliances, HVAC systems, renewable energy)
- **FR-1.2**: System shall validate device data against defined schema
- **FR-1.3**: System shall support updates and modifications to device inventory
- **FR-1.4**: System shall track device specifications (model, age, power consumption, type)

#### 2. Lifecycle Assessment Integration
- **FR-2.1**: System shall query ecoinvent database for LCA data
- **FR-2.2**: System shall map devices to appropriate LCA datasets
- **FR-2.3**: System shall cache LCA data to minimize API calls
- **FR-2.4**: System shall handle missing or incomplete LCA data gracefully

#### 3. Carbon Footprint Calculation
- **FR-3.1**: System shall calculate per-device carbon footprint
- **FR-3.2**: System shall calculate total household carbon footprint
- **FR-3.3**: System shall support multiple carbon calculation methodologies
- **FR-3.4**: System shall provide historical carbon tracking
- **FR-3.5**: System shall calculate carbon intensity (carbon per kWh)

#### 4. Home Assistant Integration
- **FR-4.1**: System shall provide climate carbon entities in Home Assistant
- **FR-4.2**: System shall support configuration via Home Assistant UI
- **FR-4.3**: System shall provide carbon reduction recommendations
- **FR-4.4**: System shall enable automation based on carbon impact

#### 5. Environmental Data Integration
- **FR-5.1**: System shall ingest data from public environmental sources
- **FR-5.2**: System shall aggregate renewable energy availability data
- **FR-5.3**: System shall track grid carbon intensity by region

### Data Requirements

#### Data Sources
- **DR-1**: Smart home device inventory (Home Assistant entities)
- **DR-2**: ecoinvent LCA database
- **DR-3**: Grid carbon intensity data
- **DR-4**: Device energy consumption metrics
- **DR-5**: Regional environmental factors

#### Data Formats
- **DR-6**: JSON for API responses and configuration
- **DR-7**: YAML for configuration files
- **DR-8**: CSV for bulk device import/export

#### Device data point:
* `purchase_date`: Date
* `device_weight`: Float (kg)
* `proxy_term`: String (Ecoinvent match)
* `embodied_carbon`: Float ($kg \ CO_2e$)
* `standby_power`: Float (Watts)
* `active_power`: Float (Watts)

## Non-Functional Requirements

### Performance
- **NFR-1.1**: Carbon calculations must complete within 2 seconds
- **NFR-1.2**: Device inventory queries must respond within 1 second
- **NFR-1.3**: System shall cache calculations to minimize redundant processing

### Reliability
- **NFR-2.1**: System shall handle API failures gracefully
- **NFR-2.2**: System shall validate all input data before processing
- **NFR-2.3**: System shall log errors and exceptions for debugging
- **NFR-2.4**: System shall maintain data integrity during errors

### Scalability
- **NFR-3.1**: System shall support 100+ devices per household
- **NFR-3.2**: System shall handle concurrent requests efficiently

### Security
- **NFR-4.1**: System shall not expose sensitive device information
- **NFR-4.2**: System shall validate all user inputs
- **NFR-4.3**: System shall use secure API communication (HTTPS)

### Maintainability
- **NFR-5.1**: Code shall have 80%+ test coverage
- **NFR-5.2**: All functions shall include docstrings
- **NFR-5.3**: Architecture shall follow separation of concerns

### Integration & Deployment
* **Platform:** Must be developed as a Home Assistant `custom_component`.
* **Installation:** Must be "one-command" installable (e.g., compatible with HACS or a shell script deployment).
* **Network Discovery:** Utilize Home Assistant's internal discovery (Zeroconf, SSDP) to identify hardware signatures for US.2.

### Data Handling
* **API Integration:** Securely handle REST API calls to `docs.api.ecoinvent.org`.
* **Local Storage:** Store the inventory and calculated results in the Home Assistant SQLite/PostgreSQL database.
* **Localization:** * Currency: Default to **CHF**.
  * Energy: Use Swiss national grid intensity averages for operational $CO_2e$ calculations.

### UI Components
* **Lovelace Cards:** Provide custom dashboard cards for the insights defined in US.8 and US.9.
* **Configuration Flow:** A user-friendly "Config Flow" UI to input the Ecoinvent API Key during setup.

## User Stories

### As a Homeowner

#### Phase 1: MVP (Manual Data Entry & Ecoinvent Integration)
* **US.1: Device Inventory (CSV Import)**
  As a home owner, I want to import my device inventory from a CSV file, so that I can quickly load my electrical equipment into the system.
  - **Acceptance Criteria:**
    - [ ] CSV file with columns: device_name, purchase_date, device_weight (kg), proxy_term, standby_power (W), active_power (W) can be imported
    - [ ] System validates all required fields are present and non-empty
    - [ ] System provides clear error messages if validation fails
    - [ ] Imported data is stored in Home Assistant database
    - [ ] User can import multiple CSVs without losing previous data

* **US.2: Manual Data Entry**
  As a home owner, I want to manually enter device data through a Home Assistant UI form, so that I can add devices without needing to prepare a CSV file.
  - **Acceptance Criteria:**
    - [ ] Config flow UI provides form fields for all device data points
    - [ ] Form includes field validation (e.g., weight > 0, valid date)
    - [ ] Data is immediately stored upon submission
    - [ ] User receives confirmation message after successful entry

* **US.3: Manual Data Modification**
  As a home owner, I want to be able to manually modify any device data (weight, proxy term, power consumption), so that I can correct errors or update information with more accurate data.
  - **Acceptance Criteria:**
    - [ ] UI displays all devices with editable fields
    - [ ] Changes are immediately persisted to database
    - [ ] User can delete devices from inventory
    - [ ] Modification history is logged

* **US.4: Ecoinvent Embodied Emissions Retrieval**
  As a home owner, I want the system to query the Ecoinvent database using the device weight and proxy term to automatically calculate the embodied carbon footprint, so that I don't have to manually calculate this.
  - **Acceptance Criteria:**
    - [ ] System successfully authenticates with Ecoinvent API using provided API key
    - [ ] For each device with valid weight and proxy_term, system retrieves kg CO₂e per kg
    - [ ] Embodied carbon is calculated as: weight × (kg CO₂e / kg) and stored
    - [ ] System handles API errors gracefully (invalid proxy term, API timeout)
    - [ ] System caches Ecoinvent results to minimize API calls
    - [ ] User can manually trigger Ecoinvent query for all devices
    - [ ] Calculated embodied_carbon field is displayed in UI

* **US.5: Device Inventory View**
  As a home owner, I want to see a summary view of all my devices with their key data and calculated embodied emissions, so that I can monitor my inventory.
  - **Acceptance Criteria:**
    - [ ] Table displays: device_name, purchase_date, weight, embodied_carbon (kg CO₂e)
    - [ ] Table is sortable by any column
    - [ ] System displays total household embodied carbon
    - [ ] UI updates in real-time when data is modified

#### Phase 2: Automation & Extended Features
* **US.6: Automated Network Discovery**
  As a home owner, I want the Home-Decarbonizer-System to automatically build an initial Device Inventory for me, based on what is on the network, so that I can have a starting data set to manage.
  - **Acceptance Criteria:**
    - [ ] System discovers Home Assistant entities (devices, lights, appliances)
    - [ ] Creates device records with device names and types
    - [ ] User can review discovered devices before importing

* **US.7: Automated Weight Population**
  As a home owner, I want the Home-Decarbonizer-System to automatically populate the weight of each device, based on its name and type, so that most of the inventory is already populated for me.
  - **Acceptance Criteria:**
    - [ ] System uses device type (e.g., "washing_machine", "refrigerator") to estimate typical weight
    - [ ] Weight suggestions are displayed for user approval
    - [ ] User can override suggested weights

* **US.8: Automated Proxy Term Mapping**
  As a home owner, I want the Home-Decarbonizer-System to automatically populate the Ecoinvent Proxy Term of each device, so that the system can query emissions data.
  - **Acceptance Criteria:**
    - [ ] System maps device types to appropriate Ecoinvent proxy terms
    - [ ] Mapping includes confidence level
    - [ ] User can override or confirm suggested proxy terms

* **US.9: Energy Consumption Modeling**
  As a home owner, I want the Home-Decarbonizer-System to automatically estimate the kWh used by each Device when on standby and when in use, so that this can be used to estimate and predict daily/weekly/monthly/annual energy consumption.
  - **Acceptance Criteria:**
    - [ ] System estimates standby and active power based on device type
    - [ ] Uses provided power values or defaults from device database
    - [ ] Calculates estimated daily/weekly/monthly/annual consumption
    - [ ] Converts to operational CO₂e using regional grid intensity

#### Phase 3: Insights & Recommendations
* **US.10: Embodied Emissions Dashboard**
  As a home owner, I want to see a dashboard showing me the embodied emissions of my Electrical Device Inventory by Month and by Year so that I can see how it has grown over time.
  - **Acceptance Criteria:**
    - [ ] Dashboard displays total embodied emissions grouped by purchase month/year
    - [ ] Chart shows trend over time
    - [ ] User can filter by device type

* **US.11: Operational Impact Dashboard**
  As a home owner, I want to see a dashboard showing me the estimated energy consumption, cost in **CHF** and $kg \ CO_2e$ for my home, so that I understand operational impact.
  - **Acceptance Criteria:**
    - [ ] Dashboard displays estimated energy consumption (kWh/day)
    - [ ] Shows estimated cost in CHF based on Swiss electricity rates
    - [ ] Shows operational CO₂e using Swiss grid intensity
    - [ ] Breaks down by device type

* **US.12: Savings Recommendations**
  As a home owner, I want to receive a set of recommendations for how to save energy and $CO_2e$ based on my current home setup, so that I can implement savings.
  - **Acceptance Criteria:**
    - [ ] System identifies highest-impact devices
    - [ ] Provides recommendations (e.g., "Replace 10-year-old refrigerator")
    - [ ] Estimates potential savings per recommendation

---

### As a Developer

* **US.13: Clear Architecture Documentation**
  As a developer, I want clear documentation on the system architecture and data flow, so that I can quickly understand how to extend the system.
  - **Acceptance Criteria:**
    - [ ] Architecture diagram showing data flow between components
    - [ ] Documentation of API contracts (data input/output formats)
    - [ ] Guide for adding new calculation methodologies
    - [ ] Examples of extending for new data sources

* **US.14: Comprehensive Test Coverage**
  As a developer, I want comprehensive unit and integration tests with 80%+ coverage, so that I can ensure data accuracy and catch regressions.
  - **Acceptance Criteria:**
    - [ ] Unit tests for all calculator and processor modules
    - [ ] Integration tests for CSV import workflow
    - [ ] Integration tests for Ecoinvent API queries
    - [ ] Test fixtures for common device types
    - [ ] Test data includes edge cases (invalid weight, missing proxy terms)
    - [ ] Code coverage >= 80%

* **US.15: Extensible Calculation Framework**
  As a developer, I want a modular calculation framework, so that I can easily add new calculation methods or modify existing ones.
  - **Acceptance Criteria:**
    - [ ] Calculator classes follow a common interface
    - [ ] New calculators can be added without modifying existing code
    - [ ] Configuration allows switching between calculation methods
    - [ ] Examples provided for custom calculator implementation

* **US.16: Logging & Debugging**
  As a developer, I want comprehensive logging throughout the system, so that I can debug issues and monitor system health.
  - **Acceptance Criteria:**
    - [ ] API calls to Ecoinvent are logged with request/response
    - [ ] Data validation errors are logged with context
    - [ ] Performance metrics logged (calculation time, API latency)
    - [ ] Error messages include actionable debugging information

## Release Phases

### MVP (Phase 1) - Manual Data Entry & Ecoinvent Integration
**Target User Stories:** US.1, US.2, US.3, US.4, US.5
**Timeline:** Initial hackathon release

**Features:**
- CSV import for device inventory
- Manual data entry via config flow UI
- Manual data modification
- Ecoinvent API integration for embodied carbon retrieval
- Device inventory summary view

**Out of Scope:**
- Automated network discovery
- Energy consumption modeling
- Dashboards and analytics
- Recommendations engine

### Phase 2 - Automation & Extended Tracking
**Target User Stories:** US.6, US.7, US.8, US.9
**Timeline:** Post-MVP release

**Features:**
- Automated network discovery
- Device weight and proxy term estimation
- Energy consumption modeling
- Operational CO₂e calculations

### Phase 3 - Insights & Optimization
**Target User Stories:** US.10, US.11, US.12
**Timeline:** Future release

**Features:**
- Embodied emissions dashboards
- Operational impact dashboards
- Recommendations engine
- Trend analysis

## Success Criteria (MVP)

- [ ] CSV file import successfully validates and stores device data
- [ ] Config flow UI allows manual data entry and modification
- [ ] Ecoinvent API successfully authenticates with provided API key
- [ ] Embodied carbon calculations match Ecoinvent data within 1%
- [ ] System handles API failures gracefully (timeout, invalid proxy term)
- [ ] Calculation time < 2 seconds per device
- [ ] All MVP requirements have associated unit/integration tests (80%+ coverage)
- [ ] Component is installable as custom_component
- [ ] Documentation includes setup guide and usage examples

## Future Enhancements

- Integration with energy price data for cost optimization
- Machine learning-based recommendations
- Comparison with similar households
- Carbon offset tracking
- Device replacement recommendations based on lifecycle analysis

# Deployment Guide

## Development Environment Setup

### Prerequisites
- Python 3.9 or higher
- Git
- Home Assistant 2024.1+ (for plugin testing)

### Quick Start Script

```bash
#!/bin/bash
# setup-dev.sh - Set up complete development environment

set -e

echo "🚀 Setting up CatHack2026 development environment..."

# Data Processing Setup
echo "📦 Setting up data-processing module..."
cd data-processing
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
cd ..

# Home Assistant Plugin Setup
echo "🏠 Setting up Home Assistant plugin..."
cd home-assistant-plugin
python -m venv venv_ha
source venv_ha/bin/activate
pip install -r requirements.txt
cd ..

echo "✅ Setup complete!"
echo "Activate environments with:"
echo "  data-processing: source data-processing/venv/bin/activate"
echo "  ha-plugin: source home-assistant-plugin/venv_ha/bin/activate"
```

### Manual Setup

**Data Processing Module:**
```bash
cd data-processing
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

**Home Assistant Plugin:**
```bash
cd home-assistant-plugin
python -m venv venv_ha
source venv_ha/bin/activate
pip install -r requirements.txt
```

## Running Tests

### Data Processing Tests
```bash
cd data-processing
source venv/bin/activate
pytest tests/ -v --cov=src/ --cov-report=html
```

### Home Assistant Plugin Tests
```bash
cd home-assistant-plugin
source venv_ha/bin/activate
pytest tests/ -v
```

## Running Services

### Start Data Processor API (Development)

```bash
cd data-processing
source venv/bin/activate

# Using Flask (example)
export FLASK_APP=api:app
export FLASK_ENV=development
python -m flask run --port 8000
```

The API will be available at `http://localhost:8000/api/v1`.

### Install in Home Assistant (Development)

**Option 1: Local Dev Container**
```bash
# Copy component to Home Assistant config
cp -r home-assistant-plugin/custom_components/climate_carbon \
  ~/.homeassistant/custom_components/

# Restart Home Assistant
```

**Option 2: Docker Setup**
```bash
# Using Home Assistant Docker
docker run -d \
  --name homeassistant \
  --privileged \
  -e TZ=UTC \
  -v ~/.homeassistant:/config \
  -p 8123:8123 \
  homeassistant/home-assistant:latest

# Copy component
docker cp home-assistant-plugin/custom_components/climate_carbon \
  homeassistant:/config/custom_components/
```

## Configuration

### Create Configuration Files

**Data Processor Configuration** (`data-processing/config/data_sources.yaml`):
```yaml
ecoinvent:
  username: ${ECOINVENT_USERNAME}
  password: ${ECOINVENT_PASSWORD}
  api_url: https://api.ecoinvent.org

public_data:
  grid_carbon_api: https://api.electricitymap.org
  grid_api_key: ${GRID_API_KEY}
  weather_api: https://api.openweathermap.org
  weather_api_key: ${WEATHER_API_KEY}
```

**Home Assistant Configuration** (`~/.homeassistant/configuration.yaml`):
```yaml
climate_carbon:
  home_id: my_home
  data_processor_endpoint: http://localhost:8000
  update_interval: 300
```

### Environment Variables

Create `.env` file in project root:
```
ECOINVENT_USERNAME=your_username
ECOINVENT_PASSWORD=your_password
GRID_API_KEY=your_grid_api_key
WEATHER_API_KEY=your_weather_api_key
DB_CONNECTION_STRING=sqlite:///app.db
```

Load with:
```bash
set -a
source .env
set +a
```

## Database Setup

### Initialize Database

```bash
cd data-processing
source venv/bin/activate
python -m src.storage.migrations create  # Run migrations
```

### Backup and Restore

```bash
# Backup
cp app.db app.db.backup

# Restore
cp app.db.backup app.db
```

## Monitoring and Debugging

### Health Check

```bash
curl http://localhost:8000/api/v1/health
```

Expected response:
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

### View Logs

**Data Processor:**
```bash
tail -f data-processing/logs/app.log
```

**Home Assistant:**
```bash
# Through UI: Settings → System → Logs
# Or check docker logs:
docker logs -f homeassistant
```

### Debug Mode

Enable verbose logging:

```python
# data-processing/src/logging_config.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Staging Deployment

### Build Artifacts

```bash
# Build Python package
cd data-processing
python setup.py sdist bdist_wheel

# Build HA component package
cd ../home-assistant-plugin
zip -r climate_carbon.zip custom_components/climate_carbon/
```

### Deploy to Staging Server

```bash
# SSH to staging server
ssh user@staging-server

# Deploy data processor
pip install --user dist/data-processor-0.1.0.tar.gz

# Deploy HA component
unzip climate_carbon.zip -d ~/.homeassistant/custom_components/

# Restart services
systemctl restart data-processor
```

## Production Deployment

### Pre-Deployment Checklist

- [ ] All tests passing (80%+ coverage)
- [ ] Code review completed
- [ ] Security audit completed
- [ ] Performance testing done
- [ ] Documentation updates
- [ ] Migration scripts tested
- [ ] Backup strategy in place
- [ ] Monitoring configured
- [ ] Rollback plan documented

### Security Considerations

1. **API Security**
   - Add authentication (OAuth2/JWT)
   - Enable HTTPS only
   - Rate limiting activated
   - CORS configured

2. **Data Security**
   - Encrypt sensitive config
   - Database backups encrypted
   - Access control implemented
   - Audit logging enabled

3. **Dependency Security**
   ```bash
   pip install safety
   safety check
   ```

### Deployment Steps

1. **Backup Current State**
   ```bash
   tar czf backup-prod-$(date +%Y%m%d).tar.gz ~/.homeassistant
   ```

2. **Deploy Services**
   ```bash
   # Update application code
   git pull origin main
   pip install -r requirements.txt
   
   # Run migrations
   python -m src.storage.migrations migrate
   
   # Restart services
   systemctl restart data-processor
   ```

3. **Verify Deployment**
   ```bash
   curl https://api.example.com/api/v1/health
   ```

4. **Monitor Health**
   ```bash
   # Check metrics
   curl https://api.example.com/api/v1/metrics
   ```

### Rollback Procedure

```bash
# If deployment fails
tar xzf backup-prod-YYYYMMDD.tar.gz -C ~/.homeassistant
systemctl restart data-processor
```

## Monitoring Setup

### Metrics and Alerts

Using Prometheus (optional):

```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'data-processor'
    static_configs:
      - targets: ['localhost:8000']
```

### Log Aggregation

Using ELK Stack (optional):

```bash
# Forward logs to Elasticsearch
docker-compose -f docker-compose.elk.yml up -d
```

## Performance Optimization

### Caching Strategy

```python
# Cache LCA data for 24 hours
CACHE_TTL = 86400  # seconds

# Cache grid intensity for 1 hour
GRID_CACHE_TTL = 3600
```

### Database Indexing

Create indexes on frequently queried columns:
```sql
CREATE INDEX idx_home_id ON device_metrics(home_id);
CREATE INDEX idx_timestamp ON device_metrics(timestamp);
```

## Support and Troubleshooting

### Common Issues

**API Not Responding**
```bash
# Check if service is running
systemctl status data-processor

# Check logs
journalctl -u data-processor -n 50

# Restart service
systemctl restart data-processor
```

**HA Component Not Loading**
```bash
# Check component syntax
python -m py_compile custom_components/climate_carbon/*.py

# Check Home Assistant logs
```

**Database Connection Error**
```bash
# Verify database file exists
ls -la app.db

# Check connection string
echo $DB_CONNECTION_STRING
```

## Maintenance Schedule

- **Daily**: Check health/monitor logs
- **Weekly**: Database optimization, backup verification
- **Monthly**: Security updates, dependency updates
- **Quarterly**: Performance review, disaster recovery drills

---

Need help? Check [CONTRIBUTING.md](CONTRIBUTING.md) or GitHub Issues.

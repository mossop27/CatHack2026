# Ecoinvent OAuth2 Credentials Setup Guide

This guide explains how to configure and use your Ecoinvent Client ID and Client Secret in the Climate Carbon project.

## Quick Start

### For Home Assistant Integration (Recommended)
The OAuth2 credentials are configured through Home Assistant's config flow UI:

1. Add Climate Carbon integration in Home Assistant
2. During setup, you'll be prompted to enter your Ecoinvent Client ID and Client Secret
3. The credentials are securely stored in Home Assistant's configuration system
4. No manual configuration files needed

### For Data Processing Module (Standalone)
Set environment variables for both credentials:

```bash
export ECOINVENT_CLIENT_ID="your-client-id-here"
export ECOINVENT_CLIENT_SECRET="your-client-secret-here"
```

Or create a `.env` file in the `data-processing/` directory:
```
ECOINVENT_CLIENT_ID=your-client-id-here
ECOINVENT_CLIENT_SECRET=your-client-secret-here
```

Then use the utility function:
```python
from src.config import get_ecoinvent_credentials, validate_ecoinvent_credentials

client_id, client_secret = get_ecoinvent_credentials()
if validate_ecoinvent_credentials(client_id, client_secret):
    # Use credentials to authenticate with Ecoinvent API
    pass
```

## Getting Ecoinvent OAuth2 Credentials

1. Visit [ecoinvent.org](https://www.ecoinvent.org/)
2. Log in to your account
3. Navigate to **Account Settings** → **API** or **Credentials**
4. Create a new OAuth2 Application/Credential pair
5. You'll receive:
   - **Client ID**: Your application identifier
   - **Client Secret**: Your application secret (keep this secure!)
6. Copy both values securely

## Storage Methods

### Development Environment

#### Option 1: Environment Variables
```bash
# For bash/zsh
export ECOINVENT_CLIENT_ID="your-client-id"
export ECOINVENT_CLIENT_SECRET="your-client-secret"

# For fish
set -gx ECOINVENT_CLIENT_ID "your-client-id"
set -gx ECOINVENT_CLIENT_SECRET "your-client-secret"

# Permanent (add to ~/.bashrc or ~/.zshrc)
echo 'export ECOINVENT_CLIENT_ID="your-client-id"' >> ~/.zshrc
echo 'export ECOINVENT_CLIENT_SECRET="your-client-secret"' >> ~/.zshrc
```

#### Option 2: .env File
Create `data-processing/.env`:
```
ECOINVENT_CLIENT_ID=your-client-id-here
ECOINVENT_CLIENT_SECRET=your-client-secret-here
```

**Important:** `.env` files are excluded from git (see `.gitignore`). Never commit credentials!

### Production Environment

#### Home Assistant
- Credentials are entered through the config flow UI
- Stored securely in Home Assistant's configuration system
- Accessed via: `hass.data[DOMAIN][entry_id + "_client_id"]` and `hass.data[DOMAIN][entry_id + "_client_secret"]`

#### Docker/Server
Set environment variables when running container:
```bash
docker run \
  -e ECOINVENT_CLIENT_ID="your-client-id" \
  -e ECOINVENT_CLIENT_SECRET="your-client-secret" \
  ...
```

## Using the Credentials in Code

### Home Assistant Component
```python
from homeassistant.core import HomeAssistant

async def get_credentials(hass: HomeAssistant, entry_id: str) -> tuple:
    """Get Ecoinvent OAuth2 credentials for config entry."""
    client_id = hass.data["climate_carbon"][f"{entry_id}_client_id"]
    client_secret = hass.data["climate_carbon"][f"{entry_id}_client_secret"]
    return client_id, client_secret
```

### Data Processing Module
```python
from src.config import get_ecoinvent_credentials, validate_ecoinvent_credentials

# Get credentials from environment
client_id, client_secret = get_ecoinvent_credentials()

# Validate before use
if validate_ecoinvent_credentials(client_id, client_secret):
    # Use credentials to authenticate with Ecoinvent
    # Example: OAuth2 token request
    auth = (client_id, client_secret)  # HTTP Basic Auth
    pass
else:
    print("Invalid or missing Ecoinvent credentials")
```

## OAuth2 Authentication Flow

The Ecoinvent API uses OAuth2 for authentication. Typical flow:

```python
import aiohttp
from src.config import get_ecoinvent_credentials

async def get_access_token():
    """Get OAuth2 access token from Ecoinvent."""
    client_id, client_secret = get_ecoinvent_credentials()
    
    token_url = "https://api.ecoinvent.org/oauth2/token"
    auth = aiohttp.BasicAuth(client_id, client_secret)
    
    async with aiohttp.ClientSession() as session:
        async with session.post(
            token_url,
            auth=auth,
            data={"grant_type": "client_credentials"}
        ) as resp:
            token_data = await resp.json()
            return token_data["access_token"]

async def query_ecoinvent(proxy_term: str, weight: float):
    \"\"\"Query Ecoinvent database for emissions data.\"\"\"
    token = await get_access_token()
    
    headers = {"Authorization": f"Bearer {token}"}
    api_url = "https://api.ecoinvent.org/v3/..."
    
    # Use token for API request
```

## Testing with Credentials

When running tests, use mock credentials:

```python
import os

# In test setup
os.environ["ECOINVENT_CLIENT_ID"] = "test-client-id-12345"
os.environ["ECOINVENT_CLIENT_SECRET"] = "test-client-secret-67890"

# Run tests
pytest tests/
```

Or use fixtures:
```python
@pytest.fixture
def ecoinvent_credentials():
    \"\"\"Provide test credentials.\"\"\"
    return "test-client-id-12345", "test-client-secret-67890"

def test_credentials_validation(ecoinvent_credentials):
    \"\"\"Test with provided credentials.\"\"\"
    client_id, client_secret = ecoinvent_credentials
    from src.config import validate_ecoinvent_credentials
    assert validate_ecoinvent_credentials(client_id, client_secret)
```

## Security Best Practices

✅ **DO:**
- Store Client ID and Secret in environment variables
- Use `.env` files only for development
- Rotate credentials periodically
- Use separate credentials for development, testing, and production
- Add `.env` and `secrets.yaml` to `.gitignore`
- Treat Client Secret like a password (never share it)

❌ **DON'T:**
- Hardcode credentials in source files
- Commit `.env` or `secrets.yaml` to git
- Share credentials in chat, email, or documentation
- Use the same credentials across environments
- Log credentials (they're masked in Home Assistant)
- Expose Client Secret in client-side code

## Troubleshooting

### "Credentials not found" Error
1. Check environment variables:
   ```bash
   echo $ECOINVENT_CLIENT_ID
   echo $ECOINVENT_CLIENT_SECRET
   ```
2. Verify `.env` file exists in `data-processing/` directory
3. Ensure Home Assistant config flow was completed
4. Check Home Assistant logs for setup errors

### "Invalid credentials" Error
1. Verify Client ID and Secret are copied correctly (no extra spaces)
2. Confirm credentials are active in your Ecoinvent account
3. Check that credentials haven't expired or been revoked
4. Try regenerating credentials on Ecoinvent dashboard
5. Ensure you're using the correct Ecoinvent environment (dev vs. production)

### Credentials Not Accessible in Code
1. Ensure environment variables are exported (not just set):
   ```bash
   export ECOINVENT_CLIENT_ID="..."  # Correct
   ECOINVENT_CLIENT_ID="..."          # Wrong - not exported
   ```
2. Verify Python process inherits parent shell environment
3. Check file permissions on `.env` file (should be readable)
4. Use `get_ecoinvent_credentials()` utility function (it handles multiple sources)
5. Verify Home Assistant is using the config flow data

### API Authentication Failures
1. Check that access token request succeeds (test with curl)
2. Verify token is included in API request headers
3. Check token hasn't expired (implement token refresh)
4. Review Ecoinvent API documentation for rate limits
5. Check API endpoint URLs are correct for your environment

## Credentials Rotation

To update your Ecoinvent credentials:

### In Home Assistant
1. Go to Settings → Devices & Services
2. Find Climate Carbon integration
3. Click Options
4. Enter new Client ID and Client Secret
5. Save

### In Development
1. Update `.env` file with new credentials
2. Restart development server
3. Re-run tests
4. Verify API connectivity

### In Production
1. Update environment variables with new credentials
2. Restart service/container
3. Monitor logs to verify authentication works
4. Keep old credentials available for rollback until verified

## References

- [Ecoinvent API Documentation](https://docs.api.ecoinvent.org/)
- [OAuth 2.0 Authentication](https://oauth.net/2/)
- [Home Assistant Config Flow](https://developers.home-assistant.io/docs/config_flow_index)
- [Environment Variables Best Practices](https://12factor.net/config)

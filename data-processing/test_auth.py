#!/usr/bin/env python3
"""Debug script to test Ecoinvent OAuth2 authentication."""

import asyncio
import logging
from pathlib import Path
from src.config import get_ecoinvent_credentials, validate_ecoinvent_credentials
from src.calculators import EcoinventAPIClient

# Setup verbose logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(name)s - %(levelname)s - %(message)s",
)

async def test_auth():
    """Test Ecoinvent authentication."""
    print("\n" + "="*70)
    print("  ECOINVENT AUTHENTICATION TEST")
    print("="*70 + "\n")
    
    # Get credentials
    print("1. Loading credentials from .env...")
    client_id, client_secret = get_ecoinvent_credentials()
    
    if not client_id or not client_secret:
        print("   ❌ Failed: Credentials not found")
        return False
    
    print(f"   ✓ Client ID: {client_id[:20]}..." if len(client_id) > 20 else f"   ✓ Client ID: {client_id}")
    print(f"   ✓ Client Secret: {'*' * 10}...")
    
    # Validate credentials
    print("\n2. Validating credential format...")
    if not validate_ecoinvent_credentials(client_id, client_secret):
        print("   ❌ Failed: Invalid credential format")
        return False
    print("   ✓ Credentials are valid format")
    
    # Create API client
    print("\n3. Creating Ecoinvent API client...")
    try:
        client = EcoinventAPIClient(client_id, client_secret)
        print("   ✓ Client created")
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False
    
    # Test authentication
    print("\n4. Testing OAuth2 authentication...")
    try:
        await client._authenticate()
        print("   ✓ Authentication successful!")
        print(f"   ✓ Access token: {client.access_token[:20]}...")
        print(f"   ✓ Token expires at: {client.token_expires_at}")
        return True
    except Exception as e:
        print(f"   ❌ Authentication failed: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_auth())
    print("\n" + "="*70)
    if success:
        print("✓ AUTHENTICATION TEST PASSED")
    else:
        print("❌ AUTHENTICATION TEST FAILED")
        print("\nTroubleshooting steps:")
        print("1. Verify credentials in .env are correct")
        print("2. Check if credentials work on Ecoinvent website")
        print("3. Verify network connectivity to sso.ecoinvent.org")
        print("4. Check firewall/proxy settings")
    print("="*70 + "\n")
    exit(0 if success else 1)

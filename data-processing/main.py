#!/usr/bin/env python3
"""CLI tool to calculate embodied carbon for smart home devices."""

from __future__ import annotations

import asyncio
import argparse
import logging
import sys
from pathlib import Path

from src.config import get_ecoinvent_credentials, validate_ecoinvent_credentials
from src.calculators import EcoinventAPIClient, DeviceCalculator
from src.storage import CSVHandler


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("climate_carbon.log"),
    ],
)
_LOGGER = logging.getLogger(__name__)


def print_banner():
    """Print welcome banner."""
    print("\n" + "="*70)
    print("  Climate Carbon - Embodied Carbon Calculator")
    print("  Ecoinvent LCA Integration")
    print("="*70 + "\n")


def print_summary(stats: dict) -> None:
    """Print calculation summary."""
    print("\n" + "="*70)
    print("  CALCULATION SUMMARY")
    print("="*70)
    print(f"Total devices processed:    {stats['total_devices']}")
    print(f"Successfully calculated:    {stats['successful']}")
    print(f"Failed calculations:        {stats['failed']}")
    print(f"Total embodied carbon:      {stats['total_embodied_carbon']:.2f} kg CO₂e")
    
    if stats['devices_with_errors']:
        print("\nDevices with errors:")
        for error in stats['devices_with_errors']:
            print(f"  - {error['name']}: {error['error']}")
    
    print("="*70 + "\n")


async def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Calculate embodied carbon for smart home devices using Ecoinvent LCA data"
    )
    
    parser.add_argument(
        "--input",
        "-i",
        type=Path,
        required=True,
        help="Input CSV file with device inventory",
    )
    
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=None,
        help="Output CSV file for results (default: input_with_carbon.csv)",
    )
    
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Only validate CSV structure, don't calculate",
    )
    
    parser.add_argument(
        "--clear-cache",
        action="store_true",
        help="Clear Ecoinvent API response cache before calculating",
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging",
    )
    
    args = parser.parse_args()
    
    # Set debug logging
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    print_banner()
    
    # Validate input file
    if not args.input.exists():
        _LOGGER.error(f"Input file not found: {args.input}")
        return 1
    
    # Validate CSV structure
    _LOGGER.info(f"Validating CSV structure: {args.input}")
    is_valid, errors = CSVHandler.validate_csv(args.input)
    
    if not is_valid:
        _LOGGER.error("CSV validation failed:")
        for error in errors:
            _LOGGER.error(f"  - {error}")
        return 1
    
    _LOGGER.info("CSV structure is valid")
    
    # If only validating, exit here
    if args.validate_only:
        print("✓ CSV validation passed")
        return 0
    
    # Load devices from CSV
    try:
        _LOGGER.info(f"Loading devices from {args.input.name}...")
        devices = CSVHandler.load_devices(args.input)
        _LOGGER.info(f"Loaded {len(devices)} devices")
    except Exception as e:
        _LOGGER.error(f"Failed to load devices: {e}")
        return 1
    
    # Get Ecoinvent credentials
    _LOGGER.info("Checking Ecoinvent credentials...")
    client_id, client_secret = get_ecoinvent_credentials()
    
    if not validate_ecoinvent_credentials(client_id, client_secret):
        _LOGGER.error(
            "Invalid or missing Ecoinvent credentials. "
            "Please set ECOINVENT_CLIENT_ID and ECOINVENT_CLIENT_SECRET "
            "in your environment or .env file."
        )
        return 1
    
    _LOGGER.info("Ecoinvent credentials validated")
    
    # Initialize API client and calculator
    try:
        _LOGGER.info("Initializing Ecoinvent API client...")
        api_client = EcoinventAPIClient(client_id, client_secret)
        
        if args.clear_cache:
            _LOGGER.info("Clearing cache...")
            api_client.clear_cache()
        
        cache_stats = api_client.get_cache_stats()
        _LOGGER.info(f"Cache stats: {cache_stats['cached_items']} items cached")
        
        calculator = DeviceCalculator(api_client)
        
    except Exception as e:
        _LOGGER.error(f"Failed to initialize API client: {e}")
        return 1
    
    # Calculate embodied carbon
    _LOGGER.info("Starting embodied carbon calculations...")
    print("Calculating embodied carbon...\n")
    
    try:
        stats = await calculator.calculate_devices_embodied_carbon(devices)
    except Exception as e:
        _LOGGER.error(f"Calculation failed: {e}")
        return 1
    
    # Print summary
    print_summary(stats)
    
    # Save results to output CSV
    if args.output is None:
        args.output = args.input.parent / f"{args.input.stem}_with_carbon.csv"
    
    try:
        _LOGGER.info(f"Saving results to {args.output.name}...")
        CSVHandler.save_devices(args.output, devices)
        _LOGGER.info(f"Results saved successfully")
    except Exception as e:
        _LOGGER.error(f"Failed to save results: {e}")
        return 1
    
    # Success
    print(f"✓ Results saved to: {args.output}")
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

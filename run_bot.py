#!/usr/bin/env python3
"""
Main entry point for running the autonomous trading bot
"""

import argparse
import yaml
import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from trading_bot.autonomous_trader import AutonomousTrader


def load_config(config_file: str) -> dict:
    """Load configuration from YAML file"""
    if not os.path.exists(config_file):
        print(f"Error: Config file '{config_file}' not found!")
        print("Please create a config.yaml file from config.yaml.example")
        sys.exit(1)

    with open(config_file, 'r') as f:
        config = yaml.safe_load(f)

    # Validate required fields
    required_fields = ['exchange', 'symbols', 'initial_capital']
    for field in required_fields:
        if field not in config:
            print(f"Error: Required field '{field}' missing from config!")
            sys.exit(1)

    return config


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Autonomous Trading Bot')
    parser.add_argument(
        '--config',
        type=str,
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Force dry-run mode (paper trading)'
    )
    parser.add_argument(
        '--live',
        action='store_true',
        help='Enable live trading (overrides config file)'
    )

    args = parser.parse_args()

    # Load configuration
    print(f"Loading configuration from {args.config}...")
    config = load_config(args.config)

    # Override dry_run from command line
    if args.dry_run:
        config['dry_run'] = True
        print("⚠️  DRY RUN mode enabled via command line")
    elif args.live:
        config['dry_run'] = False
        print("⚠️  LIVE TRADING mode enabled - REAL MONEY AT RISK!")
        response = input("Are you sure you want to continue? (type 'YES' to confirm): ")
        if response != 'YES':
            print("Live trading cancelled.")
            sys.exit(0)

    # Create logs directory
    os.makedirs(config.get('log_dir', './logs'), exist_ok=True)

    # Display configuration summary
    print("\n" + "=" * 80)
    print("TRADING BOT CONFIGURATION")
    print("=" * 80)
    print(f"Exchange: {config['exchange']}")
    print(f"Mode: {'DRY RUN (Paper Trading)' if config.get('dry_run', True) else 'LIVE TRADING'}")
    print(f"Symbols: {', '.join(config['symbols'])}")
    print(f"Initial Capital: ${config['initial_capital']:,.2f}")
    print(f"Risk per Trade: {config.get('risk_per_trade', 0.02) * 100}%")
    print(f"Scan Interval: {config.get('scan_interval', 300)} seconds")
    print("=" * 80)
    print()

    # Create and start the bot
    try:
        bot = AutonomousTrader(config)
        bot.start()
    except KeyboardInterrupt:
        print("\n\nBot stopped by user (Ctrl+C)")
    except Exception as e:
        print(f"\n\nFatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

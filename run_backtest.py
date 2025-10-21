#!/usr/bin/env python3
"""
Script for running backtests on historical data
"""

import argparse
import yaml
import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from trading_bot.backtester import Backtester


def load_config(config_file: str) -> dict:
    """Load configuration from YAML file"""
    if not os.path.exists(config_file):
        print(f"Warning: Config file '{config_file}' not found, using defaults")
        return {}

    with open(config_file, 'r') as f:
        return yaml.safe_load(f)


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Backtest Trading Strategy')
    parser.add_argument(
        '--config',
        type=str,
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    parser.add_argument(
        '--symbol',
        type=str,
        default='BTC/USDT',
        help='Trading pair to backtest (default: BTC/USDT)'
    )
    parser.add_argument(
        '--timeframe',
        type=str,
        default='1h',
        help='Timeframe for backtesting (default: 1h)'
    )
    parser.add_argument(
        '--capital',
        type=float,
        default=10000,
        help='Initial capital (default: 10000)'
    )
    parser.add_argument(
        '--commission',
        type=float,
        default=0.001,
        help='Commission rate (default: 0.001 = 0.1%%)'
    )
    parser.add_argument(
        '--slippage',
        type=float,
        default=0.0005,
        help='Slippage rate (default: 0.0005 = 0.05%%)'
    )
    parser.add_argument(
        '--start-date',
        type=str,
        help='Start date for backtest (YYYY-MM-DD)'
    )
    parser.add_argument(
        '--end-date',
        type=str,
        help='End date for backtest (YYYY-MM-DD)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='backtest_results.txt',
        help='Output file for results (default: backtest_results.txt)'
    )

    args = parser.parse_args()

    # Load configuration (for strategy parameters)
    config = load_config(args.config)

    # Display backtest parameters
    print("\n" + "=" * 80)
    print("BACKTEST PARAMETERS")
    print("=" * 80)
    print(f"Symbol: {args.symbol}")
    print(f"Timeframe: {args.timeframe}")
    print(f"Initial Capital: ${args.capital:,.2f}")
    print(f"Commission: {args.commission * 100:.2f}%")
    print(f"Slippage: {args.slippage * 100:.3f}%")
    if args.start_date:
        print(f"Start Date: {args.start_date}")
    if args.end_date:
        print(f"End Date: {args.end_date}")
    print("=" * 80)
    print()

    # Create backtester
    backtester = Backtester(
        initial_capital=args.capital,
        commission=args.commission,
        slippage=args.slippage
    )

    # Run backtest
    print("Starting backtest...\n")
    results = backtester.run(
        symbol=args.symbol,
        timeframe=args.timeframe,
        start_date=args.start_date,
        end_date=args.end_date
    )

    if 'error' in results:
        print(f"Backtest failed: {results['error']}")
        sys.exit(1)

    # Save results
    print(f"\nSaving results to {args.output}...")
    backtester.save_results(results, args.output)

    # Display summary
    metrics = results['performance_metrics']
    print("\n" + "=" * 80)
    print("BACKTEST SUMMARY")
    print("=" * 80)
    print(f"Final Capital: ${metrics['current_capital']:,.2f}")
    print(f"Total Return: {metrics['roi']:.2f}%")
    print(f"Win Rate: {metrics['win_rate']:.2f}%")
    print(f"Profit Factor: {metrics['profit_factor']:.2f}")
    print(f"Max Drawdown: {metrics['max_drawdown_pct']:.2f}%")
    print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
    print(f"Total Trades: {metrics['total_trades']}")
    print("=" * 80)
    print()

    # Performance evaluation
    if metrics['roi'] > 0 and metrics['profit_factor'] > 1.5:
        print("✅ Strategy shows positive results in backtest!")
    elif metrics['roi'] > 0:
        print("⚠️  Strategy is profitable but could be improved")
    else:
        print("❌ Strategy is not profitable - needs optimization")

    print("\nBacktest complete!")


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Example usage of the trading bot components
Demonstrates how to use each module programmatically
"""

import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from trading_bot.core import (
    DataCollector,
    IndicatorEngine,
    StrategyAnalyzer,
    TradeDecisionExplainer,
    RiskManager,
    PerformanceLogger
)
from trading_bot.backtester import Backtester


def example_1_data_collection():
    """Example: Fetch market data"""
    print("\n" + "="*80)
    print("EXAMPLE 1: Data Collection")
    print("="*80)

    # Initialize data collector
    collector = DataCollector('binance', testnet=True)

    # Fetch OHLCV data
    df = collector.fetch_ohlcv('BTC/USDT', timeframe='1h', limit=100)

    print(f"\nFetched {len(df)} candles")
    print("\nLatest 5 candles:")
    print(df.tail())

    # Get current price
    current_price = collector.get_current_price('BTC/USDT')
    print(f"\nCurrent BTC/USDT price: ${current_price:,.2f}")


def example_2_indicators():
    """Example: Calculate technical indicators"""
    print("\n" + "="*80)
    print("EXAMPLE 2: Technical Indicators")
    print("="*80)

    # Get data
    collector = DataCollector('binance', testnet=True)
    df = collector.fetch_ohlcv('BTC/USDT', timeframe='1h', limit=200)

    # Calculate indicators
    indicator_engine = IndicatorEngine()
    df = indicator_engine.calculate_all_indicators(df)

    print(f"\nCalculated indicators for {len(df)} candles")
    print("\nAvailable indicators:")
    indicators = [col for col in df.columns if col not in ['open', 'high', 'low', 'close', 'volume']]
    for i, ind in enumerate(indicators, 1):
        print(f"  {i}. {ind}")

    # Show latest values
    print("\nLatest indicator values:")
    latest = df.iloc[-1]
    print(f"  RSI: {latest['RSI']:.2f}")
    print(f"  MACD: {latest['MACD']:.4f}")
    print(f"  EMA_21: ${latest['EMA_21']:.2f}")
    print(f"  BB_position: {latest['BB_position']:.2f}")


def example_3_strategy_analysis():
    """Example: Analyze trading signals"""
    print("\n" + "="*80)
    print("EXAMPLE 3: Strategy Analysis")
    print("="*80)

    # Get data with indicators
    collector = DataCollector('binance', testnet=True)
    df = collector.fetch_ohlcv('BTC/USDT', timeframe='1h', limit=200)

    indicator_engine = IndicatorEngine()
    df = indicator_engine.calculate_all_indicators(df)

    # Analyze strategy
    strategy = StrategyAnalyzer()
    analysis = strategy.analyze(df)

    print(f"\nSignal: {analysis['signal']}")
    print(f"Confidence: {analysis['confidence']:.2f}%")
    print(f"Direction: {analysis['direction']}")

    print("\nEvidence:")
    for evidence in analysis['evidence'][:5]:
        print(f"  • {evidence}")

    print("\nTargets:")
    targets = analysis['targets']
    if targets.get('entry'):
        print(f"  Entry: ${targets['entry']:.2f}")
        print(f"  Stop Loss: ${targets['stop_loss']:.2f}")
        print(f"  Take Profit: ${targets['take_profit_2']:.2f}")


def example_4_trade_explanation():
    """Example: Generate trade explanations"""
    print("\n" + "="*80)
    print("EXAMPLE 4: Trade Decision Explanation")
    print("="*80)

    # Get analysis
    collector = DataCollector('binance', testnet=True)
    df = collector.fetch_ohlcv('BTC/USDT', timeframe='1h', limit=200)

    indicator_engine = IndicatorEngine()
    df = indicator_engine.calculate_all_indicators(df)

    strategy = StrategyAnalyzer()
    analysis = strategy.analyze(df)

    # Generate explanation
    explainer = TradeDecisionExplainer()
    explanation = explainer.explain_decision(analysis, 'BTC/USDT')

    print("\n" + explanation)

    # Short explanation
    print("\nShort version:")
    short = explainer.explain_decision_short(analysis, 'BTC/USDT')
    print(short)


def example_5_risk_management():
    """Example: Risk management and position sizing"""
    print("\n" + "="*80)
    print("EXAMPLE 5: Risk Management")
    print("="*80)

    # Initialize risk manager
    config = {
        'initial_capital': 10000,
        'risk_per_trade': 0.02,  # 2%
        'max_position_size': 0.1,  # 10%
        'min_risk_reward': 2.0
    }
    risk_manager = RiskManager(config)

    # Example trade parameters
    entry_price = 43250.00
    stop_loss = 42500.00

    # Calculate position size
    position_info = risk_manager.calculate_position_size(
        entry_price,
        stop_loss,
        signal_strength='STRONG'
    )

    print("\nPosition Sizing:")
    print(f"  Entry Price: ${entry_price:,.2f}")
    print(f"  Stop Loss: ${stop_loss:,.2f}")
    print(f"  Position Size: {position_info['position_units']:.6f} BTC")
    print(f"  Position Value: ${position_info['position_value']:,.2f}")
    print(f"  Risk Amount: ${position_info['risk_amount']:,.2f}")
    print(f"  Risk Percent: {position_info['risk_percent']:.2f}%")

    # Validate trade
    take_profit = 45000.00
    is_valid, reason = risk_manager.validate_trade(
        entry_price,
        stop_loss,
        take_profit,
        confidence=75.0
    )

    print(f"\nTrade Validation:")
    print(f"  Valid: {is_valid}")
    print(f"  Reason: {reason}")

    # Portfolio stats
    stats = risk_manager.get_portfolio_stats()
    print(f"\nPortfolio Stats:")
    print(f"  Current Capital: ${stats['current_capital']:,.2f}")
    print(f"  Open Positions: {stats['open_positions']}")
    print(f"  Total Risk: ${stats['total_risk']:,.2f}")


def example_6_backtesting():
    """Example: Run a backtest"""
    print("\n" + "="*80)
    print("EXAMPLE 6: Backtesting")
    print("="*80)

    # Create backtester
    backtester = Backtester(
        initial_capital=10000,
        commission=0.001,
        slippage=0.0005
    )

    print("\nRunning backtest on BTC/USDT...")
    print("This may take a moment...\n")

    # Run backtest
    results = backtester.run(
        symbol='BTC/USDT',
        timeframe='1h'
    )

    if 'error' in results:
        print(f"Backtest failed: {results['error']}")
        return

    # Show results
    metrics = results['performance_metrics']

    print("\n" + "="*80)
    print("BACKTEST RESULTS SUMMARY")
    print("="*80)
    print(f"\nFinal Capital: ${metrics['current_capital']:,.2f}")
    print(f"Total Return: {metrics['roi']:.2f}%")
    print(f"Total Trades: {metrics['total_trades']}")
    print(f"Win Rate: {metrics['win_rate']:.2f}%")
    print(f"Profit Factor: {metrics['profit_factor']:.2f}")
    print(f"Max Drawdown: {metrics['max_drawdown_pct']:.2f}%")
    print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")

    # Show sample trades
    trades_df = results['trades']
    if not trades_df.empty:
        print("\nFirst 3 trades:")
        print(trades_df[['trade_id', 'signal', 'entry_price', 'exit_price', 'pnl']].head(3))


def example_7_performance_tracking():
    """Example: Track performance"""
    print("\n" + "="*80)
    print("EXAMPLE 7: Performance Tracking")
    print("="*80)

    # Create performance logger
    logger = PerformanceLogger()
    logger.reset(10000)

    # Simulate some trades
    from datetime import datetime, timedelta

    trades = [
        {'pnl': 150, 'win': True},
        {'pnl': -50, 'win': False},
        {'pnl': 200, 'win': True},
        {'pnl': -30, 'win': False},
        {'pnl': 180, 'win': True},
    ]

    for i, trade_data in enumerate(trades, 1):
        trade = {
            'trade_id': f'T{i}',
            'symbol': 'BTC/USDT',
            'side': 'buy',
            'entry_price': 43000,
            'exit_price': 43000 + (trade_data['pnl'] / 0.1),
            'position_size': 0.1,
            'pnl': trade_data['pnl'],
            'timestamp': datetime.now() - timedelta(days=5-i),
            'close_timestamp': datetime.now() - timedelta(days=5-i, hours=-2)
        }
        logger.log_trade(trade)

    # Calculate metrics
    metrics = logger.calculate_metrics()

    print("\nPerformance Metrics:")
    print(f"  Total Trades: {metrics['total_trades']}")
    print(f"  Win Rate: {metrics['win_rate']:.2f}%")
    print(f"  Total P&L: ${metrics['total_pnl']:,.2f}")
    print(f"  Profit Factor: {metrics['profit_factor']:.2f}")
    print(f"  Average Win: ${metrics['avg_win']:,.2f}")
    print(f"  Average Loss: ${metrics['avg_loss']:,.2f}")

    # Generate report
    print("\n" + "-"*80)
    report = logger.generate_report()
    # Report is already printed by the function


def main():
    """Run all examples"""
    print("\n" + "="*80)
    print("TRADING BOT COMPONENT EXAMPLES")
    print("="*80)

    examples = [
        ("Data Collection", example_1_data_collection),
        ("Technical Indicators", example_2_indicators),
        ("Strategy Analysis", example_3_strategy_analysis),
        ("Trade Explanation", example_4_trade_explanation),
        ("Risk Management", example_5_risk_management),
        ("Backtesting", example_6_backtesting),
        ("Performance Tracking", example_7_performance_tracking),
    ]

    print("\nAvailable examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")

    print("\nRunning all examples...")
    print("(Press Ctrl+C to skip to next example)")

    for name, example_func in examples:
        try:
            example_func()
            input("\nPress Enter to continue to next example...")
        except KeyboardInterrupt:
            print("\n\nSkipping to next example...")
            continue
        except Exception as e:
            print(f"\n❌ Error in example: {e}")
            import traceback
            traceback.print_exc()
            input("\nPress Enter to continue...")

    print("\n" + "="*80)
    print("All examples completed!")
    print("="*80)


if __name__ == '__main__':
    main()

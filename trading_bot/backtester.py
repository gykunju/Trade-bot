"""
Backtester Module - Backtests trading strategies on historical data
Validates strategy profitability before live deployment
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime
import logging

from trading_bot.core.data_collector import DataCollector
from trading_bot.core.indicator_engine import IndicatorEngine
from trading_bot.core.strategy_analyzer import StrategyAnalyzer
from trading_bot.core.risk_manager import RiskManager
from trading_bot.core.performance_logger import PerformanceLogger


class Backtester:
    """
    Backtests trading strategies on historical data:
    - Simulates trades based on historical price data
    - Calculates realistic P&L including slippage and fees
    - Generates performance metrics
    - Produces visual equity curves
    """

    def __init__(self, initial_capital: float = 10000,
                 commission: float = 0.001,
                 slippage: float = 0.0005):
        """
        Initialize Backtester

        Args:
            initial_capital: Starting capital
            commission: Commission rate (0.1% = 0.001)
            slippage: Slippage rate (0.05% = 0.0005)
        """
        self.logger = logging.getLogger(__name__)

        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage

        # Initialize components
        self.indicator_engine = IndicatorEngine()
        self.strategy_analyzer = StrategyAnalyzer()
        self.risk_manager = RiskManager({'initial_capital': initial_capital})
        self.performance_logger = PerformanceLogger()
        self.performance_logger.reset(initial_capital)

        # Backtest state
        self.current_position = None
        self.trade_counter = 0

    def run(self, symbol: str, timeframe: str = '1h',
            start_date: Optional[str] = None,
            end_date: Optional[str] = None,
            data: Optional[pd.DataFrame] = None) -> Dict:
        """
        Run backtest on historical data

        Args:
            symbol: Trading pair symbol
            timeframe: Timeframe for backtesting
            start_date: Start date for backtest (YYYY-MM-DD)
            end_date: End date for backtest (YYYY-MM-DD)
            data: Optional pre-loaded DataFrame (overrides start/end dates)

        Returns:
            Dictionary with backtest results
        """
        self.logger.info(f"Starting backtest for {symbol} on {timeframe} timeframe")

        # Load or use provided data
        if data is None:
            data = self._load_historical_data(symbol, timeframe, start_date, end_date)

        if data is None or len(data) < 100:
            self.logger.error("Insufficient historical data for backtesting")
            return {'error': 'Insufficient data'}

        # Calculate indicators
        self.logger.info("Calculating technical indicators...")
        data = self.indicator_engine.calculate_all_indicators(data)

        # Run backtest simulation
        self.logger.info("Running backtest simulation...")
        self._simulate_trading(data, symbol)

        # Generate results
        results = self._generate_results(data, symbol)

        self.logger.info("Backtest complete!")
        return results

    def _load_historical_data(self, symbol: str, timeframe: str,
                              start_date: Optional[str],
                              end_date: Optional[str]) -> Optional[pd.DataFrame]:
        """Load historical data for backtesting"""
        try:
            # Note: In production, you would use DataCollector to fetch real historical data
            # For now, we'll generate synthetic data for demonstration
            self.logger.warning("Using synthetic data for demonstration. Replace with real data in production.")

            # Generate synthetic OHLCV data
            periods = 1000
            dates = pd.date_range(end=datetime.now(), periods=periods, freq='1H')

            # Generate realistic price movement
            np.random.seed(42)
            returns = np.random.normal(0.0002, 0.02, periods)
            price = 50000 * (1 + returns).cumprod()

            data = pd.DataFrame({
                'open': price * (1 + np.random.uniform(-0.01, 0.01, periods)),
                'high': price * (1 + np.random.uniform(0, 0.02, periods)),
                'low': price * (1 + np.random.uniform(-0.02, 0, periods)),
                'close': price,
                'volume': np.random.uniform(100, 1000, periods)
            }, index=dates)

            # Ensure high >= low
            data['high'] = data[['high', 'low', 'open', 'close']].max(axis=1)
            data['low'] = data[['low', 'open', 'close']].min(axis=1)

            return data

        except Exception as e:
            self.logger.error(f"Failed to load historical data: {e}")
            return None

    def _simulate_trading(self, data: pd.DataFrame, symbol: str):
        """Simulate trading on historical data"""
        for i in range(100, len(data)):  # Start after warmup period
            current_bar = data.iloc[:i+1]

            # Get current price
            current_price = current_bar.iloc[-1]['close']
            current_timestamp = current_bar.index[-1]

            # Check if we have an open position
            if self.current_position:
                # Check stop-loss and take-profit
                self._check_exit_conditions(current_bar, current_price, current_timestamp)
            else:
                # Look for entry signals
                self._check_entry_signals(current_bar, symbol, current_price, current_timestamp)

    def _check_entry_signals(self, data: pd.DataFrame, symbol: str,
                            current_price: float, timestamp: datetime):
        """Check for entry signals"""
        # Analyze current market conditions
        analysis = self.strategy_analyzer.analyze(data)

        # Only take trades with sufficient confidence
        if analysis['confidence'] < 65:
            return

        signal = analysis['signal']

        # Only handle BUY signals for simplicity (can add SHORT later)
        if signal not in ['BUY', 'STRONG_BUY']:
            return

        # Validate trade with risk manager
        targets = analysis.get('targets', {})
        stop_loss = targets.get('stop_loss')
        take_profit = targets.get('take_profit_2')

        if not stop_loss or not take_profit:
            return

        is_valid, reason = self.risk_manager.validate_trade(
            current_price, stop_loss, take_profit, analysis['confidence']
        )

        if not is_valid:
            return

        # Calculate position size
        signal_strength = 'STRONG' if signal == 'STRONG_BUY' else 'NORMAL'
        position_info = self.risk_manager.calculate_position_size(
            current_price, stop_loss, signal_strength
        )

        if not position_info['approved']:
            return

        # Apply slippage to entry
        entry_price = current_price * (1 + self.slippage)

        # Calculate commission
        position_value = position_info['position_value']
        commission_cost = position_value * self.commission

        # Open position
        self.trade_counter += 1
        self.current_position = {
            'trade_id': f"BT_{self.trade_counter}",
            'symbol': symbol,
            'side': 'buy',
            'entry_price': entry_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'position_size': position_info['position_units'],
            'position_value': position_value,
            'entry_timestamp': timestamp,
            'commission_paid': commission_cost,
            'signal': signal,
            'confidence': analysis['confidence']
        }

        # Register with risk manager
        self.risk_manager.register_position(
            self.current_position['trade_id'],
            entry_price,
            stop_loss,
            position_info['position_units'],
            'LONG'
        )

        self.logger.debug(f"Opened position: {self.current_position['trade_id']} @ {entry_price:.2f}")

    def _check_exit_conditions(self, data: pd.DataFrame, current_price: float,
                               timestamp: datetime):
        """Check if position should be closed"""
        if not self.current_position:
            return

        position = self.current_position
        latest_bar = data.iloc[-1]

        # Check stop-loss hit
        if latest_bar['low'] <= position['stop_loss']:
            exit_price = position['stop_loss'] * (1 - self.slippage)  # Slippage on exit
            self._close_position(exit_price, timestamp, 'Stop-loss hit')
            return

        # Check take-profit hit
        if latest_bar['high'] >= position['take_profit']:
            exit_price = position['take_profit'] * (1 - self.slippage)
            self._close_position(exit_price, timestamp, 'Take-profit hit')
            return

        # Update trailing stop if configured
        new_stop = self.risk_manager.update_trailing_stop(
            position['trade_id'],
            current_price,
            'LONG'
        )

        if new_stop:
            position['stop_loss'] = new_stop

    def _close_position(self, exit_price: float, timestamp: datetime, reason: str):
        """Close the current position"""
        position = self.current_position

        # Calculate P&L
        position_value = position['position_size'] * position['entry_price']
        exit_value = position['position_size'] * exit_price

        pnl = exit_value - position_value

        # Subtract commissions (entry + exit)
        exit_commission = exit_value * self.commission
        total_commission = position['commission_paid'] + exit_commission
        pnl -= total_commission

        # Log the trade
        trade_record = {
            'trade_id': position['trade_id'],
            'symbol': position['symbol'],
            'side': position['side'],
            'signal': position['signal'],
            'entry_price': position['entry_price'],
            'exit_price': exit_price,
            'stop_loss': position['stop_loss'],
            'take_profit': position['take_profit'],
            'position_size': position['position_size'],
            'position_value': position_value,
            'pnl': pnl,
            'commission': total_commission,
            'timestamp': position['entry_timestamp'],
            'close_timestamp': timestamp,
            'close_reason': reason,
            'confidence': position['confidence']
        }

        self.performance_logger.log_trade(trade_record)

        # Close with risk manager
        self.risk_manager.close_position(position['trade_id'], exit_price)

        self.logger.debug(f"Closed position: {position['trade_id']} @ {exit_price:.2f} - P&L: ${pnl:.2f}")

        # Clear current position
        self.current_position = None

    def _generate_results(self, data: pd.DataFrame, symbol: str) -> Dict:
        """Generate backtest results and report"""
        # Get performance metrics
        metrics = self.performance_logger.calculate_metrics()

        # Get equity curve
        equity_curve = self.performance_logger.get_equity_curve()

        # Calculate additional backtest-specific metrics
        if not equity_curve.empty:
            # Calculate drawdown series
            equity_curve['peak'] = equity_curve['equity'].cummax()
            equity_curve['drawdown_pct'] = ((equity_curve['equity'] - equity_curve['peak']) / equity_curve['peak']) * 100

            # Time underwater (time in drawdown)
            equity_curve['is_underwater'] = equity_curve['drawdown_pct'] < 0
            underwater_periods = equity_curve['is_underwater'].sum()

            # Recovery factor
            recovery_factor = abs(metrics['total_pnl'] / metrics['max_drawdown']) if metrics['max_drawdown'] != 0 else 0
        else:
            underwater_periods = 0
            recovery_factor = 0

        # Compile results
        results = {
            'symbol': symbol,
            'backtest_period': {
                'start': data.index[0].strftime('%Y-%m-%d'),
                'end': data.index[-1].strftime('%Y-%m-%d'),
                'total_bars': len(data)
            },
            'performance_metrics': metrics,
            'additional_metrics': {
                'recovery_factor': round(recovery_factor, 2),
                'underwater_periods': underwater_periods,
                'total_commission_paid': round(sum([t.get('commission', 0) for t in self.performance_logger.trades]), 2)
            },
            'equity_curve': equity_curve,
            'trades': self.performance_logger.get_trade_log()
        }

        # Generate and save report
        report = self._create_backtest_report(results)
        print(report)

        return results

    def _create_backtest_report(self, results: Dict) -> str:
        """Create formatted backtest report"""
        metrics = results['performance_metrics']
        period = results['backtest_period']

        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("BACKTEST RESULTS")
        report_lines.append("=" * 80)
        report_lines.append("")

        # Backtest period
        report_lines.append("BACKTEST PERIOD:")
        report_lines.append(f"  Symbol: {results['symbol']}")
        report_lines.append(f"  Start Date: {period['start']}")
        report_lines.append(f"  End Date: {period['end']}")
        report_lines.append(f"  Total Bars: {period['total_bars']}")
        report_lines.append("")

        # Performance summary
        report_lines.append("PERFORMANCE SUMMARY:")
        report_lines.append(f"  Initial Capital:        ${metrics['initial_capital']:,.2f}")
        report_lines.append(f"  Final Capital:          ${metrics['current_capital']:,.2f}")
        report_lines.append(f"  Total P&L:              ${metrics['total_pnl']:,.2f}")
        report_lines.append(f"  Return on Investment:   {metrics['roi']:.2f}%")
        report_lines.append(f"  Profit Factor:          {metrics['profit_factor']:.2f}")
        report_lines.append("")

        # Trade statistics
        report_lines.append("TRADE STATISTICS:")
        report_lines.append(f"  Total Trades:           {metrics['total_trades']}")
        report_lines.append(f"  Winning Trades:         {metrics['winning_trades']}")
        report_lines.append(f"  Losing Trades:          {metrics['losing_trades']}")
        report_lines.append(f"  Win Rate:               {metrics['win_rate']:.2f}%")
        report_lines.append(f"  Average Trade:          ${metrics['avg_trade']:.2f}")
        report_lines.append(f"  Expectancy:             ${metrics['expectancy']:.2f}")
        report_lines.append("")

        # Risk metrics
        report_lines.append("RISK METRICS:")
        report_lines.append(f"  Maximum Drawdown:       ${metrics['max_drawdown']:.2f} ({metrics['max_drawdown_pct']:.2f}%)")
        report_lines.append(f"  Sharpe Ratio:           {metrics['sharpe_ratio']:.2f}")
        report_lines.append(f"  Recovery Factor:        {results['additional_metrics']['recovery_factor']:.2f}")
        report_lines.append("")

        # Trade details
        report_lines.append("TRADE DETAILS:")
        report_lines.append(f"  Largest Win:            ${metrics['largest_win']:.2f}")
        report_lines.append(f"  Largest Loss:           ${metrics['largest_loss']:.2f}")
        report_lines.append(f"  Avg Win:                ${metrics['avg_win']:.2f}")
        report_lines.append(f"  Avg Loss:               ${metrics['avg_loss']:.2f}")
        report_lines.append(f"  Avg Risk/Reward:        {metrics['avg_risk_reward']:.2f}")
        report_lines.append("")

        # Costs
        report_lines.append("COSTS:")
        report_lines.append(f"  Total Commission:       ${results['additional_metrics']['total_commission_paid']:.2f}")
        report_lines.append("")

        report_lines.append("=" * 80)

        return "\n".join(report_lines)

    def save_results(self, results: Dict, filepath: str):
        """Save backtest results to file"""
        try:
            # Save trade log
            trades_df = results['trades']
            if not trades_df.empty:
                trades_file = filepath.replace('.txt', '_trades.csv')
                trades_df.to_csv(trades_file, index=False)
                self.logger.info(f"Trade log saved to {trades_file}")

            # Save equity curve
            equity_df = results['equity_curve']
            if not equity_df.empty:
                equity_file = filepath.replace('.txt', '_equity.csv')
                equity_df.to_csv(equity_file, index=False)
                self.logger.info(f"Equity curve saved to {equity_file}")

        except Exception as e:
            self.logger.error(f"Failed to save results: {e}")

"""
Autonomous Trader - Main orchestrator for the trading bot
Coordinates all components to run fully autonomous trading
"""

import time
import logging
from typing import Dict, List, Optional
from datetime import datetime
import signal
import sys

from trading_bot.core.data_collector import DataCollector
from trading_bot.core.indicator_engine import IndicatorEngine
from trading_bot.core.strategy_analyzer import StrategyAnalyzer
from trading_bot.core.trade_decision_explainer import TradeDecisionExplainer
from trading_bot.core.risk_manager import RiskManager
from trading_bot.core.trade_executor import TradeExecutor
from trading_bot.core.performance_logger import PerformanceLogger


class AutonomousTrader:
    """
    Main trading bot orchestrator that:
    - Continuously monitors markets
    - Analyzes market conditions
    - Makes trading decisions
    - Executes trades
    - Manages risk
    - Tracks performance
    """

    def __init__(self, config: Dict):
        """
        Initialize the Autonomous Trader

        Args:
            config: Configuration dictionary with all settings
        """
        self.config = config
        self.running = False

        # Setup logging
        self._setup_logging()
        self.logger = logging.getLogger(__name__)

        # Initialize components
        self.logger.info("Initializing trading bot components...")
        self._initialize_components()

        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        self.logger.info("Autonomous Trader initialized successfully!")

    def _setup_logging(self):
        """Setup logging configuration"""
        log_level = self.config.get('log_level', 'INFO')
        log_file = self.config.get('log_file', 'logs/trading_bot.log')

        logging.basicConfig(
            level=getattr(logging, log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )

    def _initialize_components(self):
        """Initialize all trading bot components"""
        # Data Collector
        self.data_collector = DataCollector(
            exchange_name=self.config['exchange'],
            api_key=self.config.get('api_key'),
            api_secret=self.config.get('api_secret'),
            testnet=self.config.get('testnet', True)
        )

        # Indicator Engine
        self.indicator_engine = IndicatorEngine()

        # Strategy Analyzer
        strategy_config = self.config.get('strategy', {})
        self.strategy_analyzer = StrategyAnalyzer(strategy_config)

        # Trade Decision Explainer
        self.explainer = TradeDecisionExplainer()

        # Risk Manager
        risk_config = {
            'initial_capital': self.config.get('initial_capital', 10000),
            'risk_per_trade': self.config.get('risk_per_trade', 0.02),
            'max_position_size': self.config.get('max_position_size', 0.1),
            'max_drawdown': self.config.get('max_drawdown', 0.20),
            'min_risk_reward': self.config.get('min_risk_reward', 2.0)
        }
        self.risk_manager = RiskManager(risk_config)

        # Trade Executor
        self.trade_executor = TradeExecutor(
            exchange=self.data_collector.exchange,
            dry_run=self.config.get('dry_run', True)
        )

        # Performance Logger
        self.performance_logger = PerformanceLogger(
            log_dir=self.config.get('log_dir', './logs')
        )
        self.performance_logger.reset(self.config.get('initial_capital', 10000))

    def start(self):
        """Start the autonomous trading bot"""
        self.logger.info("=" * 80)
        self.logger.info("STARTING AUTONOMOUS TRADING BOT")
        self.logger.info("=" * 80)

        mode = "DRY RUN (PAPER TRADING)" if self.config.get('dry_run', True) else "LIVE TRADING"
        self.logger.warning(f"MODE: {mode}")

        symbols = self.config.get('symbols', ['BTC/USDT'])
        timeframes = self.config.get('timeframes', ['15m', '1h', '4h'])
        scan_interval = self.config.get('scan_interval', 300)  # 5 minutes default

        self.running = True

        self.logger.info(f"Monitoring symbols: {', '.join(symbols)}")
        self.logger.info(f"Timeframes: {', '.join(timeframes)}")
        self.logger.info(f"Scan interval: {scan_interval} seconds")
        self.logger.info("")

        try:
            while self.running:
                self.logger.info(f"--- Scan cycle started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---")

                # Monitor each symbol
                for symbol in symbols:
                    try:
                        self._analyze_and_trade(symbol, timeframes)
                    except Exception as e:
                        self.logger.error(f"Error analyzing {symbol}: {e}", exc_info=True)

                # Check and manage open positions
                self._manage_open_positions()

                # Display performance summary
                self._display_performance_summary()

                # Wait for next scan cycle
                if self.running:
                    self.logger.info(f"Waiting {scan_interval} seconds until next scan...")
                    time.sleep(scan_interval)

        except Exception as e:
            self.logger.error(f"Fatal error in trading loop: {e}", exc_info=True)
        finally:
            self.stop()

    def _analyze_and_trade(self, symbol: str, timeframes: List[str]):
        """
        Analyze a symbol and execute trades if signals are found

        Args:
            symbol: Trading pair to analyze
            timeframes: List of timeframes to analyze
        """
        self.logger.info(f"Analyzing {symbol}...")

        # Fetch multi-timeframe data
        try:
            multi_tf_data = self.data_collector.fetch_multi_timeframe(
                symbol, timeframes, limit=500
            )
        except Exception as e:
            self.logger.error(f"Failed to fetch data for {symbol}: {e}")
            return

        if not multi_tf_data:
            self.logger.warning(f"No data available for {symbol}")
            return

        # Use primary timeframe for main analysis
        primary_tf = timeframes[0]
        df = multi_tf_data[primary_tf]

        # Calculate indicators
        df = self.indicator_engine.calculate_all_indicators(df)

        # Analyze strategy signals
        analysis = self.strategy_analyzer.analyze(df, multi_tf_data)

        # Generate explanation
        explanation_short = self.explainer.explain_decision_short(analysis, symbol)
        self.logger.info(explanation_short)

        # Check if we should trade
        signal = analysis.get('signal')
        confidence = analysis.get('confidence', 0)

        # Only trade if we have a strong signal and no open position for this symbol
        if signal in ['BUY', 'STRONG_BUY', 'SELL', 'STRONG_SELL'] and confidence >= 65:
            if not self._has_open_position(symbol):
                self._execute_trade_signal(symbol, analysis)
            else:
                self.logger.info(f"Skipping trade - already have open position for {symbol}")

        # Save detailed explanation to log file
        if self.config.get('save_decisions', True):
            log_file = f"{self.config.get('log_dir', './logs')}/decisions_{symbol.replace('/', '_')}.log"
            self.explainer.log_decision(analysis, symbol, log_file)

    def _execute_trade_signal(self, symbol: str, analysis: Dict):
        """
        Execute a trade based on analysis signal

        Args:
            symbol: Trading pair
            analysis: Analysis results
        """
        signal = analysis['signal']
        confidence = analysis['confidence']
        targets = analysis.get('targets', {})

        entry_price = targets.get('entry')
        stop_loss = targets.get('stop_loss')
        take_profit = targets.get('take_profit_2')  # Use second target

        if not all([entry_price, stop_loss, take_profit]):
            self.logger.warning("Missing trade parameters - skipping trade")
            return

        # Validate trade with risk manager
        is_valid, reason = self.risk_manager.validate_trade(
            entry_price, stop_loss, take_profit, confidence
        )

        if not is_valid:
            self.logger.warning(f"Trade validation failed: {reason}")
            return

        # Calculate position size
        signal_strength = 'STRONG' if 'STRONG' in signal else 'NORMAL'
        position_info = self.risk_manager.calculate_position_size(
            entry_price, stop_loss, signal_strength
        )

        if not position_info['approved']:
            self.logger.warning(f"Position sizing rejected: {position_info.get('reason')}")
            return

        # Generate trade reason
        evidence = analysis.get('evidence', [])
        reason = " | ".join(evidence[:3]) if evidence else "Strategy signal"

        # Execute the trade
        self.logger.info(f"EXECUTING TRADE: {signal} {symbol}")
        self.logger.info(f"  Entry: ${entry_price:.2f}")
        self.logger.info(f"  Stop Loss: ${stop_loss:.2f}")
        self.logger.info(f"  Take Profit: ${take_profit:.2f}")
        self.logger.info(f"  Position Size: {position_info['position_units']} (${position_info['position_value']:.2f})")
        self.logger.info(f"  Risk: ${position_info['risk_amount']:.2f} ({position_info['risk_percent']:.2f}%)")

        result = self.trade_executor.execute_trade(
            symbol=symbol,
            signal=signal,
            position_size=position_info['position_units'],
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            reason=reason
        )

        if result.get('success'):
            trade_id = result['trade_id']
            self.logger.info(f"✅ Trade executed successfully! Trade ID: {trade_id}")

            # Register with risk manager
            self.risk_manager.register_position(
                trade_id,
                entry_price,
                stop_loss,
                position_info['position_units'],
                'LONG' if 'BUY' in signal else 'SHORT'
            )
        else:
            self.logger.error(f"❌ Trade execution failed: {result.get('error')}")

    def _manage_open_positions(self):
        """Monitor and manage open positions"""
        open_positions = self.trade_executor.get_open_positions()

        if not open_positions:
            return

        self.logger.info(f"Managing {len(open_positions)} open position(s)...")

        for position in open_positions:
            try:
                self._update_position(position)
            except Exception as e:
                self.logger.error(f"Error updating position {position['trade_id']}: {e}")

    def _update_position(self, position: Dict):
        """Update a single position (check stops, update trailing stop, etc.)"""
        symbol = position['symbol']
        trade_id = position['trade_id']

        # Get current price
        try:
            current_price = self.data_collector.get_current_price(symbol)
        except Exception as e:
            self.logger.error(f"Failed to get current price for {symbol}: {e}")
            return

        # Update trailing stop
        direction = 'LONG' if position['side'] == 'buy' else 'SHORT'
        new_stop = self.risk_manager.update_trailing_stop(trade_id, current_price, direction)

        if new_stop:
            # Update stop-loss order
            self.trade_executor.update_stop_loss(trade_id, new_stop)
            self.logger.info(f"Trailing stop updated for {trade_id}: ${new_stop:.2f}")

        # Calculate unrealized P&L
        if position['side'] == 'buy':
            unrealized_pnl = (current_price - position['entry_price']) * position['position_size']
        else:
            unrealized_pnl = (position['entry_price'] - current_price) * position['position_size']

        pnl_percent = (unrealized_pnl / (position['entry_price'] * position['position_size'])) * 100

        self.logger.info(f"Position {trade_id}: Unrealized P&L = ${unrealized_pnl:.2f} ({pnl_percent:+.2f}%)")

    def _has_open_position(self, symbol: str) -> bool:
        """Check if there's an open position for a symbol"""
        open_positions = self.trade_executor.get_open_positions()
        return any(pos['symbol'] == symbol for pos in open_positions)

    def _display_performance_summary(self):
        """Display current performance summary"""
        stats = self.risk_manager.get_portfolio_stats()
        metrics = self.performance_logger.calculate_metrics()

        self.logger.info("")
        self.logger.info("=== PERFORMANCE SUMMARY ===")
        self.logger.info(f"Current Capital: ${stats['current_capital']:,.2f}")
        self.logger.info(f"Total P&L: ${stats['profit_loss']:,.2f} ({stats['profit_loss_percent']:+.2f}%)")
        self.logger.info(f"Open Positions: {stats['open_positions']}")
        self.logger.info(f"Total Trades: {metrics['total_trades']}")
        if metrics['total_trades'] > 0:
            self.logger.info(f"Win Rate: {metrics['win_rate']:.1f}%")
            self.logger.info(f"Profit Factor: {metrics['profit_factor']:.2f}")
        self.logger.info("=" * 27)
        self.logger.info("")

    def stop(self):
        """Stop the trading bot gracefully"""
        self.logger.info("Stopping trading bot...")
        self.running = False

        # Close all open positions (optional - user can configure this)
        if self.config.get('close_on_exit', False):
            self.logger.info("Closing all open positions...")
            open_positions = self.trade_executor.get_open_positions()
            for position in open_positions:
                result = self.trade_executor.close_position(
                    position['trade_id'],
                    reason="Bot shutdown"
                )
                if result.get('success'):
                    # Log the trade
                    self.performance_logger.log_trade(result['trade_record'])
                    # Close with risk manager
                    self.risk_manager.close_position(
                        position['trade_id'],
                        result['trade_record']['exit_price']
                    )

        # Generate final performance report
        self.logger.info("Generating final performance report...")
        report = self.performance_logger.generate_report(
            f"{self.config.get('log_dir', './logs')}/final_report.txt"
        )

        self.logger.info("Trading bot stopped successfully!")

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info(f"Received signal {signum} - initiating graceful shutdown...")
        self.stop()
        sys.exit(0)


def main():
    """Main entry point"""
    # Example configuration
    config = {
        'exchange': 'binance',
        'api_key': None,  # Set in config file
        'api_secret': None,  # Set in config file
        'testnet': True,
        'dry_run': True,  # Paper trading mode
        'symbols': ['BTC/USDT', 'ETH/USDT'],
        'timeframes': ['15m', '1h', '4h'],
        'scan_interval': 300,  # 5 minutes
        'initial_capital': 10000,
        'risk_per_trade': 0.02,  # 2% risk per trade
        'max_position_size': 0.1,  # Max 10% per position
        'max_drawdown': 0.20,  # 20% max drawdown
        'min_risk_reward': 2.0,
        'log_level': 'INFO',
        'log_file': 'logs/trading_bot.log',
        'log_dir': './logs',
        'save_decisions': True,
        'close_on_exit': False
    }

    # Create and start the bot
    bot = AutonomousTrader(config)
    bot.start()


if __name__ == '__main__':
    main()

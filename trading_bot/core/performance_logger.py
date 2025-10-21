"""
PerformanceLogger Module - Tracks and analyzes trading performance
Provides comprehensive performance metrics and reporting
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json
import logging
from pathlib import Path


class PerformanceLogger:
    """
    Tracks and analyzes trading performance:
    - Win rate and profit factor
    - Sharpe ratio and drawdown
    - Trade statistics
    - Equity curve tracking
    - Performance reports
    """

    def __init__(self, log_dir: str = './logs'):
        """
        Initialize PerformanceLogger

        Args:
            log_dir: Directory to store performance logs
        """
        self.logger = logging.getLogger(__name__)
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.trades = []
        self.equity_curve = []
        self.daily_returns = []

        # Performance metrics
        self.initial_capital = 0
        self.current_capital = 0

    def log_trade(self, trade: Dict):
        """
        Log a completed trade

        Args:
            trade: Trade dictionary with all trade information
        """
        # Ensure trade has required fields
        required_fields = ['trade_id', 'symbol', 'side', 'entry_price', 'exit_price',
                          'position_size', 'pnl', 'timestamp']

        if not all(field in trade for field in required_fields):
            self.logger.warning(f"Trade missing required fields: {trade}")
            return

        # Add calculated fields
        trade['pnl_percent'] = (trade['pnl'] / (trade['entry_price'] * trade['position_size'])) * 100
        trade['win'] = trade['pnl'] > 0

        # Duration if exit timestamp available
        if 'close_timestamp' in trade:
            duration = trade['close_timestamp'] - trade['timestamp']
            trade['duration_hours'] = duration.total_seconds() / 3600
        else:
            trade['duration_hours'] = 0

        self.trades.append(trade)

        # Update equity curve
        self.current_capital += trade['pnl']
        self.equity_curve.append({
            'timestamp': trade.get('close_timestamp', datetime.now()),
            'equity': self.current_capital,
            'trade_id': trade['trade_id'],
            'pnl': trade['pnl']
        })

        self.logger.info(f"Trade logged: {trade['trade_id']} - P&L: ${trade['pnl']:.2f}")

        # Save to file
        self._save_trade_to_file(trade)

    def calculate_metrics(self) -> Dict:
        """
        Calculate comprehensive performance metrics

        Returns:
            Dictionary with all performance metrics
        """
        if not self.trades:
            return self._empty_metrics()

        df = pd.DataFrame(self.trades)

        # Basic statistics
        total_trades = len(df)
        winning_trades = len(df[df['win'] == True])
        losing_trades = len(df[df['win'] == False])

        # Win rate
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0

        # P&L statistics
        total_pnl = df['pnl'].sum()
        avg_win = df[df['win'] == True]['pnl'].mean() if winning_trades > 0 else 0
        avg_loss = df[df['win'] == False]['pnl'].mean() if losing_trades > 0 else 0
        largest_win = df['pnl'].max()
        largest_loss = df['pnl'].min()

        # Profit factor
        gross_profit = df[df['win'] == True]['pnl'].sum() if winning_trades > 0 else 0
        gross_loss = abs(df[df['win'] == False]['pnl'].sum()) if losing_trades > 0 else 0
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0

        # Average trade
        avg_trade = df['pnl'].mean()

        # Expectancy (average win * win_rate - average loss * loss_rate)
        loss_rate = (losing_trades / total_trades) if total_trades > 0 else 0
        expectancy = (avg_win * (win_rate / 100)) + (avg_loss * loss_rate)

        # Consecutive wins/losses
        df['win_streak'] = df['win'].astype(int).groupby((df['win'] != df['win'].shift()).cumsum()).cumsum()
        df['loss_streak'] = (~df['win']).astype(int).groupby((df['win'] != df['win'].shift()).cumsum()).cumsum()
        max_consecutive_wins = df['win_streak'].max()
        max_consecutive_losses = df['loss_streak'].max()

        # Drawdown analysis
        equity_df = pd.DataFrame(self.equity_curve)
        if not equity_df.empty:
            equity_df['peak'] = equity_df['equity'].cummax()
            equity_df['drawdown'] = equity_df['equity'] - equity_df['peak']
            equity_df['drawdown_pct'] = (equity_df['drawdown'] / equity_df['peak']) * 100

            max_drawdown = equity_df['drawdown'].min()
            max_drawdown_pct = equity_df['drawdown_pct'].min()
        else:
            max_drawdown = 0
            max_drawdown_pct = 0

        # Return on capital
        roi = (total_pnl / self.initial_capital * 100) if self.initial_capital > 0 else 0

        # Sharpe ratio (annualized)
        if len(df) > 1:
            returns = df['pnl_percent']
            sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252) if returns.std() > 0 else 0
        else:
            sharpe_ratio = 0

        # Average trade duration
        avg_duration = df['duration_hours'].mean() if 'duration_hours' in df.columns else 0

        # Risk-adjusted metrics
        avg_risk_reward = abs(avg_win / avg_loss) if avg_loss != 0 else 0

        return {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': round(win_rate, 2),
            'total_pnl': round(total_pnl, 2),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(avg_loss, 2),
            'largest_win': round(largest_win, 2),
            'largest_loss': round(largest_loss, 2),
            'profit_factor': round(profit_factor, 2),
            'avg_trade': round(avg_trade, 2),
            'expectancy': round(expectancy, 2),
            'max_consecutive_wins': int(max_consecutive_wins),
            'max_consecutive_losses': int(max_consecutive_losses),
            'max_drawdown': round(max_drawdown, 2),
            'max_drawdown_pct': round(max_drawdown_pct, 2),
            'roi': round(roi, 2),
            'sharpe_ratio': round(sharpe_ratio, 2),
            'avg_duration_hours': round(avg_duration, 2),
            'avg_risk_reward': round(avg_risk_reward, 2),
            'current_capital': round(self.current_capital, 2),
            'initial_capital': round(self.initial_capital, 2)
        }

    def generate_report(self, output_file: Optional[str] = None) -> str:
        """
        Generate a comprehensive performance report

        Args:
            output_file: Optional file path to save report

        Returns:
            Formatted report string
        """
        metrics = self.calculate_metrics()

        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("TRADING BOT PERFORMANCE REPORT")
        report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("=" * 80)
        report_lines.append("")

        # Capital summary
        report_lines.append("CAPITAL SUMMARY:")
        report_lines.append(f"  Initial Capital:        ${metrics['initial_capital']:,.2f}")
        report_lines.append(f"  Current Capital:        ${metrics['current_capital']:,.2f}")
        report_lines.append(f"  Total P&L:              ${metrics['total_pnl']:,.2f}")
        report_lines.append(f"  ROI:                    {metrics['roi']:.2f}%")
        report_lines.append("")

        # Trade statistics
        report_lines.append("TRADE STATISTICS:")
        report_lines.append(f"  Total Trades:           {metrics['total_trades']}")
        report_lines.append(f"  Winning Trades:         {metrics['winning_trades']}")
        report_lines.append(f"  Losing Trades:          {metrics['losing_trades']}")
        report_lines.append(f"  Win Rate:               {metrics['win_rate']:.2f}%")
        report_lines.append("")

        # Performance metrics
        report_lines.append("PERFORMANCE METRICS:")
        report_lines.append(f"  Profit Factor:          {metrics['profit_factor']:.2f}")
        report_lines.append(f"  Average Trade:          ${metrics['avg_trade']:.2f}")
        report_lines.append(f"  Average Winner:         ${metrics['avg_win']:.2f}")
        report_lines.append(f"  Average Loser:          ${metrics['avg_loss']:.2f}")
        report_lines.append(f"  Largest Winner:         ${metrics['largest_win']:.2f}")
        report_lines.append(f"  Largest Loser:          ${metrics['largest_loss']:.2f}")
        report_lines.append(f"  Expectancy:             ${metrics['expectancy']:.2f}")
        report_lines.append(f"  Avg Risk/Reward:        {metrics['avg_risk_reward']:.2f}")
        report_lines.append("")

        # Risk metrics
        report_lines.append("RISK METRICS:")
        report_lines.append(f"  Max Drawdown:           ${metrics['max_drawdown']:.2f}")
        report_lines.append(f"  Max Drawdown %:         {metrics['max_drawdown_pct']:.2f}%")
        report_lines.append(f"  Sharpe Ratio:           {metrics['sharpe_ratio']:.2f}")
        report_lines.append(f"  Max Consecutive Wins:   {metrics['max_consecutive_wins']}")
        report_lines.append(f"  Max Consecutive Losses: {metrics['max_consecutive_losses']}")
        report_lines.append("")

        # Trade duration
        report_lines.append("TRADE DURATION:")
        report_lines.append(f"  Average Duration:       {metrics['avg_duration_hours']:.2f} hours")
        report_lines.append("")

        # Performance evaluation
        report_lines.append("PERFORMANCE EVALUATION:")
        report_lines.append(self._evaluate_performance(metrics))
        report_lines.append("")

        report_lines.append("=" * 80)

        report = "\n".join(report_lines)

        # Save to file if requested
        if output_file:
            try:
                with open(output_file, 'w') as f:
                    f.write(report)
                self.logger.info(f"Report saved to {output_file}")
            except Exception as e:
                self.logger.error(f"Failed to save report: {e}")

        return report

    def _evaluate_performance(self, metrics: Dict) -> str:
        """Evaluate performance and provide feedback"""
        evaluation = []

        # Win rate evaluation
        if metrics['win_rate'] >= 60:
            evaluation.append("  ✅ Win rate is excellent (>60%)")
        elif metrics['win_rate'] >= 50:
            evaluation.append("  ✓ Win rate is good (50-60%)")
        elif metrics['win_rate'] >= 40:
            evaluation.append("  ⚠ Win rate is acceptable but could improve (40-50%)")
        else:
            evaluation.append("  ❌ Win rate is poor (<40%) - strategy needs improvement")

        # Profit factor evaluation
        if metrics['profit_factor'] >= 2.0:
            evaluation.append("  ✅ Profit factor is excellent (>2.0)")
        elif metrics['profit_factor'] >= 1.5:
            evaluation.append("  ✓ Profit factor is good (1.5-2.0)")
        elif metrics['profit_factor'] >= 1.0:
            evaluation.append("  ⚠ Profit factor is marginal (1.0-1.5)")
        else:
            evaluation.append("  ❌ Profit factor is negative (<1.0) - losing strategy")

        # ROI evaluation
        if metrics['roi'] >= 20:
            evaluation.append("  ✅ ROI is excellent (>20%)")
        elif metrics['roi'] >= 10:
            evaluation.append("  ✓ ROI is good (10-20%)")
        elif metrics['roi'] > 0:
            evaluation.append("  ⚠ ROI is positive but low (<10%)")
        else:
            evaluation.append("  ❌ ROI is negative - losing money")

        # Sharpe ratio evaluation
        if metrics['sharpe_ratio'] >= 2.0:
            evaluation.append("  ✅ Sharpe ratio is excellent (>2.0)")
        elif metrics['sharpe_ratio'] >= 1.0:
            evaluation.append("  ✓ Sharpe ratio is good (1.0-2.0)")
        else:
            evaluation.append("  ⚠ Sharpe ratio is low (<1.0) - high volatility")

        return "\n".join(evaluation)

    def get_equity_curve(self) -> pd.DataFrame:
        """Get equity curve as DataFrame"""
        return pd.DataFrame(self.equity_curve)

    def get_trade_log(self) -> pd.DataFrame:
        """Get trade log as DataFrame"""
        return pd.DataFrame(self.trades)

    def reset(self, initial_capital: float):
        """Reset performance logger with new capital"""
        self.trades = []
        self.equity_curve = []
        self.initial_capital = initial_capital
        self.current_capital = initial_capital

        self.equity_curve.append({
            'timestamp': datetime.now(),
            'equity': initial_capital,
            'trade_id': 'initial',
            'pnl': 0
        })

        self.logger.info(f"Performance logger reset with capital: ${initial_capital:,.2f}")

    def _save_trade_to_file(self, trade: Dict):
        """Save individual trade to JSON file"""
        timestamp = datetime.now().strftime('%Y%m%d')
        trade_file = self.log_dir / f"trades_{timestamp}.json"

        try:
            # Load existing trades
            if trade_file.exists():
                with open(trade_file, 'r') as f:
                    trades = json.load(f)
            else:
                trades = []

            # Convert datetime objects to strings
            trade_copy = trade.copy()
            for key, value in trade_copy.items():
                if isinstance(value, datetime):
                    trade_copy[key] = value.isoformat()

            trades.append(trade_copy)

            # Save back
            with open(trade_file, 'w') as f:
                json.dump(trades, f, indent=2)

        except Exception as e:
            self.logger.error(f"Failed to save trade to file: {e}")

    def _empty_metrics(self) -> Dict:
        """Return empty metrics structure"""
        return {
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'win_rate': 0,
            'total_pnl': 0,
            'avg_win': 0,
            'avg_loss': 0,
            'largest_win': 0,
            'largest_loss': 0,
            'profit_factor': 0,
            'avg_trade': 0,
            'expectancy': 0,
            'max_consecutive_wins': 0,
            'max_consecutive_losses': 0,
            'max_drawdown': 0,
            'max_drawdown_pct': 0,
            'roi': 0,
            'sharpe_ratio': 0,
            'avg_duration_hours': 0,
            'avg_risk_reward': 0,
            'current_capital': self.current_capital,
            'initial_capital': self.initial_capital
        }

    def export_to_csv(self, filepath: str):
        """Export trade log to CSV"""
        df = self.get_trade_log()
        if not df.empty:
            df.to_csv(filepath, index=False)
            self.logger.info(f"Trade log exported to {filepath}")

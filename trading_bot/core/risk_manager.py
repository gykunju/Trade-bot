"""
RiskManager Module - Handles risk management and position sizing
Implements professional risk management rules for capital preservation
"""

from typing import Dict, Optional, Tuple
import logging


class RiskManager:
    """
    Manages trading risk including:
    - Position sizing based on account balance
    - Stop-loss and take-profit calculation
    - Risk per trade limits
    - Maximum drawdown protection
    - Portfolio exposure management
    """

    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize RiskManager

        Args:
            config: Risk management configuration
        """
        self.logger = logging.getLogger(__name__)
        self.config = config or self._get_default_config()

        self.total_capital = self.config['initial_capital']
        self.current_capital = self.total_capital
        self.peak_capital = self.total_capital
        self.open_positions = {}

    def _get_default_config(self) -> Dict:
        """Get default risk management configuration"""
        return {
            'initial_capital': 10000,  # Starting capital
            'risk_per_trade': 0.02,  # Risk 2% per trade
            'max_position_size': 0.1,  # Max 10% of capital per position
            'max_portfolio_risk': 0.06,  # Max 6% total portfolio risk
            'max_drawdown': 0.20,  # Max 20% drawdown before stopping
            'min_risk_reward': 2.0,  # Minimum risk/reward ratio
            'use_trailing_stop': True,
            'trailing_stop_activation': 0.015,  # 1.5% profit
            'trailing_stop_distance': 0.01  # 1% trailing distance
        }

    def calculate_position_size(self, entry_price: float, stop_loss: float,
                                signal_strength: str = 'NORMAL') -> Dict:
        """
        Calculate position size based on risk parameters

        Args:
            entry_price: Planned entry price
            stop_loss: Stop-loss price
            signal_strength: Signal strength (STRONG, NORMAL, WEAK)

        Returns:
            Dictionary with position sizing information
        """
        # Calculate risk per share/unit
        risk_per_unit = abs(entry_price - stop_loss)

        if risk_per_unit == 0:
            self.logger.warning("Risk per unit is zero - cannot calculate position size")
            return self._zero_position_response("Invalid stop-loss distance")

        # Adjust risk percentage based on signal strength
        risk_multiplier = {
            'STRONG': 1.0,
            'NORMAL': 0.7,
            'WEAK': 0.5
        }.get(signal_strength, 0.7)

        # Calculate risk amount in dollars
        risk_amount = self.current_capital * self.config['risk_per_trade'] * risk_multiplier

        # Calculate number of units to trade
        position_units = risk_amount / risk_per_unit

        # Calculate position value
        position_value = position_units * entry_price

        # Apply maximum position size constraint
        max_position_value = self.current_capital * self.config['max_position_size']

        if position_value > max_position_value:
            position_value = max_position_value
            position_units = position_value / entry_price
            actual_risk = position_units * risk_per_unit
            self.logger.info(f"Position size limited by max position constraint")
        else:
            actual_risk = risk_amount

        # Check if we're exceeding portfolio risk limits
        total_risk = self._calculate_total_portfolio_risk() + actual_risk
        max_risk = self.current_capital * self.config['max_portfolio_risk']

        if total_risk > max_risk:
            self.logger.warning(f"Position would exceed max portfolio risk")
            return self._zero_position_response("Portfolio risk limit exceeded")

        # Calculate risk percentage
        risk_percent = (actual_risk / self.current_capital) * 100

        return {
            'position_units': round(position_units, 8),
            'position_value': round(position_value, 2),
            'risk_amount': round(actual_risk, 2),
            'risk_percent': round(risk_percent, 2),
            'approved': True,
            'signal_strength': signal_strength
        }

    def validate_trade(self, entry_price: float, stop_loss: float,
                      take_profit: float, signal_confidence: float) -> Tuple[bool, str]:
        """
        Validate if a trade meets risk management criteria

        Args:
            entry_price: Entry price
            stop_loss: Stop-loss price
            take_profit: Take-profit price
            signal_confidence: Signal confidence score (0-100)

        Returns:
            Tuple of (is_valid, reason)
        """
        # Check if we're in maximum drawdown
        current_drawdown = (self.peak_capital - self.current_capital) / self.peak_capital
        if current_drawdown >= self.config['max_drawdown']:
            return False, f"Maximum drawdown reached ({current_drawdown*100:.1f}%)"

        # Check minimum confidence
        if signal_confidence < 60:
            return False, f"Signal confidence too low ({signal_confidence:.1f}%)"

        # Calculate risk/reward ratio
        risk = abs(entry_price - stop_loss)
        reward = abs(take_profit - entry_price)

        if risk == 0:
            return False, "Invalid stop-loss (risk is zero)"

        risk_reward_ratio = reward / risk

        if risk_reward_ratio < self.config['min_risk_reward']:
            return False, f"Risk/reward ratio too low ({risk_reward_ratio:.2f} < {self.config['min_risk_reward']:.2f})"

        # Check if stop-loss is reasonable (not too tight, not too wide)
        stop_loss_percent = (risk / entry_price) * 100

        if stop_loss_percent < 0.5:
            return False, f"Stop-loss too tight ({stop_loss_percent:.2f}%)"

        if stop_loss_percent > 10:
            return False, f"Stop-loss too wide ({stop_loss_percent:.2f}%)"

        return True, "Trade approved"

    def calculate_stop_loss(self, entry_price: float, atr: float,
                           direction: str = 'LONG', multiplier: float = 2.0) -> float:
        """
        Calculate stop-loss based on ATR

        Args:
            entry_price: Entry price
            atr: Average True Range value
            direction: Trade direction (LONG or SHORT)
            multiplier: ATR multiplier for stop distance

        Returns:
            Stop-loss price
        """
        stop_distance = atr * multiplier

        if direction == 'LONG':
            stop_loss = entry_price - stop_distance
        else:  # SHORT
            stop_loss = entry_price + stop_distance

        return round(stop_loss, 2)

    def calculate_take_profit(self, entry_price: float, stop_loss: float,
                             direction: str = 'LONG', risk_reward: float = 2.5) -> Tuple[float, float]:
        """
        Calculate take-profit levels based on risk/reward ratio

        Args:
            entry_price: Entry price
            stop_loss: Stop-loss price
            direction: Trade direction (LONG or SHORT)
            risk_reward: Risk/reward ratio

        Returns:
            Tuple of (take_profit_1, take_profit_2)
        """
        risk = abs(entry_price - stop_loss)

        if direction == 'LONG':
            tp1 = entry_price + (risk * (risk_reward * 0.6))  # First target at 60% of full RR
            tp2 = entry_price + (risk * risk_reward)  # Second target at full RR
        else:  # SHORT
            tp1 = entry_price - (risk * (risk_reward * 0.6))
            tp2 = entry_price - (risk * risk_reward)

        return round(tp1, 2), round(tp2, 2)

    def update_trailing_stop(self, position_id: str, current_price: float,
                            direction: str = 'LONG') -> Optional[float]:
        """
        Update trailing stop-loss for an open position

        Args:
            position_id: Unique position identifier
            current_price: Current market price
            direction: Position direction

        Returns:
            New stop-loss price if updated, None otherwise
        """
        if not self.config['use_trailing_stop']:
            return None

        if position_id not in self.open_positions:
            self.logger.warning(f"Position {position_id} not found")
            return None

        position = self.open_positions[position_id]
        entry_price = position['entry_price']
        current_stop = position['stop_loss']

        # Calculate profit percentage
        if direction == 'LONG':
            profit_pct = (current_price - entry_price) / entry_price
        else:
            profit_pct = (entry_price - current_price) / entry_price

        # Only activate trailing stop after minimum profit
        if profit_pct < self.config['trailing_stop_activation']:
            return None

        # Calculate new stop based on trailing distance
        trailing_distance = current_price * self.config['trailing_stop_distance']

        if direction == 'LONG':
            new_stop = current_price - trailing_distance
            # Only update if new stop is higher than current stop
            if new_stop > current_stop:
                position['stop_loss'] = new_stop
                self.logger.info(f"Trailing stop updated for {position_id}: {new_stop:.2f}")
                return new_stop
        else:  # SHORT
            new_stop = current_price + trailing_distance
            # Only update if new stop is lower than current stop
            if new_stop < current_stop:
                position['stop_loss'] = new_stop
                self.logger.info(f"Trailing stop updated for {position_id}: {new_stop:.2f}")
                return new_stop

        return None

    def register_position(self, position_id: str, entry_price: float,
                         stop_loss: float, position_size: float, direction: str):
        """
        Register a new open position for tracking

        Args:
            position_id: Unique position identifier
            entry_price: Entry price
            stop_loss: Initial stop-loss
            position_size: Position size in units
            direction: LONG or SHORT
        """
        self.open_positions[position_id] = {
            'entry_price': entry_price,
            'stop_loss': stop_loss,
            'position_size': position_size,
            'direction': direction,
            'risk_amount': abs(entry_price - stop_loss) * position_size
        }

        self.logger.info(f"Position {position_id} registered: {position_size} units @ {entry_price}")

    def close_position(self, position_id: str, exit_price: float) -> Dict:
        """
        Close a position and update capital

        Args:
            position_id: Position to close
            exit_price: Exit price

        Returns:
            Dictionary with P&L information
        """
        if position_id not in self.open_positions:
            self.logger.warning(f"Position {position_id} not found")
            return {}

        position = self.open_positions[position_id]
        entry_price = position['entry_price']
        position_size = position['position_size']
        direction = position['direction']

        # Calculate P&L
        if direction == 'LONG':
            pnl = (exit_price - entry_price) * position_size
        else:
            pnl = (entry_price - exit_price) * position_size

        pnl_percent = (pnl / (entry_price * position_size)) * 100

        # Update capital
        self.current_capital += pnl

        # Update peak capital
        if self.current_capital > self.peak_capital:
            self.peak_capital = self.current_capital

        # Remove position
        del self.open_positions[position_id]

        self.logger.info(f"Position {position_id} closed. P&L: ${pnl:.2f} ({pnl_percent:.2f}%)")

        return {
            'position_id': position_id,
            'pnl': round(pnl, 2),
            'pnl_percent': round(pnl_percent, 2),
            'new_capital': round(self.current_capital, 2)
        }

    def get_current_drawdown(self) -> float:
        """Get current drawdown percentage"""
        return ((self.peak_capital - self.current_capital) / self.peak_capital) * 100

    def get_portfolio_stats(self) -> Dict:
        """Get current portfolio statistics"""
        return {
            'total_capital': round(self.total_capital, 2),
            'current_capital': round(self.current_capital, 2),
            'peak_capital': round(self.peak_capital, 2),
            'profit_loss': round(self.current_capital - self.total_capital, 2),
            'profit_loss_percent': round(((self.current_capital - self.total_capital) / self.total_capital) * 100, 2),
            'current_drawdown': round(self.get_current_drawdown(), 2),
            'open_positions': len(self.open_positions),
            'total_risk': round(self._calculate_total_portfolio_risk(), 2)
        }

    def _calculate_total_portfolio_risk(self) -> float:
        """Calculate total risk from all open positions"""
        return sum(pos['risk_amount'] for pos in self.open_positions.values())

    def _zero_position_response(self, reason: str) -> Dict:
        """Return a zero position response"""
        return {
            'position_units': 0,
            'position_value': 0,
            'risk_amount': 0,
            'risk_percent': 0,
            'approved': False,
            'reason': reason
        }

    def reset_capital(self, new_capital: float):
        """Reset capital to a new value"""
        self.total_capital = new_capital
        self.current_capital = new_capital
        self.peak_capital = new_capital
        self.logger.info(f"Capital reset to ${new_capital:.2f}")

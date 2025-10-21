"""
TradeExecutor Module - Handles order execution and trade management
Interfaces with exchange APIs to execute trades
"""

import ccxt
from typing import Dict, Optional, List
from datetime import datetime
import logging
import time
import uuid


class TradeExecutor:
    """
    Executes trades on the exchange:
    - Place market and limit orders
    - Manage open orders
    - Set stop-loss and take-profit orders
    - Monitor order execution
    """

    def __init__(self, exchange: ccxt.Exchange, dry_run: bool = True):
        """
        Initialize TradeExecutor

        Args:
            exchange: CCXT exchange instance
            dry_run: If True, simulate trades without executing
        """
        self.logger = logging.getLogger(__name__)
        self.exchange = exchange
        self.dry_run = dry_run

        self.open_orders = {}
        self.order_history = []

        if dry_run:
            self.logger.info("TradeExecutor initialized in DRY RUN mode - no real trades will be executed")
        else:
            self.logger.warning("TradeExecutor initialized in LIVE mode - real trades will be executed!")

    def execute_trade(self, symbol: str, signal: str, position_size: float,
                     entry_price: float, stop_loss: float, take_profit: float,
                     reason: str = "") -> Dict:
        """
        Execute a trade based on signal

        Args:
            symbol: Trading pair symbol
            signal: Trade signal (BUY, SELL, STRONG_BUY, STRONG_SELL)
            position_size: Size of position in base currency units
            entry_price: Entry price
            stop_loss: Stop-loss price
            take_profit: Take-profit price
            reason: Reason for the trade

        Returns:
            Dictionary with trade execution results
        """
        if position_size <= 0:
            return self._failed_trade_response("Invalid position size")

        # Determine order side
        if signal in ['BUY', 'STRONG_BUY']:
            side = 'buy'
        elif signal in ['SELL', 'STRONG_SELL']:
            side = 'sell'
        else:
            return self._failed_trade_response("Invalid signal type")

        # Generate unique trade ID
        trade_id = str(uuid.uuid4())[:8]

        # Execute entry order
        if self.dry_run:
            entry_order = self._simulate_order(symbol, side, position_size, entry_price)
        else:
            entry_order = self._place_market_order(symbol, side, position_size)

        if not entry_order or entry_order.get('status') == 'failed':
            return self._failed_trade_response("Failed to execute entry order")

        # Place stop-loss order
        if stop_loss:
            sl_side = 'sell' if side == 'buy' else 'buy'
            if self.dry_run:
                sl_order = self._simulate_order(symbol, sl_side, position_size, stop_loss, 'stop_loss')
            else:
                sl_order = self._place_stop_loss_order(symbol, sl_side, position_size, stop_loss)
        else:
            sl_order = None

        # Place take-profit order
        if take_profit:
            tp_side = 'sell' if side == 'buy' else 'buy'
            if self.dry_run:
                tp_order = self._simulate_order(symbol, tp_side, position_size, take_profit, 'take_profit')
            else:
                tp_order = self._place_take_profit_order(symbol, tp_side, position_size, take_profit)
        else:
            tp_order = None

        # Record the trade
        trade_record = {
            'trade_id': trade_id,
            'symbol': symbol,
            'side': side,
            'signal': signal,
            'position_size': position_size,
            'entry_price': entry_order.get('price', entry_price),
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'entry_order_id': entry_order.get('id'),
            'sl_order_id': sl_order.get('id') if sl_order else None,
            'tp_order_id': tp_order.get('id') if tp_order else None,
            'timestamp': datetime.now(),
            'status': 'open',
            'reason': reason,
            'dry_run': self.dry_run
        }

        self.open_orders[trade_id] = trade_record
        self.order_history.append(trade_record)

        self.logger.info(f"Trade executed: {trade_id} - {side.upper()} {position_size} {symbol} @ {entry_price}")

        return {
            'success': True,
            'trade_id': trade_id,
            'entry_order': entry_order,
            'sl_order': sl_order,
            'tp_order': tp_order,
            'trade_record': trade_record
        }

    def _place_market_order(self, symbol: str, side: str, amount: float) -> Optional[Dict]:
        """
        Place a market order on the exchange

        Args:
            symbol: Trading pair
            side: 'buy' or 'sell'
            amount: Order amount

        Returns:
            Order information dictionary
        """
        try:
            self.logger.info(f"Placing market {side} order: {amount} {symbol}")
            order = self.exchange.create_market_order(symbol, side, amount)

            return {
                'id': order['id'],
                'symbol': order['symbol'],
                'type': 'market',
                'side': order['side'],
                'price': order.get('average') or order.get('price', 0),
                'amount': order['amount'],
                'status': order['status'],
                'timestamp': order['timestamp']
            }

        except Exception as e:
            self.logger.error(f"Failed to place market order: {e}")
            return {'status': 'failed', 'error': str(e)}

    def _place_limit_order(self, symbol: str, side: str, amount: float, price: float) -> Optional[Dict]:
        """Place a limit order"""
        try:
            self.logger.info(f"Placing limit {side} order: {amount} {symbol} @ {price}")
            order = self.exchange.create_limit_order(symbol, side, amount, price)

            return {
                'id': order['id'],
                'symbol': order['symbol'],
                'type': 'limit',
                'side': order['side'],
                'price': order['price'],
                'amount': order['amount'],
                'status': order['status'],
                'timestamp': order['timestamp']
            }

        except Exception as e:
            self.logger.error(f"Failed to place limit order: {e}")
            return {'status': 'failed', 'error': str(e)}

    def _place_stop_loss_order(self, symbol: str, side: str, amount: float, stop_price: float) -> Optional[Dict]:
        """Place a stop-loss order"""
        try:
            self.logger.info(f"Placing stop-loss order: {amount} {symbol} @ {stop_price}")

            # Different exchanges have different stop-loss order types
            # This is a generic implementation - may need exchange-specific adjustments
            order = self.exchange.create_order(
                symbol=symbol,
                type='stop_loss_limit',
                side=side,
                amount=amount,
                price=stop_price,
                params={'stopPrice': stop_price}
            )

            return {
                'id': order['id'],
                'symbol': order['symbol'],
                'type': 'stop_loss',
                'side': order['side'],
                'price': stop_price,
                'amount': order['amount'],
                'status': order['status'],
                'timestamp': order['timestamp']
            }

        except Exception as e:
            self.logger.error(f"Failed to place stop-loss order: {e}")
            return {'status': 'failed', 'error': str(e)}

    def _place_take_profit_order(self, symbol: str, side: str, amount: float, tp_price: float) -> Optional[Dict]:
        """Place a take-profit order"""
        try:
            self.logger.info(f"Placing take-profit order: {amount} {symbol} @ {tp_price}")

            order = self.exchange.create_order(
                symbol=symbol,
                type='take_profit_limit',
                side=side,
                amount=amount,
                price=tp_price,
                params={'stopPrice': tp_price}
            )

            return {
                'id': order['id'],
                'symbol': order['symbol'],
                'type': 'take_profit',
                'side': order['side'],
                'price': tp_price,
                'amount': order['amount'],
                'status': order['status'],
                'timestamp': order['timestamp']
            }

        except Exception as e:
            self.logger.error(f"Failed to place take-profit order: {e}")
            return {'status': 'failed', 'error': str(e)}

    def _simulate_order(self, symbol: str, side: str, amount: float,
                       price: float, order_type: str = 'market') -> Dict:
        """Simulate an order for dry-run mode"""
        order_id = f"SIM_{uuid.uuid4().hex[:8]}"

        return {
            'id': order_id,
            'symbol': symbol,
            'type': order_type,
            'side': side,
            'price': price,
            'amount': amount,
            'status': 'closed',
            'timestamp': int(time.time() * 1000),
            'simulated': True
        }

    def close_position(self, trade_id: str, reason: str = "Manual close") -> Dict:
        """
        Close an open position

        Args:
            trade_id: ID of the trade to close
            reason: Reason for closing

        Returns:
            Close order information
        """
        if trade_id not in self.open_orders:
            return self._failed_trade_response(f"Trade {trade_id} not found")

        trade = self.open_orders[trade_id]
        symbol = trade['symbol']
        position_size = trade['position_size']

        # Determine close side (opposite of entry)
        close_side = 'sell' if trade['side'] == 'buy' else 'buy'

        # Execute close order
        if self.dry_run:
            # In dry run, simulate getting current price
            close_price = trade['entry_price'] * 1.01  # Simulate 1% profit
            close_order = self._simulate_order(symbol, close_side, position_size, close_price)
        else:
            close_order = self._place_market_order(symbol, close_side, position_size)

        if not close_order or close_order.get('status') == 'failed':
            return self._failed_trade_response("Failed to close position")

        # Cancel stop-loss and take-profit orders
        if not self.dry_run:
            if trade.get('sl_order_id'):
                self._cancel_order(symbol, trade['sl_order_id'])
            if trade.get('tp_order_id'):
                self._cancel_order(symbol, trade['tp_order_id'])

        # Update trade record
        trade['status'] = 'closed'
        trade['exit_price'] = close_order.get('price')
        trade['close_reason'] = reason
        trade['close_timestamp'] = datetime.now()

        # Calculate P&L
        if trade['side'] == 'buy':
            pnl = (trade['exit_price'] - trade['entry_price']) * position_size
        else:
            pnl = (trade['entry_price'] - trade['exit_price']) * position_size

        trade['pnl'] = pnl

        # Remove from open orders
        del self.open_orders[trade_id]

        self.logger.info(f"Position closed: {trade_id} - P&L: ${pnl:.2f}")

        return {
            'success': True,
            'trade_id': trade_id,
            'close_order': close_order,
            'pnl': pnl,
            'trade_record': trade
        }

    def _cancel_order(self, symbol: str, order_id: str) -> bool:
        """Cancel an order"""
        try:
            self.exchange.cancel_order(order_id, symbol)
            self.logger.info(f"Order {order_id} cancelled")
            return True
        except Exception as e:
            self.logger.error(f"Failed to cancel order {order_id}: {e}")
            return False

    def get_open_positions(self) -> List[Dict]:
        """Get all open positions"""
        return list(self.open_orders.values())

    def get_order_status(self, order_id: str, symbol: str) -> Optional[Dict]:
        """Get the status of an order"""
        if self.dry_run:
            return {'status': 'simulated', 'id': order_id}

        try:
            order = self.exchange.fetch_order(order_id, symbol)
            return {
                'id': order['id'],
                'status': order['status'],
                'filled': order.get('filled', 0),
                'remaining': order.get('remaining', 0),
                'price': order.get('average') or order.get('price', 0)
            }
        except Exception as e:
            self.logger.error(f"Failed to fetch order status: {e}")
            return None

    def update_stop_loss(self, trade_id: str, new_stop_loss: float) -> bool:
        """
        Update stop-loss for an open position

        Args:
            trade_id: Trade ID
            new_stop_loss: New stop-loss price

        Returns:
            True if successful
        """
        if trade_id not in self.open_orders:
            self.logger.error(f"Trade {trade_id} not found")
            return False

        trade = self.open_orders[trade_id]
        symbol = trade['symbol']

        # Cancel old stop-loss order
        if trade.get('sl_order_id') and not self.dry_run:
            self._cancel_order(symbol, trade['sl_order_id'])

        # Place new stop-loss order
        sl_side = 'sell' if trade['side'] == 'buy' else 'buy'
        position_size = trade['position_size']

        if self.dry_run:
            new_sl_order = self._simulate_order(symbol, sl_side, position_size, new_stop_loss, 'stop_loss')
        else:
            new_sl_order = self._place_stop_loss_order(symbol, sl_side, position_size, new_stop_loss)

        if new_sl_order and new_sl_order.get('status') != 'failed':
            trade['stop_loss'] = new_stop_loss
            trade['sl_order_id'] = new_sl_order.get('id')
            self.logger.info(f"Stop-loss updated for {trade_id}: {new_stop_loss}")
            return True

        return False

    def get_trade_history(self, limit: int = 50) -> List[Dict]:
        """Get trade history"""
        return self.order_history[-limit:]

    def _failed_trade_response(self, reason: str) -> Dict:
        """Return a failed trade response"""
        return {
            'success': False,
            'error': reason
        }

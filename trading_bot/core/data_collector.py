"""
DataCollector Module - Fetches real-time and historical market data
Supports multiple exchanges via CCXT and other data sources
"""

import ccxt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging
import time


class DataCollector:
    """
    Handles all market data retrieval operations including:
    - Real-time price data
    - Historical OHLCV data
    - Multi-timeframe data fetching
    - Data caching and validation
    """

    def __init__(self, exchange_name: str = 'binance', api_key: str = None,
                 api_secret: str = None, testnet: bool = True):
        """
        Initialize the DataCollector

        Args:
            exchange_name: Name of the exchange (binance, alpaca, etc.)
            api_key: API key for the exchange
            api_secret: API secret for the exchange
            testnet: Whether to use testnet/sandbox mode
        """
        self.logger = logging.getLogger(__name__)
        self.exchange_name = exchange_name

        # Initialize exchange
        try:
            exchange_class = getattr(ccxt, exchange_name)
            self.exchange = exchange_class({
                'apiKey': api_key,
                'secret': api_secret,
                'enableRateLimit': True,
                'options': {'defaultType': 'spot'}
            })

            if testnet:
                self.exchange.set_sandbox_mode(True)
                self.logger.info(f"Initialized {exchange_name} in TESTNET mode")
            else:
                self.logger.info(f"Initialized {exchange_name} in LIVE mode")

        except Exception as e:
            self.logger.error(f"Failed to initialize exchange: {e}")
            raise

        # Data cache
        self.cache = {}
        self.cache_duration = 60  # seconds

    def fetch_ohlcv(self, symbol: str, timeframe: str = '1h',
                    limit: int = 500, since: Optional[int] = None) -> pd.DataFrame:
        """
        Fetch OHLCV (Open, High, Low, Close, Volume) data

        Args:
            symbol: Trading pair symbol (e.g., 'BTC/USDT')
            timeframe: Candlestick timeframe ('1m', '5m', '15m', '1h', '4h', '1d')
            limit: Number of candles to fetch
            since: Timestamp to fetch from (milliseconds)

        Returns:
            DataFrame with OHLCV data
        """
        cache_key = f"{symbol}_{timeframe}_{limit}"

        # Check cache
        if cache_key in self.cache:
            cached_data, cached_time = self.cache[cache_key]
            if time.time() - cached_time < self.cache_duration:
                self.logger.debug(f"Returning cached data for {cache_key}")
                return cached_data.copy()

        try:
            self.logger.info(f"Fetching {limit} candles for {symbol} on {timeframe}")
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, since, limit)

            # Convert to DataFrame
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)

            # Cache the data
            self.cache[cache_key] = (df, time.time())

            self.logger.info(f"Successfully fetched {len(df)} candles for {symbol}")
            return df

        except Exception as e:
            self.logger.error(f"Error fetching OHLCV data: {e}")
            raise

    def fetch_multi_timeframe(self, symbol: str,
                              timeframes: List[str] = ['15m', '1h', '4h', '1d'],
                              limit: int = 500) -> Dict[str, pd.DataFrame]:
        """
        Fetch data for multiple timeframes simultaneously

        Args:
            symbol: Trading pair symbol
            timeframes: List of timeframes to fetch
            limit: Number of candles per timeframe

        Returns:
            Dictionary mapping timeframe to DataFrame
        """
        multi_tf_data = {}

        for tf in timeframes:
            try:
                df = self.fetch_ohlcv(symbol, tf, limit)
                multi_tf_data[tf] = df
                self.logger.info(f"Fetched {tf} timeframe: {len(df)} candles")
            except Exception as e:
                self.logger.error(f"Failed to fetch {tf} timeframe: {e}")
                continue

        return multi_tf_data

    def get_current_price(self, symbol: str) -> float:
        """
        Get the current market price for a symbol

        Args:
            symbol: Trading pair symbol

        Returns:
            Current price as float
        """
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            return ticker['last']
        except Exception as e:
            self.logger.error(f"Error fetching current price: {e}")
            raise

    def get_orderbook(self, symbol: str, limit: int = 20) -> Dict:
        """
        Get the current orderbook (bid/ask levels)

        Args:
            symbol: Trading pair symbol
            limit: Depth of orderbook to fetch

        Returns:
            Dictionary with bids and asks
        """
        try:
            orderbook = self.exchange.fetch_order_book(symbol, limit)
            return {
                'bids': orderbook['bids'],
                'asks': orderbook['asks'],
                'spread': orderbook['asks'][0][0] - orderbook['bids'][0][0] if orderbook['asks'] and orderbook['bids'] else 0
            }
        except Exception as e:
            self.logger.error(f"Error fetching orderbook: {e}")
            raise

    def get_market_info(self, symbol: str) -> Dict:
        """
        Get market information (min order size, tick size, fees, etc.)

        Args:
            symbol: Trading pair symbol

        Returns:
            Dictionary with market information
        """
        try:
            markets = self.exchange.load_markets()
            market = markets[symbol]

            return {
                'symbol': symbol,
                'base': market['base'],
                'quote': market['quote'],
                'min_amount': market['limits']['amount']['min'],
                'max_amount': market['limits']['amount']['max'],
                'min_cost': market['limits']['cost']['min'],
                'precision_price': market['precision']['price'],
                'precision_amount': market['precision']['amount'],
                'maker_fee': market['maker'],
                'taker_fee': market['taker']
            }
        except Exception as e:
            self.logger.error(f"Error fetching market info: {e}")
            raise

    def validate_data(self, df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validate OHLCV data for completeness and correctness

        Args:
            df: DataFrame to validate

        Returns:
            Tuple of (is_valid, list of issues)
        """
        issues = []

        # Check for required columns
        required_cols = ['open', 'high', 'low', 'close', 'volume']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            issues.append(f"Missing columns: {missing_cols}")

        # Check for null values
        null_counts = df[required_cols].isnull().sum()
        if null_counts.any():
            issues.append(f"Null values found: {null_counts[null_counts > 0].to_dict()}")

        # Check high >= low
        if (df['high'] < df['low']).any():
            issues.append("Invalid candles: high < low detected")

        # Check close within high/low range
        if ((df['close'] > df['high']) | (df['close'] < df['low'])).any():
            issues.append("Invalid candles: close outside high/low range")

        # Check for negative values
        if (df[required_cols] < 0).any().any():
            issues.append("Negative values detected in price/volume data")

        is_valid = len(issues) == 0
        return is_valid, issues

    def resample_data(self, df: pd.DataFrame, target_timeframe: str) -> pd.DataFrame:
        """
        Resample data to a different timeframe

        Args:
            df: Source DataFrame
            target_timeframe: Target timeframe for resampling

        Returns:
            Resampled DataFrame
        """
        # Map timeframe strings to pandas offset aliases
        tf_map = {
            '1m': '1min', '5m': '5min', '15m': '15min', '30m': '30min',
            '1h': '1H', '2h': '2H', '4h': '4H', '6h': '6H',
            '1d': '1D', '1w': '1W'
        }

        resample_rule = tf_map.get(target_timeframe, target_timeframe)

        resampled = df.resample(resample_rule).agg({
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }).dropna()

        return resampled

    def clear_cache(self):
        """Clear the data cache"""
        self.cache.clear()
        self.logger.info("Data cache cleared")

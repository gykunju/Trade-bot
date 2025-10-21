"""
IndicatorEngine Module - Computes technical indicators and market metrics
Provides comprehensive technical analysis toolkit
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging


class IndicatorEngine:
    """
    Calculates various technical indicators for market analysis:
    - Trend indicators (EMA, SMA, MACD)
    - Momentum indicators (RSI, Stochastic)
    - Volatility indicators (Bollinger Bands, ATR)
    - Volume indicators
    - Support/Resistance levels
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def calculate_all_indicators(self, df: pd.DataFrame,
                                 config: Optional[Dict] = None) -> pd.DataFrame:
        """
        Calculate all indicators and add them to the DataFrame

        Args:
            df: DataFrame with OHLCV data
            config: Optional configuration for indicator parameters

        Returns:
            DataFrame with all indicators added
        """
        if config is None:
            config = self._get_default_config()

        df = df.copy()

        # Trend indicators
        df = self.add_moving_averages(df, config.get('ma_periods', [10, 20, 50, 100, 200]))
        df = self.add_ema(df, config.get('ema_periods', [9, 21, 50, 100]))
        df = self.add_macd(df, **config.get('macd', {}))

        # Momentum indicators
        df = self.add_rsi(df, config.get('rsi_period', 14))
        df = self.add_stochastic(df, **config.get('stochastic', {}))

        # Volatility indicators
        df = self.add_bollinger_bands(df, **config.get('bollinger', {}))
        df = self.add_atr(df, config.get('atr_period', 14))

        # Volume indicators
        df = self.add_volume_indicators(df)

        # Price action
        df = self.add_price_action_signals(df)

        self.logger.info(f"Calculated all indicators. DataFrame shape: {df.shape}")
        return df

    def _get_default_config(self) -> Dict:
        """Get default indicator configuration"""
        return {
            'ma_periods': [20, 50, 100, 200],
            'ema_periods': [9, 21, 50, 100],
            'macd': {'fast': 12, 'slow': 26, 'signal': 9},
            'rsi_period': 14,
            'stochastic': {'k_period': 14, 'd_period': 3},
            'bollinger': {'period': 20, 'std_dev': 2},
            'atr_period': 14
        }

    def add_moving_averages(self, df: pd.DataFrame, periods: List[int]) -> pd.DataFrame:
        """Add Simple Moving Averages"""
        for period in periods:
            df[f'SMA_{period}'] = df['close'].rolling(window=period).mean()
        return df

    def add_ema(self, df: pd.DataFrame, periods: List[int]) -> pd.DataFrame:
        """Add Exponential Moving Averages"""
        for period in periods:
            df[f'EMA_{period}'] = df['close'].ewm(span=period, adjust=False).mean()
        return df

    def add_macd(self, df: pd.DataFrame, fast: int = 12,
                 slow: int = 26, signal: int = 9) -> pd.DataFrame:
        """
        Add MACD (Moving Average Convergence Divergence) indicator

        Args:
            df: DataFrame with price data
            fast: Fast EMA period
            slow: Slow EMA period
            signal: Signal line period
        """
        ema_fast = df['close'].ewm(span=fast, adjust=False).mean()
        ema_slow = df['close'].ewm(span=slow, adjust=False).mean()

        df['MACD'] = ema_fast - ema_slow
        df['MACD_signal'] = df['MACD'].ewm(span=signal, adjust=False).mean()
        df['MACD_hist'] = df['MACD'] - df['MACD_signal']

        return df

    def add_rsi(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """
        Add RSI (Relative Strength Index)

        Args:
            df: DataFrame with price data
            period: RSI calculation period
        """
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))

        return df

    def add_stochastic(self, df: pd.DataFrame, k_period: int = 14,
                       d_period: int = 3) -> pd.DataFrame:
        """
        Add Stochastic Oscillator

        Args:
            df: DataFrame with price data
            k_period: %K period
            d_period: %D period (signal line)
        """
        low_min = df['low'].rolling(window=k_period).min()
        high_max = df['high'].rolling(window=k_period).max()

        df['Stoch_K'] = 100 * (df['close'] - low_min) / (high_max - low_min)
        df['Stoch_D'] = df['Stoch_K'].rolling(window=d_period).mean()

        return df

    def add_bollinger_bands(self, df: pd.DataFrame, period: int = 20,
                           std_dev: float = 2.0) -> pd.DataFrame:
        """
        Add Bollinger Bands

        Args:
            df: DataFrame with price data
            period: Moving average period
            std_dev: Standard deviation multiplier
        """
        df['BB_middle'] = df['close'].rolling(window=period).mean()
        rolling_std = df['close'].rolling(window=period).std()

        df['BB_upper'] = df['BB_middle'] + (rolling_std * std_dev)
        df['BB_lower'] = df['BB_middle'] - (rolling_std * std_dev)
        df['BB_width'] = (df['BB_upper'] - df['BB_lower']) / df['BB_middle']
        df['BB_position'] = (df['close'] - df['BB_lower']) / (df['BB_upper'] - df['BB_lower'])

        return df

    def add_atr(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """
        Add ATR (Average True Range) - volatility indicator

        Args:
            df: DataFrame with OHLC data
            period: ATR calculation period
        """
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())

        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        df['ATR'] = true_range.rolling(window=period).mean()
        df['ATR_percent'] = (df['ATR'] / df['close']) * 100

        return df

    def add_volume_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add volume-based indicators"""
        # Volume Moving Average
        df['Volume_MA'] = df['volume'].rolling(window=20).mean()
        df['Volume_ratio'] = df['volume'] / df['Volume_MA']

        # On-Balance Volume (OBV)
        df['OBV'] = (np.sign(df['close'].diff()) * df['volume']).fillna(0).cumsum()

        # Volume-Weighted Average Price (VWAP) - daily reset
        df['VWAP'] = (df['volume'] * (df['high'] + df['low'] + df['close']) / 3).cumsum() / df['volume'].cumsum()

        return df

    def add_price_action_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add price action and pattern recognition signals"""
        # Higher highs and higher lows (uptrend)
        df['HH'] = df['high'] > df['high'].shift(1)
        df['HL'] = df['low'] > df['low'].shift(1)

        # Lower highs and lower lows (downtrend)
        df['LH'] = df['high'] < df['high'].shift(1)
        df['LL'] = df['low'] < df['low'].shift(1)

        # Bullish/Bearish candles
        df['Bullish'] = df['close'] > df['open']
        df['Bearish'] = df['close'] < df['open']

        # Candle body and wick sizes
        df['Body_size'] = np.abs(df['close'] - df['open'])
        df['Upper_wick'] = df['high'] - df[['open', 'close']].max(axis=1)
        df['Lower_wick'] = df[['open', 'close']].min(axis=1) - df['low']

        # Doji detection (small body relative to range)
        df['Doji'] = df['Body_size'] / (df['high'] - df['low']) < 0.1

        return df

    def detect_support_resistance(self, df: pd.DataFrame,
                                  window: int = 20,
                                  num_levels: int = 5) -> Dict[str, List[float]]:
        """
        Detect support and resistance levels

        Args:
            df: DataFrame with price data
            window: Window for local min/max detection
            num_levels: Number of S/R levels to identify

        Returns:
            Dictionary with support and resistance levels
        """
        # Find local maxima (resistance)
        df['local_max'] = df['high'] == df['high'].rolling(window=window, center=True).max()

        # Find local minima (support)
        df['local_min'] = df['low'] == df['low'].rolling(window=window, center=True).min()

        resistance_levels = df[df['local_max']]['high'].values
        support_levels = df[df['local_min']]['low'].values

        # Cluster nearby levels
        resistance = self._cluster_levels(resistance_levels, num_levels)
        support = self._cluster_levels(support_levels, num_levels)

        return {
            'resistance': sorted(resistance, reverse=True)[:num_levels],
            'support': sorted(support, reverse=True)[:num_levels]
        }

    def _cluster_levels(self, levels: np.ndarray, num_clusters: int) -> List[float]:
        """Cluster nearby price levels"""
        if len(levels) == 0:
            return []

        levels = sorted(levels)
        clustered = []

        # Simple clustering by proximity
        current_cluster = [levels[0]]

        for i in range(1, len(levels)):
            if (levels[i] - current_cluster[-1]) / current_cluster[-1] < 0.01:  # 1% threshold
                current_cluster.append(levels[i])
            else:
                clustered.append(np.mean(current_cluster))
                current_cluster = [levels[i]]

        if current_cluster:
            clustered.append(np.mean(current_cluster))

        return clustered

    def detect_divergence(self, df: pd.DataFrame, lookback: int = 50) -> Dict[str, bool]:
        """
        Detect RSI divergence patterns

        Args:
            df: DataFrame with price and RSI data
            lookback: Number of periods to look back

        Returns:
            Dictionary indicating bullish/bearish divergence
        """
        recent_df = df.tail(lookback).copy()

        # Price highs and lows
        price_high = recent_df['high'].max()
        price_low = recent_df['low'].min()
        price_high_idx = recent_df['high'].idxmax()
        price_low_idx = recent_df['low'].idxmin()

        # RSI highs and lows
        rsi_high = recent_df['RSI'].max()
        rsi_low = recent_df['RSI'].min()
        rsi_high_idx = recent_df['RSI'].idxmax()
        rsi_low_idx = recent_df['RSI'].idxmin()

        # Bullish divergence: price makes lower low, RSI makes higher low
        bullish_div = (price_low_idx > rsi_low_idx and
                       recent_df.loc[price_low_idx, 'low'] < recent_df.loc[rsi_low_idx, 'low'] and
                       recent_df.loc[price_low_idx, 'RSI'] > recent_df.loc[rsi_low_idx, 'RSI'])

        # Bearish divergence: price makes higher high, RSI makes lower high
        bearish_div = (price_high_idx > rsi_high_idx and
                       recent_df.loc[price_high_idx, 'high'] > recent_df.loc[rsi_high_idx, 'high'] and
                       recent_df.loc[price_high_idx, 'RSI'] < recent_df.loc[rsi_high_idx, 'RSI'])

        return {
            'bullish_divergence': bullish_div,
            'bearish_divergence': bearish_div
        }

    def calculate_trend_strength(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate trend strength metrics

        Returns:
            Dictionary with trend strength indicators
        """
        latest = df.iloc[-1]

        # ADX-like calculation (simplified)
        pos_dm = df['high'].diff()
        neg_dm = -df['low'].diff()

        pos_dm[pos_dm < 0] = 0
        neg_dm[neg_dm < 0] = 0

        tr = df['ATR'] if 'ATR' in df.columns else df['high'] - df['low']
        pos_di = 100 * (pos_dm.rolling(14).mean() / tr)
        neg_di = 100 * (neg_dm.rolling(14).mean() / tr)

        trend_strength = abs(pos_di.iloc[-1] - neg_di.iloc[-1])

        # EMA alignment score
        ema_cols = [col for col in df.columns if col.startswith('EMA_')]
        if len(ema_cols) >= 2:
            emas = [latest[col] for col in sorted(ema_cols)]
            alignment = all(emas[i] < emas[i+1] for i in range(len(emas)-1))  # Bullish
            if not alignment:
                alignment = all(emas[i] > emas[i+1] for i in range(len(emas)-1))  # Bearish

            ema_score = 100 if alignment else 50
        else:
            ema_score = 50

        return {
            'trend_strength': trend_strength,
            'ema_alignment_score': ema_score,
            'directional_movement': (pos_di.iloc[-1] - neg_di.iloc[-1])
        }

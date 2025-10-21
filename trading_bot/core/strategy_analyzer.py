"""
StrategyAnalyzer Module - Combines multiple indicators to generate trading signals
Implements various trading strategies with confluence-based decision making
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from enum import Enum
import logging


class SignalType(Enum):
    """Types of trading signals"""
    STRONG_BUY = "STRONG_BUY"
    BUY = "BUY"
    NEUTRAL = "NEUTRAL"
    SELL = "SELL"
    STRONG_SELL = "STRONG_SELL"


class StrategyAnalyzer:
    """
    Analyzes market data using multiple strategies and generates trading signals:
    - RSI divergence trading
    - EMA crossover trend following
    - Support/Resistance breakout
    - Bollinger Bands mean reversion
    - Multi-timeframe confluence
    """

    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the StrategyAnalyzer

        Args:
            config: Configuration dictionary for strategy parameters
        """
        self.logger = logging.getLogger(__name__)
        self.config = config or self._get_default_config()

    def _get_default_config(self) -> Dict:
        """Get default strategy configuration"""
        return {
            'rsi_oversold': 30,
            'rsi_overbought': 70,
            'rsi_extreme_oversold': 20,
            'rsi_extreme_overbought': 80,
            'macd_min_histogram': 0,
            'bb_extreme_threshold': 0.05,
            'trend_strength_min': 20,
            'min_confluence_score': 60,
            'volume_surge_threshold': 1.5
        }

    def analyze(self, df: pd.DataFrame,
                multi_tf_data: Optional[Dict[str, pd.DataFrame]] = None) -> Dict:
        """
        Perform comprehensive analysis and generate trading signal

        Args:
            df: DataFrame with price data and indicators (primary timeframe)
            multi_tf_data: Optional dict of DataFrames for other timeframes

        Returns:
            Dictionary with signal, confidence score, and detailed analysis
        """
        if df is None or len(df) < 50:
            return self._no_signal_response("Insufficient data")

        # Get latest data point
        latest = df.iloc[-1]
        prev = df.iloc[-2]

        # Individual strategy signals
        signals = []
        evidence = []

        # 1. RSI Strategy
        rsi_signal, rsi_score, rsi_evidence = self._analyze_rsi(df)
        signals.append(rsi_signal)
        evidence.extend(rsi_evidence)

        # 2. MACD Strategy
        macd_signal, macd_score, macd_evidence = self._analyze_macd(df)
        signals.append(macd_signal)
        evidence.extend(macd_evidence)

        # 3. EMA Crossover Strategy
        ema_signal, ema_score, ema_evidence = self._analyze_ema(df)
        signals.append(ema_signal)
        evidence.extend(ema_evidence)

        # 4. Bollinger Bands Strategy
        bb_signal, bb_score, bb_evidence = self._analyze_bollinger(df)
        signals.append(bb_signal)
        evidence.extend(bb_evidence)

        # 5. Volume Analysis
        volume_signal, volume_score, volume_evidence = self._analyze_volume(df)
        signals.append(volume_signal)
        evidence.extend(volume_evidence)

        # 6. Support/Resistance
        sr_signal, sr_score, sr_evidence = self._analyze_support_resistance(df)
        signals.append(sr_signal)
        evidence.extend(sr_evidence)

        # 7. Multi-timeframe Analysis (if available)
        mtf_signal, mtf_score, mtf_evidence = 0, 0, []
        if multi_tf_data:
            mtf_signal, mtf_score, mtf_evidence = self._analyze_multi_timeframe(multi_tf_data)
            signals.append(mtf_signal)
            evidence.extend(mtf_evidence)

        # Calculate weighted confidence score
        weights = [20, 20, 15, 15, 10, 10, 10]  # Adjust based on strategy importance
        if not multi_tf_data:
            weights = weights[:-1]  # Remove MTF weight if not available

        scores = [rsi_score, macd_score, ema_score, bb_score, volume_score, sr_score]
        if multi_tf_data:
            scores.append(mtf_score)

        # Normalize weights
        total_weight = sum(weights)
        normalized_weights = [w / total_weight for w in weights]

        # Calculate overall confidence score (0-100)
        confidence_score = sum(s * w for s, w in zip(scores, normalized_weights))

        # Determine overall signal
        avg_signal = sum(signals) / len(signals)

        if confidence_score >= self.config['min_confluence_score']:
            if avg_signal >= 0.5:
                if avg_signal >= 0.8 and confidence_score >= 75:
                    signal_type = SignalType.STRONG_BUY
                else:
                    signal_type = SignalType.BUY
            elif avg_signal <= -0.5:
                if avg_signal <= -0.8 and confidence_score >= 75:
                    signal_type = SignalType.STRONG_SELL
                else:
                    signal_type = SignalType.SELL
            else:
                signal_type = SignalType.NEUTRAL
        else:
            signal_type = SignalType.NEUTRAL

        # Calculate expected price targets
        targets = self._calculate_targets(df, signal_type)

        return {
            'signal': signal_type.value,
            'confidence': round(confidence_score, 2),
            'direction': 'BULLISH' if avg_signal > 0 else 'BEARISH' if avg_signal < 0 else 'NEUTRAL',
            'evidence': evidence,
            'current_price': float(latest['close']),
            'targets': targets,
            'individual_scores': {
                'rsi': rsi_score,
                'macd': macd_score,
                'ema': ema_score,
                'bollinger': bb_score,
                'volume': volume_score,
                'support_resistance': sr_score,
                'multi_timeframe': mtf_score
            }
        }

    def _analyze_rsi(self, df: pd.DataFrame) -> Tuple[float, float, List[str]]:
        """Analyze RSI for trading signals"""
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        evidence = []
        signal = 0
        score = 50

        if 'RSI' not in df.columns:
            return 0, 50, ["RSI data not available"]

        rsi = latest['RSI']
        rsi_prev = prev['RSI']

        # Extreme oversold - strong buy signal
        if rsi < self.config['rsi_extreme_oversold']:
            signal = 1.0
            score = 90
            evidence.append(f"RSI extremely oversold at {rsi:.2f} (< {self.config['rsi_extreme_oversold']})")

        # Oversold - buy signal
        elif rsi < self.config['rsi_oversold']:
            signal = 0.7
            score = 75
            evidence.append(f"RSI oversold at {rsi:.2f} (< {self.config['rsi_oversold']})")

        # Extreme overbought - strong sell signal
        elif rsi > self.config['rsi_extreme_overbought']:
            signal = -1.0
            score = 90
            evidence.append(f"RSI extremely overbought at {rsi:.2f} (> {self.config['rsi_extreme_overbought']})")

        # Overbought - sell signal
        elif rsi > self.config['rsi_overbought']:
            signal = -0.7
            score = 75
            evidence.append(f"RSI overbought at {rsi:.2f} (> {self.config['rsi_overbought']})")

        # RSI turning up from oversold
        if rsi < 40 and rsi > rsi_prev and rsi_prev < rsi - 2:
            signal = max(signal, 0.5)
            score = max(score, 70)
            evidence.append(f"RSI bouncing from oversold (from {rsi_prev:.2f} to {rsi:.2f})")

        # RSI turning down from overbought
        elif rsi > 60 and rsi < rsi_prev and rsi_prev > rsi + 2:
            signal = min(signal, -0.5)
            score = max(score, 70)
            evidence.append(f"RSI dropping from overbought (from {rsi_prev:.2f} to {rsi:.2f})")

        return signal, score, evidence

    def _analyze_macd(self, df: pd.DataFrame) -> Tuple[float, float, List[str]]:
        """Analyze MACD for trading signals"""
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        evidence = []
        signal = 0
        score = 50

        if 'MACD' not in df.columns:
            return 0, 50, ["MACD data not available"]

        macd = latest['MACD']
        macd_signal = latest['MACD_signal']
        macd_hist = latest['MACD_hist']

        macd_prev = prev['MACD']
        macd_signal_prev = prev['MACD_signal']
        macd_hist_prev = prev['MACD_hist']

        # Bullish crossover
        if macd > macd_signal and macd_prev <= macd_signal_prev:
            signal = 0.8
            score = 85
            evidence.append(f"MACD bullish crossover (MACD: {macd:.4f} > Signal: {macd_signal:.4f})")

        # Bearish crossover
        elif macd < macd_signal and macd_prev >= macd_signal_prev:
            signal = -0.8
            score = 85
            evidence.append(f"MACD bearish crossover (MACD: {macd:.4f} < Signal: {macd_signal:.4f})")

        # Histogram turning positive
        if macd_hist > 0 and macd_hist_prev <= 0:
            signal = max(signal, 0.6)
            score = max(score, 75)
            evidence.append(f"MACD histogram turned positive ({macd_hist:.4f})")

        # Histogram turning negative
        elif macd_hist < 0 and macd_hist_prev >= 0:
            signal = min(signal, -0.6)
            score = max(score, 75)
            evidence.append(f"MACD histogram turned negative ({macd_hist:.4f})")

        # Strong positive histogram
        elif macd_hist > 0 and macd_hist > macd_hist_prev:
            signal = 0.4
            score = 60
            evidence.append(f"MACD histogram strengthening ({macd_hist:.4f})")

        # Strong negative histogram
        elif macd_hist < 0 and macd_hist < macd_hist_prev:
            signal = -0.4
            score = 60
            evidence.append(f"MACD histogram weakening ({macd_hist:.4f})")

        return signal, score, evidence

    def _analyze_ema(self, df: pd.DataFrame) -> Tuple[float, float, List[str]]:
        """Analyze EMA crossovers for trend following"""
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        evidence = []
        signal = 0
        score = 50

        # Check for EMA columns
        ema_cols = sorted([col for col in df.columns if col.startswith('EMA_')])
        if len(ema_cols) < 2:
            return 0, 50, ["Insufficient EMA data"]

        # Use EMA 9 and EMA 21 for crossover signals
        if 'EMA_9' in df.columns and 'EMA_21' in df.columns:
            ema_fast = latest['EMA_9']
            ema_slow = latest['EMA_21']
            ema_fast_prev = prev['EMA_9']
            ema_slow_prev = prev['EMA_21']

            # Golden cross (bullish)
            if ema_fast > ema_slow and ema_fast_prev <= ema_slow_prev:
                signal = 0.9
                score = 85
                evidence.append(f"Golden cross: EMA9 ({ema_fast:.2f}) crossed above EMA21 ({ema_slow:.2f})")

            # Death cross (bearish)
            elif ema_fast < ema_slow and ema_fast_prev >= ema_slow_prev:
                signal = -0.9
                score = 85
                evidence.append(f"Death cross: EMA9 ({ema_fast:.2f}) crossed below EMA21 ({ema_slow:.2f})")

            # Trending with EMAs
            elif ema_fast > ema_slow:
                signal = 0.5
                score = 65
                evidence.append(f"Bullish trend: EMA9 above EMA21")

            elif ema_fast < ema_slow:
                signal = -0.5
                score = 65
                evidence.append(f"Bearish trend: EMA9 below EMA21")

        # Check EMA alignment for trend strength
        ema_values = [latest[col] for col in ema_cols]
        bullish_alignment = all(ema_values[i] < ema_values[i+1] for i in range(len(ema_values)-1))
        bearish_alignment = all(ema_values[i] > ema_values[i+1] for i in range(len(ema_values)-1))

        if bullish_alignment:
            signal = max(signal, 0.6)
            score = max(score, 75)
            evidence.append("Strong bullish trend: All EMAs in perfect alignment")

        elif bearish_alignment:
            signal = min(signal, -0.6)
            score = max(score, 75)
            evidence.append("Strong bearish trend: All EMAs in perfect alignment")

        return signal, score, evidence

    def _analyze_bollinger(self, df: pd.DataFrame) -> Tuple[float, float, List[str]]:
        """Analyze Bollinger Bands for mean reversion signals"""
        latest = df.iloc[-1]
        evidence = []
        signal = 0
        score = 50

        if 'BB_upper' not in df.columns:
            return 0, 50, ["Bollinger Bands data not available"]

        bb_position = latest['BB_position']
        price = latest['close']
        bb_upper = latest['BB_upper']
        bb_lower = latest['BB_lower']
        bb_middle = latest['BB_middle']

        # Extreme lower band touch - mean reversion buy
        if bb_position < self.config['bb_extreme_threshold']:
            signal = 0.8
            score = 80
            evidence.append(f"Price at extreme lower Bollinger Band (position: {bb_position:.2f})")

        # Lower band touch - buy signal
        elif bb_position < 0.2:
            signal = 0.6
            score = 70
            evidence.append(f"Price near lower Bollinger Band (position: {bb_position:.2f})")

        # Extreme upper band touch - mean reversion sell
        elif bb_position > (1 - self.config['bb_extreme_threshold']):
            signal = -0.8
            score = 80
            evidence.append(f"Price at extreme upper Bollinger Band (position: {bb_position:.2f})")

        # Upper band touch - sell signal
        elif bb_position > 0.8:
            signal = -0.6
            score = 70
            evidence.append(f"Price near upper Bollinger Band (position: {bb_position:.2f})")

        # Bollinger Band squeeze (low volatility -> potential breakout)
        if 'BB_width' in df.columns:
            bb_width = latest['BB_width']
            avg_bb_width = df['BB_width'].tail(50).mean()

            if bb_width < avg_bb_width * 0.7:
                score = max(score, 60)
                evidence.append(f"Bollinger Band squeeze detected (width: {bb_width:.4f})")

        return signal, score, evidence

    def _analyze_volume(self, df: pd.DataFrame) -> Tuple[float, float, List[str]]:
        """Analyze volume for confirmation signals"""
        latest = df.iloc[-1]
        evidence = []
        signal = 0
        score = 50

        if 'Volume_ratio' not in df.columns:
            return 0, 50, ["Volume data not available"]

        volume_ratio = latest['Volume_ratio']
        is_bullish = latest['close'] > latest['open']

        # High volume surge
        if volume_ratio > self.config['volume_surge_threshold']:
            if is_bullish:
                signal = 0.5
                score = 70
                evidence.append(f"High bullish volume surge ({volume_ratio:.2f}x average)")
            else:
                signal = -0.5
                score = 70
                evidence.append(f"High bearish volume surge ({volume_ratio:.2f}x average)")

        # Volume confirmation
        elif volume_ratio > 1.2:
            if is_bullish:
                signal = 0.3
                score = 60
                evidence.append(f"Above-average bullish volume ({volume_ratio:.2f}x)")
            else:
                signal = -0.3
                score = 60
                evidence.append(f"Above-average bearish volume ({volume_ratio:.2f}x)")

        return signal, score, evidence

    def _analyze_support_resistance(self, df: pd.DataFrame) -> Tuple[float, float, List[str]]:
        """Analyze support and resistance levels"""
        latest = df.iloc[-1]
        evidence = []
        signal = 0
        score = 50

        current_price = latest['close']

        # Check if price is near support/resistance levels
        # Using pivot points as S/R proxy
        high = df['high'].tail(20).max()
        low = df['low'].tail(20).min()
        pivot = (high + low + latest['close']) / 3

        resistance = 2 * pivot - low
        support = 2 * pivot - high

        # Distance from support/resistance (as percentage)
        dist_to_support = abs(current_price - support) / current_price
        dist_to_resistance = abs(current_price - resistance) / current_price

        # Near support - potential buy
        if dist_to_support < 0.01:  # Within 1%
            signal = 0.6
            score = 70
            evidence.append(f"Price near support level at {support:.2f}")

        # Near resistance - potential sell
        elif dist_to_resistance < 0.01:  # Within 1%
            signal = -0.6
            score = 70
            evidence.append(f"Price near resistance level at {resistance:.2f}")

        return signal, score, evidence

    def _analyze_multi_timeframe(self, multi_tf_data: Dict[str, pd.DataFrame]) -> Tuple[float, float, List[str]]:
        """Analyze multiple timeframes for confluence"""
        evidence = []
        signals = []

        for tf, df in multi_tf_data.items():
            if len(df) < 20:
                continue

            latest = df.iloc[-1]

            # Check trend direction on this timeframe
            if 'EMA_21' in df.columns and 'EMA_50' in df.columns:
                if latest['EMA_21'] > latest['EMA_50']:
                    signals.append(1)
                    evidence.append(f"{tf} timeframe: Bullish (EMA21 > EMA50)")
                else:
                    signals.append(-1)
                    evidence.append(f"{tf} timeframe: Bearish (EMA21 < EMA50)")

        if not signals:
            return 0, 50, ["Multi-timeframe data insufficient"]

        # Calculate alignment
        avg_signal = sum(signals) / len(signals)
        alignment = abs(avg_signal)  # 0 = no alignment, 1 = perfect alignment

        score = 50 + (alignment * 40)  # 50-90 range

        return avg_signal, score, evidence

    def _calculate_targets(self, df: pd.DataFrame, signal_type: SignalType) -> Dict:
        """Calculate entry, stop-loss, and take-profit targets"""
        latest = df.iloc[-1]
        current_price = latest['close']
        atr = latest.get('ATR', current_price * 0.02)  # Default to 2% if ATR not available

        targets = {
            'entry': current_price,
            'stop_loss': None,
            'take_profit_1': None,
            'take_profit_2': None,
            'risk_reward_ratio': None
        }

        if signal_type in [SignalType.BUY, SignalType.STRONG_BUY]:
            # Long position targets
            targets['stop_loss'] = current_price - (atr * 2)
            targets['take_profit_1'] = current_price + (atr * 3)  # 1.5:1 R/R
            targets['take_profit_2'] = current_price + (atr * 5)  # 2.5:1 R/R
            targets['risk_reward_ratio'] = 2.5

        elif signal_type in [SignalType.SELL, SignalType.STRONG_SELL]:
            # Short position targets
            targets['stop_loss'] = current_price + (atr * 2)
            targets['take_profit_1'] = current_price - (atr * 3)  # 1.5:1 R/R
            targets['take_profit_2'] = current_price - (atr * 5)  # 2.5:1 R/R
            targets['risk_reward_ratio'] = 2.5

        return targets

    def _no_signal_response(self, reason: str) -> Dict:
        """Return a neutral signal response"""
        return {
            'signal': SignalType.NEUTRAL.value,
            'confidence': 0,
            'direction': 'NEUTRAL',
            'evidence': [reason],
            'current_price': None,
            'targets': {},
            'individual_scores': {}
        }

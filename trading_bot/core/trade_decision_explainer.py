"""
TradeDecisionExplainer Module - Generates human-readable explanations for trading decisions
Provides clear, detailed reasoning for each trade recommendation
"""

from typing import Dict, List
from datetime import datetime
import logging


class TradeDecisionExplainer:
    """
    Generates comprehensive explanations for trading decisions including:
    - Signal justification
    - Market condition analysis
    - Entry/exit recommendations
    - Risk assessment
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def explain_decision(self, analysis: Dict, symbol: str) -> str:
        """
        Generate a comprehensive explanation of the trading decision

        Args:
            analysis: Analysis results from StrategyAnalyzer
            symbol: Trading pair symbol

        Returns:
            Formatted explanation string
        """
        explanation_parts = []

        # Header
        explanation_parts.append("=" * 80)
        explanation_parts.append(f"TRADING DECISION ANALYSIS - {symbol}")
        explanation_parts.append(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        explanation_parts.append("=" * 80)
        explanation_parts.append("")

        # Overall Signal
        signal = analysis.get('signal', 'NEUTRAL')
        confidence = analysis.get('confidence', 0)
        direction = analysis.get('direction', 'NEUTRAL')

        explanation_parts.append("SIGNAL SUMMARY:")
        explanation_parts.append(f"  Signal: {signal}")
        explanation_parts.append(f"  Confidence Score: {confidence:.2f}/100")
        explanation_parts.append(f"  Market Direction: {direction}")
        explanation_parts.append("")

        # Confidence interpretation
        conf_interpretation = self._interpret_confidence(confidence)
        explanation_parts.append(f"  Interpretation: {conf_interpretation}")
        explanation_parts.append("")

        # Current Market Price
        current_price = analysis.get('current_price')
        if current_price:
            explanation_parts.append(f"Current Price: ${current_price:.2f}")
            explanation_parts.append("")

        # Trading Recommendation
        recommendation = self._generate_recommendation(signal, confidence)
        explanation_parts.append("RECOMMENDATION:")
        explanation_parts.append(f"  {recommendation}")
        explanation_parts.append("")

        # Evidence and Reasoning
        evidence = analysis.get('evidence', [])
        if evidence:
            explanation_parts.append("TECHNICAL EVIDENCE:")
            explanation_parts.append(self._format_evidence(evidence))
            explanation_parts.append("")

        # Individual Indicator Scores
        scores = analysis.get('individual_scores', {})
        if scores:
            explanation_parts.append("INDICATOR BREAKDOWN:")
            explanation_parts.append(self._format_scores(scores))
            explanation_parts.append("")

        # Entry and Exit Targets
        targets = analysis.get('targets', {})
        if targets and targets.get('entry'):
            explanation_parts.append("SUGGESTED TRADE PARAMETERS:")
            explanation_parts.append(self._format_targets(targets, signal))
            explanation_parts.append("")

        # Risk Assessment
        explanation_parts.append("RISK ASSESSMENT:")
        explanation_parts.append(self._generate_risk_assessment(analysis))
        explanation_parts.append("")

        # Market Conditions Summary
        explanation_parts.append("MARKET CONDITIONS SUMMARY:")
        explanation_parts.append(self._summarize_market_conditions(evidence, direction))
        explanation_parts.append("")

        explanation_parts.append("=" * 80)

        return "\n".join(explanation_parts)

    def explain_decision_short(self, analysis: Dict, symbol: str) -> str:
        """
        Generate a concise one-line explanation

        Args:
            analysis: Analysis results from StrategyAnalyzer
            symbol: Trading pair symbol

        Returns:
            Short explanation string
        """
        signal = analysis.get('signal', 'NEUTRAL')
        confidence = analysis.get('confidence', 0)
        price = analysis.get('current_price', 0)

        evidence = analysis.get('evidence', [])
        top_evidence = evidence[:2] if len(evidence) >= 2 else evidence

        evidence_str = " | ".join(top_evidence) if top_evidence else "No strong signals"

        return f"{symbol}: {signal} (Confidence: {confidence:.1f}%) @ ${price:.2f} - {evidence_str}"

    def _interpret_confidence(self, confidence: float) -> str:
        """Interpret confidence score"""
        if confidence >= 85:
            return "VERY HIGH - Strong confluence of multiple indicators"
        elif confidence >= 70:
            return "HIGH - Good agreement across indicators"
        elif confidence >= 60:
            return "MODERATE - Some agreement across indicators"
        elif confidence >= 50:
            return "LOW - Weak or conflicting signals"
        else:
            return "VERY LOW - Insufficient or contradictory signals"

    def _generate_recommendation(self, signal: str, confidence: float) -> str:
        """Generate actionable recommendation"""
        if confidence < 60:
            return "⚠️  NO TRADE - Insufficient confidence. Wait for clearer signals."

        if signal == "STRONG_BUY":
            return "✅ STRONG BUY - Enter long position with full planned allocation"
        elif signal == "BUY":
            return "✅ BUY - Consider entering long position with reduced size"
        elif signal == "STRONG_SELL":
            return "❌ STRONG SELL - Enter short position with full planned allocation"
        elif signal == "SELL":
            return "❌ SELL - Consider entering short position with reduced size"
        else:
            return "⏸️  HOLD - Remain in cash or maintain current positions"

    def _format_evidence(self, evidence: List[str]) -> str:
        """Format evidence list into readable string"""
        formatted = []

        # Group evidence by category
        rsi_evidence = [e for e in evidence if 'RSI' in e]
        macd_evidence = [e for e in evidence if 'MACD' in e]
        ema_evidence = [e for e in evidence if 'EMA' in e or 'cross' in e.lower()]
        bb_evidence = [e for e in evidence if 'Bollinger' in e]
        volume_evidence = [e for e in evidence if 'volume' in e.lower()]
        other_evidence = [e for e in evidence if e not in rsi_evidence + macd_evidence +
                         ema_evidence + bb_evidence + volume_evidence]

        categories = [
            ("Momentum (RSI)", rsi_evidence),
            ("Trend (MACD)", macd_evidence),
            ("Moving Averages", ema_evidence),
            ("Volatility (Bollinger Bands)", bb_evidence),
            ("Volume Analysis", volume_evidence),
            ("Other Signals", other_evidence)
        ]

        for category, items in categories:
            if items:
                formatted.append(f"  {category}:")
                for item in items:
                    formatted.append(f"    • {item}")

        return "\n".join(formatted) if formatted else "  No specific evidence available"

    def _format_scores(self, scores: Dict) -> str:
        """Format individual indicator scores"""
        formatted = []

        score_names = {
            'rsi': 'RSI Strategy',
            'macd': 'MACD Strategy',
            'ema': 'EMA Crossover',
            'bollinger': 'Bollinger Bands',
            'volume': 'Volume Analysis',
            'support_resistance': 'Support/Resistance',
            'multi_timeframe': 'Multi-Timeframe'
        }

        for key, name in score_names.items():
            if key in scores and scores[key] > 0:
                score = scores[key]
                bar = self._create_score_bar(score)
                formatted.append(f"  {name:.<30} {score:>5.1f}/100  {bar}")

        return "\n".join(formatted) if formatted else "  No scores available"

    def _create_score_bar(self, score: float, width: int = 20) -> str:
        """Create a visual bar representation of score"""
        filled = int((score / 100) * width)
        bar = "█" * filled + "░" * (width - filled)

        # Color coding (using simple characters)
        if score >= 80:
            return f"[{bar}] 🟢"
        elif score >= 60:
            return f"[{bar}] 🟡"
        else:
            return f"[{bar}] 🔴"

    def _format_targets(self, targets: Dict, signal: str) -> str:
        """Format entry and exit targets"""
        formatted = []

        entry = targets.get('entry')
        stop_loss = targets.get('stop_loss')
        tp1 = targets.get('take_profit_1')
        tp2 = targets.get('take_profit_2')
        rr_ratio = targets.get('risk_reward_ratio')

        if entry:
            formatted.append(f"  Entry Price:         ${entry:.2f}")

        if stop_loss:
            sl_distance = abs(entry - stop_loss)
            sl_percent = (sl_distance / entry) * 100
            formatted.append(f"  Stop Loss:           ${stop_loss:.2f} (-{sl_percent:.2f}%)")

        if tp1:
            tp1_distance = abs(tp1 - entry)
            tp1_percent = (tp1_distance / entry) * 100
            formatted.append(f"  Take Profit 1:       ${tp1:.2f} (+{tp1_percent:.2f}%)")

        if tp2:
            tp2_distance = abs(tp2 - entry)
            tp2_percent = (tp2_distance / entry) * 100
            formatted.append(f"  Take Profit 2:       ${tp2:.2f} (+{tp2_percent:.2f}%)")

        if rr_ratio:
            formatted.append(f"  Risk/Reward Ratio:   1:{rr_ratio:.1f}")

        return "\n".join(formatted) if formatted else "  No targets calculated"

    def _generate_risk_assessment(self, analysis: Dict) -> str:
        """Generate risk assessment text"""
        confidence = analysis.get('confidence', 0)
        signal = analysis.get('signal', 'NEUTRAL')

        risk_level = "UNKNOWN"
        risk_description = ""

        if signal == 'NEUTRAL' or confidence < 60:
            risk_level = "HIGH"
            risk_description = "Low confidence or no clear signal - high risk of false signal"
        elif confidence >= 80:
            risk_level = "LOW"
            risk_description = "High confidence with strong confluence - favorable risk profile"
        elif confidence >= 70:
            risk_level = "MODERATE"
            risk_description = "Good confidence but consider reducing position size"
        else:
            risk_level = "MODERATE-HIGH"
            risk_description = "Borderline confidence - proceed with caution"

        return f"  Risk Level: {risk_level}\n  Assessment: {risk_description}"

    def _summarize_market_conditions(self, evidence: List[str], direction: str) -> str:
        """Summarize overall market conditions"""
        summary = []

        # Determine market state from evidence
        oversold = any('oversold' in e.lower() for e in evidence)
        overbought = any('overbought' in e.lower() for e in evidence)
        trending = any('trend' in e.lower() or 'cross' in e.lower() for e in evidence)
        ranging = any('bollinger' in e.lower() for e in evidence)

        if direction == 'BULLISH':
            if oversold:
                summary.append("  • Market is recovering from oversold conditions")
            if trending:
                summary.append("  • Bullish trend confirmed by multiple indicators")
            summary.append("  • Momentum favors upward price movement")

        elif direction == 'BEARISH':
            if overbought:
                summary.append("  • Market is correcting from overbought conditions")
            if trending:
                summary.append("  • Bearish trend confirmed by multiple indicators")
            summary.append("  • Momentum favors downward price movement")

        else:
            summary.append("  • Market is currently neutral or consolidating")
            summary.append("  • No clear directional bias detected")
            summary.append("  • Wait for stronger signals before entering trades")

        if ranging:
            summary.append("  • Price is trading within established range")

        return "\n".join(summary) if summary else "  • Unable to determine clear market conditions"

    def log_decision(self, analysis: Dict, symbol: str, log_file: str = None):
        """
        Log the decision to a file

        Args:
            analysis: Analysis results
            symbol: Trading pair
            log_file: Optional path to log file
        """
        explanation = self.explain_decision(analysis, symbol)

        if log_file:
            try:
                with open(log_file, 'a') as f:
                    f.write(explanation + "\n\n")
                self.logger.info(f"Decision logged to {log_file}")
            except Exception as e:
                self.logger.error(f"Failed to write to log file: {e}")
        else:
            print(explanation)

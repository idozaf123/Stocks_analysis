"""
Trading Signal Generator
Generates buy/sell/hold signals with entry, stop-loss, and take-profit levels
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from app.technical.indicator_calculator import IndicatorCalculator
from app.technical.pattern_detector import PatternDetector
from app.technical.support_resistance import SupportResistanceDetector
from app.models.schemas import TradingSignal, TradingSignalResponse
from app.config import settings

logger = logging.getLogger(__name__)


class SignalGenerator:
    """Generate trading signals based on technical analysis"""

    def __init__(
        self,
        indicator_calculator: IndicatorCalculator,
        pattern_detector: PatternDetector,
        support_resistance_detector: SupportResistanceDetector
    ):
        self.indicator_calculator = indicator_calculator
        self.pattern_detector = pattern_detector
        self.support_resistance_detector = support_resistance_detector
        self.min_confidence = settings.MIN_CONFIDENCE_SCORE

    async def generate_signal(
        self,
        symbol: str,
        price_data: List[Dict],
        timeframe: str = "1D",
        current_price: Optional[float] = None
    ) -> TradingSignalResponse:
        """
        Generate comprehensive trading signal

        Args:
            symbol: Stock symbol
            price_data: Historical price data
            timeframe: Chart timeframe
            current_price: Current price (optional)

        Returns:
            Trading signal response
        """
        try:
            # Prepare data
            df = self._prepare_dataframe(price_data)

            if current_price is None:
                current_price = float(df['close'].iloc[-1])

            # Calculate indicators
            indicators = await self.indicator_calculator.calculate_all_indicators(
                price_data,
                timeframe
            )

            # Detect patterns
            patterns = await self.pattern_detector.detect_patterns(price_data)

            # Find support/resistance
            levels = await self.support_resistance_detector.find_levels(price_data)

            # Analyze signal
            signal_analysis = self._analyze_signal(
                df,
                indicators,
                patterns,
                levels,
                current_price
            )

            # Calculate entry/exit levels
            entry_exit = self._calculate_entry_exit_levels(
                df,
                indicators,
                levels,
                signal_analysis['signal_type'],
                current_price
            )

            # Build trading signal
            signal = TradingSignal(
                type=signal_analysis['signal_type'],
                confidence=signal_analysis['confidence'],
                entry_price=entry_exit['entry'],
                stop_loss=entry_exit['stop_loss'],
                take_profit_1=entry_exit['tp1'],
                take_profit_2=entry_exit['tp2'],
                take_profit_3=entry_exit['tp3'],
                risk_reward_ratio=entry_exit['risk_reward'],
                reasoning=signal_analysis['reasoning'],
                technical_factors=signal_analysis['factors'],
                timestamp=datetime.utcnow()
            )

            # Create chart annotations
            annotations = self._create_chart_annotations(
                entry_exit,
                levels,
                indicators
            )

            return TradingSignalResponse(
                symbol=symbol,
                signal=signal,
                chart_annotations=annotations
            )

        except Exception as e:
            logger.error(f"Error generating signal: {str(e)}")
            raise

    def _prepare_dataframe(self, price_data: List[Dict]) -> pd.DataFrame:
        """Convert price data to DataFrame"""
        df = pd.DataFrame(price_data)

        if 'time' in df.columns and df['time'].dtype == 'object':
            df['time'] = pd.to_datetime(df['time'])

        df = df.sort_values('time')
        df.set_index('time', inplace=True)

        return df

    def _analyze_signal(
        self,
        df: pd.DataFrame,
        indicators: Dict[str, Any],
        patterns: List,
        levels: Dict[str, List],
        current_price: float
    ) -> Dict[str, Any]:
        """
        Analyze all factors to determine signal

        Returns:
            Dictionary with signal type, confidence, reasoning, and factors
        """
        bullish_score = 0
        bearish_score = 0
        factors = []

        # Analyze moving averages
        ma = indicators.get('moving_averages', {})
        if ma.get('sma_20') and current_price > ma['sma_20']:
            bullish_score += 10
            factors.append(f"Price above 20-day SMA (${ma['sma_20']:.2f})")
        elif ma.get('sma_20') and current_price < ma['sma_20']:
            bearish_score += 10
            factors.append(f"Price below 20-day SMA (${ma['sma_20']:.2f})")

        if ma.get('sma_50') and current_price > ma['sma_50']:
            bullish_score += 15
            factors.append(f"Price above 50-day SMA (${ma['sma_50']:.2f})")
        elif ma.get('sma_50') and current_price < ma['sma_50']:
            bearish_score += 15
            factors.append(f"Price below 50-day SMA (${ma['sma_50']:.2f})")

        # Golden Cross / Death Cross
        if ma.get('sma_50') and ma.get('sma_200'):
            if ma['sma_50'] > ma['sma_200']:
                bullish_score += 10
                factors.append("Golden Cross (50-day > 200-day SMA)")
            elif ma['sma_50'] < ma['sma_200']:
                bearish_score += 10
                factors.append("Death Cross (50-day < 200-day SMA)")

        # RSI Analysis
        rsi = indicators.get('rsi', {})
        if rsi.get('signal') == 'oversold':
            bullish_score += 15
            factors.append(f"RSI oversold at {rsi.get('value', 0):.1f}")
        elif rsi.get('signal') == 'overbought':
            bearish_score += 15
            factors.append(f"RSI overbought at {rsi.get('value', 0):.1f}")

        # Check for RSI divergence
        if self._check_bullish_divergence(df, rsi):
            bullish_score += 20
            factors.append("Bullish divergence detected on RSI")

        # MACD Analysis
        macd = indicators.get('macd', {})
        if macd.get('crossover') == 'bullish':
            bullish_score += 20
            factors.append("MACD bullish crossover")
        elif macd.get('crossover') == 'bearish':
            bearish_score += 20
            factors.append("MACD bearish crossover")

        if macd.get('histogram', 0) > 0:
            bullish_score += 5
        else:
            bearish_score += 5

        # Bollinger Bands
        bb = indicators.get('bollinger_bands', {})
        if bb.get('position') == 'below_lower':
            bullish_score += 10
            factors.append("Price below lower Bollinger Band (potential bounce)")
        elif bb.get('position') == 'above_upper':
            bearish_score += 10
            factors.append("Price above upper Bollinger Band (potential pullback)")

        # Pattern Analysis
        bullish_patterns = [p for p in patterns if p.type == 'bullish']
        bearish_patterns = [p for p in patterns if p.type == 'bearish']

        for pattern in bullish_patterns:
            bullish_score += int(pattern.confidence * 15)
            factors.append(f"Bullish pattern: {pattern.name}")

        for pattern in bearish_patterns:
            bearish_score += int(pattern.confidence * 15)
            factors.append(f"Bearish pattern: {pattern.name}")

        # Support/Resistance Analysis
        support_levels = levels.get('support', [])
        resistance_levels = levels.get('resistance', [])

        # Check if price is near strong support
        for level in support_levels:
            if level.strength > 0.7:
                price_diff = abs(current_price - level.level) / current_price
                if price_diff < 0.02:  # Within 2%
                    bullish_score += 15
                    factors.append(f"Near strong support at ${level.level:.2f}")
                    break

        # Check if price is near strong resistance
        for level in resistance_levels:
            if level.strength > 0.7:
                price_diff = abs(current_price - level.level) / current_price
                if price_diff < 0.02:  # Within 2%
                    bearish_score += 15
                    factors.append(f"Near strong resistance at ${level.level:.2f}")
                    break

        # Volume Analysis
        obv = indicators.get('obv', {})
        if obv.get('trend') == 'bullish':
            bullish_score += 8
            factors.append("Volume trend is bullish (OBV)")
        elif obv.get('trend') == 'bearish':
            bearish_score += 8
            factors.append("Volume trend is bearish (OBV)")

        # Trend Strength (ADX)
        adx = indicators.get('adx', {})
        trend_strength = adx.get('trend_strength')
        if trend_strength in ['strong', 'very_strong']:
            # Strong trend adds weight to the direction
            if bullish_score > bearish_score:
                bullish_score += 10
                factors.append(f"Strong trend strength (ADX: {adx.get('value', 0):.1f})")
            else:
                bearish_score += 10
                factors.append(f"Strong trend strength (ADX: {adx.get('value', 0):.1f})")

        # Determine signal type
        total_score = bullish_score + bearish_score
        if total_score == 0:
            signal_type = 'hold'
            confidence = 50
        elif bullish_score > bearish_score:
            signal_type = 'buy'
            confidence = min(int((bullish_score / total_score) * 100), 95)
        elif bearish_score > bullish_score:
            signal_type = 'sell'
            confidence = min(int((bearish_score / total_score) * 100), 95)
        else:
            signal_type = 'hold'
            confidence = 50

        # Build reasoning
        if signal_type == 'buy':
            reasoning = f"BUY signal detected with {confidence}% confidence. "
            reasoning += f"Technical analysis shows {len([f for f in factors if any(word in f.lower() for word in ['above', 'bullish', 'oversold', 'support'])])} bullish indicators. "
            reasoning += "Key factors: " + "; ".join(factors[:3])
        elif signal_type == 'sell':
            reasoning = f"SELL signal detected with {confidence}% confidence. "
            reasoning += f"Technical analysis shows {len([f for f in factors if any(word in f.lower() for word in ['below', 'bearish', 'overbought', 'resistance'])])} bearish indicators. "
            reasoning += "Key factors: " + "; ".join(factors[:3])
        else:
            reasoning = "HOLD recommended. Mixed signals or insufficient conviction for entry."

        return {
            'signal_type': signal_type,
            'confidence': confidence,
            'reasoning': reasoning,
            'factors': factors,
            'bullish_score': bullish_score,
            'bearish_score': bearish_score
        }

    def _calculate_entry_exit_levels(
        self,
        df: pd.DataFrame,
        indicators: Dict[str, Any],
        levels: Dict[str, List],
        signal_type: str,
        current_price: float
    ) -> Dict[str, float]:
        """Calculate entry, stop-loss, and take-profit levels"""
        atr = indicators.get('atr', {}).get('value', current_price * 0.02)

        if signal_type == 'buy':
            # Entry at current price
            entry = current_price

            # Stop-loss calculation
            support_levels = levels.get('support', [])
            if support_levels:
                # Use nearest support as stop-loss
                nearest_support = min(support_levels, key=lambda x: abs(x.level - current_price))
                stop_loss = nearest_support.level * 0.98  # Slightly below support
            else:
                # Use ATR-based stop-loss (1.5 * ATR below entry)
                stop_loss = entry - (1.5 * atr)

            # Risk amount
            risk = entry - stop_loss

            # Take-profit levels using risk-reward ratios
            tp1 = entry + (risk * 1.5)  # 1.5:1 RR
            tp2 = entry + (risk * 2.5)  # 2.5:1 RR
            tp3 = entry + (risk * 4.0)  # 4:1 RR

            # Check against resistance levels
            resistance_levels = levels.get('resistance', [])
            if resistance_levels:
                # Adjust TPs to just below resistance if they're close
                for i, tp in enumerate([tp1, tp2, tp3]):
                    for res in resistance_levels:
                        if res.level > tp and (res.level - tp) / tp < 0.05:
                            # TP is close to resistance, adjust down
                            if i == 0:
                                tp1 = res.level * 0.98
                            elif i == 1:
                                tp2 = res.level * 0.98
                            else:
                                tp3 = res.level * 0.98

            risk_reward = (tp1 - entry) / risk if risk > 0 else 0

        elif signal_type == 'sell':
            entry = current_price

            # Stop-loss above resistance
            resistance_levels = levels.get('resistance', [])
            if resistance_levels:
                nearest_resistance = min(resistance_levels, key=lambda x: abs(x.level - current_price))
                stop_loss = nearest_resistance.level * 1.02
            else:
                stop_loss = entry + (1.5 * atr)

            risk = stop_loss - entry

            tp1 = entry - (risk * 1.5)
            tp2 = entry - (risk * 2.5)
            tp3 = entry - (risk * 4.0)

            risk_reward = (entry - tp1) / risk if risk > 0 else 0

        else:  # hold
            entry = current_price
            stop_loss = current_price * 0.95
            tp1 = current_price * 1.05
            tp2 = current_price * 1.10
            tp3 = current_price * 1.15
            risk_reward = 1.0

        return {
            'entry': round(entry, 2),
            'stop_loss': round(stop_loss, 2),
            'tp1': round(tp1, 2),
            'tp2': round(tp2, 2),
            'tp3': round(tp3, 2),
            'risk_reward': round(risk_reward, 2)
        }

    def _check_bullish_divergence(self, df: pd.DataFrame, rsi: Dict) -> bool:
        """Check for bullish divergence (price making lower lows, RSI making higher lows)"""
        try:
            if len(df) < 20:
                return False

            # Simple check: price is declining but RSI is improving
            price_change = (df['close'].iloc[-1] - df['close'].iloc[-10]) / df['close'].iloc[-10]
            rsi_value = rsi.get('value', 50)

            if price_change < -0.05 and rsi_value > 35:  # Price down > 5% but RSI not too low
                return True

            return False

        except Exception:
            return False

    def _create_chart_annotations(
        self,
        entry_exit: Dict[str, float],
        levels: Dict[str, List],
        indicators: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create annotations for chart display"""
        annotations = {
            'entry': entry_exit['entry'],
            'stop_loss': entry_exit['stop_loss'],
            'take_profit_levels': [
                entry_exit['tp1'],
                entry_exit['tp2'],
                entry_exit['tp3']
            ],
            'support_levels': [level.level for level in levels.get('support', [])[:3]],
            'resistance_levels': [level.level for level in levels.get('resistance', [])[:3]],
            'moving_averages': {
                'sma_20': indicators.get('moving_averages', {}).get('sma_20'),
                'sma_50': indicators.get('moving_averages', {}).get('sma_50'),
                'sma_200': indicators.get('moving_averages', {}).get('sma_200')
            }
        }

        return annotations

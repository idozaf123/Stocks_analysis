"""
Chart Pattern Detector
Detects candlestick patterns and chart formations
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any
from datetime import datetime
import logging

try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False

from app.models.schemas import Pattern

logger = logging.getLogger(__name__)


class PatternDetector:
    """Detect chart patterns and candlestick formations"""

    def __init__(self):
        self.patterns = []

    async def detect_patterns(self, price_data: List[Dict]) -> List[Pattern]:
        """
        Detect all patterns in price data

        Args:
            price_data: List of price bars

        Returns:
            List of detected patterns
        """
        try:
            df = self._prepare_dataframe(price_data)
            patterns = []

            # Candlestick patterns (using TA-Lib if available)
            if TALIB_AVAILABLE:
                patterns.extend(await self._detect_candlestick_patterns_talib(df))
            else:
                patterns.extend(await self._detect_candlestick_patterns_manual(df))

            # Chart patterns
            patterns.extend(await self._detect_chart_patterns(df))

            return patterns

        except Exception as e:
            logger.error(f"Error detecting patterns: {str(e)}")
            return []

    def _prepare_dataframe(self, price_data: List[Dict]) -> pd.DataFrame:
        """Convert price data to pandas DataFrame"""
        df = pd.DataFrame(price_data)

        if 'time' in df.columns and df['time'].dtype == 'object':
            df['time'] = pd.to_datetime(df['time'])

        df = df.sort_values('time')
        df.set_index('time', inplace=True)

        return df

    async def _detect_candlestick_patterns_talib(self, df: pd.DataFrame) -> List[Pattern]:
        """Detect candlestick patterns using TA-Lib"""
        patterns = []

        # Define patterns to check
        pattern_functions = {
            'CDLDOJI': ('Doji', 'neutral', 'Indecision in the market'),
            'CDLHAMMER': ('Hammer', 'bullish', 'Potential bullish reversal'),
            'CDLINVERTEDHAMMER': ('Inverted Hammer', 'bullish', 'Potential bullish reversal'),
            'CDLSHOOTINGSTAR': ('Shooting Star', 'bearish', 'Potential bearish reversal'),
            'CDLENGULFING': ('Engulfing Pattern', 'both', 'Strong reversal signal'),
            'CDLMORNINGSTAR': ('Morning Star', 'bullish', 'Strong bullish reversal'),
            'CDLEVENINGSTAR': ('Evening Star', 'bearish', 'Strong bearish reversal'),
            'CDLHARAMI': ('Harami', 'both', 'Trend reversal signal'),
            'CDLPIERCING': ('Piercing Pattern', 'bullish', 'Bullish reversal signal'),
            'CDLDARKCLOUDCOVER': ('Dark Cloud Cover', 'bearish', 'Bearish reversal signal'),
            'CDL3WHITESOLDIERS': ('Three White Soldiers', 'bullish', 'Strong bullish continuation'),
            'CDL3BLACKCROWS': ('Three Black Crows', 'bearish', 'Strong bearish continuation'),
        }

        for func_name, (name, pattern_type, description) in pattern_functions.items():
            try:
                func = getattr(talib, func_name)
                result = func(df['open'], df['high'], df['low'], df['close'])

                # Check last 5 bars for pattern
                for i in range(max(0, len(result) - 5), len(result)):
                    if result.iloc[i] != 0:
                        signal_value = result.iloc[i]

                        # Determine if bullish or bearish
                        if pattern_type == 'both':
                            actual_type = 'bullish' if signal_value > 0 else 'bearish'
                        else:
                            actual_type = pattern_type

                        patterns.append(Pattern(
                            name=name,
                            type=actual_type,
                            confidence=0.7,
                            description=description,
                            detected_at=df.index[i]
                        ))

            except Exception as e:
                logger.debug(f"Error detecting {func_name}: {str(e)}")

        return patterns

    async def _detect_candlestick_patterns_manual(self, df: pd.DataFrame) -> List[Pattern]:
        """Manually detect basic candlestick patterns"""
        patterns = []

        # Calculate body and shadow sizes
        df['body'] = abs(df['close'] - df['open'])
        df['upper_shadow'] = df['high'] - df[['open', 'close']].max(axis=1)
        df['lower_shadow'] = df[['open', 'close']].min(axis=1) - df['low']
        df['range'] = df['high'] - df['low']

        # Detect Doji (small body)
        for i in range(len(df) - 5, len(df)):
            if i < 0:
                continue

            body_size = df['body'].iloc[i] / df['range'].iloc[i]

            if body_size < 0.1:  # Small body
                patterns.append(Pattern(
                    name='Doji',
                    type='neutral',
                    confidence=0.6,
                    description='Indecision in the market',
                    detected_at=df.index[i]
                ))

            # Hammer (bullish)
            elif (df['lower_shadow'].iloc[i] > df['body'].iloc[i] * 2 and
                  df['upper_shadow'].iloc[i] < df['body'].iloc[i] * 0.1):
                patterns.append(Pattern(
                    name='Hammer',
                    type='bullish',
                    confidence=0.65,
                    description='Potential bullish reversal',
                    detected_at=df.index[i]
                ))

            # Shooting Star (bearish)
            elif (df['upper_shadow'].iloc[i] > df['body'].iloc[i] * 2 and
                  df['lower_shadow'].iloc[i] < df['body'].iloc[i] * 0.1):
                patterns.append(Pattern(
                    name='Shooting Star',
                    type='bearish',
                    confidence=0.65,
                    description='Potential bearish reversal',
                    detected_at=df.index[i]
                ))

        return patterns

    async def _detect_chart_patterns(self, df: pd.DataFrame) -> List[Pattern]:
        """Detect chart patterns like head and shoulders, triangles, etc."""
        patterns = []

        try:
            # Double bottom/top detection
            patterns.extend(self._detect_double_patterns(df))

            # Support/Resistance breakout
            patterns.extend(self._detect_breakouts(df))

        except Exception as e:
            logger.error(f"Error detecting chart patterns: {str(e)}")

        return patterns

    def _detect_double_patterns(self, df: pd.DataFrame) -> List[Pattern]:
        """Detect double top and double bottom patterns"""
        patterns = []

        if len(df) < 20:
            return patterns

        # Use rolling window to find local peaks and troughs
        window = 5
        df['local_max'] = df['high'].rolling(window=window, center=True).max() == df['high']
        df['local_min'] = df['low'].rolling(window=window, center=True).min() == df['low']

        # Find peaks
        peaks = df[df['local_max']].tail(4)
        if len(peaks) >= 2:
            last_two_peaks = peaks.tail(2)
            if abs(last_two_peaks['high'].iloc[0] - last_two_peaks['high'].iloc[1]) / last_two_peaks['high'].iloc[0] < 0.02:
                patterns.append(Pattern(
                    name='Double Top',
                    type='bearish',
                    confidence=0.75,
                    description='Bearish reversal pattern forming',
                    detected_at=last_two_peaks.index[-1]
                ))

        # Find troughs
        troughs = df[df['local_min']].tail(4)
        if len(troughs) >= 2:
            last_two_troughs = troughs.tail(2)
            if abs(last_two_troughs['low'].iloc[0] - last_two_troughs['low'].iloc[1]) / last_two_troughs['low'].iloc[0] < 0.02:
                patterns.append(Pattern(
                    name='Double Bottom',
                    type='bullish',
                    confidence=0.75,
                    description='Bullish reversal pattern forming',
                    detected_at=last_two_troughs.index[-1]
                ))

        return patterns

    def _detect_breakouts(self, df: pd.DataFrame) -> List[Pattern]:
        """Detect support/resistance breakouts"""
        patterns = []

        if len(df) < 20:
            return patterns

        # Calculate recent high and low
        lookback = 20
        recent_high = df['high'].iloc[-lookback:].max()
        recent_low = df['low'].iloc[-lookback:].min()

        current_price = df['close'].iloc[-1]
        prev_price = df['close'].iloc[-2]

        # Resistance breakout
        if prev_price < recent_high * 0.99 and current_price > recent_high:
            patterns.append(Pattern(
                name='Resistance Breakout',
                type='bullish',
                confidence=0.7,
                description='Price breaking above resistance',
                detected_at=df.index[-1]
            ))

        # Support breakdown
        if prev_price > recent_low * 1.01 and current_price < recent_low:
            patterns.append(Pattern(
                name='Support Breakdown',
                type='bearish',
                confidence=0.7,
                description='Price breaking below support',
                detected_at=df.index[-1]
            ))

        return patterns

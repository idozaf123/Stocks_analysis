"""
Technical Indicator Calculator
Calculates various technical indicators using TA-Lib and pandas-ta
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, List
import logging

try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False
    logging.warning("TA-Lib not available, using pandas-ta only")

import pandas_ta as ta
from app.config import settings

logger = logging.getLogger(__name__)


class IndicatorCalculator:
    """Calculate technical indicators from price data"""

    def __init__(self):
        self.rsi_period = settings.RSI_PERIOD
        self.macd_fast = settings.MACD_FAST
        self.macd_slow = settings.MACD_SLOW
        self.macd_signal = settings.MACD_SIGNAL
        self.bb_period = settings.BB_PERIOD
        self.bb_std = settings.BB_STD
        self.atr_period = settings.ATR_PERIOD

    def _prepare_dataframe(self, price_data: List[Dict]) -> pd.DataFrame:
        """Convert price data to pandas DataFrame"""
        df = pd.DataFrame(price_data)

        # Ensure required columns
        required_cols = ['time', 'open', 'high', 'low', 'close', 'volume']
        for col in required_cols:
            if col not in df.columns:
                raise ValueError(f"Missing required column: {col}")

        # Convert time to datetime if string
        if df['time'].dtype == 'object':
            df['time'] = pd.to_datetime(df['time'])

        df = df.sort_values('time')
        df.set_index('time', inplace=True)

        return df

    async def calculate_all_indicators(
        self,
        price_data: List[Dict],
        timeframe: str = "1D"
    ) -> Dict[str, Any]:
        """
        Calculate all technical indicators

        Args:
            price_data: List of price bars
            timeframe: Chart timeframe

        Returns:
            Dictionary of all indicators
        """
        try:
            df = self._prepare_dataframe(price_data)

            indicators = {}

            # Moving Averages
            indicators['moving_averages'] = self._calculate_moving_averages(df)

            # Momentum Indicators
            indicators['rsi'] = self._calculate_rsi(df)
            indicators['macd'] = self._calculate_macd(df)
            indicators['stochastic'] = self._calculate_stochastic(df)

            # Volatility Indicators
            indicators['bollinger_bands'] = self._calculate_bollinger_bands(df)
            indicators['atr'] = self._calculate_atr(df)

            # Volume Indicators
            indicators['obv'] = self._calculate_obv(df)

            # Trend Indicators
            indicators['adx'] = self._calculate_adx(df)
            indicators['parabolic_sar'] = self._calculate_parabolic_sar(df)

            # Generate signals from indicators
            indicators['signals'] = self._generate_indicator_signals(indicators, df)

            return indicators

        except Exception as e:
            logger.error(f"Error calculating indicators: {str(e)}")
            raise

    def _calculate_moving_averages(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate Simple and Exponential Moving Averages"""
        result = {
            'sma_20': None,
            'sma_50': None,
            'sma_200': None,
            'ema_9': None,
            'ema_12': None,
            'ema_26': None
        }

        try:
            if TALIB_AVAILABLE:
                result['sma_20'] = float(talib.SMA(df['close'], timeperiod=20).iloc[-1])
                result['sma_50'] = float(talib.SMA(df['close'], timeperiod=50).iloc[-1]) if len(df) >= 50 else None
                result['sma_200'] = float(talib.SMA(df['close'], timeperiod=200).iloc[-1]) if len(df) >= 200 else None
                result['ema_9'] = float(talib.EMA(df['close'], timeperiod=9).iloc[-1])
                result['ema_12'] = float(talib.EMA(df['close'], timeperiod=12).iloc[-1])
                result['ema_26'] = float(talib.EMA(df['close'], timeperiod=26).iloc[-1])
            else:
                result['sma_20'] = float(df['close'].rolling(window=20).mean().iloc[-1])
                result['sma_50'] = float(df['close'].rolling(window=50).mean().iloc[-1]) if len(df) >= 50 else None
                result['sma_200'] = float(df['close'].rolling(window=200).mean().iloc[-1]) if len(df) >= 200 else None
                result['ema_9'] = float(df['close'].ewm(span=9, adjust=False).mean().iloc[-1])
                result['ema_12'] = float(df['close'].ewm(span=12, adjust=False).mean().iloc[-1])
                result['ema_26'] = float(df['close'].ewm(span=26, adjust=False).mean().iloc[-1])

            result['current_price'] = float(df['close'].iloc[-1])

            # Determine trend
            if result['sma_20'] and result['sma_50']:
                if result['sma_20'] > result['sma_50']:
                    result['trend'] = 'bullish'
                else:
                    result['trend'] = 'bearish'

        except Exception as e:
            logger.error(f"Error calculating moving averages: {str(e)}")

        return result

    def _calculate_rsi(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate Relative Strength Index"""
        result = {'value': None, 'signal': None}

        try:
            if TALIB_AVAILABLE:
                rsi = talib.RSI(df['close'], timeperiod=self.rsi_period)
            else:
                delta = df['close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=self.rsi_period).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=self.rsi_period).mean()
                rs = gain / loss
                rsi = 100 - (100 / (1 + rs))

            result['value'] = float(rsi.iloc[-1])

            # Determine signal
            if result['value'] > settings.RSI_OVERBOUGHT:
                result['signal'] = 'overbought'
            elif result['value'] < settings.RSI_OVERSOLD:
                result['signal'] = 'oversold'
            else:
                result['signal'] = 'neutral'

        except Exception as e:
            logger.error(f"Error calculating RSI: {str(e)}")

        return result

    def _calculate_macd(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        result = {
            'macd': None,
            'signal': None,
            'histogram': None,
            'crossover': None
        }

        try:
            if TALIB_AVAILABLE:
                macd, signal, hist = talib.MACD(
                    df['close'],
                    fastperiod=self.macd_fast,
                    slowperiod=self.macd_slow,
                    signalperiod=self.macd_signal
                )
            else:
                exp1 = df['close'].ewm(span=self.macd_fast, adjust=False).mean()
                exp2 = df['close'].ewm(span=self.macd_slow, adjust=False).mean()
                macd = exp1 - exp2
                signal = macd.ewm(span=self.macd_signal, adjust=False).mean()
                hist = macd - signal

            result['macd'] = float(macd.iloc[-1])
            result['signal'] = float(signal.iloc[-1])
            result['histogram'] = float(hist.iloc[-1])

            # Detect crossover
            if len(hist) >= 2:
                if hist.iloc[-2] < 0 and hist.iloc[-1] > 0:
                    result['crossover'] = 'bullish'
                elif hist.iloc[-2] > 0 and hist.iloc[-1] < 0:
                    result['crossover'] = 'bearish'
                else:
                    result['crossover'] = 'none'

        except Exception as e:
            logger.error(f"Error calculating MACD: {str(e)}")

        return result

    def _calculate_stochastic(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate Stochastic Oscillator"""
        result = {'k': None, 'd': None, 'signal': None}

        try:
            if TALIB_AVAILABLE:
                k, d = talib.STOCH(
                    df['high'],
                    df['low'],
                    df['close'],
                    fastk_period=14,
                    slowk_period=3,
                    slowd_period=3
                )
            else:
                # Calculate manually
                low_14 = df['low'].rolling(window=14).min()
                high_14 = df['high'].rolling(window=14).max()
                k = 100 * ((df['close'] - low_14) / (high_14 - low_14))
                d = k.rolling(window=3).mean()

            result['k'] = float(k.iloc[-1])
            result['d'] = float(d.iloc[-1])

            if result['k'] > 80:
                result['signal'] = 'overbought'
            elif result['k'] < 20:
                result['signal'] = 'oversold'
            else:
                result['signal'] = 'neutral'

        except Exception as e:
            logger.error(f"Error calculating Stochastic: {str(e)}")

        return result

    def _calculate_bollinger_bands(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate Bollinger Bands"""
        result = {
            'upper': None,
            'middle': None,
            'lower': None,
            'bandwidth': None,
            'position': None
        }

        try:
            if TALIB_AVAILABLE:
                upper, middle, lower = talib.BBANDS(
                    df['close'],
                    timeperiod=self.bb_period,
                    nbdevup=self.bb_std,
                    nbdevdn=self.bb_std
                )
            else:
                middle = df['close'].rolling(window=self.bb_period).mean()
                std = df['close'].rolling(window=self.bb_period).std()
                upper = middle + (std * self.bb_std)
                lower = middle - (std * self.bb_std)

            result['upper'] = float(upper.iloc[-1])
            result['middle'] = float(middle.iloc[-1])
            result['lower'] = float(lower.iloc[-1])
            result['bandwidth'] = float((upper.iloc[-1] - lower.iloc[-1]) / middle.iloc[-1] * 100)

            current_price = df['close'].iloc[-1]
            if current_price > result['upper']:
                result['position'] = 'above_upper'
            elif current_price < result['lower']:
                result['position'] = 'below_lower'
            else:
                result['position'] = 'within_bands'

        except Exception as e:
            logger.error(f"Error calculating Bollinger Bands: {str(e)}")

        return result

    def _calculate_atr(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate Average True Range"""
        result = {'value': None, 'percentage': None}

        try:
            if TALIB_AVAILABLE:
                atr = talib.ATR(df['high'], df['low'], df['close'], timeperiod=self.atr_period)
            else:
                high_low = df['high'] - df['low']
                high_close = np.abs(df['high'] - df['close'].shift())
                low_close = np.abs(df['low'] - df['close'].shift())
                ranges = pd.concat([high_low, high_close, low_close], axis=1)
                true_range = np.max(ranges, axis=1)
                atr = true_range.rolling(self.atr_period).mean()

            result['value'] = float(atr.iloc[-1])
            result['percentage'] = float((atr.iloc[-1] / df['close'].iloc[-1]) * 100)

        except Exception as e:
            logger.error(f"Error calculating ATR: {str(e)}")

        return result

    def _calculate_obv(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate On-Balance Volume"""
        result = {'value': None, 'trend': None}

        try:
            if TALIB_AVAILABLE:
                obv = talib.OBV(df['close'], df['volume'])
            else:
                obv = (np.sign(df['close'].diff()) * df['volume']).fillna(0).cumsum()

            result['value'] = float(obv.iloc[-1])

            # Determine trend
            if len(obv) >= 10:
                obv_sma = obv.rolling(window=10).mean()
                if obv.iloc[-1] > obv_sma.iloc[-1]:
                    result['trend'] = 'bullish'
                else:
                    result['trend'] = 'bearish'

        except Exception as e:
            logger.error(f"Error calculating OBV: {str(e)}")

        return result

    def _calculate_adx(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate Average Directional Index"""
        result = {'value': None, 'trend_strength': None}

        try:
            if TALIB_AVAILABLE:
                adx = talib.ADX(df['high'], df['low'], df['close'], timeperiod=14)
            else:
                # Simplified ADX calculation
                df_ta = df.copy()
                df_ta.ta.adx(length=14, append=True)
                adx = df_ta[f'ADX_14']

            result['value'] = float(adx.iloc[-1])

            if result['value'] > 50:
                result['trend_strength'] = 'very_strong'
            elif result['value'] > 25:
                result['trend_strength'] = 'strong'
            else:
                result['trend_strength'] = 'weak'

        except Exception as e:
            logger.error(f"Error calculating ADX: {str(e)}")

        return result

    def _calculate_parabolic_sar(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate Parabolic SAR"""
        result = {'value': None, 'signal': None}

        try:
            if TALIB_AVAILABLE:
                sar = talib.SAR(df['high'], df['low'], acceleration=0.02, maximum=0.2)
            else:
                # Use pandas-ta
                df_ta = df.copy()
                df_ta.ta.psar(append=True)
                sar = df_ta['PSARl_0.02_0.2'].fillna(df_ta['PSARs_0.02_0.2'])

            result['value'] = float(sar.iloc[-1])

            current_price = df['close'].iloc[-1]
            if current_price > result['value']:
                result['signal'] = 'bullish'
            else:
                result['signal'] = 'bearish'

        except Exception as e:
            logger.error(f"Error calculating Parabolic SAR: {str(e)}")

        return result

    def _generate_indicator_signals(
        self,
        indicators: Dict[str, Any],
        df: pd.DataFrame
    ) -> Dict[str, str]:
        """Generate trading signals from indicators"""
        signals = {
            'overall': 'neutral',
            'strength': 0,
            'bullish_count': 0,
            'bearish_count': 0,
            'factors': []
        }

        current_price = df['close'].iloc[-1]

        # Moving averages
        ma = indicators.get('moving_averages', {})
        if ma.get('sma_20') and current_price > ma['sma_20']:
            signals['bullish_count'] += 1
            signals['factors'].append('Price above SMA(20)')

        if ma.get('sma_50') and current_price > ma['sma_50']:
            signals['bullish_count'] += 1
            signals['factors'].append('Price above SMA(50)')

        # RSI
        rsi = indicators.get('rsi', {})
        if rsi.get('signal') == 'oversold':
            signals['bullish_count'] += 1
            signals['factors'].append('RSI oversold')
        elif rsi.get('signal') == 'overbought':
            signals['bearish_count'] += 1
            signals['factors'].append('RSI overbought')

        # MACD
        macd = indicators.get('macd', {})
        if macd.get('crossover') == 'bullish':
            signals['bullish_count'] += 2
            signals['factors'].append('MACD bullish crossover')
        elif macd.get('crossover') == 'bearish':
            signals['bearish_count'] += 2
            signals['factors'].append('MACD bearish crossover')

        # Determine overall signal
        total = signals['bullish_count'] + signals['bearish_count']
        if total > 0:
            signals['strength'] = int((abs(signals['bullish_count'] - signals['bearish_count']) / total) * 100)

        if signals['bullish_count'] > signals['bearish_count']:
            signals['overall'] = 'bullish'
        elif signals['bearish_count'] > signals['bullish_count']:
            signals['overall'] = 'bearish'

        return signals

"""
Support and Resistance Level Detector
Automatically identifies key price levels
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Any
from datetime import datetime
import logging
from scipy.signal import argrelextrema

from app.models.schemas import SupportResistanceLevel

logger = logging.getLogger(__name__)


class SupportResistanceDetector:
    """Detect support and resistance levels"""

    def __init__(self, lookback_period: int = 50):
        self.lookback_period = lookback_period

    async def find_levels(
        self,
        price_data: List[Dict],
        num_levels: int = 5
    ) -> Dict[str, List[SupportResistanceLevel]]:
        """
        Find support and resistance levels

        Args:
            price_data: List of price bars
            num_levels: Number of levels to identify

        Returns:
            Dictionary with support and resistance levels
        """
        try:
            df = self._prepare_dataframe(price_data)

            support_levels = await self._find_support_levels(df, num_levels)
            resistance_levels = await self._find_resistance_levels(df, num_levels)

            return {
                'support': support_levels,
                'resistance': resistance_levels
            }

        except Exception as e:
            logger.error(f"Error finding support/resistance levels: {str(e)}")
            return {'support': [], 'resistance': []}

    def _prepare_dataframe(self, price_data: List[Dict]) -> pd.DataFrame:
        """Convert price data to pandas DataFrame"""
        df = pd.DataFrame(price_data)

        if 'time' in df.columns and df['time'].dtype == 'object':
            df['time'] = pd.to_datetime(df['time'])

        df = df.sort_values('time')
        df.set_index('time', inplace=True)

        return df

    async def _find_support_levels(
        self,
        df: pd.DataFrame,
        num_levels: int
    ) -> List[SupportResistanceLevel]:
        """Find support levels (price bounces from below)"""
        levels = []

        # Find local minima
        window = 5
        df['local_min'] = df['low'].rolling(window=window, center=True).min() == df['low']

        local_mins = df[df['local_min']]['low']

        if len(local_mins) == 0:
            return levels

        # Cluster similar price levels
        clustered_levels = self._cluster_levels(local_mins.values)

        # Sort by number of touches and recency
        for level_price, touches, last_touch_idx in clustered_levels[:num_levels]:
            strength = min(touches / 5.0, 1.0)  # Normalize to 0-1

            levels.append(SupportResistanceLevel(
                level=float(level_price),
                type='support',
                strength=strength,
                touches=touches,
                last_touch=df.index[last_touch_idx]
            ))

        return levels

    async def _find_resistance_levels(
        self,
        df: pd.DataFrame,
        num_levels: int
    ) -> List[SupportResistanceLevel]:
        """Find resistance levels (price bounces from above)"""
        levels = []

        # Find local maxima
        window = 5
        df['local_max'] = df['high'].rolling(window=window, center=True).max() == df['high']

        local_maxs = df[df['local_max']]['high']

        if len(local_maxs) == 0:
            return levels

        # Cluster similar price levels
        clustered_levels = self._cluster_levels(local_maxs.values)

        # Sort by number of touches and recency
        for level_price, touches, last_touch_idx in clustered_levels[:num_levels]:
            strength = min(touches / 5.0, 1.0)  # Normalize to 0-1

            levels.append(SupportResistanceLevel(
                level=float(level_price),
                type='resistance',
                strength=strength,
                touches=touches,
                last_touch=df.index[last_touch_idx]
            ))

        return levels

    def _cluster_levels(
        self,
        prices: np.ndarray,
        threshold_percent: float = 0.02
    ) -> List[tuple]:
        """
        Cluster similar price levels together

        Args:
            prices: Array of price levels
            threshold_percent: Percentage threshold for clustering

        Returns:
            List of (level_price, touch_count, last_touch_index) tuples
        """
        if len(prices) == 0:
            return []

        clusters = []
        sorted_prices = sorted(enumerate(prices), key=lambda x: x[1])

        current_cluster = [sorted_prices[0]]

        for i in range(1, len(sorted_prices)):
            idx, price = sorted_prices[i]
            cluster_avg = np.mean([p for _, p in current_cluster])

            if abs(price - cluster_avg) / cluster_avg <= threshold_percent:
                current_cluster.append((idx, price))
            else:
                # Save current cluster
                cluster_price = np.mean([p for _, p in current_cluster])
                cluster_touches = len(current_cluster)
                last_touch_idx = max([idx for idx, _ in current_cluster])

                clusters.append((cluster_price, cluster_touches, last_touch_idx))

                # Start new cluster
                current_cluster = [(idx, price)]

        # Add last cluster
        if current_cluster:
            cluster_price = np.mean([p for _, p in current_cluster])
            cluster_touches = len(current_cluster)
            last_touch_idx = max([idx for idx, _ in current_cluster])
            clusters.append((cluster_price, cluster_touches, last_touch_idx))

        # Sort by touch count and recency
        clusters.sort(key=lambda x: (x[1], x[2]), reverse=True)

        return clusters

    async def find_pivot_points(self, price_data: List[Dict]) -> Dict[str, float]:
        """
        Calculate pivot points (used in intraday trading)

        Args:
            price_data: List of price bars

        Returns:
            Dictionary with pivot levels
        """
        try:
            df = self._prepare_dataframe(price_data)

            # Use previous day's data
            prev_high = df['high'].iloc[-2]
            prev_low = df['low'].iloc[-2]
            prev_close = df['close'].iloc[-2]

            # Standard pivot point formula
            pivot = (prev_high + prev_low + prev_close) / 3

            # Support and resistance levels
            r1 = (2 * pivot) - prev_low
            r2 = pivot + (prev_high - prev_low)
            r3 = prev_high + 2 * (pivot - prev_low)

            s1 = (2 * pivot) - prev_high
            s2 = pivot - (prev_high - prev_low)
            s3 = prev_low - 2 * (prev_high - pivot)

            return {
                'pivot': float(pivot),
                'r1': float(r1),
                'r2': float(r2),
                'r3': float(r3),
                's1': float(s1),
                's2': float(s2),
                's3': float(s3)
            }

        except Exception as e:
            logger.error(f"Error calculating pivot points: {str(e)}")
            return {}

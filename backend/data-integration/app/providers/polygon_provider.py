"""
Polygon.io data provider
"""
import httpx
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import logging
from .base_provider import BaseDataProvider

logger = logging.getLogger(__name__)


class PolygonProvider(BaseDataProvider):
    """Polygon.io data provider for real-time and historical data"""

    BASE_URL = "https://api.polygon.io"

    def __init__(self, api_key: str):
        super().__init__(name="Polygon.io", api_key=api_key)

    async def _make_request(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Make API request to Polygon.io"""
        if params is None:
            params = {}

        params["apiKey"] = self.api_key

        url = f"{self.BASE_URL}{endpoint}"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            if data.get("status") == "ERROR":
                raise ValueError(f"API Error: {data.get('error', 'Unknown error')}")

            return data

    async def get_price_data(
        self,
        symbol: str,
        timeframe: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Fetch historical price data from Polygon.io"""
        try:
            self._increment_request_counter()

            # Map timeframes to Polygon multiplier and timespan
            timeframe_map = {
                "1m": ("1", "minute"),
                "5m": ("5", "minute"),
                "15m": ("15", "minute"),
                "1h": ("1", "hour"),
                "4h": ("4", "hour"),
                "1D": ("1", "day"),
                "1W": ("1", "week"),
                "1M": ("1", "month")
            }

            multiplier, timespan = timeframe_map.get(timeframe, ("1", "day"))

            # Set default dates
            if not end_date:
                end_date = datetime.utcnow()
            if not start_date:
                start_date = end_date - timedelta(days=100)

            # Format dates for Polygon API
            from_date = start_date.strftime("%Y-%m-%d")
            to_date = end_date.strftime("%Y-%m-%d")

            endpoint = f"/v2/aggs/ticker/{symbol}/range/{multiplier}/{timespan}/{from_date}/{to_date}"

            params = {
                "adjusted": "true",
                "sort": "desc",
                "limit": limit
            }

            data = await self._make_request(endpoint, params)

            results = data.get("results", [])
            if not results:
                return []

            price_data = []
            for bar in results:
                price_data.append({
                    "time": datetime.fromtimestamp(bar["t"] / 1000),  # Convert from milliseconds
                    "open": float(bar["o"]),
                    "high": float(bar["h"]),
                    "low": float(bar["l"]),
                    "close": float(bar["c"]),
                    "volume": int(bar["v"]),
                    "timeframe": timeframe
                })

            return price_data

        except Exception as e:
            self._handle_error(e)
            raise

    async def get_latest_price(self, symbol: str) -> Dict[str, Any]:
        """Fetch latest price from Polygon.io"""
        try:
            self._increment_request_counter()

            # Get previous close
            endpoint = f"/v2/aggs/ticker/{symbol}/prev"
            data = await self._make_request(endpoint)

            results = data.get("results", [])
            if not results:
                raise ValueError(f"No data available for {symbol}")

            prev_bar = results[0]
            previous_close = float(prev_bar["c"])

            # Get latest trade
            endpoint = f"/v2/last/trade/{symbol}"
            trade_data = await self._make_request(endpoint)

            last_trade = trade_data.get("results", {})
            current_price = float(last_trade.get("p", previous_close))

            change = current_price - previous_close
            change_percent = (change / previous_close * 100) if previous_close else 0

            return {
                "symbol": symbol,
                "price": current_price,
                "change": change,
                "change_percent": change_percent,
                "volume": int(prev_bar["v"]),
                "timestamp": datetime.fromtimestamp(last_trade.get("t", 0) / 1000000),  # Nanoseconds
                "previous_close": previous_close,
                "open": float(prev_bar["o"]),
                "high": float(prev_bar["h"]),
                "low": float(prev_bar["l"])
            }

        except Exception as e:
            self._handle_error(e)
            raise

    async def get_asset_info(self, symbol: str) -> Dict[str, Any]:
        """Fetch asset information from Polygon.io"""
        try:
            self._increment_request_counter()

            endpoint = f"/v3/reference/tickers/{symbol}"
            data = await self._make_request(endpoint)

            results = data.get("results", {})

            return {
                "symbol": symbol,
                "name": results.get("name", symbol),
                "exchange": results.get("primary_exchange"),
                "asset_type": results.get("type", "CS").lower(),
                "sector": results.get("sic_description"),
                "industry": None,
                "country": results.get("locale"),
                "currency": results.get("currency_name", "USD"),
                "description": results.get("description"),
                "website": results.get("homepage_url"),
                "market_cap": results.get("market_cap"),
                "employees": results.get("total_employees")
            }

        except Exception as e:
            self._handle_error(e)
            raise

    async def get_fundamentals(
        self,
        symbol: str,
        statement_type: Optional[str] = None,
        period: str = "annual"
    ) -> Dict[str, Any]:
        """
        Polygon.io has limited fundamental data in basic tiers
        This is a placeholder - fundamentals work better with Alpha Vantage
        """
        raise NotImplementedError("Fundamental data is limited in Polygon.io. Use Alpha Vantage instead.")

    async def search_symbols(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for symbols using Polygon.io"""
        try:
            self._increment_request_counter()

            endpoint = "/v3/reference/tickers"
            params = {
                "search": query,
                "active": "true",
                "limit": limit
            }

            data = await self._make_request(endpoint, params)

            results = data.get("results", [])

            symbol_list = []
            for result in results:
                symbol_list.append({
                    "symbol": result.get("ticker"),
                    "name": result.get("name"),
                    "type": result.get("type"),
                    "region": result.get("locale"),
                    "currency": result.get("currency_name", "USD"),
                    "match_score": 0.8  # Polygon doesn't provide match scores
                })

            return symbol_list

        except Exception as e:
            self._handle_error(e)
            raise

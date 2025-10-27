"""
Alpha Vantage data provider
"""
import httpx
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging
from .base_provider import BaseDataProvider

logger = logging.getLogger(__name__)


class AlphaVantageProvider(BaseDataProvider):
    """Alpha Vantage data provider"""

    BASE_URL = "https://www.alphavantage.co/query"

    def __init__(self, api_key: str):
        super().__init__(name="Alpha Vantage", api_key=api_key)

    async def _make_request(self, params: Dict[str, str]) -> Dict[str, Any]:
        """Make API request to Alpha Vantage"""
        params["apikey"] = self.api_key

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(self.BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()

            # Check for API errors
            if "Error Message" in data:
                raise ValueError(f"API Error: {data['Error Message']}")

            if "Note" in data:
                # Rate limit message
                self.is_available = False
                raise ValueError(f"Rate limit exceeded: {data['Note']}")

            return data

    async def get_price_data(
        self,
        symbol: str,
        timeframe: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Fetch historical price data from Alpha Vantage"""
        try:
            self._increment_request_counter()

            # Map timeframes to Alpha Vantage functions
            function_map = {
                "1m": "TIME_SERIES_INTRADAY",
                "5m": "TIME_SERIES_INTRADAY",
                "15m": "TIME_SERIES_INTRADAY",
                "1h": "TIME_SERIES_INTRADAY",
                "1D": "TIME_SERIES_DAILY",
                "1W": "TIME_SERIES_WEEKLY",
                "1M": "TIME_SERIES_MONTHLY"
            }

            interval_map = {
                "1m": "1min",
                "5m": "5min",
                "15m": "15min",
                "1h": "60min"
            }

            function = function_map.get(timeframe, "TIME_SERIES_DAILY")
            params = {
                "function": function,
                "symbol": symbol,
                "outputsize": "full"
            }

            if timeframe in interval_map:
                params["interval"] = interval_map[timeframe]

            data = await self._make_request(params)

            # Parse response based on function type
            time_series_key = None
            for key in data.keys():
                if "Time Series" in key:
                    time_series_key = key
                    break

            if not time_series_key:
                return []

            time_series = data[time_series_key]

            result = []
            for timestamp_str, values in sorted(time_series.items(), reverse=True)[:limit]:
                timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d" if timeframe in ["1D", "1W", "1M"] else "%Y-%m-%d %H:%M:%S")

                result.append({
                    "time": timestamp,
                    "open": float(values.get("1. open", 0)),
                    "high": float(values.get("2. high", 0)),
                    "low": float(values.get("3. low", 0)),
                    "close": float(values.get("4. close", 0)),
                    "volume": int(values.get("5. volume", 0)),
                    "timeframe": timeframe
                })

            return result

        except Exception as e:
            self._handle_error(e)
            raise

    async def get_latest_price(self, symbol: str) -> Dict[str, Any]:
        """Fetch latest price from Alpha Vantage"""
        try:
            self._increment_request_counter()

            params = {
                "function": "GLOBAL_QUOTE",
                "symbol": symbol
            }

            data = await self._make_request(params)
            quote = data.get("Global Quote", {})

            if not quote:
                raise ValueError(f"No quote data available for {symbol}")

            return {
                "symbol": symbol,
                "price": float(quote.get("05. price", 0)),
                "change": float(quote.get("09. change", 0)),
                "change_percent": float(quote.get("10. change percent", "0").rstrip("%")),
                "volume": int(quote.get("06. volume", 0)),
                "timestamp": datetime.strptime(quote.get("07. latest trading day", ""), "%Y-%m-%d"),
                "previous_close": float(quote.get("08. previous close", 0)),
                "open": float(quote.get("02. open", 0)),
                "high": float(quote.get("03. high", 0)),
                "low": float(quote.get("04. low", 0))
            }

        except Exception as e:
            self._handle_error(e)
            raise

    async def get_asset_info(self, symbol: str) -> Dict[str, Any]:
        """Fetch asset information from Alpha Vantage"""
        try:
            self._increment_request_counter()

            params = {
                "function": "OVERVIEW",
                "symbol": symbol
            }

            data = await self._make_request(params)

            return {
                "symbol": symbol,
                "name": data.get("Name", symbol),
                "exchange": data.get("Exchange"),
                "asset_type": data.get("AssetType", "stock").lower(),
                "sector": data.get("Sector"),
                "industry": data.get("Industry"),
                "country": data.get("Country"),
                "currency": data.get("Currency", "USD"),
                "description": data.get("Description"),
                "market_cap": float(data.get("MarketCapitalization", 0)) if data.get("MarketCapitalization") else None,
                "employees": None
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
        """Fetch fundamental data from Alpha Vantage"""
        try:
            self._increment_request_counter()

            function_map = {
                "income": "INCOME_STATEMENT",
                "balance": "BALANCE_SHEET",
                "cashflow": "CASH_FLOW"
            }

            if statement_type and statement_type not in function_map:
                raise ValueError(f"Invalid statement type: {statement_type}")

            # Get overview data
            params = {
                "function": "OVERVIEW",
                "symbol": symbol
            }

            overview = await self._make_request(params)

            result = {
                "symbol": symbol,
                "statement_type": statement_type or "overview",
                "period": period,
                "statements": []
            }

            # If specific statement requested
            if statement_type:
                params = {
                    "function": function_map[statement_type],
                    "symbol": symbol
                }

                data = await self._make_request(params)

                report_key = "annualReports" if period == "annual" else "quarterlyReports"
                reports = data.get(report_key, [])

                for report in reports:
                    fiscal_date = report.get("fiscalDateEnding", "")
                    result["statements"].append({
                        "period_end": fiscal_date,
                        "fiscal_year": int(fiscal_date[:4]) if fiscal_date else 0,
                        "fiscal_period": "FY" if period == "annual" else report.get("reportedCurrency", "Q"),
                        "data": report
                    })
            else:
                # Return overview data
                result["statements"].append({
                    "period_end": datetime.utcnow().strftime("%Y-%m-%d"),
                    "fiscal_year": datetime.utcnow().year,
                    "fiscal_period": "FY",
                    "data": overview
                })

            return result

        except Exception as e:
            self._handle_error(e)
            raise

    async def search_symbols(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for symbols using Alpha Vantage"""
        try:
            self._increment_request_counter()

            params = {
                "function": "SYMBOL_SEARCH",
                "keywords": query
            }

            data = await self._make_request(params)
            matches = data.get("bestMatches", [])

            results = []
            for match in matches[:limit]:
                results.append({
                    "symbol": match.get("1. symbol"),
                    "name": match.get("2. name"),
                    "type": match.get("3. type"),
                    "region": match.get("4. region"),
                    "currency": match.get("8. currency"),
                    "match_score": float(match.get("9. matchScore", 0))
                })

            return results

        except Exception as e:
            self._handle_error(e)
            raise

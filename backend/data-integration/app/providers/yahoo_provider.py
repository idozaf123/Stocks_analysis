"""
Yahoo Finance data provider using yfinance library
"""
import yfinance as yf
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import logging
from .base_provider import BaseDataProvider

logger = logging.getLogger(__name__)


class YahooFinanceProvider(BaseDataProvider):
    """Yahoo Finance data provider (free, no API key required)"""

    def __init__(self):
        super().__init__(name="Yahoo Finance", api_key=None)

    async def get_price_data(
        self,
        symbol: str,
        timeframe: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Fetch historical price data from Yahoo Finance"""
        try:
            self._increment_request_counter()

            # Map timeframes to yfinance intervals
            interval_map = {
                "1m": "1m",
                "5m": "5m",
                "15m": "15m",
                "1h": "1h",
                "4h": "4h",
                "1D": "1d",
                "1W": "1wk",
                "1M": "1mo"
            }

            interval = interval_map.get(timeframe, "1d")

            # Set default date range if not provided
            if not end_date:
                end_date = datetime.utcnow()
            if not start_date:
                start_date = end_date - timedelta(days=100)

            # Fetch data
            ticker = yf.Ticker(symbol)
            df = ticker.history(
                start=start_date,
                end=end_date,
                interval=interval
            )

            if df.empty:
                logger.warning(f"No data returned for {symbol}")
                return []

            # Limit results
            if len(df) > limit:
                df = df.tail(limit)

            # Convert to list of dictionaries
            result = []
            for index, row in df.iterrows():
                result.append({
                    "time": index.to_pydatetime(),
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                    "volume": int(row["Volume"]),
                    "timeframe": timeframe
                })

            return result

        except Exception as e:
            self._handle_error(e)
            raise

    async def get_latest_price(self, symbol: str) -> Dict[str, Any]:
        """Fetch latest price from Yahoo Finance"""
        try:
            self._increment_request_counter()

            ticker = yf.Ticker(symbol)
            info = ticker.info

            # Get recent history for change calculation
            hist = ticker.history(period="2d")

            if hist.empty:
                raise ValueError(f"No data available for {symbol}")

            latest = hist.iloc[-1]
            previous_close = info.get("previousClose", hist.iloc[-2]["Close"] if len(hist) > 1 else latest["Close"])

            current_price = float(latest["Close"])
            change = current_price - previous_close
            change_percent = (change / previous_close * 100) if previous_close else 0

            return {
                "symbol": symbol,
                "price": current_price,
                "change": change,
                "change_percent": change_percent,
                "volume": int(latest["Volume"]),
                "timestamp": latest.name.to_pydatetime(),
                "previous_close": float(previous_close),
                "open": float(latest["Open"]),
                "high": float(latest["High"]),
                "low": float(latest["Low"])
            }

        except Exception as e:
            self._handle_error(e)
            raise

    async def get_asset_info(self, symbol: str) -> Dict[str, Any]:
        """Fetch asset information from Yahoo Finance"""
        try:
            self._increment_request_counter()

            ticker = yf.Ticker(symbol)
            info = ticker.info

            return {
                "symbol": symbol,
                "name": info.get("longName", info.get("shortName", symbol)),
                "exchange": info.get("exchange"),
                "asset_type": "stock",
                "sector": info.get("sector"),
                "industry": info.get("industry"),
                "country": info.get("country"),
                "currency": info.get("currency", "USD"),
                "description": info.get("longBusinessSummary"),
                "website": info.get("website"),
                "market_cap": info.get("marketCap"),
                "employees": info.get("fullTimeEmployees")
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
        """Fetch fundamental data from Yahoo Finance"""
        try:
            self._increment_request_counter()

            ticker = yf.Ticker(symbol)

            result = {
                "symbol": symbol,
                "statement_type": statement_type or "all",
                "period": period,
                "statements": []
            }

            if statement_type == "income" or statement_type is None:
                financials = ticker.financials if period == "annual" else ticker.quarterly_financials
                if not financials.empty:
                    for date_col in financials.columns:
                        data = financials[date_col].to_dict()
                        result["statements"].append({
                            "period_end": date_col.strftime("%Y-%m-%d"),
                            "fiscal_year": date_col.year,
                            "fiscal_period": "FY" if period == "annual" else f"Q{(date_col.month-1)//3 + 1}",
                            "data": {k: float(v) if v is not None else None for k, v in data.items()}
                        })

            if statement_type == "balance" or statement_type is None:
                balance_sheet = ticker.balance_sheet if period == "annual" else ticker.quarterly_balance_sheet
                if not balance_sheet.empty:
                    for date_col in balance_sheet.columns:
                        data = balance_sheet[date_col].to_dict()
                        result["statements"].append({
                            "period_end": date_col.strftime("%Y-%m-%d"),
                            "fiscal_year": date_col.year,
                            "fiscal_period": "FY" if period == "annual" else f"Q{(date_col.month-1)//3 + 1}",
                            "data": {k: float(v) if v is not None else None for k, v in data.items()}
                        })

            if statement_type == "cashflow" or statement_type is None:
                cashflow = ticker.cashflow if period == "annual" else ticker.quarterly_cashflow
                if not cashflow.empty:
                    for date_col in cashflow.columns:
                        data = cashflow[date_col].to_dict()
                        result["statements"].append({
                            "period_end": date_col.strftime("%Y-%m-%d"),
                            "fiscal_year": date_col.year,
                            "fiscal_period": "FY" if period == "annual" else f"Q{(date_col.month-1)//3 + 1}",
                            "data": {k: float(v) if v is not None else None for k, v in data.items()}
                        })

            return result

        except Exception as e:
            self._handle_error(e)
            raise

    async def search_symbols(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for symbols - Yahoo Finance doesn't have a direct search API,
        so this is a simplified implementation
        """
        try:
            self._increment_request_counter()

            # Try to get info for the symbol directly
            try:
                ticker = yf.Ticker(query.upper())
                info = ticker.info

                if info and "symbol" in info:
                    return [{
                        "symbol": query.upper(),
                        "name": info.get("longName", info.get("shortName", query)),
                        "type": info.get("quoteType", "EQUITY"),
                        "region": info.get("country", "US"),
                        "currency": info.get("currency", "USD"),
                        "match_score": 1.0
                    }]
            except:
                pass

            return []

        except Exception as e:
            self._handle_error(e)
            raise

"""
Base class for data providers
"""
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class BaseDataProvider(ABC):
    """Abstract base class for all data providers"""

    def __init__(self, name: str, api_key: Optional[str] = None):
        self.name = name
        self.api_key = api_key
        self.is_available = True
        self.last_error: Optional[str] = None
        self.requests_today = 0
        self.rate_limit_remaining: Optional[int] = None

    @abstractmethod
    async def get_price_data(
        self,
        symbol: str,
        timeframe: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Fetch historical price data

        Args:
            symbol: Stock symbol
            timeframe: Time interval (1m, 5m, 15m, 1h, 4h, 1D, 1W, 1M)
            start_date: Start date
            end_date: End date
            limit: Maximum number of bars

        Returns:
            List of price bars
        """
        pass

    @abstractmethod
    async def get_latest_price(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch latest price

        Args:
            symbol: Stock symbol

        Returns:
            Latest price data
        """
        pass

    @abstractmethod
    async def get_asset_info(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch asset information

        Args:
            symbol: Stock symbol

        Returns:
            Asset information
        """
        pass

    @abstractmethod
    async def get_fundamentals(
        self,
        symbol: str,
        statement_type: Optional[str] = None,
        period: str = "annual"
    ) -> Dict[str, Any]:
        """
        Fetch fundamental data

        Args:
            symbol: Stock symbol
            statement_type: Type of statement (income, balance, cashflow)
            period: Annual or quarterly

        Returns:
            Fundamental data
        """
        pass

    @abstractmethod
    async def search_symbols(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for symbols

        Args:
            query: Search query
            limit: Maximum results

        Returns:
            List of matching symbols
        """
        pass

    async def check_availability(self) -> bool:
        """
        Check if provider is available

        Returns:
            True if available
        """
        try:
            # Attempt a simple query
            await self.search_symbols("AAPL", limit=1)
            self.is_available = True
            self.last_error = None
            return True
        except Exception as e:
            self.is_available = False
            self.last_error = str(e)
            logger.error(f"{self.name} provider unavailable: {str(e)}")
            return False

    def get_status(self) -> Dict[str, Any]:
        """
        Get provider status

        Returns:
            Status information
        """
        return {
            "name": self.name,
            "is_available": self.is_available,
            "last_error": self.last_error,
            "requests_today": self.requests_today,
            "rate_limit_remaining": self.rate_limit_remaining
        }

    def _increment_request_counter(self):
        """Increment request counter"""
        self.requests_today += 1

    def _handle_error(self, error: Exception) -> None:
        """
        Handle provider error

        Args:
            error: Exception that occurred
        """
        self.last_error = str(error)
        logger.error(f"{self.name} error: {str(error)}")

        # Mark as unavailable if critical error
        if "rate limit" in str(error).lower() or "unauthorized" in str(error).lower():
            self.is_available = False

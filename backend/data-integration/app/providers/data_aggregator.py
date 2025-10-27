"""
Data aggregator that orchestrates multiple providers with fallback and caching
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging
from .base_provider import BaseDataProvider
from app.cache.redis_client import RedisCache
from app.config import settings

logger = logging.getLogger(__name__)


class DataAggregator:
    """
    Aggregates data from multiple providers with intelligent fallback and caching
    """

    def __init__(self, providers: List[BaseDataProvider], cache: RedisCache):
        self.providers = providers
        self.cache = cache
        logger.info(f"Data aggregator initialized with {len(providers)} providers")

    async def get_price_data(
        self,
        symbol: str,
        timeframe: str = "1D",
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> Dict[str, Any]:
        """
        Get price data with caching and fallback

        Args:
            symbol: Stock symbol
            timeframe: Time interval
            start_date: Start date
            end_date: End date
            limit: Maximum bars

        Returns:
            Price data response
        """
        # Generate cache key
        cache_key = f"price:{symbol}:{timeframe}:{start_date}:{end_date}:{limit}"

        # Check cache first
        cached_data = await self.cache.get(cache_key)
        if cached_data:
            logger.info(f"Cache hit for {symbol} price data")
            return cached_data

        # Try each provider in order
        last_error = None
        for provider in self.providers:
            if not provider.is_available:
                continue

            try:
                logger.info(f"Fetching {symbol} price data from {provider.name}")
                data = await provider.get_price_data(
                    symbol,
                    timeframe,
                    start_date,
                    end_date,
                    limit
                )

                if data:
                    result = {
                        "symbol": symbol,
                        "timeframe": timeframe,
                        "data": data,
                        "count": len(data),
                        "source": provider.name
                    }

                    # Cache the result
                    await self.cache.set(
                        cache_key,
                        result,
                        ttl=settings.CACHE_REAL_TIME_PRICES_TTL
                    )

                    return result

            except Exception as e:
                last_error = e
                logger.warning(f"{provider.name} failed for {symbol}: {str(e)}")
                continue

        # All providers failed
        error_msg = f"All providers failed to fetch price data for {symbol}"
        if last_error:
            error_msg += f": {str(last_error)}"
        logger.error(error_msg)
        raise Exception(error_msg)

    async def get_latest_price(self, symbol: str) -> Dict[str, Any]:
        """
        Get latest price with caching and fallback

        Args:
            symbol: Stock symbol

        Returns:
            Latest price data
        """
        cache_key = f"latest_price:{symbol}"

        # Check cache
        cached_data = await self.cache.get(cache_key)
        if cached_data:
            logger.info(f"Cache hit for {symbol} latest price")
            return cached_data

        # Try each provider
        last_error = None
        for provider in self.providers:
            if not provider.is_available:
                continue

            try:
                logger.info(f"Fetching {symbol} latest price from {provider.name}")
                data = await provider.get_latest_price(symbol)

                if data:
                    # Cache with short TTL
                    await self.cache.set(
                        cache_key,
                        data,
                        ttl=60  # 1 minute for real-time data
                    )
                    return data

            except Exception as e:
                last_error = e
                logger.warning(f"{provider.name} failed for {symbol}: {str(e)}")
                continue

        error_msg = f"All providers failed to fetch latest price for {symbol}"
        if last_error:
            error_msg += f": {str(last_error)}"
        raise Exception(error_msg)

    async def get_asset_info(self, symbol: str) -> Dict[str, Any]:
        """
        Get asset information with caching and fallback

        Args:
            symbol: Stock symbol

        Returns:
            Asset information
        """
        cache_key = f"asset_info:{symbol}"

        # Check cache
        cached_data = await self.cache.get(cache_key)
        if cached_data:
            logger.info(f"Cache hit for {symbol} asset info")
            return cached_data

        # Try each provider
        last_error = None
        for provider in self.providers:
            if not provider.is_available:
                continue

            try:
                logger.info(f"Fetching {symbol} asset info from {provider.name}")
                data = await provider.get_asset_info(symbol)

                if data:
                    # Cache for longer (24 hours)
                    await self.cache.set(
                        cache_key,
                        data,
                        ttl=86400
                    )
                    return data

            except Exception as e:
                last_error = e
                logger.warning(f"{provider.name} failed for {symbol}: {str(e)}")
                continue

        error_msg = f"All providers failed to fetch asset info for {symbol}"
        if last_error:
            error_msg += f": {str(last_error)}"
        raise Exception(error_msg)

    async def get_fundamentals(
        self,
        symbol: str,
        statement_type: Optional[str] = None,
        period: str = "annual"
    ) -> Dict[str, Any]:
        """
        Get fundamental data with caching and fallback

        Args:
            symbol: Stock symbol
            statement_type: Type of statement
            period: Annual or quarterly

        Returns:
            Fundamental data
        """
        cache_key = f"fundamentals:{symbol}:{statement_type}:{period}"

        # Check cache
        cached_data = await self.cache.get(cache_key)
        if cached_data:
            logger.info(f"Cache hit for {symbol} fundamentals")
            return cached_data

        # Try each provider
        last_error = None
        for provider in self.providers:
            if not provider.is_available:
                continue

            try:
                logger.info(f"Fetching {symbol} fundamentals from {provider.name}")
                data = await provider.get_fundamentals(symbol, statement_type, period)

                if data and data.get("statements"):
                    result = {
                        **data,
                        "source": provider.name
                    }

                    # Cache for 24 hours
                    await self.cache.set(
                        cache_key,
                        result,
                        ttl=settings.CACHE_FUNDAMENTAL_DATA_TTL
                    )
                    return result

            except NotImplementedError:
                # Provider doesn't support fundamentals, skip
                continue
            except Exception as e:
                last_error = e
                logger.warning(f"{provider.name} failed for {symbol}: {str(e)}")
                continue

        error_msg = f"All providers failed to fetch fundamentals for {symbol}"
        if last_error:
            error_msg += f": {str(last_error)}"
        raise Exception(error_msg)

    async def search_symbols(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for symbols with fallback

        Args:
            query: Search query
            limit: Maximum results

        Returns:
            List of matching symbols
        """
        cache_key = f"search:{query}:{limit}"

        # Check cache
        cached_data = await self.cache.get(cache_key)
        if cached_data:
            logger.info(f"Cache hit for search query: {query}")
            return cached_data

        # Try each provider
        last_error = None
        for provider in self.providers:
            if not provider.is_available:
                continue

            try:
                logger.info(f"Searching '{query}' using {provider.name}")
                results = await provider.search_symbols(query, limit)

                if results:
                    # Cache for 1 hour
                    await self.cache.set(cache_key, results, ttl=3600)
                    return results

            except Exception as e:
                last_error = e
                logger.warning(f"{provider.name} search failed: {str(e)}")
                continue

        error_msg = f"All providers failed to search for '{query}'"
        if last_error:
            error_msg += f": {str(last_error)}"
        raise Exception(error_msg)

    async def get_providers_status(self) -> List[Dict[str, Any]]:
        """
        Get status of all providers

        Returns:
            List of provider statuses
        """
        statuses = []
        for provider in self.providers:
            statuses.append(provider.get_status())
        return statuses

    async def check_all_providers(self) -> Dict[str, bool]:
        """
        Check availability of all providers

        Returns:
            Dictionary of provider availability
        """
        results = {}
        for provider in self.providers:
            is_available = await provider.check_availability()
            results[provider.name] = is_available

        logger.info(f"Provider availability check: {results}")
        return results

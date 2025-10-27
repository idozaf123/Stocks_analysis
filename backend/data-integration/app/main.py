"""
Data Integration Service
Main FastAPI application for aggregating stock data from multiple providers
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from typing import Optional, List
from datetime import datetime, timedelta

from app.config import settings
from app.providers.data_aggregator import DataAggregator
from app.providers.alpha_vantage_provider import AlphaVantageProvider
from app.providers.yahoo_provider import YahooFinanceProvider
from app.providers.polygon_provider import PolygonProvider
from app.cache.redis_client import RedisCache
from app.models.schemas import (
    PriceDataResponse,
    FinancialStatementsResponse,
    AssetInfo,
    HealthCheckResponse
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global instances
redis_cache: Optional[RedisCache] = None
data_aggregator: Optional[DataAggregator] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize services on startup and cleanup on shutdown"""
    global redis_cache, data_aggregator

    logger.info("Starting Data Integration Service...")

    # Initialize Redis cache
    redis_cache = RedisCache(settings.REDIS_URL)
    await redis_cache.connect()
    logger.info("Redis cache connected")

    # Initialize providers
    providers = []

    if settings.ALPHA_VANTAGE_API_KEY:
        providers.append(AlphaVantageProvider(settings.ALPHA_VANTAGE_API_KEY))
        logger.info("Alpha Vantage provider initialized")

    if settings.POLYGON_API_KEY:
        providers.append(PolygonProvider(settings.POLYGON_API_KEY))
        logger.info("Polygon provider initialized")

    # Always include Yahoo Finance as fallback
    providers.append(YahooFinanceProvider())
    logger.info("Yahoo Finance provider initialized")

    # Initialize data aggregator
    data_aggregator = DataAggregator(providers, redis_cache)
    logger.info("Data aggregator initialized")

    yield

    # Cleanup
    logger.info("Shutting down Data Integration Service...")
    await redis_cache.close()


# Create FastAPI app
app = FastAPI(
    title="Stock Analysis - Data Integration API",
    description="Aggregates stock data from multiple providers",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_model=HealthCheckResponse)
async def root():
    """Health check endpoint"""
    return HealthCheckResponse(
        status="healthy",
        service="data-integration",
        timestamp=datetime.utcnow()
    )


@app.get("/api/v1/asset/{symbol}", response_model=AssetInfo)
async def get_asset_info(symbol: str):
    """
    Get basic information about an asset

    Args:
        symbol: Stock symbol (e.g., NVDA, AAPL)
    """
    try:
        data = await data_aggregator.get_asset_info(symbol.upper())
        return data
    except Exception as e:
        logger.error(f"Error fetching asset info for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/price/{symbol}", response_model=PriceDataResponse)
async def get_price_data(
    symbol: str,
    timeframe: str = Query("1D", description="Timeframe: 1m, 5m, 15m, 1h, 4h, 1D, 1W, 1M"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    limit: int = Query(100, description="Number of bars to return", le=1000)
):
    """
    Get historical price data for an asset

    Args:
        symbol: Stock symbol
        timeframe: Time interval for bars
        start_date: Start date for data
        end_date: End date for data
        limit: Maximum number of bars to return
    """
    try:
        # Parse dates
        start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
        end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else None

        # Default to last 100 days if no dates provided
        if not start and not end:
            end = datetime.utcnow()
            start = end - timedelta(days=100)

        data = await data_aggregator.get_price_data(
            symbol.upper(),
            timeframe=timeframe,
            start_date=start,
            end_date=end,
            limit=limit
        )

        return data
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid date format: {str(e)}")
    except Exception as e:
        logger.error(f"Error fetching price data for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/price/{symbol}/latest")
async def get_latest_price(symbol: str):
    """
    Get the latest price for an asset

    Args:
        symbol: Stock symbol
    """
    try:
        data = await data_aggregator.get_latest_price(symbol.upper())
        return data
    except Exception as e:
        logger.error(f"Error fetching latest price for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/fundamentals/{symbol}", response_model=FinancialStatementsResponse)
async def get_fundamentals(
    symbol: str,
    statement_type: Optional[str] = Query(None, description="income, balance, cashflow"),
    period: Optional[str] = Query("annual", description="annual or quarterly")
):
    """
    Get fundamental financial data for an asset

    Args:
        symbol: Stock symbol
        statement_type: Type of financial statement
        period: Annual or quarterly data
    """
    try:
        data = await data_aggregator.get_fundamentals(
            symbol.upper(),
            statement_type=statement_type,
            period=period
        )
        return data
    except Exception as e:
        logger.error(f"Error fetching fundamentals for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/search")
async def search_symbols(
    query: str = Query(..., description="Search query", min_length=1),
    limit: int = Query(10, description="Maximum results", le=50)
):
    """
    Search for stock symbols

    Args:
        query: Search string
        limit: Maximum number of results
    """
    try:
        results = await data_aggregator.search_symbols(query, limit=limit)
        return {"results": results}
    except Exception as e:
        logger.error(f"Error searching symbols with query '{query}': {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/cache/clear")
async def clear_cache(symbol: Optional[str] = None):
    """
    Clear cache for a specific symbol or all cached data

    Args:
        symbol: Optional symbol to clear cache for
    """
    try:
        if symbol:
            await redis_cache.delete_pattern(f"*{symbol.upper()}*")
            return {"message": f"Cache cleared for {symbol.upper()}"}
        else:
            await redis_cache.flush_db()
            return {"message": "All cache cleared"}
    except Exception as e:
        logger.error(f"Error clearing cache: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/providers/status")
async def get_providers_status():
    """Get status of all data providers"""
    try:
        status = await data_aggregator.get_providers_status()
        return {"providers": status}
    except Exception as e:
        logger.error(f"Error getting provider status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8002,
        reload=True,
        log_level="info"
    )

"""
Pydantic schemas for data validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from decimal import Decimal


class PriceBar(BaseModel):
    """Single price bar (OHLCV)"""
    time: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    timeframe: str = "1D"


class PriceDataResponse(BaseModel):
    """Response for price data requests"""
    symbol: str
    timeframe: str
    data: List[PriceBar]
    count: int
    source: str = "aggregated"


class LatestPrice(BaseModel):
    """Latest price information"""
    symbol: str
    price: float
    change: float
    change_percent: float
    volume: int
    timestamp: datetime
    previous_close: Optional[float] = None
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None


class AssetInfo(BaseModel):
    """Basic asset information"""
    symbol: str
    name: str
    exchange: Optional[str] = None
    asset_type: str = "stock"
    sector: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None
    currency: str = "USD"
    description: Optional[str] = None
    website: Optional[str] = None
    market_cap: Optional[float] = None
    employees: Optional[int] = None


class FinancialStatement(BaseModel):
    """Financial statement data"""
    period_end: str
    fiscal_year: int
    fiscal_period: str  # Q1, Q2, Q3, Q4, FY
    data: Dict[str, Any]


class FinancialStatementsResponse(BaseModel):
    """Response for financial statements"""
    symbol: str
    statement_type: str  # income, balance, cashflow
    period: str  # annual, quarterly
    statements: List[FinancialStatement]
    source: str = "aggregated"


class SearchResult(BaseModel):
    """Stock search result"""
    symbol: str
    name: str
    type: str
    region: str
    currency: str
    match_score: Optional[float] = None


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str
    service: str
    timestamp: datetime


class ProviderStatus(BaseModel):
    """Data provider status"""
    name: str
    is_available: bool
    last_check: datetime
    error_message: Optional[str] = None
    requests_today: int = 0
    rate_limit_remaining: Optional[int] = None

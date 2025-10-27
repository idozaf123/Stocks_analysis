"""
Pydantic schemas for analysis engine
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class PriceBar(BaseModel):
    """Single price bar"""
    time: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int


class TechnicalAnalysisRequest(BaseModel):
    """Request for technical analysis"""
    symbol: str
    timeframe: str = "1D"
    price_data: List[Dict[str, Any]]


class IndicatorData(BaseModel):
    """Technical indicator data"""
    name: str
    values: Dict[str, Any]
    signal: Optional[str] = None  # bullish, bearish, neutral
    description: Optional[str] = None


class Pattern(BaseModel):
    """Chart pattern"""
    name: str
    type: str  # bullish, bearish
    confidence: float
    description: str
    detected_at: datetime


class SupportResistanceLevel(BaseModel):
    """Support or resistance level"""
    level: float
    type: str  # support, resistance
    strength: float  # 0-1
    touches: int
    last_touch: datetime


class TechnicalAnalysisResponse(BaseModel):
    """Response for technical analysis"""
    symbol: str
    timeframe: str
    indicators: Dict[str, Any]
    patterns: List[Pattern]
    support_resistance: Dict[str, List[SupportResistanceLevel]]
    timestamp: datetime


class FinancialRatios(BaseModel):
    """Financial ratios"""
    profitability: Dict[str, float]
    valuation: Dict[str, float]
    liquidity: Dict[str, float]
    leverage: Dict[str, float]
    efficiency: Dict[str, float]
    growth: Dict[str, float]


class FundamentalAnalysisResponse(BaseModel):
    """Response for fundamental analysis"""
    symbol: str
    ratios: FinancialRatios
    score: int  # 0-100
    grade: str  # A+, A, B, C, D, F
    strengths: List[str]
    weaknesses: List[str]
    recommendation: str  # strong_buy, buy, hold, sell, strong_sell
    timestamp: datetime


class TradingSignal(BaseModel):
    """Trading signal details"""
    type: str  # buy, sell, hold
    confidence: int  # 0-100
    entry_price: float
    stop_loss: float
    take_profit_1: float
    take_profit_2: Optional[float] = None
    take_profit_3: Optional[float] = None
    risk_reward_ratio: float
    reasoning: str
    technical_factors: List[str]
    timestamp: datetime


class TradingSignalResponse(BaseModel):
    """Response for trading signal"""
    symbol: str
    signal: TradingSignal
    chart_annotations: Optional[Dict[str, Any]] = None

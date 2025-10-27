"""
Analysis Engine Service
Main FastAPI application for technical and fundamental analysis
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from typing import Optional
from datetime import datetime

from app.config import settings
from app.technical.indicator_calculator import IndicatorCalculator
from app.technical.pattern_detector import PatternDetector
from app.technical.support_resistance import SupportResistanceDetector
from app.fundamental.ratio_calculator import RatioCalculator
from app.fundamental.scoring import FundamentalScorer
from app.signals.signal_generator import SignalGenerator
from app.models.schemas import (
    TechnicalAnalysisRequest,
    TechnicalAnalysisResponse,
    FundamentalAnalysisResponse,
    TradingSignalResponse
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global service instances
indicator_calculator: Optional[IndicatorCalculator] = None
pattern_detector: Optional[PatternDetector] = None
support_resistance_detector: Optional[SupportResistanceDetector] = None
ratio_calculator: Optional[RatioCalculator] = None
fundamental_scorer: Optional[FundamentalScorer] = None
signal_generator: Optional[SignalGenerator] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize services on startup"""
    global indicator_calculator, pattern_detector, support_resistance_detector
    global ratio_calculator, fundamental_scorer, signal_generator

    logger.info("Starting Analysis Engine Service...")

    # Initialize technical analysis services
    indicator_calculator = IndicatorCalculator()
    pattern_detector = PatternDetector()
    support_resistance_detector = SupportResistanceDetector()
    logger.info("Technical analysis services initialized")

    # Initialize fundamental analysis services
    ratio_calculator = RatioCalculator()
    fundamental_scorer = FundamentalScorer()
    logger.info("Fundamental analysis services initialized")

    # Initialize signal generator
    signal_generator = SignalGenerator(
        indicator_calculator,
        pattern_detector,
        support_resistance_detector
    )
    logger.info("Signal generator initialized")

    yield

    logger.info("Shutting down Analysis Engine Service...")


# Create FastAPI app
app = FastAPI(
    title="Stock Analysis - Analysis Engine API",
    description="Technical and fundamental analysis engine",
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


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "analysis-engine",
        "timestamp": datetime.utcnow()
    }


@app.post("/api/v1/technical/analyze", response_model=TechnicalAnalysisResponse)
async def analyze_technical(request: TechnicalAnalysisRequest):
    """
    Perform comprehensive technical analysis

    Args:
        request: Technical analysis request with price data
    """
    try:
        logger.info(f"Technical analysis requested for {request.symbol}")

        # Calculate all indicators
        indicators = await indicator_calculator.calculate_all_indicators(
            request.price_data,
            request.timeframe
        )

        # Detect patterns
        patterns = await pattern_detector.detect_patterns(request.price_data)

        # Find support/resistance levels
        levels = await support_resistance_detector.find_levels(request.price_data)

        return TechnicalAnalysisResponse(
            symbol=request.symbol,
            timeframe=request.timeframe,
            indicators=indicators,
            patterns=patterns,
            support_resistance=levels,
            timestamp=datetime.utcnow()
        )

    except Exception as e:
        logger.error(f"Error in technical analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/technical/indicators")
async def calculate_indicators(request: TechnicalAnalysisRequest):
    """
    Calculate technical indicators only

    Args:
        request: Request with price data
    """
    try:
        indicators = await indicator_calculator.calculate_all_indicators(
            request.price_data,
            request.timeframe
        )
        return {"symbol": request.symbol, "indicators": indicators}

    except Exception as e:
        logger.error(f"Error calculating indicators: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/fundamental/analyze", response_model=FundamentalAnalysisResponse)
async def analyze_fundamental(
    symbol: str,
    financial_data: dict
):
    """
    Perform fundamental analysis

    Args:
        symbol: Stock symbol
        financial_data: Financial statements and company data
    """
    try:
        logger.info(f"Fundamental analysis requested for {symbol}")

        # Calculate financial ratios
        ratios = await ratio_calculator.calculate_ratios(financial_data)

        # Generate fundamental score
        score_data = await fundamental_scorer.calculate_score(
            symbol,
            financial_data,
            ratios
        )

        return FundamentalAnalysisResponse(
            symbol=symbol,
            ratios=ratios,
            score=score_data["score"],
            grade=score_data["grade"],
            strengths=score_data["strengths"],
            weaknesses=score_data["weaknesses"],
            recommendation=score_data["recommendation"],
            timestamp=datetime.utcnow()
        )

    except Exception as e:
        logger.error(f"Error in fundamental analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/signals/generate", response_model=TradingSignalResponse)
async def generate_signal(
    symbol: str,
    price_data: list,
    timeframe: str = "1D",
    current_price: Optional[float] = None
):
    """
    Generate trading signal

    Args:
        symbol: Stock symbol
        price_data: Historical price data
        timeframe: Chart timeframe
        current_price: Current price (optional)
    """
    try:
        logger.info(f"Signal generation requested for {symbol}")

        signal = await signal_generator.generate_signal(
            symbol,
            price_data,
            timeframe,
            current_price
        )

        return signal

    except Exception as e:
        logger.error(f"Error generating signal: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/indicators/list")
async def list_indicators():
    """Get list of available technical indicators"""
    return {
        "indicators": [
            "SMA", "EMA", "RSI", "MACD", "Bollinger Bands",
            "ATR", "Stochastic", "ADX", "Parabolic SAR", "OBV"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )

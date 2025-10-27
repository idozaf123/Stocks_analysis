"""
Configuration settings for Analysis Engine
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""

    # Application
    FRONTEND_URL: str = "http://localhost:3000"

    # Data Integration Service
    DATA_INTEGRATION_URL: str = "http://localhost:8002"

    # Technical Analysis Settings
    RSI_PERIOD: int = 14
    RSI_OVERBOUGHT: int = 70
    RSI_OVERSOLD: int = 30

    MACD_FAST: int = 12
    MACD_SLOW: int = 26
    MACD_SIGNAL: int = 9

    BB_PERIOD: int = 20
    BB_STD: int = 2

    ATR_PERIOD: int = 14

    # Signal Generation
    MIN_CONFIDENCE_SCORE: int = 60
    DEFAULT_RISK_REWARD_RATIO: float = 2.0

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

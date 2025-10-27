"""
Configuration settings for Data Integration Service
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Redis Configuration
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    # API Keys
    ALPHA_VANTAGE_API_KEY: Optional[str] = None
    POLYGON_API_KEY: Optional[str] = None
    IEX_CLOUD_API_KEY: Optional[str] = None
    FINANCIAL_MODELING_PREP_API_KEY: Optional[str] = None

    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/stocks_analysis"

    # Application
    FRONTEND_URL: str = "http://localhost:3000"

    # Cache TTL (seconds)
    CACHE_REAL_TIME_PRICES_TTL: int = 60
    CACHE_TECHNICAL_ANALYSIS_TTL: int = 300
    CACHE_FUNDAMENTAL_DATA_TTL: int = 86400

    # Rate Limiting
    API_RATE_LIMIT_PER_MINUTE: int = 60

    # Data Provider Preferences
    PRIMARY_DATA_PROVIDER: str = "alpha_vantage"
    FALLBACK_DATA_PROVIDER: str = "yahoo_finance"

    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()

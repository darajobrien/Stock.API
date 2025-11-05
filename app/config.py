from __future__ import annotations

from functools import lru_cache
from typing import Optional

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = Field("Stock API", description="Human-friendly name for the service.")
    market_data_api_key: Optional[str] = Field(
        default=None,
        env=["MARKET_DATA_API_KEY", "ALPHAVANTAGE_API_KEY"],
        description="API token used for the market data provider (Alpha Vantage compatible).",
    )
    insider_trading_api_key: Optional[str] = Field(
        default=None,
        env=["INSIDER_TRADING_API_KEY", "FMP_API_KEY"],
        description="API token for insider trading data provider (Financial Modeling Prep compatible).",
    )
    congress_trading_api_key: Optional[str] = Field(
        default=None,
        env=["CONGRESS_TRADING_API_KEY", "QUIVER_API_KEY"],
        description="API token for the congressional trading data provider (QuiverQuant compatible).",
    )
    http_timeout_seconds: float = Field(10.0, description="Timeout used for outbound HTTP requests.")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Return the cached application settings."""

    return Settings()

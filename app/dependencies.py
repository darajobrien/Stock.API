from __future__ import annotations

from functools import lru_cache

from fastapi import Depends

from app.config import get_settings
from app.services.analyzer import InsightAnalyzer
from app.services.congress import CongressTradingService
from app.services.insider_trading import InsiderTradingService
from app.services.market_data import MarketDataService
from app.utils.http import HttpClient


@lru_cache()
def get_http_client() -> HttpClient:
    settings = get_settings()
    return HttpClient(timeout=settings.http_timeout_seconds)


def get_market_data_service(client: HttpClient = Depends(get_http_client)) -> MarketDataService:
    return MarketDataService(http_client=client)


def get_insider_trading_service(client: HttpClient = Depends(get_http_client)) -> InsiderTradingService:
    return InsiderTradingService(http_client=client)


def get_congress_trading_service(client: HttpClient = Depends(get_http_client)) -> CongressTradingService:
    return CongressTradingService(http_client=client)


def get_insight_analyzer(
    market_service: MarketDataService = Depends(get_market_data_service),
    insider_service: InsiderTradingService = Depends(get_insider_trading_service),
    congress_service: CongressTradingService = Depends(get_congress_trading_service),
) -> InsightAnalyzer:
    return InsightAnalyzer(
        market_data_service=market_service,
        insider_service=insider_service,
        congress_service=congress_service,
    )

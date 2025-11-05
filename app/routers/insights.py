from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_congress_trading_service, get_insider_trading_service, get_insight_analyzer
from app.services.analyzer import InsightAnalyzer, SymbolInsight
from app.services.congress import CongressTradingService, CongressionalTrade
from app.services.insider_trading import InsiderTrade, InsiderTradingService

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/{symbol}", response_model=SymbolInsight)
async def build_symbol_insight(symbol: str, analyzer: InsightAnalyzer = Depends(get_insight_analyzer)) -> SymbolInsight:
    try:
        return await analyzer.build_insight(symbol)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/{symbol}/insider", response_model=list[InsiderTrade])
async def get_insider_trades(
    symbol: str, service: InsiderTradingService = Depends(get_insider_trading_service)
) -> list[InsiderTrade]:
    try:
        return await service.get_recent_trades(symbol)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/{symbol}/congress", response_model=list[CongressionalTrade])
async def get_congress_trades(
    symbol: str, service: CongressTradingService = Depends(get_congress_trading_service)
) -> list[CongressionalTrade]:
    try:
        return await service.get_recent_trades(symbol)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_market_data_service
from app.services.market_data import MarketDataService, Quote

router = APIRouter(prefix="/stocks", tags=["stocks"])


@router.get("/{symbol}/quote", response_model=Quote)
async def get_quote(symbol: str, service: MarketDataService = Depends(get_market_data_service)) -> Quote:
    try:
        return await service.get_quote(symbol)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

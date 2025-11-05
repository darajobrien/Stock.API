from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel

from app.config import get_settings
from app.utils.http import HttpClient


def _to_float(value: Optional[str]) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    cleaned = value.replace(',', '').replace('$', '').strip()
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


class InsiderTrade(BaseModel):
    symbol: str
    reporting_cik: Optional[str]
    transaction_date: datetime
    transaction_shares: Optional[float]
    transaction_price: Optional[float]
    insider_name: Optional[str]
    transaction_type: Optional[str]


class InsiderTradingService:
    """Retrieve insider trading activity for a given symbol."""

    BASE_URL = "https://financialmodelingprep.com/api/v4/insider-trading"

    def __init__(self, http_client: HttpClient) -> None:
        self._http = http_client
        self._settings = get_settings()

    async def get_recent_trades(self, symbol: str, limit: int = 20) -> List[InsiderTrade]:
        if not self._settings.insider_trading_api_key:
            raise RuntimeError("Insider trading API key is not configured.")

        params = {
            "symbol": symbol.upper(),
            "apikey": self._settings.insider_trading_api_key,
            "page": 0,
            "size": limit,
        }

        response = await self._http.get(self.BASE_URL, params=params)
        data = response.json()
        trades: List[InsiderTrade] = []
        for raw in data:
            try:
                trade = InsiderTrade(
                    symbol=raw.get("symbol", "").upper(),
                    reporting_cik=raw.get("cik"),
                    transaction_date=datetime.fromisoformat(raw.get("filingDate")),
                    transaction_shares=_to_float(raw.get("securitiesTransacted")),
                    transaction_price=_to_float(raw.get("price")),
                    insider_name=raw.get("insiderTradingName"),
                    transaction_type=raw.get("transactionType"),
                )
            except Exception:
                continue
            trades.append(trade)
        return trades

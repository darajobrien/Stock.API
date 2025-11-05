from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel

from app.config import get_settings
from app.utils.http import HttpClient


def _parse_amount(range_str: str) -> Optional[float]:
    cleaned = range_str.replace("$", "").replace(",", "").strip()
    if not cleaned:
        return None
    if "-" in cleaned:
        low, high = cleaned.split("-", 1)
        try:
            return (float(low) + float(high)) / 2
        except ValueError:
            return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def _parse_date(value: str) -> datetime:
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return datetime.strptime(value, "%Y-%m-%d")


class CongressionalTrade(BaseModel):
    symbol: str
    representative: Optional[str]
    party: Optional[str]
    transaction_date: datetime
    transaction_type: Optional[str]
    amount: Optional[float]


class CongressTradingService:
    """Retrieve congressional trading activity via the QuiverQuant compatible API."""

    BASE_URL = "https://api.quiverquant.com/beta/historical/congresstrading"

    def __init__(self, http_client: HttpClient) -> None:
        self._http = http_client
        self._settings = get_settings()

    async def get_recent_trades(self, symbol: str, limit: int = 25) -> List[CongressionalTrade]:
        if not self._settings.congress_trading_api_key:
            raise RuntimeError("Congress trading API key is not configured.")

        url = f"{self.BASE_URL}/{symbol.upper()}"
        headers = {"Authorization": f"Token {self._settings.congress_trading_api_key}"}
        response = await self._http.get(url, headers=headers)
        data = response.json()
        trades: List[CongressionalTrade] = []
        for raw in data[:limit]:
            try:
                trade = CongressionalTrade(
                    symbol=raw.get("Ticker", "").upper(),
                    representative=raw.get("Representative"),
                    party=raw.get("Party"),
                    transaction_date=_parse_date(raw.get("TransactionDate")),
                    transaction_type=raw.get("Transaction"),
                    amount=_parse_amount(raw.get("Range", "")) if raw.get("Range") else None,
                )
            except Exception:
                continue
            trades.append(trade)
        return trades

from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel

from app.config import get_settings
from app.utils.http import HttpClient


class Quote(BaseModel):
    symbol: str
    price: float
    open: Optional[float]
    high: Optional[float]
    low: Optional[float]
    previous_close: Optional[float]
    change_percent: Optional[float]


class MarketDataService:
    """Retrieve market data using the Alpha Vantage compatible API."""

    BASE_URL = "https://www.alphavantage.co/query"

    def __init__(self, http_client: HttpClient) -> None:
        self._http = http_client
        self._settings = get_settings()

    async def get_quote(self, symbol: str) -> Quote:
        if not self._settings.market_data_api_key:
            raise RuntimeError("Market data API key is not configured.")

        params = {
            "function": "GLOBAL_QUOTE",
            "symbol": symbol.upper(),
            "apikey": self._settings.market_data_api_key,
        }

        response = await self._http.get(self.BASE_URL, params=params)
        payload = response.json()
        quote = self._parse_quote(payload)
        if quote is None:
            raise ValueError(f"Quote for symbol '{symbol}' is unavailable.")
        return quote

    def _parse_quote(self, payload: Dict[str, Any]) -> Optional[Quote]:
        try:
            raw_quote = payload["Global Quote"]
        except KeyError:
            return None

        def to_float(value: Any) -> Optional[float]:
            if value is None:
                return None
            if isinstance(value, (int, float)):
                return float(value)
            value = str(value).strip()
            if not value:
                return None
            try:
                return float(value)
            except ValueError:
                return None

        return Quote(
            symbol=raw_quote.get("01. symbol", "").upper(),
            price=to_float(raw_quote.get("05. price", "0")) or 0.0,
            open=to_float(raw_quote.get("02. open", "")),
            high=to_float(raw_quote.get("03. high", "")),
            low=to_float(raw_quote.get("04. low", "")),
            previous_close=to_float(raw_quote.get("08. previous close", "")),
            change_percent=to_float(raw_quote.get("10. change percent", "").replace("%", "")),
        )

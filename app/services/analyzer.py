from __future__ import annotations

from datetime import datetime, timedelta
from statistics import mean
from typing import Dict, List

from pydantic import BaseModel

from app.services.congress import CongressTradingService, CongressionalTrade
from app.services.insider_trading import InsiderTradingService, InsiderTrade
from app.services.market_data import MarketDataService, Quote


class InsightScore(BaseModel):
    score: float
    rationale: str


class SymbolInsight(BaseModel):
    symbol: str
    latest_quote: Quote
    insider_trades: List[InsiderTrade]
    congressional_trades: List[CongressionalTrade]
    scores: Dict[str, InsightScore]
    overall_signal: str


class InsightAnalyzer:
    """Produce a simple buy/hold/sell insight by combining multiple data sources."""

    def __init__(
        self,
        market_data_service: MarketDataService,
        insider_service: InsiderTradingService,
        congress_service: CongressTradingService,
    ) -> None:
        self._market = market_data_service
        self._insider = insider_service
        self._congress = congress_service

    async def build_insight(self, symbol: str) -> SymbolInsight:
        quote = await self._market.get_quote(symbol)
        insider_trades = await self._insider.get_recent_trades(symbol)
        congress_trades = await self._congress.get_recent_trades(symbol)

        scores: Dict[str, InsightScore] = {}
        scores["insider_activity"] = self._score_insider_activity(insider_trades)
        scores["congress_activity"] = self._score_congress_activity(congress_trades)
        scores["price_momentum"] = self._score_price_momentum(quote)

        average_score = mean(score.score for score in scores.values())
        if average_score >= 0.5:
            signal = "buy"
        elif average_score <= -0.5:
            signal = "sell"
        else:
            signal = "hold"

        return SymbolInsight(
            symbol=symbol.upper(),
            latest_quote=quote,
            insider_trades=insider_trades,
            congressional_trades=congress_trades,
            scores=scores,
            overall_signal=signal,
        )

    def _score_insider_activity(self, trades: List[InsiderTrade]) -> InsightScore:
        recent_cutoff = datetime.utcnow() - timedelta(days=30)
        recent_trades = [trade for trade in trades if trade.transaction_date >= recent_cutoff]
        buy_trades = [
            trade
            for trade in recent_trades
            if "p" == (trade.transaction_type or "").lower()[:1]
            or "buy" in (trade.transaction_type or "").lower()
        ]
        sell_trades = [
            trade
            for trade in recent_trades
            if "s" == (trade.transaction_type or "").lower()[:1]
            or "sale" in (trade.transaction_type or "").lower()
            or "sell" in (trade.transaction_type or "").lower()
        ]

        score = 0.0
        if recent_trades:
            net = len(buy_trades) - len(sell_trades)
            score = net / max(len(recent_trades), 1)

        return InsightScore(
            score=score,
            rationale=(
                f"{len(buy_trades)} recent insider buys vs {len(sell_trades)} sells "
                f"over the last 30 days."
            ),
        )

    def _score_congress_activity(self, trades: List[CongressionalTrade]) -> InsightScore:
        recent_cutoff = datetime.utcnow() - timedelta(days=60)
        recent_trades = [trade for trade in trades if trade.transaction_date >= recent_cutoff]

        buy_trades = [
            trade
            for trade in recent_trades
            if "purchase" in (trade.transaction_type or "").lower()
            or "buy" in (trade.transaction_type or "").lower()
        ]
        sell_trades = [
            trade
            for trade in recent_trades
            if "sale" in (trade.transaction_type or "").lower()
            or "sell" in (trade.transaction_type or "").lower()
        ]

        score = 0.0
        net_amount = 0.0
        if recent_trades:
            net_amount = sum((trade.amount or 0.0) for trade in buy_trades) - sum((trade.amount or 0.0) for trade in sell_trades)
            score = max(min(net_amount / 1_000_000, 1.0), -1.0)

        return InsightScore(
            score=score,
            rationale=(
                f"Net congressional trade flow ${net_amount:,.0f} over the last 60 days "
                f"({len(buy_trades)} buys / {len(sell_trades)} sells)."
            ) if recent_trades else "No congressional trades in the last 60 days.",
        )

    def _score_price_momentum(self, quote: Quote) -> InsightScore:
        if quote.change_percent is None:
            return InsightScore(score=0.0, rationale="Insufficient intraday price data.")

        change = quote.change_percent / 100.0
        score = max(min(change * 5, 1.0), -1.0)
        rationale = f"Latest price change of {quote.change_percent:.2f}% implies a momentum score of {score:.2f}."
        return InsightScore(score=score, rationale=rationale)

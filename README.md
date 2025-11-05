# Stock.API

FastAPI service that surfaces live equity quotes, insider trading activity, and U.S. congressional trade disclosures.
The service aggregates those feeds into a lightweight "buy/hold/sell" insight so ChatGPT (or any other client)
can quickly judge whether the flow of information is favorable for a ticker.

## Features

- **Live quotes** powered by an Alpha Vantage compatible API (`GLOBAL_QUOTE`).
- **Corporate insider trades** from the Financial Modeling Prep insider-trading feed.
- **Congressional trades** from the QuiverQuant congressional trading feed.
- **Insight engine** that combines the data into a simple signal with supporting rationale.

## Getting started

### Prerequisites

- Python 3.10+
- API tokens for your data providers:
  - `MARKET_DATA_API_KEY` or `ALPHAVANTAGE_API_KEY`
  - `INSIDER_TRADING_API_KEY` or `FMP_API_KEY`
  - `CONGRESS_TRADING_API_KEY` or `QUIVER_API_KEY`

### Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file (or set environment variables directly) with your provider keys:

```bash
cp .env.example .env  # optional helper if you create one
```

Example `.env` snippet:

```
MARKET_DATA_API_KEY=your-alpha-vantage-key
INSIDER_TRADING_API_KEY=your-fmp-key
CONGRESS_TRADING_API_KEY=your-quiver-token
```

### Running the API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open http://localhost:8000/docs for the interactive Swagger UI.

## API overview

| Endpoint | Description |
| --- | --- |
| `GET /stocks/{symbol}/quote` | Latest quote snapshot. |
| `GET /insights/{symbol}/insider` | Recent insider trades. |
| `GET /insights/{symbol}/congress` | Recent congressional trades. |
| `GET /insights/{symbol}` | Aggregated signal combining all sources. |

All endpoints return `503 Service Unavailable` when their upstream API key is missing.

## Insight scoring

The `GET /insights/{symbol}` endpoint produces a JSON payload with:

- The latest quote snapshot
- Lists of insider and congressional trades
- Component scores for insider activity, congressional flow, and intraday momentum
- A final `overall_signal` of `buy`, `hold`, or `sell`

The scoring heuristics are intentionally simple so that downstream agents can layer on their own logic.
They can be extended independently by modifying `app/services/analyzer.py`.

## Development notes

- The HTTP clients share a single connection pool managed by FastAPI's lifespan hooks.
- Service classes are dependency-injected through FastAPI's dependency system so they are easy to mock in tests.
- All Pydantic models live alongside their service modules for clarity.

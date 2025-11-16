# MCP Server

This repository contains a small FastAPI-based microservice ("MCP Server") that exposes market data endpoints (ticker, ohlcv, orderbook, trades). It uses a pluggable `MarketService` backend (ccxt adapter is included), and an async Redis cache for short-term caching.

## Goals & approach

- Provide a thin HTTP API on top of a market data service (`MarketService`) so clients can request ticker, OHLCV, order book and recent trades.
- Keep the HTTP layer minimal: endpoints are GET-only and forward requests to the service layer, returning 502 on service errors.
- Use an async Redis client (`redis.asyncio`) to cache responses and share state across workers/processes.
- Use `ccxt` as the adapter to fetch market data from exchanges; the adapter is wrapped in `app/adapters/ccxt_adapter.py` and used by `app/services/market_service.py`.

## Repository layout

```
mcp_server/
├─ app/
│  ├─ api/v1/endpoints.py        # FastAPI routes (mounted at /api/v1)
│  ├─ cache/redis_cache.py       # async redis helper (init/get/set/close)
│  ├─ services/market_service.py # service that talks to adapters and cache
│  ├─ adapters/ccxt_adapter.py   # ccxt-based exchange wrapper
│  ├─ config.py                  # pydantic settings for env vars
│  └─ main.py                    # FastAPI app creation + startup/shutdown hooks
├─ requirements.txt
├─ run_server.sh
├─ Dockerfile
└─ tests/
```

## API Endpoints

All endpoints are mounted under the prefix `/api/v1` in `app/main.py`.

- GET `/` — Health check (returns `{ "status": "ok" }`).
- GET `/api/v1/ticker` — Query params: `symbol` (required), `exchange` (optional). Returns ticker data.
- GET `/api/v1/ohlcv` — Query params: `symbol` (required), `exchange` (optional), `timeframe` (default `1m`), `since` (opt, ms), `limit` (default 100).
- GET `/api/v1/orderbook` — Query params: `symbol` (required), `exchange` (optional), `limit` (default 50).
- GET `/api/v1/trades` — Query params: `symbol` (required), `exchange` (optional), `limit` (default 50).

Example (ticker):

```bash
curl 'http://localhost:8000/api/v1/ticker?symbol=BTC%2FUSDT&exchange=binance'
```

Notes:
- Errors from the service layer are returned as HTTP 502 (Bad Gateway) with the exception string in the `detail` field.
- The API is synchronous from the client's point-of-view but implemented with async handlers.

## Configuration / Environment variables

Configuration is centralized in `app/config.py` (Pydantic `Settings`) — the important values are:

- `REDIS_HOST` (default: `localhost`)
- `REDIS_PORT` (default: `6379`)
- `REDIS_DB` (default: `0`)
- `REDIS_URL` (default: `redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}`)
- `DEFAULT_EXCHANGE` (default: `binance`)

When running locally, you can export these env vars, or set them in your process manager / Docker compose.

## Requirements

The project requires Python 3.13 (developed with that runtime). Key Python dependencies are recorded in `requirements.txt` and include:

- fastapi
- uvicorn[standard]
- ccxt
- redis (redis-py, for `redis.asyncio`)
- aioredis (note: present historically; code uses `redis.asyncio`) 

Install requirements into a virtual environment (example using the repo root):

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If you have a project-specific virtualenv as in the original environment (`menv`), use that python's `-m pip install -r requirements.txt` instead.

## Running the server (development)

There are two convenient ways to run in development mode (reload on file change):

1) run_script (provided):

```bash
./run_server.sh
# (script wraps uvicorn; make executable if needed: chmod +x run_server.sh)
```

2) uvicorn directly with your venv python:

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Before starting, ensure Redis is reachable at the configured `REDIS_URL` (or start a local Redis instance or Docker container). Example using Docker:

```bash
docker run -p 6379:6379 -d --name redis redis:7
```

## Docker / Production

- A `Dockerfile` and a `docker-compose.yml` placeholder exist to containerize the service. In production you should:
	- provide a managed Redis instance (or separate container in compose)
	- configure environment variables securely (secrets manager / env file)
	- run behind a reverse proxy / load balancer

## Tests

Unit tests live in `tests/unit/`. Run them with pytest (the project has `pytest` and `pytest-asyncio` in requirements):

```bash
python -m pytest -q
```

## Troubleshooting

- ModuleNotFoundError: No module named 'redis' — install dependencies as shown above (make sure you're using the same Python interpreter / virtualenv used to run the server).
- IndentationError or SyntaxError — ensure files saved with consistent indentation. Tools like `python -m py_compile <file>` detect syntax problems.
- If endpoints return 502, inspect logs for exceptions raised by `MarketService` or the adapter (`app/services/market_service.py` and `app/adapters/ccxt_adapter.py`).

## Assumptions made while working on the project

- The `MarketService` returns awaitable/async methods (`get_ticker`, `get_ohlcv`, `get_order_book`, `get_trades`) and handles any exchange-specific normalization.
- Redis is used purely as a short-term caching layer without complex serialization requirements (JSON storage is used in `app/cache/redis_cache.py`).
- The code is intended for a developer environment; production hardening (timeouts, retries, rate limiting, auth) will be necessary before exposing this service publicly.

## Next improvements (suggested)

- Add OpenAPI response schemas / Pydantic models for the endpoints to improve documentation and validation.
- Add end-to-end tests that spin up a test Redis and mock CCXT responses.
- Add graceful retry/backoff around external exchange calls (tenacity is in requirements for this reason).
- Add CI pipeline steps: install, lint, test, and build Docker image.

---

If you want, I can also:
- add example response schemas to the endpoints (Pydantic models),
- add short curl-based smoke tests, or
- generate a small `docker-compose.yml` example wiring Redis and the service for local testing.



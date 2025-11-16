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

# MCP Server

A compact FastAPI microservice that exposes market data endpoints (ticker, OHLCV, orderbook, trades) backed by a pluggable `MarketService` and an async Redis cache.

This README documents project structure, how to set up and run locally, configuration env vars, API details, schema types, testing, known compatibility notes, and assumptions made during development.

## Quick summary

- Base URL (dev): http://localhost:8000
- API prefix: `/api/v1`
- Key features:
	- FastAPI endpoints that call an async `MarketService` (ccxt adapter)
	- Async Redis caching (`redis.asyncio`) in `app/cache/redis_cache.py`
	- Pydantic schemas in `app/schemas.py` used for validation and docs

## Repository layout

```
mcp_server/
├─ app/
│  ├─ api/v1/endpoints.py        # FastAPI routes (mounted at /api/v1)
│  ├─ cache/redis_cache.py       # async redis helper (init/get/set/close)
│  ├─ services/market_service.py # business logic, caching orchestration
│  ├─ adapters/ccxt_adapter.py   # ccxt wrapper to fetch exchange data
│  ├─ config.py                  # pydantic settings and env defaults
│  ├─ schemas.py                 # Pydantic response/request schemas
	│  └─ main.py                   # FastAPI app, startup/shutdown hooks
├─ requirements.txt
├─ run_server.sh                  # convenience script to start uvicorn
├─ Dockerfile
├─ docker-compose.yml
└─ tests/unit/                    # unit tests
```

## API endpoints

All endpoints are GET and mounted at `/api/v1`.

- GET `/` — Health check. Returns: `{ "status": "ok" }`.

- GET `/api/v1/ticker`
	- Query params: `symbol` (required, e.g. `BTC/USDT`), `exchange` (optional, e.g. `binance`)
	- Returns ticker object for the symbol (see `app/schemas.py` -> `TickerModel`).

- GET `/api/v1/ohlcv`
	- Query params: `symbol` (required), `exchange` (optional), `timeframe` (default `1m`), `since` (optional, ms epoch), `limit` (default 100)
	- Returns OHLCV list (see `OHLCVModel`).

- GET `/api/v1/orderbook`
	- Query params: `symbol` (required), `exchange` (optional), `limit` (default 50)
	- Returns order book (see `OrderBookModel`).

- GET `/api/v1/trades`
	- Query params: `symbol` (required), `exchange` (optional), `limit` (default 50)
	- Returns recent trades (see `TradeModel` / `TradesModel`).

Example curl (ticker):

```bash
curl 'http://localhost:8000/api/v1/ticker?symbol=BTC%2FUSDT&exchange=binance'
```

Error behavior
- If the service layer raises an exception, endpoints return HTTP 502 with the exception message in `detail`.

## Schemas

Pydantic models are declared in `app/schemas.py`. Key models include:

- `TickerModel` — fields like symbol, timestamp, last, bid, ask, baseVolume, etc.
- `OHLCVModel` — list of OHLCV arrays: `[timestamp, open, high, low, close, volume]`.
- `OrderBookModel` — `bids`, `asks`, timestamp.
- `TradeModel` / `TradesModel` — individual trades and lists.

These schemas are used to standardize API outputs and appear in OpenAPI docs available at `/docs` when the app runs.

## Configuration (env vars)

Configuration lives in `app/config.py` (Pydantic `Settings`). Important env vars and defaults:

- `REDIS_HOST` (default: `localhost`)
- `REDIS_PORT` (default: `6379`)
- `REDIS_DB` (default: `0`)
- `REDIS_URL` (default: `redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}`)
- `DEFAULT_EXCHANGE` (default: `binance`) — used when the `exchange` query param is omitted.

Set them in your shell or in your container orchestration before running the server.

## Requirements and compatibility

Project dependencies are in `requirements.txt`. Key ones:

- fastapi
- uvicorn[standard]
- ccxt
- redis (redis-py) — used via `redis.asyncio`
- aioredis (historical; the code uses `redis.asyncio`)
- tenacity
- httpx
- pytest, pytest-asyncio (tests)

Compatibility note (important):
- Tests in this repo use `httpx.AsyncClient(app=app, ...)` which relies on older httpx API behavior. Newer httpx releases (0.28+) removed the `app=` kwarg. If you run tests and see failures like:
	`TypeError: AsyncClient.__init__() got an unexpected keyword argument 'app'`
	then either pin `httpx` to an older version (for example `httpx==0.23.3`) or update tests to use a modern ASGI testing approach.

Recommended quick install (project venv called `menv` in this repo):

```bash
# from repo root
python -m venv menv
source menv/bin/activate
python -m pip install -r requirements.txt
```

If you prefer to pin `httpx` to a compatible version, add `httpx==0.23.3` to `requirements.txt` and reinstall.

## Run locally (development)

1) Start Redis (local) if you don't have one already:

```bash
docker run -p 6379:6379 -d --name redis redis:7
```

2) Start the app using the convenience script or uvicorn:

```bash
./run_server.sh
# or
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000/docs` for the interactive OpenAPI UI.

## Tests

Run unit tests from project root so `app` is importable:

```bash
# ensure venv is activated and deps installed
python -m pytest -q tests/unit
```

If you hit the `AsyncClient(..., app=app)` TypeError, either pin `httpx` to a compatible version as noted above or update tests to use an ASGI transport / Lifespan manager.

## Docker

This repo contains a `Dockerfile` and `docker-compose.yml`. Typical local compose usage:

```bash
docker-compose up --build
```

Ensure the compose file wires a Redis service and sets any required env vars (or use external Redis and set `REDIS_URL`).

## Troubleshooting

- ModuleNotFoundError: No module named 'redis' — install requirements in the same Python environment used to run uvicorn.
- Pydantic model errors — ensure attributes in `app/config.py` are properly typed (non-field attributes should be annotated with `ClassVar`).
- IndentationError / SyntaxError — run `python -m py_compile <file>` to find the syntax issue.
- Httpx AsyncClient TypeError — see compatibility note above.

## Assumptions and design notes

- `MarketService` methods are async and return exchange-normalized data. The service orchestrates fetching data from the `CCXTAdapter`, caching in Redis, and returning structured responses.
- Redis is used for short-term caching of responses (JSON serialized) to reduce external exchange calls.
- OpenAPI schemas are provided via `app/schemas.py` to document response shapes.
- The project is primarily a developer-facing service; production hardening (authentication, rate limiting, connection pooling, monitoring) is out-of-scope for this repository.

## Where to look next

- `app/services/market_service.py` — caching and orchestration logic.
- `app/adapters/ccxt_adapter.py` — exchange-layer implementation.
- `app/cache/redis_cache.py` — Redis client helpers (init/get/set/close).
- `tests/unit/` — examples of how the endpoints and adapters are exercised in tests.

---

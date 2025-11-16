from typing import Any, Dict, Optional, List
from app.adapters.ccxt_adapter import CCXTAdapter
from app.cache.redis_cache import get as redis_get, set as redis_set
from app.config import settings, ExchangeEnum
from app.utils.errors import ExchangeNotSupportedError


class MarketService:
    """
    Orchestrates data retrieval from CCXT with caching on Redis.
    Supports:
      - ticker
      - ohlcv
      - orderbook
      - trades
    """

    def __init__(self, exchange: Optional[str] = None):
        exch = exchange or settings.DEFAULT_EXCHANGE.value
        # normalize to string
        if isinstance(exch, ExchangeEnum):
            exch = exch.value
        if exch not in settings.SUPPORTED_EXCHANGES:
            raise ExchangeNotSupportedError(f"Exchange '{exch}' is not supported.")
        self.exchange = exch


    # ----------------------------------------------------------------------
    #   TICKER
    # ----------------------------------------------------------------------
    async def get_ticker(self, symbol: str) -> Dict[str, Any]:
        cache_key = f"ticker:{self.exchange}:{symbol}"
        cached = await redis_get(cache_key)

        if cached:
            return {"source": "cache", "data": cached}

        adapter = CCXTAdapter(self.exchange)
        try:
            ticker = await adapter.fetch_ticker(symbol)
        finally:
            await adapter.close()

        await redis_set(cache_key, ticker, ttl=2)
        return {"source": "exchange", "data": ticker}

    # ----------------------------------------------------------------------
    #   OHLCV
    # ----------------------------------------------------------------------
    async def get_ohlcv(
        self,
        symbol: str,
        timeframe: str = "1m",
        since: Optional[int] = None,
        limit: int = 100,
    ) -> Dict[str, Any]:

        cache_key = f"ohlcv:{self.exchange}:{symbol}:{timeframe}:{since}:{limit}"
        cached = await redis_get(cache_key)

        if cached:
            return {"source": "cache", "data": cached}

        adapter = CCXTAdapter(self.exchange)
        try:
            ohlcv = await adapter.fetch_ohlcv(
                symbol, timeframe=timeframe, since=since, limit=limit
            )
        finally:
            await adapter.close()

        await redis_set(cache_key, ohlcv, ttl=60)
        return {"source": "exchange", "data": ohlcv}

    # ----------------------------------------------------------------------
    #   ORDERBOOK
    # ----------------------------------------------------------------------
    async def get_orderbook(self, symbol: str, limit: int = 50) -> Dict[str, Any]:
        cache_key = f"orderbook:{self.exchange}:{symbol}:{limit}"
        cached = await redis_get(cache_key)

        if cached:
            return {"source": "cache", "data": cached}

        adapter = CCXTAdapter(self.exchange)
        try:
            orderbook = await adapter.fetch_order_book(symbol, limit=limit)
        finally:
            await adapter.close()

        await redis_set(cache_key, orderbook, ttl=1)
        return {"source": "exchange", "data": orderbook}

    # ----------------------------------------------------------------------
    #   TRADES
    # ----------------------------------------------------------------------
    async def get_trades(self, symbol: str, limit: int = 50) -> Dict[str, Any]:
        cache_key = f"trades:{self.exchange}:{symbol}:{limit}"
        cached = await redis_get(cache_key)

        if cached:
            return {"source": "cache", "data": cached}

        adapter = CCXTAdapter(self.exchange)
        try:
            trades = await adapter.fetch_trades(symbol, limit=limit)
        finally:
            await adapter.close()

        await redis_set(cache_key, trades, ttl=2)
        return {"source": "exchange", "data": trades}

import ccxt.async_support as ccxt
from typing import Any, List, Optional, Dict

from app.utils.retries import retry_on_transient
from app.utils.errors import AdapterError


class CCXTAdapter:
    """
    Adapter that wraps CCXT async functions and applies retry logic.
    Handles:
      - ticker
      - ohlcv
      - orderbook
      - trades
    """

    def __init__(self, exchange_id: str = "binance", api_key: Optional[str] = None, secret: Optional[str] = None):
        if not hasattr(ccxt, exchange_id):
            raise AdapterError(f"Exchange '{exchange_id}' not supported", retryable=False)

        self.exchange_id = exchange_id
        exchange_cls = getattr(ccxt, exchange_id)

        self._exchange = exchange_cls({
            "apiKey": api_key,
            "secret": secret,
            "enableRateLimit": True,
        })

    # ---------------------
    #   TICKER
    # ---------------------
    @retry_on_transient
    async def fetch_ticker(self, symbol: str) -> Dict[str, Any]:
        try:
            return await self._exchange.fetch_ticker(symbol)
        except Exception as e:
            raise AdapterError(str(e), retryable=True)

    # ---------------------
    #   OHLCV
    # ---------------------
    @retry_on_transient
    async def fetch_ohlcv(
        self,
        symbol: str,
        timeframe: str = "1m",
        since: Optional[int] = None,
        limit: int = 100,
    ) -> List[List[Any]]:
        try:
            return await self._exchange.fetch_ohlcv(symbol, timeframe=timeframe, since=since, limit=limit)
        except Exception as e:
            raise AdapterError(str(e), retryable=True)

    # ---------------------
    #   ORDER BOOK
    # ---------------------
    @retry_on_transient
    async def fetch_order_book(self, symbol: str, limit: int = 50) -> Dict[str, Any]:
        try:
            return await self._exchange.fetch_order_book(symbol, limit=limit)
        except Exception as e:
            raise AdapterError(str(e), retryable=True)

    # ---------------------
    #   TRADES
    # ---------------------
    @retry_on_transient
    async def fetch_trades(self, symbol: str, limit: int = 50) -> List[Dict[str, Any]]:
        try:
            return await self._exchange.fetch_trades(symbol, limit=limit)
        except Exception as e:
            raise AdapterError(str(e), retryable=True)

    # ---------------------
    #   CLOSE ADAPTER
    # ---------------------
    async def close(self):
        try:
            await self._exchange.close()
        except Exception:
            pass

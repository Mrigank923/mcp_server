import pytest
import pytest_asyncio
from app.adapters.ccxt_adapter import CCXTAdapter


@pytest.mark.asyncio
async def test_fetch_ticker_monkeypatch(monkeypatch):
	async def fake_fetch_ticker(self, symbol):
		return {"symbol": symbol, "last": 12345}


	monkeypatch.setattr(CCXTAdapter, 'fetch_ticker', fake_fetch_ticker)
	adapter = CCXTAdapter('binance')
	r = await adapter.fetch_ticker('BTC/USDT')
	assert r['last'] == 12345
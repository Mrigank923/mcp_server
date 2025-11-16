import pytest
from httpx import AsyncClient
from app.main import app
from unittest.mock import patch


@pytest.mark.asyncio
async def test_ticker_endpoint(monkeypatch):
    async def fake_get_ticker(self, symbol):
        return {"source": "exchange", "data": {"symbol": symbol, "last": 999}}


    with patch('app.services.market_service.MarketService.get_ticker', new=fake_get_ticker):
        async with AsyncClient(app=app, base_url="http://test") as ac:
            r = await ac.get('/api/v1/ticker?symbol=BTC/USDT')
        assert r.status_code == 200
        body = r.json()
        assert body['data']['last'] == 999


@pytest.mark.asyncio
async def test_orderbook_endpoint():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        resp = await ac.get("/api/v1/orderbook", params={"symbol": "BTC/USDT"})
    assert resp.status_code == 200
    data = resp.json()
    assert "bids" in data
    assert "asks" in data


@pytest.mark.asyncio
async def test_trades_endpoint():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        resp = await ac.get("/api/v1/trades", params={"symbol": "BTC/USDT"})
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
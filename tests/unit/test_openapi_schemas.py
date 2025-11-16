import pytest
from httpx import AsyncClient
from unittest.mock import patch
from app.main import app

@pytest.mark.asyncio
async def test_ticker_schema_matches():
    fake_ticker = {
        "symbol": "BTC/USDT",
        "last": 1000.5,
        "bid": 999.0,
        "ask": 1001.0,
        "timestamp": 1690000000000,
        "info": {}
    }

    async def fake_get_ticker(self, symbol):
        return {"source": "exchange", "data": fake_ticker}

    with patch("app.services.market_service.MarketService.get_ticker", new=fake_get_ticker):
        async with AsyncClient(app=app, base_url="http://test") as ac:
            r = await ac.get("/api/v1/ticker", params={"symbol": "BTC/USDT"})
            assert r.status_code == 200
            body = r.json()
            assert body["symbol"] == "BTC/USDT"
            assert "last" in body

@pytest.mark.asyncio
async def test_trades_schema_matches():
    fake_trades = [{"id": "1", "price": 100.0, "amount": 0.1}]
    async def fake_get_trades(self, symbol, limit=50):
        return {"source": "exchange", "data": fake_trades}

    with patch("app.services.market_service.MarketService.get_trades", new=fake_get_trades):
        async with AsyncClient(app=app, base_url="http://test") as ac:
            r = await ac.get("/api/v1/trades", params={"symbol": "BTC/USDT"})
            assert r.status_code == 200
            body = r.json()
            assert "trades" in body
            assert isinstance(body["trades"], list)

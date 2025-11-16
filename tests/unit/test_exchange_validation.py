import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_invalid_exchange_returns_422_or_400():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # FastAPI will reject invalid enum value with 422
        r = await ac.get("/api/v1/ticker", params={"exchange": "unsupported-ex", "symbol": "BTC/USDT"})
        assert r.status_code in (400, 422)

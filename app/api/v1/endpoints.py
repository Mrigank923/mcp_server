from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from app.services.market_service import MarketService
from app.config import ExchangeEnum
from app import schemas

router = APIRouter()


@router.get('/ticker', response_model=schemas.TickerModel)
async def ticker(
    exchange: Optional[ExchangeEnum] = Query(None),
    symbol: str = Query(..., min_length=3)
):
    exch = exchange.value if exchange else None
    try:
        svc = MarketService(exch)
        result = await svc.get_ticker(symbol)
        # result is {"source": "...", "data": {...}}
        return result["data"]
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.get('/ohlcv', response_model=schemas.OHLCVModel)
async def ohlcv(
    exchange: Optional[ExchangeEnum] = Query(None),
    symbol: str = Query(..., min_length=3),
    timeframe: str = Query('1m'),
    since: Optional[int] = Query(None),
    limit: int = Query(100, ge=1, le=1000)
):
    exch = exchange.value if exchange else None
    try:
        svc = MarketService(exch)
        result = await svc.get_ohlcv(symbol, timeframe=timeframe, since=since, limit=limit)
        return {"ohlcv": result["data"]}
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.get('/orderbook', response_model=schemas.OrderBookModel)
async def orderbook(
    exchange: Optional[ExchangeEnum] = Query(None),
    symbol: str = Query(..., min_length=3),
    limit: int = Query(50, ge=1, le=500)
):
    exch = exchange.value if exchange else None
    try:
        svc = MarketService(exch)
        result = await svc.get_orderbook(symbol, limit=limit)
        return result["data"]
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.get('/trades', response_model=schemas.TradesModel)
async def trades(
    exchange: Optional[ExchangeEnum] = Query(None),
    symbol: str = Query(..., min_length=3),
    limit: int = Query(50, ge=1, le=500)
):
    exch = exchange.value if exchange else None
    try:
        svc = MarketService(exch)
        result = await svc.get_trades(symbol, limit=limit)
        return {"trades": result["data"]}
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

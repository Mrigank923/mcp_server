from fastapi import APIRouter, Query, HTTPException
from app.services.market_service import MarketService
from typing import Optional


router = APIRouter()


@router.get('/ticker')
async def ticker(exchange: Optional[str] = Query(None), symbol: str = Query(...)):
    svc = MarketService(exchange)
    try:
        result = await svc.get_ticker(symbol)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
    return result


@router.get('/ohlcv')
async def ohlcv(exchange: Optional[str] = Query(None), symbol: str = Query(...), timeframe: str = Query('1m'), since: Optional[int] = Query(None), limit: int = Query(100)):
    svc = MarketService(exchange)
    try:
        result = await svc.get_ohlcv(symbol, timeframe=timeframe, since=since, limit=limit)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
    return result


@router.get('/orderbook')
async def orderbook(
    exchange: Optional[str] = Query(None),
    symbol: str = Query(...),
    limit: int = Query(50)
):
    svc = MarketService(exchange)
    try:
        result = await svc.get_order_book(symbol, limit)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
    return result


@router.get('/trades')
async def trades(
    exchange: Optional[str] = Query(None),
    symbol: str = Query(...),
    limit: int = Query(50)
):
    svc = MarketService(exchange)
    try:
        result = await svc.get_trades(symbol, limit)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
    return result

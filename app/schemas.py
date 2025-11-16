from typing import List, Optional, Any
from pydantic import BaseModel


class TickerModel(BaseModel):
    symbol: Optional[str]
    timestamp: Optional[int]
    datetime: Optional[str]
    high: Optional[float]
    low: Optional[float]
    bid: Optional[float]
    ask: Optional[float]
    last: Optional[float]
    baseVolume: Optional[float]
    quoteVolume: Optional[float]
    info: Optional[Any] = None


class OHLCVModel(BaseModel):
    # Represented as a list of lists: [timestamp, open, high, low, close, volume]
    ohlcv: List[List[float]]


class OrderBookModel(BaseModel):
    bids: List[List[float]]
    asks: List[List[float]]
    timestamp: Optional[int]
    datetime: Optional[str]
    nonce: Optional[int]


class TradeModel(BaseModel):
    id: Optional[str]
    timestamp: Optional[int]
    datetime: Optional[str]
    symbol: Optional[str]
    price: Optional[float]
    amount: Optional[float]
    info: Optional[Any] = None


class TradesModel(BaseModel):
    trades: List[TradeModel]

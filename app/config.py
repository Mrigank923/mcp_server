import os
from pydantic import BaseModel
from enum import Enum
from typing import ClassVar, Set


class ExchangeEnum(str, Enum):
    BINANCE = "binance"
    OKX = "okx"
    COINBASEPRO = "coinbasepro"
    KRAKEN = "kraken"


class Settings(BaseModel):
    # Redis
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB: int = int(os.getenv("REDIS_DB", 0))
    REDIS_URL: str = os.getenv(
        "REDIS_URL",
        f"redis://{os.getenv('REDIS_HOST', 'localhost')}:{os.getenv('REDIS_PORT', 6379)}/{os.getenv('REDIS_DB', 0)}"
    )

    # CCXT
    CCXT_RATE_LIMIT: bool = True

   # Default exchange for endpoints
    DEFAULT_EXCHANGE: ExchangeEnum = ExchangeEnum.BINANCE

    # Supported exchanges (for validation)
    SUPPORTED_EXCHANGES: ClassVar[Set[str]] = {e.value for e in ExchangeEnum}

    class Config:
        arbitrary_types_allowed = True


settings = Settings()

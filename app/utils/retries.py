from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from asyncio import TimeoutError
import aiohttp
import ccxt


# Retry configuration
RETRY_STOP = stop_after_attempt(4)  # max 4 attempts
RETRY_WAIT = wait_exponential(multiplier=0.5, min=0.5, max=10)  # exponential backoff


# Transient errors where retry makes sense
TRANSIENT_ERRORS = (
    TimeoutError,
    aiohttp.ClientError,
    ccxt.NetworkError,
    ccxt.ExchangeNotAvailable,
    ccxt.RequestTimeout,
)


# Retry decorator usable for adapter calls (ticker, trades, etc.)
retry_on_transient = retry(
    reraise=True,
    stop=RETRY_STOP,
    wait=RETRY_WAIT,
    retry=retry_if_exception_type(TRANSIENT_ERRORS),
)

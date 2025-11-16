import json
import redis.asyncio as redis_async

from app.config import settings


redis_client: redis_async.Redis | None = None


async def init_redis():
    """Initialize the Redis client once."""
    global redis_client
    if redis_client is None:
        redis_client = redis_async.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return redis_client


async def close_redis():
    """Close Redis connection gracefully."""
    global redis_client
    if redis_client:
        await redis_client.close()
        redis_client = None


async def get(key: str):
    """Get a value from Redis."""
    client = await init_redis()
    try:
        data = await client.get(key)
        return json.loads(data) if data else None
    except Exception:
        return None


async def set(key: str, value, ttl: int = 5):
    """Store a value in Redis with optional TTL."""
    client = await init_redis()
    try:
        await client.set(key, json.dumps(value), ex=ttl)
    except Exception:
        pass

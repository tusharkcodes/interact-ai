import redis.asyncio as redis

from app.core.config import settings

redis_client = redis.from_url(
    settings.REDIS_URL,
    decode_responses=True,
)


async def redis_set(
    key: str,
    value: str,
    expire: int | None = 600
) -> bool:
    """Store a value in Redis."""
    return await redis_client.set(
        key,
        value,
        ex=expire
    )


async def redis_get(key: str) -> str | None:
    """Retrieve a value from Redis."""
    return await redis_client.get(key)


async def redis_delete(key: str) -> int:
    """Delete a Redis key."""
    return await redis_client.delete(key)


async def close_redis():
    await redis_client.aclose()

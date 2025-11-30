"""Redis client configuration and connection management."""
import redis.asyncio as redis
from typing import Optional

from app.core.config import settings


class RedisClient:
    """Redis client wrapper for async operations."""
    
    _client: Optional[redis.Redis] = None
    
    @classmethod
    async def get_client(cls) -> redis.Redis:
        """Get or create Redis client instance."""
        if cls._client is None:
            cls._client = await redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
                max_connections=10,
            )
        return cls._client
    
    @classmethod
    async def close(cls):
        """Close Redis connection."""
        if cls._client:
            await cls._client.close()
            cls._client = None


async def get_redis() -> redis.Redis:
    """Dependency to get Redis client."""
    return await RedisClient.get_client()

"""
Redis cache client for caching API responses
"""
import json
import logging
from typing import Optional, Any, List
from datetime import timedelta
import redis.asyncio as redis

logger = logging.getLogger(__name__)


class RedisCache:
    """Async Redis cache client"""

    def __init__(self, redis_url: str):
        self.redis_url = redis_url
        self.client: Optional[redis.Redis] = None

    async def connect(self):
        """Establish connection to Redis"""
        try:
            self.client = await redis.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            # Test connection
            await self.client.ping()
            logger.info("Successfully connected to Redis")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {str(e)}")
            raise

    async def close(self):
        """Close Redis connection"""
        if self.client:
            await self.client.close()
            logger.info("Redis connection closed")

    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache

        Args:
            key: Cache key

        Returns:
            Cached value or None
        """
        try:
            value = await self.client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Error getting key {key} from cache: {str(e)}")
            return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> bool:
        """
        Set value in cache

        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds

        Returns:
            Success status
        """
        try:
            json_value = json.dumps(value, default=str)
            if ttl:
                await self.client.setex(key, ttl, json_value)
            else:
                await self.client.set(key, json_value)
            return True
        except Exception as e:
            logger.error(f"Error setting key {key} in cache: {str(e)}")
            return False

    async def delete(self, key: str) -> bool:
        """
        Delete key from cache

        Args:
            key: Cache key

        Returns:
            Success status
        """
        try:
            await self.client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Error deleting key {key} from cache: {str(e)}")
            return False

    async def delete_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern

        Args:
            pattern: Key pattern (e.g., "stock:*")

        Returns:
            Number of keys deleted
        """
        try:
            keys = []
            async for key in self.client.scan_iter(match=pattern):
                keys.append(key)

            if keys:
                return await self.client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"Error deleting pattern {pattern} from cache: {str(e)}")
            return 0

    async def exists(self, key: str) -> bool:
        """
        Check if key exists

        Args:
            key: Cache key

        Returns:
            True if exists
        """
        try:
            return await self.client.exists(key) > 0
        except Exception as e:
            logger.error(f"Error checking existence of key {key}: {str(e)}")
            return False

    async def flush_db(self) -> bool:
        """
        Clear all data from current database

        Returns:
            Success status
        """
        try:
            await self.client.flushdb()
            logger.info("Redis database flushed")
            return True
        except Exception as e:
            logger.error(f"Error flushing database: {str(e)}")
            return False

    async def increment(self, key: str, amount: int = 1) -> int:
        """
        Increment counter

        Args:
            key: Cache key
            amount: Amount to increment

        Returns:
            New value
        """
        try:
            return await self.client.incrby(key, amount)
        except Exception as e:
            logger.error(f"Error incrementing key {key}: {str(e)}")
            return 0

    async def expire(self, key: str, ttl: int) -> bool:
        """
        Set expiration on key

        Args:
            key: Cache key
            ttl: Time to live in seconds

        Returns:
            Success status
        """
        try:
            return await self.client.expire(key, ttl)
        except Exception as e:
            logger.error(f"Error setting expiration on key {key}: {str(e)}")
            return False

    async def get_ttl(self, key: str) -> int:
        """
        Get remaining TTL for key

        Args:
            key: Cache key

        Returns:
            TTL in seconds, -1 if no expiration, -2 if key doesn't exist
        """
        try:
            return await self.client.ttl(key)
        except Exception as e:
            logger.error(f"Error getting TTL for key {key}: {str(e)}")
            return -2

    async def set_hash(self, name: str, mapping: dict, ttl: Optional[int] = None) -> bool:
        """
        Set hash field values

        Args:
            name: Hash name
            mapping: Dictionary of field-value pairs
            ttl: Optional expiration time

        Returns:
            Success status
        """
        try:
            await self.client.hset(name, mapping=mapping)
            if ttl:
                await self.client.expire(name, ttl)
            return True
        except Exception as e:
            logger.error(f"Error setting hash {name}: {str(e)}")
            return False

    async def get_hash(self, name: str) -> Optional[dict]:
        """
        Get all hash fields

        Args:
            name: Hash name

        Returns:
            Dictionary of field-value pairs
        """
        try:
            return await self.client.hgetall(name)
        except Exception as e:
            logger.error(f"Error getting hash {name}: {str(e)}")
            return None

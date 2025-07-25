"""
redis_client.py

Asynchronous Redis client connection handler using redis.asyncio.

This module defines a RedisClient class for interacting with a Redis store
(ideal for Upstash or other cloud-based Redis providers). It supports basic
Redis operations including get, set, delete, and expiration management.

The Redis URL is loaded from a `.env` file or passed in explicitly.

Exports:
- redis_client: A singleton instance of RedisClient used throughout the app.
"""

import os
import certifi
import redis.asyncio as redis
from typing import Optional, Any
from dotenv import load_dotenv

# Load environment variables from .env file
dotenv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.env'))
load_dotenv(dotenv_path)

class RedisClient:
    """
    A lightweight asynchronous Redis client wrapper.
    Uses `redis.asyncio` for non-blocking I/O with Redis.

    Attributes:
        url (str): Redis connection URL.
        client (redis.Redis): Redis client instance.
    """

    def __init__(self, url: Optional[str] = None):
        """
        Initialize the Redis client with a secure connection.

        Args:
            url (Optional[str]): Redis connection URL. If not provided,
                                 it is loaded from the REDIS_URL environment variable.

        Raises:
            ValueError: If no URL is available.
        """
        self.url: Optional[str] = url or os.getenv("REDIS_URL")
        print(f"Using Redis URL: {self.url}")
        if not self.url:
            raise ValueError("REDIS_URL environment variable not set.")

        # Create a Redis client with SSL verification
        self.client: redis.Redis = redis.from_url(
            self.url,
            ssl_cert_reqs='required',
            ssl_ca_certs=certifi.where(),
            decode_responses=True  # Automatically decode to UTF-8 strings
        )

    async def set(self, key: str, value: Any, ex: Optional[int] = None) -> bool:
        """
        Set a key-value pair in Redis.

        Args:
            key (str): The Redis key.
            value (Any): The value to store (will be stringified).
            ex (Optional[int]): Expiration time in seconds.

        Returns:
            bool: True if successful.
        """
        return await self.client.set(key, value, ex=ex)

    async def get(self, key: str) -> Optional[str]:
        """
        Retrieve the value of a key.

        Args:
            key (str): The Redis key.

        Returns:
            Optional[str]: The value as a string, or None if not found.
        """
        return await self.client.get(key)

    async def delete(self, key: str) -> int:
        """
        Delete a key from Redis.

        Args:
            key (str): The Redis key.

        Returns:
            int: Number of keys deleted (0 or 1).
        """
        return await self.client.delete(key)

    async def exists(self, key: str) -> bool:
        """
        Check if a key exists.

        Args:
            key (str): The Redis key.

        Returns:
            bool: True if the key exists, False otherwise.
        """
        return await self.client.exists(key) > 0

    async def expire(self, key: str, ttl: int) -> bool:
        """
        Set a TTL (time-to-live) for a key.

        Args:
            key (str): The Redis key.
            ttl (int): Expiration time in seconds.

        Returns:
            bool: True if the TTL was set successfully.
        """
        return await self.client.expire(key, ttl)

    async def incr(self, key: str) -> int:
      """
      Increment the integer value of a key by one.

      Args:
          key (str): The Redis key.

      Returns:
          int: The new value after increment.
      """
      return await self.client.incr(key)


    async def lrange(self, key: str, start: int, end: int) -> list[str]:
      """
      Get a range of elements from a Redis list.

      Args:
          key (str): Redis list key.
          start (int): Start index.
          end (int): End index.

      Returns:
          List[str]: List of string elements.
      """
      return await self.client.lrange(key, start, end)


    async def close(self) -> None:
        """
        Cleanly close the Redis connection.
        """
        await self.client.close()

# Singleton RedisClient instance to be reused across the app
redis_client = RedisClient()

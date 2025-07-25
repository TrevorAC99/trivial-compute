"""
session_service.py

This module provides the SessionService class for managing game session data
stored in Redis with JSON serialization.

Features include:
- Creating, retrieving, updating, and deleting session data
- Handling session expiration (TTL)
- Updating individual session fields or appending to list fields
- Checking existence and listing all active sessions

It uses an async Redis client (`redis_client`) for interaction with Redis.
"""

from typing import Optional, Dict, Any, List
from database.connection.redis_client import redis_client
import json


class SessionNotFound(Exception):
    """Exception raised when a requested session is not found in Redis."""
    pass


class SessionService:
    def __init__(self, prefix: str = "session"):
        """
        Initialize the SessionService.

        Args:
            prefix (str): Redis key prefix for namespacing sessions.
        """
        self.prefix = prefix

    def _key(self, session_id: str) -> str:
        """
        Generate the Redis key for a given session ID.

        Args:
            session_id (str): The session identifier.

        Returns:
            str: The Redis key string.
        """
        return f"{self.prefix}:{session_id}"

    async def create_session(self, session_id: str, data: Dict[str, Any], ttl: int = 10800):
        """
        Create a new session or overwrite existing session data with a TTL.

        Args:
            session_id (str): Unique session ID.
            data (Dict[str, Any]): Session data to store.
            ttl (int): Time to live in seconds (default 3600 = 1 hour).
        """
        value = json.dumps(data)
        await redis_client.set(self._key(session_id), value, ex=ttl)

    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve session data by session ID.

        Args:
            session_id (str): Unique session ID.

        Returns:
            Optional[Dict[str, Any]]: Session data dictionary if found, else None.
        """
        value = await redis_client.get(self._key(session_id))
        return json.loads(value) if value else None

    async def update_session(self, session_id: str, updates: Dict[str, Any]):
        """
        Update fields of an existing session by merging the updates.

        Args:
            session_id (str): Unique session ID.
            updates (Dict[str, Any]): Partial data to merge into session.

        Raises:
            SessionNotFound: If the session does not exist.
        """
        existing = await self.get_session(session_id)
        if not existing:
            raise SessionNotFound(f"Session '{session_id}' not found.")
        existing.update(updates)
        await self.create_session(session_id, existing)

    async def delete_session(self, session_id: str):
        """
        Delete a session by its ID.

        Args:
            session_id (str): Unique session ID.
        """
        await redis_client.delete(self._key(session_id))

    async def set_field(self, session_id: str, key: str, value: Any):
        """
        Set or overwrite a single field in a session.

        Args:
            session_id (str): Unique session ID.
            key (str): Field key to set.
            value (Any): Value to assign to the field.

        Raises:
            SessionNotFound: If the session does not exist.
        """
        session = await self.get_session(session_id)
        if session is None:
            raise SessionNotFound(f"Session '{session_id}' not found.")
        session[key] = value
        await self.create_session(session_id, session)

    async def append_to_list(self, session_id: str, key: str, item: Any):
        """
        Append an item to a list field inside the session data.
        Creates the list if it does not exist.

        Args:
            session_id (str): Unique session ID.
            key (str): List field key.
            item (Any): Item to append to the list.

        Raises:
            SessionNotFound: If the session does not exist.
        """
        session = await self.get_session(session_id)
        if session is None:
            raise SessionNotFound(f"Session '{session_id}' not found.")
        session.setdefault(key, []).append(item)
        await self.create_session(session_id, session)

    async def touch(self, session_id: str, ttl: int = 3600):
        """
        Refresh or extend the TTL (expiration time) of a session.

        Args:
            session_id (str): Unique session ID.
            ttl (int): New TTL in seconds (default 3600 = 1 hour).
        """
        await redis_client.expire(self._key(session_id), ttl)

    async def exists(self, session_id: str) -> bool:
        """
        Check if a session exists in Redis.

        Args:
            session_id (str): Unique session ID.

        Returns:
            bool: True if session exists, False otherwise.
        """
        return await redis_client.exists(self._key(session_id)) > 0

    async def list_sessions(self) -> List[str]:
        """
        List all active session IDs under the current prefix.

        Returns:
            List[str]: List of session IDs (without prefix).
        """
        keys = await redis_client.keys(f"{self.prefix}:*")
        # Keys are bytes, decode and strip prefix
        return [key.decode().split(":", 1)[1] for key in keys]

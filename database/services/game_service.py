"""
game_service.py

This module defines the GameService class, which manages the game state
in Redis for the trivial-compute game.

Responsibilities include:
- Creating a new game session with category IDs
- Retrieving and updating game state stored in Redis
- Managing game turn progression and finish status
- Checking if a player has won based on collected chips

Dependencies:
- redis_client: Async Redis client for interacting with Redis storage.
- PlayerService: Used to query player chip data for win condition checks.

Exports:
- GameService: Core service class for game state management in Redis.
"""

from typing import List, Dict, Any
from database.connection.redis_client import redis_client
from fastapi import HTTPException
import json


class GameNotFound(Exception):
    """Exception raised when a game session is not found in Redis."""
    pass


class GameService:
    def __init__(self, prefix: str = "game"):
        """
        Initialize the GameService with a Redis key prefix.

        Args:
            prefix (str): Redis key prefix for namespacing game sessions.
        """
        self.prefix = prefix

    def _key(self, game_id: int) -> str:
        """
        Generate the Redis key for storing game state.

        Args:
            game_id (int): The game ID.

        Returns:
            str: Redis key string.
        """
        return f"{self.prefix}:{game_id}"

    async def create_game(self, category_ids: List[int]) -> int:
        """
        Create a new game session with given categories and default state.

        Args:
            category_ids (List[int]): List of 4 category IDs.

        Returns:
            int: Generated game ID.
        """
        # In Redis, you can use an atomic counter for game IDs
        game_id = await redis_client.incr(f"{self.prefix}:id_counter")
        game_state = {
            "current_turn": 0,
            "is_finished": False,
            "category_ids": category_ids,
        }
        await redis_client.set(self._key(game_id), json.dumps(game_state))
        return game_id

    async def get_game(self, game_id: int) -> Dict[str, Any]:
        """
        Retrieve the game state by ID.

        Args:
            game_id (int): The game ID.

        Returns:
            Dict[str, Any]: The game state.

        Raises:
            GameNotFound: If no game state exists for given ID.
        """
        raw = await redis_client.get(self._key(game_id))
        if not raw:
            raise GameNotFound(f"Game {game_id} not found.")
        return json.loads(raw)

    async def save_game(self, game_id: int, game_state: Dict[str, Any]) -> None:
        """
        Save the updated game state back to Redis.

        Args:
            game_id (int): The game ID.
            game_state (Dict[str, Any]): The new game state.
        """
        await redis_client.set(self._key(game_id), json.dumps(game_state))

    async def update_turn(self, game_id: int) -> None:
        """
        Increment the current turn counter of the game.

        Args:
            game_id (int): The game ID.

        Raises:
            GameNotFound: If the game does not exist.
        """
        game_state = await self.get_game(game_id)
        game_state["current_turn"] += 1
        await self.save_game(game_id, game_state)

    async def finish_game(self, game_id: int) -> None:
        """
        Mark the game as finished.

        Args:
            game_id (int): The game ID.

        Raises:
            GameNotFound: If the game does not exist.
        """
        game_state = await self.get_game(game_id)
        game_state["is_finished"] = True
        await self.save_game(game_id, game_state)

    async def has_player_won(self, game_id: int, player_id: int, player_service) -> bool:
        """
        Check if the player has collected all category chips to win.

        Args:
            game_id (int): The game ID.
            player_id (int): The player ID.
            player_service: Instance of PlayerService for chip retrieval.

        Returns:
            bool: True if player has won, False otherwise.

        Raises:
            GameNotFound: If the game does not exist.
        """
        game_state = await self.get_game(game_id)
        player_chips = await player_service.get_player_chips(game_id, player_id)
        return set(game_state["category_ids"]).issubset(set(player_chips))


    async def delete_game(self, game_id: int) -> None:
        """
        Delete a game session from Redis.

        This removes:
        - The core game state stored under its Redis key.

        Args:
            game_id (int): The ID of the game to delete.

        Raises:
            GameNotFound: If the game does not exist.
        """
        key = self._key(game_id)
        exists = await redis_client.exists(key)
        if not exists:
            raise GameNotFound(f"Game {game_id} not found.")
        await redis_client.delete(key)





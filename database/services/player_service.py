"""
player_service.py

This module defines the PlayerService class, which manages all player-related
state and data using Redis for the trivia game backend.

Responsibilities include:
- Creating and retrieving players
- Tracking player turns and board positions
- Awarding and retrieving player chips
- Managing player data scoped by game

Dependencies:
- redis_client: Async Redis client for storing and retrieving player data.

Exports:
- PlayerService: Core class for player state and data manipulation.
"""

from typing import List, Dict, Any
from database.connection.redis_client import redis_client
from fastapi import HTTPException
import json


class PlayerNotFound(Exception):
    """Raised when a player is not found in Redis."""
    pass


class PlayerService:
    def __init__(self, prefix: str = "player"):
        """
        Initialize PlayerService with Redis key prefix.

        Args:
            prefix (str): Redis key prefix for namespacing players.
        """
        self.prefix = prefix

    def _player_key(self, player_id: int) -> str:
        """
        Redis key for individual player data.

        Args:
            player_id (int): Player ID.

        Returns:
            str: Redis key string.
        """
        return f"{self.prefix}:{player_id}"

    def _game_players_key(self, game_id: int) -> str:
        """
        Redis key for storing the list of player IDs in a game.

        Args:
            game_id (int): Game ID.

        Returns:
            str: Redis key string.
        """
        return f"{self.prefix}:game:{game_id}:players"

    def _player_chips_key(self, player_id: int) -> str:
        """
        Redis key for storing a player's awarded chips (as a Redis set).

        Args:
            player_id (int): Player ID.

        Returns:
            str: Redis key string.
        """
        return f"{self.prefix}:{player_id}:chips"

    async def _generate_player_id(self) -> int:
        """
        Generate a unique player ID using Redis atomic counter.

        Returns:
            int: New player ID.
        """
        return await redis_client.incr(f"{self.prefix}:id_counter")

    async def create_player(self, name: str, game_id: int, position_x: int, position_y: int) -> int:
        """
        Create a new player for a game with initial board position.

        Args:
            name (str): Player name.
            game_id (int): Game ID to associate with.
            position_x (int): Starting X coordinate.
            position_y (int): Starting Y coordinate.

        Returns:
            int: Created player ID.
        """
        player_id = await self._generate_player_id()
        player_data = {
            "id": player_id,
            "name": name,
            "game_id": game_id,
            "position_x": position_x,
            "position_y": position_y
        }
        # Store player data as JSON string
        await redis_client.set(self._player_key(player_id), json.dumps(player_data))
        # Add player ID to the game's player list (as a Redis list)
        await redis_client.rpush(self._game_players_key(game_id), player_id)
        return player_id

    async def get_player_by_id(self, player_id: int) -> Dict[str, Any]:
        """
        Retrieve player data by ID.

        Args:
            player_id (int): Player ID.

        Returns:
            dict: Player data.

        Raises:
            PlayerNotFound: If no player found.
        """
        raw = await redis_client.get(self._player_key(player_id))
        if not raw:
            raise PlayerNotFound(f"Player {player_id} not found.")
        return json.loads(raw)

    async def get_players_in_game(self, game_id: int) -> List[Dict[str, Any]]:
        """
        Get all players in a given game.

        Args:
            game_id (int): Game ID.

        Returns:
            List[dict]: List of player data dicts.
        """
        player_ids = await redis_client.lrange(self._game_players_key(game_id), 0, -1)
        players = []
        for pid_bytes in player_ids:
            pid = int(pid_bytes)
            player = await self.get_player_by_id(pid)
            players.append(player)
        return players

    async def get_current_player(self, game_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determine the current player based on the game state and turn.

        Args:
            game_state (Dict[str, Any]): Game state dict (must include current_turn and id).

        Returns:
            dict: Player data for current turn.

        Raises:
            HTTPException: If game has no players or invalid turn index.
        """
        game_id = game_state["id"]
        current_turn = game_state["current_turn"]
        players = await self.get_players_in_game(game_id)
        if not players:
            raise HTTPException(status_code=404, detail="No players in game")
        index = current_turn % len(players)
        return players[index]

    async def update_position(self, player_id: int, x: int, y: int) -> None:
        """
        Update a player's board position.

        Args:
            player_id (int): Player ID.
            x (int): New X position.
            y (int): New Y position.

        Raises:
            PlayerNotFound: If player does not exist.
        """
        player = await self.get_player_by_id(player_id)
        player["position_x"] = x
        player["position_y"] = y
        await redis_client.set(self._player_key(player_id), json.dumps(player))

    async def award_chip(self, player_id: int, category_id: int) -> None:
        """
        Award a chip to a player if not already awarded.

        Args:
            player_id (int): Player ID.
            category_id (int): Category chip ID.
        """
        chips_key = self._player_chips_key(player_id)
        await redis_client.sadd(chips_key, category_id)

    async def get_player_chips(self, player_id: int) -> List[int]:
        """
        Retrieve all category chips a player has earned.

        Args:
            player_id (int): Player ID.

        Returns:
            List[int]: List of category IDs.
        """
        chips_key = self._player_chips_key(player_id)
        chips = await redis_client.smembers(chips_key)
        return [int(c) for c in chips]

    async def get_turn_index(self, game_state: Dict[str, Any]) -> int:
        """
        Compute the current turn index (modulo number of players).

        Args:
            game_state (Dict[str, Any]): Game state dict.

        Returns:
            int: Turn index.
        """
        game_id = game_state["id"]
        current_turn = game_state["current_turn"]
        players = await self.get_players_in_game(game_id)
        return current_turn % len(players) if players else 0

    async def add_player_id(self, key: str) -> int:
      """
      Retrieve the value of a key.

      Args:
          key (str): The Redis key.

      Returns:
          int: Player ID.
      """
      return await redis_client.incr(key)

    async def delete_player(self, player_id: int) -> None:
        """
        Delete a player and all related data from Redis.

        This removes:
        - The player's core data
        - Their chip set
        - Their ID from the game's player list

        Args:
            player_id (int): Player ID to delete.

        Raises:
            PlayerNotFound: If the player does not exist.
        """
        # Fetch player data to identify game
        player = await self.get_player_by_id(player_id)
        game_id = player["game_id"]

        # Keys to delete
        player_key = self._player_key(player_id)
        chips_key = self._player_chips_key(player_id)
        game_players_key = self._game_players_key(game_id)

        # Remove player ID from the game's player list
        await redis_client.lrem(game_players_key, 0, player_id)

        # Delete player data and chips
        await redis_client.delete(player_key)
        await redis_client.delete(chips_key)

    async def delete_players_in_game(self, game_id: int) -> None:
        """
        Delete all players and their associated data (e.g., chips) for a given game.

        Args:
            game_id (int): The game ID.
        """
        player_ids = await redis_client.lrange(self._game_players_key(game_id), 0, -1)
        for pid_bytes in player_ids:
            player_id = int(pid_bytes)
            # Delete player record
            await redis_client.delete(self._player_key(player_id))
            # Delete chip set
            await redis_client.delete(self._player_chips_key(player_id))
        # Delete the game's player list
        await redis_client.delete(self._game_players_key(game_id))



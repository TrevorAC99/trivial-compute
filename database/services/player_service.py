"""
player_service.py

This module defines the PlayerService class, which handles all player-related
interactions with the PostgreSQL database in the trivia game backend.

Responsibilities include:
- Creating and retrieving players
- Tracking player turns and board positions
- Awarding and retrieving player chips
- Managing player data associated with a specific game

Dependencies:
- Database: An abstraction layer for async PostgreSQL queries.

Exports:
- PlayerService: Core class for player state and data manipulation.
"""

from typing import List, Dict, Any
from database.connection.db import Database
from fastapi import HTTPException


class PlayerService:
    def __init__(self, db: Database):
        """
        Initialize the PlayerService with a database connection.

        Args:
            db (Database): Async database access layer.
        """
        self.db = db

    async def create_player(self, name: str, game_id: int, position_x: int, position_y: int) -> int:
        """
        Create a new player for a given game with initial board position.

        Args:
            name (str): Player name.
            game_id (int): ID of the game to join.
            position_x (int): Starting X position.
            position_y (int): Starting Y position.

        Returns:
            int: The newly created player ID.
        """
        query = """
            INSERT INTO players (name, game_id, position_x, position_y)
            VALUES ($1, $2, $3, $4)
            RETURNING id;
        """
        return await self.db.insert_and_return_id(query, name, game_id, position_x, position_y)

    async def get_player_by_id(self, player_id: int) -> Dict[str, Any]:
        """
        Fetch a player by their ID.

        Args:
            player_id (int): Player's unique ID.

        Returns:
            dict: Player record.

        Raises:
            HTTPException: If player is not found.
        """
        query = "SELECT * FROM players WHERE id = $1;"
        row = await self.db.fetch_one(query, player_id)
        if not row:
            raise HTTPException(status_code=404, detail="Player not found")
        return dict(row)

    async def get_players_in_game(self, game_id: int) -> List[Dict[str, Any]]:
        """
        Get all players participating in a specific game.

        Args:
            game_id (int): ID of the game.

        Returns:
            List[dict]: List of player records.
        """
        query = "SELECT * FROM players WHERE game_id = $1 ORDER BY id;"
        rows = await self.db.fetch_all(query, game_id)
        return [dict(row) for row in rows]

    async def get_current_player(self, game_id: int) -> Dict[str, Any]:
        """
        Determine the current player based on the game turn.

        Args:
            game_id (int): Game ID.

        Returns:
            dict: Player whose turn it currently is.
        """
        game = await self.db.fetch_one("SELECT * FROM games WHERE id = $1;", game_id)
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")

        players = await self.get_players_in_game(game_id)
        turn = game['current_turn']
        return players[turn % len(players)]

    async def update_position(self, player_id: int, x: int, y: int) -> str:
        """
        Update a player's position on the board.

        Args:
            player_id (int): Player ID.
            x (int): New X position.
            y (int): New Y position.

        Returns:
            str: Execution status or confirmation.
        """
        query = "UPDATE players SET position_x = $1, position_y = $2 WHERE id = $3;"
        return await self.db.execute(query, x, y, player_id)

    async def award_chip(self, player_id: int, category_id: int) -> None:
        """
        Award a player a chip for answering a category correctly (if not already awarded).

        Args:
            player_id (int): Player ID.
            category_id (int): Category chip to award.
        """
        query = """
            SELECT 1 FROM player_chips
            WHERE player_id = $1 AND category_id = $2;
        """
        existing = await self.db.fetch_one(query, player_id, category_id)
        if not existing:
            await self.db.execute(
                "INSERT INTO player_chips (player_id, category_id) VALUES ($1, $2);",
                player_id, category_id
            )

    async def get_player_chips(self, player_id: int) -> List[int]:
        """
        Retrieve the list of category chips a player has earned.

        Args:
            player_id (int): Player ID.

        Returns:
            List[int]: List of category IDs.
        """
        query = "SELECT category_id FROM player_chips WHERE player_id = $1;"
        rows = await self.db.fetch_all(query, player_id)
        return [row["category_id"] for row in rows]

    async def get_turn_index(self, game_id: int) -> int:
      """
      Get the current turn index (modulo number of players).

      Args:
          game_id (int): Game ID.

      Returns:
          int: Turn index.
      """
      game = await self.db.fetch_one("SELECT * FROM games WHERE id = $1;", game_id)
      if not game:
        raise HTTPException(status_code=404, detail="Game not found")

      players = await self.get_players_in_game(game_id)
      return game['current_turn'] % len(players) if players else 0

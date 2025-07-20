"""
game_service.py

Provides database-backed logic for managing game state in the trivial-compute game.

This service interacts with the `games` table in the database and exposes
functions to create a game, retrieve its state, update the turn, mark the game
as finished, and determine whether a player has won.

Dependencies:
- Relies on the `Database` class for database interaction.
- Depends on `PlayerService` for player chip checks in win conditions.

Exports:
- GameService: Core service class for game logic.
"""

from typing import List, Dict, Any, Optional
from database.connection.db import Database
from fastapi import HTTPException


class GameService:
    def __init__(self, db: Database):
        """
        Initialize the service with a Database instance.

        Args:
            db (Database): The database connection handler.
        """
        self.db = db

    async def create_game(self, category_ids: List[int]) -> int:
        """
        Create a new game with the given list of category IDs.

        Args:
            category_ids (List[int]): Exactly 4 category IDs for the game.

        Returns:
            int: The ID of the newly created game.
        """
        query = """
            INSERT INTO games (current_turn, is_finished, category_ids)
            VALUES (0, FALSE, $1)
            RETURNING id;
        """
        return await self.db.insert_and_return_id(query, category_ids)

    async def get_game_by_id(self, game_id: int) -> dict:
        """
        Retrieve a game record by its ID.

        Args:
            game_id (int): The ID of the game to retrieve.

        Returns:
            dict: Game data.
        """
        game = await self.db.fetch_one("SELECT * FROM games WHERE id = $1;", game_id)
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        return dict(game)

    async def update_turn(self, game_id: int) -> None:
        """
        Increment the turn counter for a given game.

        Args:
            game_id (int): The game ID.
        """
        query = "UPDATE games SET current_turn = current_turn + 1 WHERE id = $1;"
        await self.db.execute(query, game_id)

    async def finish_game(self, game_id: int) -> None:
        """
        Mark a game as finished.

        Args:
            game_id (int): The game ID.
        """
        query = "UPDATE games SET is_finished = TRUE WHERE id = $1;"
        await self.db.execute(query, game_id)

    async def has_player_won(self, game_id: int, player_id: int, player_service) -> bool:
        """
        Determine if a player has collected all required category chips and won.

        Args:
            game_id (int): The game ID.
            player_id (int): The player ID.
            player_service: An instance of PlayerService to fetch player chips.

        Returns:
            bool: True if player has all required chips, False otherwise.
        """
        game = await self.get_game_by_id(game_id)
        player_chips = await player_service.get_player_chips(player_id)
        return set(game["category_ids"]).issubset(set(player_chips))

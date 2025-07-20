"""
player.py

Pydantic models defining the request and response schemas
for player-related operations in the API.

Includes:
- PlayerCreate: Schema for creating a new player.
- PlayerResponse: Schema for returning player data.
- PlayerUpdate: Schema for updating player fields.
- ChipResponse: Schema for returning player's chips (categories earned).
"""

from pydantic import BaseModel
from typing import Optional, List


class PlayerCreate(BaseModel):
    """
    Request schema for creating a new player.

    Attributes:
        name (str): Name of the player.
        game_id (int): ID of the game the player joins.
        position_x (int): Initial X-coordinate on the board (default 0).
        position_y (int): Initial Y-coordinate on the board (default 0).
    """
    name: str
    game_id: int
    position_x: int = 0
    position_y: int = 0


class PlayerResponse(BaseModel):
    """
    Response schema for returning player data.

    Attributes:
        id (int): Unique identifier for the player.
        name (str): Player's display name.
        game_id (int): ID of the associated game.
        position_x (int): X-coordinate on the board.
        position_y (int): Y-coordinate on the board.
        chips (List[int]): List of category IDs representing earned chips.
    """
    id: int
    name: str
    game_id: int
    position_x: int
    position_y: int
    chips: List[int] = []


class PlayerUpdate(BaseModel):
    """
    Request schema for updating player data.

    Attributes:
        position_x (Optional[int]): Updated X position.
        position_y (Optional[int]): Updated Y position.
    """
    position_x: Optional[int] = None
    position_y: Optional[int] = None


class ChipResponse(BaseModel):
    """
    Response schema for returning player's earned chips.

    Attributes:
        player_id (int): ID of the player.
        category_ids (List[int]): List of category IDs the player has chips for.
    """
    player_id: int
    category_ids: List[int]

"""
player.py

Pydantic models defining the request and response schemas
for player-related operations in the API.

Includes:
- PlayerCreate: Schema for creating a new player.
- PlayerResponse: Schema for returning player data.
- ChipResponse: Schema for returning player's chips (categories earned).

Note:
- Player IDs are UUID strings (not integers), consistent with Redis-based session storage.
"""

from pydantic import BaseModel, Field
from typing import List


class PlayerCreate(BaseModel):
    """
    Request schema for creating a new player.

    Attributes:
        name (str): Name of the player.
        game_id (int): ID of the game the player joins.
        position_x (int): Initial X-coordinate on the board (default is center).
        position_y (int): Initial Y-coordinate on the board (default is center).
    """
    name: str
    game_id: int
    position_x: int = 4
    position_y: int = 4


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
        must_leave_headquarters (bool): Whether the player must leave HQ before attempting again.
        must_leave_center (bool): Whether the player must leave the center square before attempting again.
    """
    id: int
    name: str
    game_id: int
    position_x: int
    position_y: int
    chips: List[int] = []
    must_leave_headquarters: bool = False
    must_leave_center: bool = False


class ChipResponse(BaseModel):
    """
    Response schema for returning player's earned chips.

    Attributes:
        player_id (int): ID of the player.
        category_ids (List[int]): List of category IDs the player has chips for.
    """
    player_id: int
    category_ids: List[int]

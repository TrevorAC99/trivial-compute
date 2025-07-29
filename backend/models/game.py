"""
game.py

Pydantic models defining the request and response schemas
for game-related operations in the API.

Includes:
- GameCreate: Schema for creating a new game.
- GameResponse: Schema for returning game data.
- GameUpdate: Schema for updating game fields.
- MoveResponse: Schema for the result of a player’s move.
- TurnResponse: Schema for information about the current turn.
- GameBoardResponse: Schema listing players on the board.
- BoardState: Schema representing overall game board state.
"""

from typing import List, Tuple, Optional
from pydantic import BaseModel
from .question import QuestionResponse
from .player import PlayerResponse


class GameCreate(BaseModel):
    """
    Request schema for creating a new game.

    Attributes:
        category_ids (List[int]): IDs of the four categories selected by players.
    """
    category_ids: List[int]


class GameResponse(BaseModel):
    """
    Response schema for returning game state.

    Attributes:
        id (int): Unique identifier for the game.
        current_turn (int): Current turn index.
        is_finished (bool): Whether the game has concluded.
        category_ids (List[int]): Category IDs selected for this game.
    """
    id: int
    current_turn: int
    is_finished: bool
    category_ids: List[int]


class GameUpdate(BaseModel):
    """
    Request schema for updating game data (used rarely).

    Attributes:
        current_turn (Optional[int]): New value for turn tracker.
        is_finished (Optional[bool]): Game finished flag.
    """
    current_turn: Optional[int] = None
    is_finished: Optional[bool] = None


class MoveRequest(BaseModel):
    """
    Request schema for a player move.

    Attributes:
        destination (Tuple[int, int]): Final position after the move.
    """
    destination: Tuple[int, int]


class MoveResponse(BaseModel):
    """
    Response schema after a player moves.

    Attributes:
        question (QuestionResponse): Random question assigned at the destination.
        category_id (int): ID of the category at the destination.
        destination (Tuple[int, int]): Final position after the move.
        valid_moves (List[Tuple[int, int]]): Valid positions player could have moved to.
        victory (Optional[bool]): Optional field to indicate if the move caused victory.
    """
    question: Optional[QuestionResponse]
    category_id: int
    destination: Tuple[int, int]
    valid_moves: List[Tuple[int, int]]
    victory: Optional[bool] = False


class TurnResponse(BaseModel):
    """
    Response schema for the current player's turn.

    Attributes:
        player (PlayerResponse): Information about the current player.
        turn_index (int): Index of the current turn in the player list.
    """
    player: PlayerResponse
    turn_index: int


class GameBoardResponse(BaseModel):
    """
    Response schema listing all players on the game board.

    Attributes:
        players (List[PlayerResponse]): List of players with their states.
    """
    players: List[PlayerResponse]


class BoardState(BaseModel):
    """
    Response schema representing the full game board state.

    Attributes:
        players (List[PlayerResponse]): All players currently in the game.
        current_turn_index (int): Index of the player whose turn it is.
        is_finished (bool): Flag indicating if the game is finished.
    """
    players: List[PlayerResponse]
    current_turn_index: int
    is_finished: bool


class RollResponse(BaseModel):
    """
    Response schema for a player's die roll and available movement options.

    Attributes:
        value (int): The result of the die roll (1 to 6).
        valid_moves (List[Tuple[int, int]]): List of valid board coordinates the player can move to based on the roll.
    """
    value: int
    valid_moves: List[Tuple[int, int]]


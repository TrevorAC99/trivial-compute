"""
board.py

FastAPI router module for retrieving player positions and overall board state in a game.

This module only uses Redis as the source of truth for:
- Player positions
- Current turn tracking
- Game completion status

Endpoints:
- GET /positions/{game_id} : Get all players' positions from Redis
- GET /state/{game_id}     : Get full board state (players, current turn, game status) from Redis
"""
from typing import List
from fastapi import APIRouter, HTTPException
from ..dependencies.session import SessionServiceType
from ..models.player import PlayerResponse
from ..models.game import BoardState

router = APIRouter()

@router.get("/positions/{game_id}")
async def get_player_positions(
    game_id: int,
    session_service: SessionServiceType
) -> List[PlayerResponse]:
    """
    Get current positions of all players in a game from Redis.
    """
    session = await session_service.get_session(str(game_id))
    if not session or not session.get("players"):
        raise HTTPException(status_code=404, detail="No players found in session.")

    return [PlayerResponse(**p) for p in session["players"]]


@router.get("/state/{game_id}")
async def get_board_state(
    game_id: int,
    session_service: SessionServiceType
) -> BoardState:
    """
    Get full board state for a game from Redis.
    """
    session = await session_service.get_session(str(game_id))
    if not session or not session.get("players"):
        raise HTTPException(status_code=404, detail="Game session not found or empty.")

    players = [PlayerResponse(**p) for p in session["players"]]
    current_turn = session.get("current_turn", 0)
    is_finished = session.get("is_finished", False)

    return BoardState(
        players=players,
        current_turn_index=current_turn % len(players),
        is_finished=is_finished
    )

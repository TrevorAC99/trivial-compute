"""
board.py

FastAPI router module for retrieving player positions and board state in a game.

Provides endpoints to:
- Get real-time or fallback player positions
- Get the current board state (turn, players, game status)

Utilizes Redis-backed session store when available, falling back to the database
as a secondary data source.

Endpoints:
- GET /positions/{game_id} : Get all players' positions in a game
- GET /state/{game_id}     : Get full board state of a game
"""

from typing import List
from fastapi import APIRouter, HTTPException
from ..dependencies.player import PlayerServiceType
from ..dependencies.game import GameServiceType
from ..dependencies.session import SessionServiceType
from ..models.player import PlayerResponse
from ..models.game import BoardState

router = APIRouter()

@router.get("/positions/{game_id}")
async def get_player_positions(
    game_id: int,
    player_service: PlayerServiceType,
    session_service: SessionServiceType
) -> List[PlayerResponse]:
    """
    Get current positions of all players in a game.
    """
    # Attempt to retrieve players from Redis session store
    session = await session_service.get_session(game_id)
    if session and session.get("players"):
        return [PlayerResponse(**p) for p in session["players"]]

    # Fallback to database if Redis session not available
    players = await player_service.get_players_in_game(game_id)
    if not players:
        raise HTTPException(status_code=404, detail="No players found for game.")

    return [PlayerResponse(**player) for player in players]


@router.get("/state/{game_id}")
async def get_board_state(
    game_id: int,
    game_service: GameServiceType,
    player_service: PlayerServiceType,
    session_service: SessionServiceType
) -> BoardState:
    """
    Get the current state of the game board.

    Returns player list, current turn index, and whether the game is finished.
    """
    # Try retrieving session data from Redis
    session = await session_service.get_session(str(game_id))
    players = []

    if session and session.get("players"):
        players = [PlayerResponse(**p) for p in session["players"]]
        current_turn = session.get("current_turn", 0)
        is_finished = session.get("is_finished", False)
    else:
        # Fallback to DB if Redis session data not available
        game = await game_service.get_game(game_id)
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")

        db_players = await player_service.get_players_in_game(game_id)
        if not db_players:
            raise HTTPException(status_code=404, detail="No players in game")

        players = [PlayerResponse(**p) for p in db_players]
        current_turn = game["current_turn"]
        is_finished = game["is_finished"]

    # Return structured board state
    return BoardState(
        players=players,
        current_turn_index=current_turn % len(players) if players else 0,
        is_finished=is_finished
    )

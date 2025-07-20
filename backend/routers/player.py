"""
player.py

FastAPI router module for managing player-related operations.

Handles:
- Joining a game (adds player to DB and Redis session)
- Retrieving players in a game
- Getting player details
- Fetching earned category chips

Endpoints:
- POST /                : Join a game
- GET /game/{game_id}   : Get all players in a game
- GET /{player_id}      : Get player details by ID
- GET /{player_id}/chips: Get category chips for a player
"""

from fastapi import APIRouter, HTTPException, status
from typing import List
from ..dependencies.player import PlayerServiceType
from ..dependencies.session import SessionServiceType
from ..models.player import PlayerCreate, PlayerResponse, ChipResponse

router = APIRouter()

@router.post("/")
async def join_game(
    payload: PlayerCreate,
    player_service: PlayerServiceType,
    session_service: SessionServiceType,
) -> PlayerResponse:
    """
    Join a game as a new player and update the session in Redis.
    """
    # Create player in Postgres
    player_id = await player_service.create_player(
        name=payload.name,
        game_id=payload.game_id,
        position_x=payload.position_x,
        position_y=payload.position_y
    )
    player = await player_service.get_player_by_id(player_id)
    player_data = PlayerResponse(**player)

    # Load Redis session
    session_id = str(payload.game_id)
    session = await session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Check for duplicates or full game
    session_players = session.get("players", [])
    if any(p["id"] == player_data.id for p in session_players):
        raise HTTPException(status_code=400, detail="Player already joined session")
    if len(session_players) >= 4:
        raise HTTPException(status_code=403, detail="Game is full")

    # Append new player to session
    session_players.append({
        "id": player_data.id,
        "name": player_data.name,
        "game_id": player_data.game_id,
        "position_x": player_data.position_x,
        "position_y": player_data.position_y,
        "chips": []
    })

    session["players"] = session_players
    await session_service.update_session(session_id, session)

    return PlayerResponse(**player)


@router.get("/game/{game_id}")
async def get_players_in_game(
    game_id: int,
    player_service: PlayerServiceType
) -> List[PlayerResponse]:
    """
    Retrieve all players currently in a given game.
    """
    players = await player_service.get_players_in_game(game_id)
    return [PlayerResponse(**p) for p in players]


@router.get("/{player_id}")
async def get_player_by_id(
    player_id: int,
    player_service: PlayerServiceType
) -> PlayerResponse:
    """
    Retrieve a specific player by their ID.
    """
    player = await player_service.get_player_by_id(player_id)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    return PlayerResponse(**player)


@router.get("/{player_id}/chips")
async def get_player_chips(
    player_id: int,
    player_service: PlayerServiceType
) -> ChipResponse:
    """
    Retrieve the category chips collected by a player.
    """
    chips = await player_service.get_player_chips(player_id)
    return ChipResponse(player_id=player_id, category_ids=chips)

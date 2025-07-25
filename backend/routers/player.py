"""
player.py

FastAPI router module for managing player-related operations using Redis sessions.

This module handles:
- Joining a game (adds player to Redis session)
- Retrieving all players in a game from Redis
- Retrieving player details from Redis session
- Fetching earned category chips for a player from Redis session

Note:
- Player data (including positions and chips) is stored and managed exclusively in Redis sessions.
- No direct database operations for player entities are performed here.
- Player IDs are generated as UUID strings upon joining.

Endpoints:
- POST /                : Join a game (add player to Redis session)
- GET /game/{game_id}   : Get all players in a game from Redis session
- GET /{player_id}      : Retrieve a player by ID (game_id required for efficient lookup)
- GET /{player_id}/chips: Retrieve category chips for a player from Redis session (game_id required)
"""

from fastapi import APIRouter, HTTPException
from typing import List

from database.services.player_service import PlayerNotFound
from ..dependencies.session import SessionServiceType
from ..dependencies.player import PlayerServiceType
from ..models.player import PlayerCreate, PlayerResponse, ChipResponse
import uuid

router = APIRouter()

@router.post("/")
async def join_game(
    payload: PlayerCreate,
    player_service: PlayerServiceType,
    session_service: SessionServiceType,
) -> PlayerResponse:
    """
    Join a game as a new player and update the Redis session.
    """
    session_id = str(payload.game_id)
    session = await session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session_players = session.get("players", [])
    if len(session_players) >= 4:
        raise HTTPException(status_code=403, detail="Game is full")

    if any(p["name"] == payload.name for p in session_players):
        raise HTTPException(status_code=400, detail="Player name already taken")

    # Generate unique integer player ID using Redis atomic counter
    new_player_id = await player_service.add_player_id("player:id_counter")


    new_player = {
        "id": int(new_player_id),
        "name": payload.name,
        "game_id": payload.game_id,
        "position_x": payload.position_x,
        "position_y": payload.position_y,
        "chips": []
    }
    session_players.append(new_player)
    session["players"] = session_players
    await session_service.update_session(session_id, session)

    return PlayerResponse(**new_player)


@router.get("/game/{game_id}")
async def get_players_in_game(
    game_id: int,
    session_service: SessionServiceType
) -> List[PlayerResponse]:
    """
    Retrieve all players currently in a given game from Redis session.
    """
    session = await session_service.get_session(str(game_id))
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    players = session.get("players", [])
    return [PlayerResponse(**p) for p in players]


@router.get("/{player_id}")
async def get_player_by_id(
    player_id: int,
    game_id: int = None,
    session_service: SessionServiceType = None,
) -> PlayerResponse:
    """
    Retrieve a specific player by their ID from Redis session.
    """
    if not game_id or not session_service:
        raise HTTPException(status_code=400, detail="game_id query parameter is required")

    session = await session_service.get_session(str(game_id))
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    player = next((p for p in session.get("players", []) if p["id"] == player_id), None)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")

    return PlayerResponse(**player)


@router.get("/{player_id}/chips")
async def get_player_chips(
    player_id: int,
    game_id: int,
    session_service: SessionServiceType
) -> ChipResponse:
    """
    Retrieve the category chips collected by a player from Redis session.
    """
    session = await session_service.get_session(str(game_id))
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    player = next((p for p in session.get("players", []) if p["id"] == player_id), None)
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")

    return ChipResponse(player_id=player_id, category_ids=player.get("chips", []))

@router.delete("/{player_id}")
async def delete_player(
    player_id: int,
    game_id: int,
    session_service: SessionServiceType,
) -> None:
    """
    Delete a specific player and their associated data (e.g., chips) from Redis session.
    """
    session = await session_service.get_session(str(game_id))
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    players = session.get("players", [])
    player_index = next((i for i, p in enumerate(players) if p["id"] == player_id), None)
    if player_index is None:
        raise HTTPException(status_code=404, detail="Player not found")

    # Remove player from session players list
    players.pop(player_index)
    session["players"] = players

    # Save the updated session back
    await session_service.create_session(str(game_id), session)


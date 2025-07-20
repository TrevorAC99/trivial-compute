"""
session_sync.py

Provides functionality to rebuild and sync the Redis session state
from the source of truth (PostgreSQL database).

This is especially useful for:
- Restoring a lost Redis session,
- Manually syncing state after out-of-sync issues,
- Initializing Redis during testing or server restarts.
"""

from ..dependencies.session import SessionServiceType
from ..dependencies.game import GameServiceType
from ..dependencies.player import PlayerServiceType
from fastapi import HTTPException

async def sync_session_from_db(
    game_id: int,
    session_service: SessionServiceType,
    game_service: GameServiceType,
    player_service: PlayerServiceType,
    ttl: int = 3600
) -> dict:
    """
    Reconstruct session state for a game from the database and store it in Redis.

    This pulls canonical data from PostgreSQL (via game_service and player_service),
    builds the in-memory session structure (Redis), and caches it with an optional TTL.

    Args:
        game_id (int): The game ID to sync.
        session_service (SessionService): Redis-backed session service.
        game_service (GameService): DB-backed game service.
        player_service (PlayerService): DB-backed player service.
        ttl (int): Expiration in seconds for Redis session (default: 1 hour).

    Returns:
        dict: The full reconstructed session state.

    Raises:
        HTTPException: If game or players are not found in the database.
    """
    # Get game metadata from DB
    game = await game_service.get_game_by_id(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    # Get all players in the game from DB
    players = await player_service.get_players_in_game(game_id)
    if not players:
        raise HTTPException(status_code=404, detail="No players found in game")

    # Rebuild session player records, including chips
    session_players = []
    for p in players:
        chips = await player_service.get_player_chips(p["id"])
        session_players.append({
            "id": p["id"],
            "name": p["name"],
            "position_x": p["position_x"],
            "position_y": p["position_y"],
            "chips": chips
        })

    # Compose final session state
    session_data = {
        "category_ids": game["category_ids"],
        "current_turn": game["current_turn"],
        "is_finished": game["is_finished"],
        "players": session_players
    }

    # Write to Redis with optional TTL
    await session_service.create_session(str(game_id), session_data, ttl=ttl)
    return session_data

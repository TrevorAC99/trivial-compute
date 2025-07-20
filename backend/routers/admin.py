"""
admin.py

FastAPI router module for synchronizing session data from the database
for a specific game.

Defines an administrative endpoint for syncing session state across services,
using dependency injection for session, game, and player services.

Endpoint:
- POST /sync-session/{game_id} : Sync session data for a specific game ID
"""

from fastapi import APIRouter
from ..utils.session_sync import sync_session_from_db
from ..dependencies.session import SessionServiceType
from ..dependencies.game import GameServiceType
from ..dependencies.player import PlayerServiceType

router = APIRouter()

@router.post("/sync-session/{game_id}")
async def admin_sync_session(
    game_id: int,
    session_service: SessionServiceType,
    game_service: GameServiceType,
    player_service: PlayerServiceType
):
    """
    Synchronize the session for a given game ID from the database.

    This endpoint is intended for admin use to force a sync of session data
    (e.g., after data inconsistencies or manual updates).
    """
    # Trigger session synchronization logic using all three services
    session = await sync_session_from_db(
        game_id,
        session_service=session_service,
        game_service=game_service,
        player_service=player_service
    )

    # Return a success message along with the updated session object
    return {"detail": "Session synced", "session": session}

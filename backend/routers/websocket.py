from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from ..utils.websocket import manager

router = APIRouter()

@router.websocket("/ws/game/{game_id}")
async def game_updates(websocket: WebSocket, game_id: int):
    """
    Establish a WebSocket connection for a specific game session.

    Clients connected to this endpoint will receive real-time updates
    via the WebSocket manager, such as player movements, game status changes, etc.
    """

    #await websocket.accept()

    game_id = int(game_id)
    await manager.connect(game_id, websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(game_id, websocket)


@router.get("/ws-info")
def websocket_info():
    """
    Documentation for the WebSocket game updates endpoint.

    - **Endpoint**: `/ws/game/{game_id}`
    - **Method**: WebSocket
    - **Path Parameter**: `game_id` - ID of the game session.
    - **Behavior**: Connects the client to real-time game updates.

    Clients must use a WebSocket client to connect. This route is informational only.
    """
    return {
        "websocket_url": "/ws/game/{game_id}",
        "method": "WebSocket",
        "description": "Connect to receive real-time updates for a game session.",
        "params": {
            "game_id": "Integer game ID used to subscribe to game events."
        },
        "example_client_code": "new WebSocket('ws://localhost:8000/ws/game/123')"
    }

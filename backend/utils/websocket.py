"""
websocket.py

Provides a simple WebSocket connection manager for handling
real-time communication in multiplayer games.

Features:
- Manages active WebSocket connections by game ID.
- Supports broadcasting messages to all clients in a game.
- Handles connection lifecycle (connect, disconnect).

Exports:
- manager: A singleton instance of ConnectionManager to be used across the app.
"""

from typing import Dict, List
from fastapi import WebSocket

class ConnectionManager:
    """
    Manages active WebSocket connections grouped by game ID.
    """
    def __init__(self):
        # Maps game_id -> list of active WebSocket connections
        self.active_connections: Dict[int, List[WebSocket]] = {}

    async def connect(self, game_id: int, websocket: WebSocket):
        """
        Accept a new WebSocket connection and register it under the game ID.

        Args:
            game_id (int): ID of the game this client is connected to.
            websocket (WebSocket): WebSocket connection instance.
        """
        await websocket.accept()
        self.active_connections.setdefault(game_id, []).append(websocket)

    def disconnect(self, game_id: int, websocket: WebSocket):
        """
        Remove a WebSocket connection from the manager.

        Args:
            game_id (int): Game ID the client was connected to.
            websocket (WebSocket): The WebSocket connection to remove.
        """
        self.active_connections[game_id].remove(websocket)
        if not self.active_connections[game_id]:
            # Clean up if no more clients are connected to this game
            del self.active_connections[game_id]

    async def broadcast(self, game_id: int, message: dict):
        """
        Send a message to all active WebSocket clients in a game.

        Args:
            game_id (int): ID of the game to broadcast to.
            message (dict): Message payload to send (must be JSON-serializable).
        """
        connections = self.active_connections.get(game_id, [])
        for conn in connections:
            await conn.send_json(message)

# Singleton instance to be reused by all route handlers
manager = ConnectionManager()

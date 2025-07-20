"""
game.py

Provides the dependency injection setup for the GameService
to be used in FastAPI route handlers.

This module creates a singleton GameService instance using the
shared Database connection, and wraps it in a callable class
to enable FastAPI's dependency injection system.

Exports:
- GameServiceType: An Annotated type alias to inject GameService
  into FastAPI endpoints seamlessly.
"""

from fastapi import Depends
from typing import Annotated
from database.services.game_service import GameService
from database.connection.db import db


class GameServiceDependency:
    """
    Dependency provider for `GameService`.

    This class allows FastAPI to inject a single instance of
    GameService into route handlers using dependency injection.

    If the service requires async setup or teardown in the future,
    such logic can be added here.
    """

    def __init__(self):
        """
        Initialize the dependency with a GameService instance,
        using the default Database connection.
        """
        self.service = GameService(db)

    async def __call__(self) -> GameService:
        """
        Callable method used by FastAPI to get the service instance.

        Returns:
            GameService: The singleton service instance.
        """
        return self.service


# Annotated alias for easy use in FastAPI route function parameters
GameServiceType = Annotated[GameService, Depends(GameServiceDependency())]

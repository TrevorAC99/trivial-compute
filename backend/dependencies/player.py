"""
player.py

Defines the dependency provider for the PlayerService to be used
with FastAPI's dependency injection system.

This module initializes a singleton Database instance and provides
a PlayerService wrapper class that can be injected into FastAPI
route handlers to access player-related business logic.

Exports:
- PlayerServiceType: An Annotated type alias to be used as a dependency
  injection token for PlayerService in FastAPI routes.
"""

from fastapi import Depends
from typing import Annotated
from database.services.player_service import PlayerService
from database.connection.db import db


class PlayerServiceDependency:
    """
    Dependency provider for `PlayerService`.

    This class allows FastAPI to inject a single instance of PlayerService
    into route handlers via dependency injection.

    Additional async setup or teardown logic can be added here if needed.
    """

    def __init__(self):
        """
        Initialize the dependency with a PlayerService instance,
        using the default Database connection.
        """
        self.service = PlayerService(db)

    async def __call__(self) -> PlayerService:
        """
        Callable method used by FastAPI to get the service instance.

        Returns:
            PlayerService: The singleton player service instance.
        """
        return self.service


# Annotated alias for use as a dependency in FastAPI route parameters
PlayerServiceType = Annotated[PlayerService, Depends(PlayerServiceDependency())]

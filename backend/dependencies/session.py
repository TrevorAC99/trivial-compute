"""
session.py

Provides the dependency injection setup for the SessionService
used in FastAPI route handlers.

Exports:
- SessionServiceType: Annotated alias for dependency injection.
"""

from fastapi import Depends
from typing import Annotated
from database.services.session_service import SessionService


class SessionServiceDependency:
    """
    Dependency provider for `SessionService`.

    This class enables FastAPI to inject a singleton instance of
    SessionService into route handlers via dependency injection.
    """

    def __init__(self):
        """
        Initialize the dependency with a SessionService instance.
        """
        self.service = SessionService()

    async def __call__(self) -> SessionService:
        """
        Callable method used by FastAPI to retrieve the service instance.

        Returns:
            SessionService: The singleton SessionService instance.
        """
        return self.service


# Annotated alias for use in FastAPI route parameters
SessionServiceType = Annotated[SessionService, Depends(SessionServiceDependency())]

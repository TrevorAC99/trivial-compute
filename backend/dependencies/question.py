"""
question-service.py

Provides the dependency injection setup for the QuestionService
used in FastAPI route handlers.

This module initializes a singleton Database instance and wraps
the QuestionService in a callable class for seamless injection
into routes.

Exports:
- QuestionServiceType: An Annotated type alias to use as a dependency
  in FastAPI endpoints for accessing QuestionService functionality.
"""
from fastapi import Depends
from typing import Annotated
from database.services.question_service import QuestionService
from database.connection.db import db


class QuestionServiceDependency:
    """
    Dependency provider for `QuestionService`.

    This class enables injection of a `QuestionService` instance
    into FastAPI route handlers using the dependency injection system.

    If your service ever needs asynchronous initialization, connection setup,
    or cleanup logic, you can include that here.
    """
    def __init__(self):
        """
        Initialize the dependency with a `QuestionService` instance.
        Uses the default `Database` instance unless specified otherwise.
        """
        self.service = QuestionService(db)

    async def __call__(self) -> QuestionService:
        """
        Callable interface that FastAPI uses to inject the dependency.

        Returns:
            QuestionService: The service instance.
        """
        return self.service

# Annotated alias for use in FastAPI routes
QuestionServiceType = Annotated[QuestionService, Depends(QuestionServiceDependency())]

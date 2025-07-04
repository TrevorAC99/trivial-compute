"""
category-service.py

Defines the dependency provider for the CategoryService to be used
with FastAPI's dependency injection system.

This module sets up a singleton Database instance and a CategoryService
wrapper class that FastAPI routes can depend on for accessing category-service
business logic.

Exports:
- CategoryServiceType: Annotated type to use as a dependency injection alias
  for CategoryService in route handlers.
"""
from fastapi import Depends
from typing import Annotated
from database.services.category_service import CategoryService
from database.connection.db import db


class CategoryServiceDependency:
    """
    Dependency provider for `CategoryService`.

    This class allows injecting `CategoryService` into routes
    using FastAPI's dependency injection system.
    """
    def __init__(self):
        """
        Initialize the `CategoryServiceDependency` with a default `CategoryService` instance.
        """
        self.service = CategoryService(db)

    async def __call__(self) -> CategoryService:
        """
        Return the `CategoryService` instance.
        """
        return self.service

# Annotated alias for use in FastAPI routes
CategoryServiceType = Annotated[CategoryService, Depends(CategoryServiceDependency())]

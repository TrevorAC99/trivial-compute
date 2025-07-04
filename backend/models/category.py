"""
category-service.py

Pydantic models defining the request and response schemas
for category-service-related operations in the API.

Includes:
- CategoryCreate: Schema for creating new categories.
- CategoryResponse: Schema for returning category-service data.
- CategoryUpdate: Schema for updating existing categories with optional fields.

These models facilitate validation, serialization, and documentation
for FastAPI endpoints related to categories.
"""

from typing import Optional
from pydantic import BaseModel


class CategoryCreate(BaseModel):
    """
    Request schema for creating a new category-service.

    Attributes:
        name (str): Name of the category-service (e.g., "Science", "History").
        color (str): Unique color code or name associated with the category-service (e.g., "#FF5733" or "blue").
    """
    name: str
    color: str


class CategoryResponse(BaseModel):
    """
    Response schema for returning category-service data.

    Attributes:
        id (int): Unique identifier for the category-service.
        name (str): Name of the category-service.
        color (str): Color code or name assigned to the category-service.
    """
    id: int
    name: str
    color: str


class CategoryUpdate(BaseModel):
    """
    Request schema for updating a category-service.
    Both fields are optional to allow partial updates.

    Attributes:
        name (Optional[str]): New name of the category-service.
        color (Optional[str]): New color code or name for the category-service.
    """
    name: Optional[str] = None
    color: Optional[str] = None

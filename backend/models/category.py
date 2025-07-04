"""
category.py

Pydantic models defining the request and response schemas
for category-related operations in the API.

Includes:
- CategoryCreate: Schema for creating new categories.
- CategoryResponse: Schema for returning category data.
- CategoryUpdate: Schema for updating existing categories with optional fields.

These models facilitate validation, serialization, and documentation
for FastAPI endpoints related to categories.
"""

from typing import Optional
from pydantic import BaseModel


class CategoryCreate(BaseModel):
    """
    Request schema for creating a new category.

    Attributes:
        name (str): Name of the category (e.g., "Science", "History").
        color (str): Unique color code or name associated with the category (e.g., "#FF5733" or "blue").
    """
    name: str
    color: str


class CategoryResponse(BaseModel):
    """
    Response schema for returning category data.

    Attributes:
        id (int): Unique identifier for the category.
        name (str): Name of the category.
        color (str): Color code or name assigned to the category.
    """
    id: int
    name: str
    color: str


class CategoryUpdate(BaseModel):
    """
    Request schema for updating a category.
    Both fields are optional to allow partial updates.

    Attributes:
        name (Optional[str]): New name of the category.
        color (Optional[str]): New color code or name for the category.
    """
    name: Optional[str] = None
    color: Optional[str] = None

"""
category_service.py

Provides the CategoryService class for managing category-service-related
database operations. This service handles creating, retrieving,
updating, and deleting category-service records using asynchronous
PostgreSQL queries via the provided Database connection.

Intended for use in business logic or API endpoints requiring
category-service data management.
"""

from typing import List, Dict, Any
from database.connection.db import Database


class CategoryService:
  """
  Service class encapsulating all category-service-related database operations.

  Methods include:
  - create_category
  - get_all_categories
  - update_category
  - delete_category
  - get_category_by_id

  Uses async database calls to interact with the PostgreSQL database.
  """

  def __init__(self, db: Database):
    """
    Initialize the CategoryService with a Database instance.
    """
    self.db = db

  async def create_category(self, name: str, color: str) -> int:
    """
    Insert a new category-service into the database.

    :param name: The name of the category-service.
    :param color: The color associated with the category-service.
    :return: The ID of the newly created category-service.
    """
    query = """
            INSERT INTO categories (name, color)
            VALUES ($1, $2)
            RETURNING id; \
            """
    return await self.db.insert_and_return_id(query, name, color)

  async def get_all_categories(self) -> List[Dict[str, Any]]:
    """
    Retrieve all categories from the database.

    :return: A list of dictionaries representing each category-service.
    """
    query = "SELECT * FROM categories ORDER BY id;"
    rows = await self.db.fetch_all(query)
    return [dict(row) for row in rows]

  async def update_category(self, category_id: int, name: str, color: str) -> str:
    """
    Update the name and color of an existing category-service.

    :param category_id: The ID of the category-service to update.
    :param name: The new name for the category-service.
    :param color: The new color for the category-service.
    :return: A string indicating the result (e.g., "UPDATE 1").
    """
    query = """
            UPDATE categories
            SET name  = $1,
                color = $2
            WHERE id = $3; \
            """
    return await self.db.execute(query, name, color, category_id)

  async def delete_category(self, category_id: int) -> str:
    """
    Delete a category-service by its ID.

    :param category_id: The ID of the category-service to delete.
    :return: A string indicating the result (e.g., "DELETE 1").
    """
    query = "DELETE FROM categories WHERE id = $1;"
    return await self.db.execute(query, category_id)

  async def get_category_by_id(self, category_id: int) -> Dict[str, Any]:
    """
    Retrieve a category-service by its ID.

    :param category_id: The ID of the category-service to fetch.
    :return: A dictionary of the category-service data, or None if not found.
    """
    query = "SELECT * FROM categories WHERE id = $1;"
    row = await self.db.fetch_one(query, category_id)
    return dict(row) if row else None

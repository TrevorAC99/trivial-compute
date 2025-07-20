"""
category_service.py

Provides the CategoryService class for managing category-related
database operations. This service handles creating, retrieving,
updating, and deleting category records using asynchronous
PostgreSQL queries via the provided Database connection.

Intended for use in business logic or API endpoints requiring
category data management.
"""

from typing import List, Dict, Any
from database.connection.db import Database


class CategoryService:
    """
    Service class encapsulating all category-related database operations.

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

        Args:
            db (Database): Database connection instance.
        """
        self.db = db

    async def create_category(self, name: str, color: str) -> int:
        """
        Insert a new category into the database.

        Args:
            name (str): The name of the category.
            color (str): The color associated with the category.

        Returns:
            int: The ID of the newly created category.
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

        Returns:
            List[Dict[str, Any]]: A list of dictionaries representing each category.
        """
        query = "SELECT * FROM categories ORDER BY id;"
        rows = await self.db.fetch_all(query)
        return [dict(row) for row in rows]

    async def update_category(self, category_id: int, name: str, color: str) -> str:
        """
        Update the name and color of an existing category.

        Args:
            category_id (int): The ID of the category to update.
            name (str): The new name for the category.
            color (str): The new color for the category.

        Returns:
            str: A string indicating the result (e.g., "UPDATE 1").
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
        Delete a category by its ID.

        Args:
            category_id (int): The ID of the category to delete.

        Returns:
            str: A string indicating the result (e.g., "DELETE 1").
        """
        query = "DELETE FROM categories WHERE id = $1;"
        return await self.db.execute(query, category_id)

    async def get_category_by_id(self, category_id: int) -> Dict[str, Any]:
        """
        Retrieve a category by its ID.

        Args:
            category_id (int): The ID of the category to fetch.

        Returns:
            Dict[str, Any]: A dictionary of the category data, or None if not found.
        """
        query = "SELECT * FROM categories WHERE id = $1;"
        row = await self.db.fetch_one(query, category_id)
        return dict(row) if row else None

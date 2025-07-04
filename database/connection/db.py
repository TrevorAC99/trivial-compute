"""
db.py

Asynchronous PostgreSQL database connection handler using asyncpg.

Provides a Database class that manages a connection pool, executes queries,
fetches data, and handles transactions. Connection parameters are loaded
from a `.env` file or passed explicitly.

Designed for easy integration with FastAPI or other async Python apps.
"""

import asyncpg
import os
from typing import Optional, Any, List, Tuple, Union
from dotenv import load_dotenv

dotenv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.env'))
load_dotenv(dotenv_path)

class Database:
    def __init__(self, dsn: Optional[str] = None):
        """
        Initialize the Database with a DSN (Data Source Name).
        If not provided, loads from the DATABASE_URL environment variable.

        Raises:
            ValueError: If no DSN is provided and DATABASE_URL is unset.
        """
        self.dsn: Optional[str] = dsn or os.getenv("DATABASE_URL")
        print(f"Using database DSN: {self.dsn}")
        if not self.dsn:
            raise ValueError("DATABASE_URL environment variable not set.")
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self) -> None:
        """Create a connection pool to the PostgreSQL database."""
        if not self.pool:
            try:
                self.pool = await asyncpg.create_pool(dsn=self.dsn)
            except Exception as e:
                print(f"Error creating database pool: {e}")
                raise

    async def disconnect(self) -> None:
        """Close the connection pool."""
        if self.pool:
            try:
                await self.pool.close()
            except Exception as e:
                print(f"Error closing database pool: {e}")
                raise

    async def fetch_one(self, query: str, *args: Any) -> Optional[asyncpg.Record]:
        """
        Execute a SELECT query and return a single row.

        Args:
            query (str): SQL query to execute.
            *args: Query parameters.

        Returns:
            Optional[asyncpg.Record]: Single database record or None.
        """
        if not self.pool:
            raise RuntimeError("Database connection pool is not initialized.")
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(query, *args)

    async def fetch_all(self, query: str, *args: Any) -> List[asyncpg.Record]:
        """
        Execute a SELECT query and return all matching rows.

        Args:
            query (str): SQL query to execute.
            *args: Query parameters.

        Returns:
            List[asyncpg.Record]: List of database records.
        """
        if not self.pool:
            raise RuntimeError("Database connection pool is not initialized.")
        async with self.pool.acquire() as conn:
            return await conn.fetch(query, *args)

    async def fetch_val(self, query: str, *args: Any) -> Any:
        """
        Execute a query and return a single scalar value.

        Args:
            query (str): SQL query to execute.
            *args: Query parameters.

        Returns:
            Any: Single scalar value from query.
        """
        if not self.pool:
            raise RuntimeError("Database connection pool is not initialized.")
        async with self.pool.acquire() as conn:
            return await conn.fetchval(query, *args)

    async def execute(self, query: str, *args: Any) -> str:
        """
        Execute a non-returning query (e.g., INSERT, UPDATE, DELETE).

        Args:
            query (str): SQL query to execute.
            *args: Query parameters.

        Returns:
            str: Status string returned by asyncpg (e.g., 'INSERT 0 1').
        """
        if not self.pool:
            raise RuntimeError("Database connection pool is not initialized.")
        async with self.pool.acquire() as conn:
            return await conn.execute(query, *args)

    async def insert_and_return_id(self, query: str, *args: Any) -> int:
        """
        Execute an INSERT query with RETURNING clause and return the generated ID.

        Args:
            query (str): INSERT SQL query with RETURNING id.
            *args: Query parameters.

        Returns:
            int: The generated primary key ID.
        """
        if not self.pool:
            raise RuntimeError("Database connection pool is not initialized.")
        async with self.pool.acquire() as conn:
            return await conn.fetchval(query, *args)

    async def transaction(self, queries: List[Tuple[str, Union[Tuple[Any, ...], List[Any]]]]) -> None:
        """
        Execute multiple queries in a single transaction.
        Rolls back all if any one fails.

        Args:
            queries (List[Tuple[str, Union[Tuple[Any, ...], List[Any]]]]):
                List of (query, parameters) tuples.
        """
        if not self.pool:
            raise RuntimeError("Database connection pool is not initialized.")
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                for query, params in queries:
                    await conn.execute(query, *params)



# Create a single instance to reuse
db = Database()

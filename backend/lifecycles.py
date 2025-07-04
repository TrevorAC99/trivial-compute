"""
lifecycles.py

Defines application lifecycle event handlers for Trivial Compute.

Includes async functions to connect to and disconnect from the database
when the FastAPI application starts up and shuts down, respectively.

These handlers should be registered with the FastAPI app instance
to manage database connection lifecycle properly.
"""

from database.connection.db import db

async def on_startup():
    """
    Connect to the database when the application starts.

    This ensures the database connection pool is ready
    before handling any incoming requests.
    """
    await db.connect()

async def on_shutdown():
    """
    Disconnect from the database when the application shuts down.

    This cleans up database connections and resources gracefully.
    """
    await db.disconnect()

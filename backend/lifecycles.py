"""
lifecycles.py

Defines application lifecycle event handlers for Trivial Compute.

Includes async functions to connect to and disconnect from the database
and Redis when the FastAPI application starts up and shuts down, respectively.

These handlers should be registered with the FastAPI app instance
to manage connection lifecycles properly.
"""

from database.connection.db import db
from database.connection.redis_client import redis_client  # Adjust path as needed

async def on_startup():
    """
    Connect to the database and Redis when the application starts.

    This ensures the database and Redis clients are ready
    before handling any incoming requests.
    """
    await db.connect()
    # Redis connection is lazy (connects on first command), but you can ping to test it
    try:
        await redis_client.client.ping()
        print("Redis is connected and reachable.")
    except Exception as e:
        print(f"Redis connection failed: {e}")
        raise

async def on_shutdown():
    """
    Disconnect from the database and Redis when the application shuts down.

    This cleans up database and Redis connections gracefully.
    """
    await db.disconnect()
    await redis_client.close()

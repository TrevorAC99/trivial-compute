"""
main.py

Main FastAPI application entry point for Trivial Compute.

Sets up the application instance, connects to the database on startup,
disconnects on shutdown, and includes all routers with appropriate prefixes
and tags for modular API organization.
"""

from fastapi import FastAPI
from .routers import home, category, question
from database.connection.db import db

app = FastAPI(title="Trivial Compute")


@app.on_event("startup")
async def startup():
    """
    Connect to the database when the application starts.
    """
    await db.connect()

@app.on_event("shutdown")
async def shutdown():
    """
    Disconnect from the database when the application shuts down.
    """
    await db.disconnect()


# Include home router
app.include_router(
    home.router,
    prefix="/default",
    tags=["Home"]
)

# Include category router
app.include_router(
    category.router,
    prefix="/categories",
    tags=["Category"]
)

# Include question router
app.include_router(
    question.router,
    prefix="/questions",
    tags=["Question"]
)

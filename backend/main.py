"""
main.py

Main FastAPI application entry point for Trivial Compute.

Sets up the application instance, connects to the database on startup,
disconnects on shutdown, and includes all routers with appropriate prefixes
and tags for modular API organization.
"""

from fastapi import FastAPI
from .lifecycles import on_startup, on_shutdown
from .routers import home, category, question
from .middleware import setup_cors

app = FastAPI(title="Trivial Compute")

setup_cors(app)

app.on_event("startup")(on_startup)    # Register startup event handler
app.on_event("shutdown")(on_shutdown)  # Register shutdown event handler

# Include home router
app.include_router(
    home.router,
    prefix="/default",
    tags=["Home"]
)

# Include category-service router
app.include_router(
    category.router,
    prefix="/categories",
    tags=["Category"]
)

# Include question-service router
app.include_router(
    question.router,
    prefix="/questions",
    tags=["Question"]
)

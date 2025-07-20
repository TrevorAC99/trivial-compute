"""
home.py

FastAPI router module for the home endpoint.

Provides a basic welcome message for the root path of the API.

Endpoints:
- GET / : Root endpoint returning a welcome message
"""

from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def read_home() -> dict[str, str]:
    """
    Root endpoint returning a welcome message.
    """
    return {"message": "Welcome to the Trivial Compute Game!"}

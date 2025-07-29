"""
middleware.py

This module contains middleware setup functions for the FastAPI application.

Currently, it provides configuration for Cross-Origin Resource Sharing (CORS),
allowing the frontend application to communicate securely with the backend
by permitting cross-origin HTTP requests from specified origins.

Usage:
    Import the setup function and call it with your FastAPI app instance
    to enable the middleware.

Example:
    from fastapi import FastAPI
    from .middleware import setup_cors

    app = FastAPI()
    setup_cors(app)
"""

from fastapi.middleware.cors import CORSMiddleware

def setup_cors(app):
    """
    Configures and adds the CORS middleware to the FastAPI app.

    This middleware enables cross-origin requests from allowed origins,
    essential for frontend-backend communication when they run on different domains or ports.

    Args:
        app (FastAPI): The FastAPI application instance to configure.
    """

    origins = [
        "http://localhost:4200",  # Frontend dev server URL - adjust as needed for production,
        "https://localhost:4200", # possibly use an environment variable.
        "http://127.0.0.1:4200",
        "https://127.0.0.1:4200",
    ]

    # Add CORS middleware with permissive settings for development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,       # Allowed origins for cross-origin requests
        allow_credentials=True,      # Allow cookies, authorization headers, etc.
        allow_methods=["*"],         # Allow all HTTP methods (GET, POST, PUT, DELETE, etc.)
        allow_headers=["*"],         # Allow all headers
    )

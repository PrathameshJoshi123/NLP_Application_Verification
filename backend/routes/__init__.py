"""
Backend Routes Package

Contains API route definitions and endpoint handlers for
various backend services.
"""

from .stage2_routes import router as stage2_router

__all__ = ["stage2_router"]

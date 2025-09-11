"""
Middleware package for auth service
"""

from .logging import RequestLoggingMiddleware

__all__ = ["RequestLoggingMiddleware"]

"""
Middleware package for notes service
"""

from .logging import RequestLoggingMiddleware

__all__ = ["RequestLoggingMiddleware"]

"""
FastAPI Middleware for centralized request/response logging
"""

import time
import json
from typing import Callable
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logging import get_logger

logger = get_logger(__name__)

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log all HTTP requests and responses"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Start timing
        start_time = time.time()
        
        # Extract request info
        method = request.method
        url = str(request.url)
        path = request.url.path
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        
        # Extract user info if available (from JWT token)
        user_id = None
        username = None
        if hasattr(request.state, 'user'):
            user_id = getattr(request.state.user, 'id', None)
            username = getattr(request.state.user, 'username', None)
        
        # Log incoming request
        logger.info("HTTP request received", extra={
            "event_type": "http_request",
            "method": method,
            "path": path,
            "url": url,
            "client_ip": client_ip,
            "user_agent": user_agent[:100] if user_agent else None,  # Truncate long user agents
            "user_id": user_id,
            "username": username
        })
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate response time
            response_time_ms = (time.time() - start_time) * 1000
            
            # Log successful response
            logger.info("HTTP response sent", extra={
                "event_type": "http_response", 
                "method": method,
                "path": path,
                "status_code": response.status_code,
                "response_time_ms": round(response_time_ms, 2),
                "client_ip": client_ip,
                "user_id": user_id,
                "username": username
            })
            
            return response
            
        except Exception as e:
            # Calculate response time for errors
            response_time_ms = (time.time() - start_time) * 1000
            
            # Log error response
            logger.error("HTTP request failed", extra={
                "event_type": "http_error",
                "method": method,
                "path": path,
                "error": str(e),
                "error_type": type(e).__name__,
                "response_time_ms": round(response_time_ms, 2),
                "client_ip": client_ip,
                "user_id": user_id,
                "username": username
            })
            
            # Return generic error response
            return JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"}
            )

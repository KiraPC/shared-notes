"""
SharedNotes Auth Service - Authentication Microservice
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.core.config import settings
from app.core.database import Base  # Removed engine import here
from app.core.logging import setup_logging, get_logger
from app.middleware.logging import RequestLoggingMiddleware
from app.routers import users, sessions, tokens, health

# Import models for SQLAlchemy registration
from app.models import user, session

# Setup JSON logging
setup_logging(settings.LOG_LEVEL)
logger = get_logger(__name__)

# FastAPI initialization
app = FastAPI(
    title="SharedNotes Auth Service",
    description="Microservice for authentication and user management of SharedNotes system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

logger.info("Auth service initializing", extra={
    "service": "auth-service",
    "version": "1.0.0"
})

# Function to initialize database (called only when necessary)
def init_db():
    """Initialize database by creating tables"""
    from app.core.database import engine
    logger.info("Initializing database tables")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request Logging Middleware
app.add_middleware(RequestLoggingMiddleware)

# RESTful Routers
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["Sessions"])
app.include_router(tokens.router, prefix="/api/v1/tokens", tags=["Tokens"])

logger.info("API routes registered successfully")

@app.on_event("startup")
async def startup_event():
    """Initialize the database on startup"""
    logger.info("Auth service starting up")
    init_db()
    logger.info("Auth service startup completed")

@app.get("/", include_in_schema=False)
async def root():
    """Redirect to API documentation"""
    return RedirectResponse(url="/docs")

if __name__ == "__main__":
    logger.info("Starting auth service via uvicorn")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )

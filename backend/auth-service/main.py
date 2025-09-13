"""
SharedNotes Auth Service - Authentication Microservice
"""

import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.core.config import settings
from app.core.database import Base
from app.core.logging import setup_logging, get_logger
from app.middleware.logging import RequestLoggingMiddleware
from app.routers import users, sessions, tokens, health

# Import models for SQLAlchemy registration
from app.models import user, session


setup_logging(settings.LOG_LEVEL)
logger = get_logger(__name__)

# Function to initialize database
def init_db():
    """Initialize database by creating tables"""
    from app.core.database import engine
    logger.info("Initializing database tables")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Auth service starting up")
    init_db()
    logger.info("Auth service startup completed")
    
    yield
    
    logger.info("Auth service shutting down")


app = FastAPI(
    title="SharedNotes Auth Service",
    description="Microservice for authentication and user management of SharedNotes system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

logger.info("Auth service initializing", extra={
    "service": "auth-service",
    "version": "1.0.0"
})


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RequestLoggingMiddleware)

app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["Sessions"])
app.include_router(tokens.router, prefix="/api/v1/tokens", tags=["Tokens"])

logger.info("API routes registered successfully")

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

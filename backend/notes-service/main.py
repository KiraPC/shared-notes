"""
Notes Service - FastAPI Main App
Microservice for shared notes management
"""

import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base
from app.core.logging import setup_logging, get_logger
from app.middleware.logging import RequestLoggingMiddleware
from app.routers import health, notes, shares, search, tags
from app.events import TriggerService, NotesEventListener

# Setup JSON logging
setup_logging(settings.LOG_LEVEL)
logger = get_logger(__name__)

# Global event listener instance
event_listener = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle"""
    global event_listener
    
    # Startup
    logger.info("Notes Service starting up", extra={
        "service": "notes-service", 
        "version": settings.VERSION
    })
    
    # Initialize database
    init_db()
    
    # Create database triggers
    try:
        await TriggerService.create_all_triggers()
        logger.info("Database triggers created successfully")
    except Exception as e:
        logger.error("Failed to create database triggers", extra={"error": str(e)})

    # Start event listener
    try:
        event_listener = NotesEventListener()
        asyncio.create_task(event_listener.start_listening())
        logger.info("Event listener started successfully")
    except Exception as e:
        logger.warning("Failed to start event listener", extra={"error": str(e)})
    
    yield
    
    # Shutdown
    logger.info("Notes Service shutting down")
    
    # Stop event listener
    if event_listener:
        event_listener.stop()
        logger.info("Event listener stopped")
        
# Create database tables
def init_db():
    """Initialize database by creating all tables"""
    logger.info("Initializing database tables")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")

# Initialize FastAPI app
app = FastAPI(
    title="Notes Service",
    description="Microservice for shared notes management with JWT authentication",
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

logger.info("Notes Service initializing", extra={
    "service": "notes-service",
    "version": settings.VERSION
})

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

# Include routers
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(notes.router, prefix="/api/v1/notes", tags=["Notes"])
app.include_router(shares.router, prefix="/api/v1/notes", tags=["Shares"])
app.include_router(search.router, prefix="/api/v1/search", tags=["Search"])
app.include_router(tags.router, prefix="/api/v1/tags", tags=["Tags"])

logger.info("API routes registered successfully")

@app.get("/", include_in_schema=False)
async def root():
    """Redirect to documentation"""
    return RedirectResponse(url="/docs")

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting notes service via uvicorn", extra={
        "host": "0.0.0.0",
        "port": 8002,
        "debug": settings.DEBUG
    })
    
    # Start server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8002,
        reload=settings.DEBUG
    )

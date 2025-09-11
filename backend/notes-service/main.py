"""
Notes Service - FastAPI Main Ap    # Create database triggers
Microservice for shared notes management
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base
from app.routers import health, notes, shares, search
from app.events import TriggerService, NotesEventListener

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global event listener instance
event_listener = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle"""
    global event_listener
    
    # Startup
    logger.info("🚀 Starting Notes Service...")
    
    # Initialize database
    init_db()
    
    # Create database triggers
    try:
        await TriggerService.create_all_triggers()
        logger.info("✅ Database triggers created")
    except Exception as e:
        logger.error(f"❌ Failed to create triggers: {e}")

    # Start event listener
    try:
        event_listener = NotesEventListener()
        asyncio.create_task(event_listener.start_listening())
        logger.info("✅ Event listener started")
    except Exception as e:
        logger.warning(f"⚠️  Failed to start event listener: {e}")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Notes Service...")
    
    # Stop event listener
    if event_listener:
        event_listener.stop()
        logger.info("🛑 Event listener stopped")
        
# Create database tables
def init_db():
    """Initialize database by creating all tables"""
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables created")

# Initialize FastAPI app
app = FastAPI(
    title="Notes Service",
    description="Microservice for shared notes management with JWT authentication",
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(notes.router, prefix="/api/v1/notes", tags=["Notes"])
app.include_router(shares.router, prefix="/api/v1/notes", tags=["Shares"])
app.include_router(search.router, prefix="/api/v1/search", tags=["Search"])

@app.get("/", include_in_schema=False)
async def root():
    """Redirect to documentation"""
    return RedirectResponse(url="/docs")

if __name__ == "__main__":
    import uvicorn
    
    # Start server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8002,
        reload=settings.DEBUG
    )

"""
Notes Service - FastAPI Main Application
Microservice for shared notes management
"""

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine, Base
from app.routers import health, notes, shares

# Create database tables
def init_db():
    """Initialize database by creating all tables"""
    Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Notes Service",
    description="Microservice for shared notes management with JWT authentication",
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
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

@app.get("/", include_in_schema=False)
async def root():
    """Redirect to documentation"""
    return RedirectResponse(url="/docs")

if __name__ == "__main__":
    import uvicorn
    
    # Initialize database
    init_db()
    
    # Start server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8002,
        reload=settings.DEBUG
    )

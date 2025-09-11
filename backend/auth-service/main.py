"""
SharedNotes Auth Service - Authentication Microservice
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.core.config import settings
from app.core.database import Base  # Removed engine import here
from app.routers import users, sessions, tokens, health

# Import models for SQLAlchemy registration
from app.models import user, session

# FastAPI initialization
app = FastAPI(
    title="SharedNotes Auth Service",
    description="Microservice for authentication and user management of SharedNotes system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Function to initialize database (called only when necessary)
def init_db():
    """Initialize database by creating tables"""
    from app.core.database import engine
    Base.metadata.create_all(bind=engine)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# RESTful Routers
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["Sessions"])
app.include_router(tokens.router, prefix="/api/v1/tokens", tags=["Tokens"])

@app.get("/", include_in_schema=False)
async def root():
    """Redirect to API documentation"""
    return RedirectResponse(url="/docs")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )

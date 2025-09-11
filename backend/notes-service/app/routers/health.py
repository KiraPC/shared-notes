"""
Health Router for Notes Service
"""

from fastapi import APIRouter
from app.core.config import settings

router = APIRouter()

@router.get("/")
async def health_check():
    """Health check endpoint to verify service status"""
    return {
        "status": "healthy",
        "service": "notes-service", 
        "version": settings.VERSION
    }

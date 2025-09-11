"""
Tags Router - User-scoped tag management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.user import CurrentUser
from app.schemas.tag import TagCreate, TagUpdate, TagResponse
from app.schemas.note import MessageResponse
from app.services.tags import TagService

router = APIRouter()

def get_tag_service(db: Session = Depends(get_db)) -> TagService:
    """Dependency for TagService"""
    return TagService(db)

@router.get("/", response_model=List[TagResponse])
async def get_my_tags(
    current_user: CurrentUser = Depends(get_current_user),
    tag_service: TagService = Depends(get_tag_service)
):
    """Get all tags for the current user"""
    tags = tag_service.get_user_tags(current_user.id)
    return tags

@router.get("/{tag_name}", response_model=TagResponse)
async def get_tag_by_name(
    tag_name: str,
    current_user: CurrentUser = Depends(get_current_user),
    tag_service: TagService = Depends(get_tag_service)
):
    """Get a specific tag by name for the current user"""
    tag = tag_service.get_user_tag_by_name(current_user.id, tag_name)
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tag '{tag_name}' not found"
        )
    return tag

@router.post("/", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
async def create_tag(
    tag_data: TagCreate,
    current_user: CurrentUser = Depends(get_current_user),
    tag_service: TagService = Depends(get_tag_service)
):
    """Create a new tag for the current user"""
    try:
        tag = tag_service.create_tag(current_user.id, tag_data)
        return tag
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.put("/{tag_name}", response_model=TagResponse)
async def update_tag(
    tag_name: str,
    tag_data: TagUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    tag_service: TagService = Depends(get_tag_service)
):
    """Update a tag for the current user"""
    try:
        tag = tag_service.update_tag(current_user.id, tag_name, tag_data)
        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tag '{tag_name}' not found"
            )
        return tag
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete("/{tag_name}", response_model=MessageResponse)
async def delete_tag(
    tag_name: str,
    current_user: CurrentUser = Depends(get_current_user),
    tag_service: TagService = Depends(get_tag_service)
):
    """Delete a tag for the current user"""
    success = tag_service.delete_tag(current_user.id, tag_name)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tag '{tag_name}' not found"
        )
    return MessageResponse(message=f"Tag '{tag_name}' deleted successfully")

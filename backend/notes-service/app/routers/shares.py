"""
Shares Router
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.user import CurrentUser
from app.schemas.note import (
    NoteShareCreate,
    NoteShareResponse,
    MessageResponse
)
from app.services.shares import NoteShareService

router = APIRouter()
security = HTTPBearer()

def get_share_service(db: Session = Depends(get_db)) -> NoteShareService:
    """Dependency for NoteShareService"""
    return NoteShareService(db)

def get_access_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Extract access token from Authorization header"""
    return credentials.credentials

@router.post("/{note_id}/shares", response_model=NoteShareResponse, status_code=status.HTTP_201_CREATED)
async def share_note(
    note_id: int,
    share_data: NoteShareCreate,
    current_user: CurrentUser = Depends(get_current_user),
    access_token: str = Depends(get_access_token),
    share_service: NoteShareService = Depends(get_share_service)
):
    """
    Share a note with another user
    """
    try:
        share = await share_service.share_note(note_id, share_data, current_user, access_token)
        
        if not share:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Note not found or you don't have permission to share it"
            )
        
        return NoteShareResponse.model_validate(share)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sharing note: {str(e)}"
        )

@router.get("/{note_id}/shares", response_model=List[NoteShareResponse])
async def get_note_shares(
    note_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    share_service: NoteShareService = Depends(get_share_service)
):
    """
    Get all shares for a note
    Only owner can see shares
    """
    shares = share_service.get_note_shares(note_id, current_user)
    
    if not shares and note_id:
        # Check if note exists and belongs to user
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found or you don't have permission to see shares"
        )
    
    return [NoteShareResponse.model_validate(share) for share in shares]

@router.delete("/{note_id}/shares/{share_id}", response_model=MessageResponse)
async def remove_note_share(
    note_id: int,
    share_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    share_service: NoteShareService = Depends(get_share_service)
):
    """
    Remove note share
    
    Permissions:
    - Owner: can remove any share
    - Recipient: can remove only their own share
    """
    success = share_service.remove_share(note_id, share_id, current_user)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Share not found or you don't have permission to remove it"
        )
    
    return MessageResponse(
        message="Share removed successfully"
    )

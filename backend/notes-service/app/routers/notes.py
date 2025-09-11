"""
Notes Router
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.user import CurrentUser
from app.schemas.note import (
    NoteCreate, 
    NoteUpdate, 
    NoteResponse, 
    MessageResponse
)
from app.services.notes import NotesService

router = APIRouter()

def get_notes_service(db: Session = Depends(get_db)) -> NotesService:
    """Dependency for NotesService"""
    return NotesService(db)

@router.post("/", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(
    note_data: NoteCreate,
    current_user: CurrentUser = Depends(get_current_user),
    notes_service: NotesService = Depends(get_notes_service)
):
    """Create a new note"""
    try:
        note = notes_service.create_note(note_data, current_user)
        
        # Create response with additional metadata
        response = NoteResponse.model_validate(note)
        response.is_shared = False  # Newly created note, not shared
        response.can_edit = True    # Owner can always edit
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating note: {str(e)}"
        )

@router.get("/", response_model=list[NoteResponse])
async def get_my_notes(
    tag_names: Optional[List[str]] = Query(None, description="Filter by tag names"),
    current_user: CurrentUser = Depends(get_current_user),
    notes_service: NotesService = Depends(get_notes_service)
):
    """
    Get only user's own notes (not shared ones)
    Optional tag filtering by names
    """
    try:
        # Direct filtering by tag names in the service
        my_notes = notes_service.get_user_notes(current_user, tag_names)
        my_notes_response = []
        for note in my_notes:
            response = NoteResponse.model_validate(note)
            response.is_shared = False
            response.can_edit = True
            my_notes_response.append(response)
        
        return my_notes_response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving notes: {str(e)}"
        )

@router.get("/shared", response_model=list[NoteResponse])
async def get_shared_notes(
    current_user: CurrentUser = Depends(get_current_user),
    notes_service: NotesService = Depends(get_notes_service)
):
    """
    Get only notes shared with the user
    """
    try:
        # Only notes shared with user
        shared_notes = notes_service.get_shared_notes(current_user)
        shared_notes_response = []
        for note in shared_notes:
            response = NoteResponse.model_validate(note)
            response.is_shared = True
            response.can_edit = False  # Shared notes are read-only
            shared_notes_response.append(response)
        
        return shared_notes_response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving shared notes: {str(e)}"
        )

@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(
    note_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    notes_service: NotesService = Depends(get_notes_service)
):
    """
    Get specific note by IDid}
    Automatically checks permissions (owner/shared)
    """
    note = notes_service.get_note_by_id(note_id, current_user)
    
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found or you don't have permission to access it"
        )
    
    # Determine metadata for response
    response = NoteResponse.model_validate(note)
    response.is_shared = note.owner_id != current_user.id
    response.can_edit = notes_service.can_user_edit_note(note_id, current_user)
    
    return response

@router.put("/{note_id}", response_model=NoteResponse)
async def update_note(
    note_id: int,
    note_data: NoteUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    notes_service: NotesService = Depends(get_notes_service)
):
    """
    Update a noteid}
    Only owner can modify the note
    """
    note = notes_service.update_note(note_id, note_data, current_user)
    
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found or you don't have permission to modify it"
        )
    
    response = NoteResponse.model_validate(note)
    response.is_shared = False  # If can modify, is the owner
    response.can_edit = True
    
    return response

@router.delete("/{note_id}", response_model=MessageResponse)
async def delete_note(
    note_id: int,
    current_user: CurrentUser = Depends(get_current_user),
    notes_service: NotesService = Depends(get_notes_service)
):
    """
    Delete a noteid}
    Only owner can delete the note
    """
    success = notes_service.delete_note(note_id, current_user)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found or you don't have permission to delete it"
        )
    
    return MessageResponse(
        message="Note deleted successfully"
    )

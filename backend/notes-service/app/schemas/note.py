"""
Pydantic schemas for note management
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from app.schemas.tag import TagResponse

class NoteCreate(BaseModel):
    """Schema for note creation"""
    title: str = Field(..., min_length=1, max_length=200, description="Note title")
    content: str = Field(..., min_length=1, description="Note content")
    tag_names: Optional[List[str]] = Field(default=[], description="List of tag names to assign")

class NoteUpdate(BaseModel):
    """Schema for note update"""
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="New title")
    content: Optional[str] = Field(None, min_length=1, description="New content")
    tag_names: Optional[List[str]] = Field(None, description="List of tag names to assign")

class NoteResponse(BaseModel):
    """Schema for note response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    title: str
    content: str
    owner_id: int
    owner_username: str
    is_shared: bool = False  # Indicates if note is shared with current user
    can_edit: bool = True    # Indicates if user can edit the note
    share_count: int = 0     # Number of users this note is shared with
    tags: List[TagResponse] = Field(default_factory=list, description="Associated tags")
    created_at: datetime
    updated_at: Optional[datetime]

class NoteShareCreate(BaseModel):
    """Schema for note sharing"""
    shared_with_username: str = Field(..., min_length=3, max_length=50, description="Recipient username")

class NoteShareResponse(BaseModel):
    """Schema for sharing response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    note_id: int
    shared_with_user_id: int
    shared_with_username: str
    shared_by_user_id: int
    shared_by_username: str
    shared_at: datetime

class NotesListResponse(BaseModel):
    """Schema for notes list"""
    my_notes: List[NoteResponse] = Field(default_factory=list, description="Notes created by user")
    shared_notes: List[NoteResponse] = Field(default_factory=list, description="Notes shared with user")

class MessageResponse(BaseModel):
    """Schema for generic messages"""
    message: str = Field(..., description="Response message")
    success: bool = Field(default=True, description="Operation status")

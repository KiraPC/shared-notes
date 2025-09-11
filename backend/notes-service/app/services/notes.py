"""
Service for note management
"""

from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_

from app.models.note import Note, NoteShare
from app.models.tag import Tag
from app.schemas.note import NoteCreate, NoteUpdate
from app.schemas.user import CurrentUser

class NotesService:
    """Service for CRUD operations on notes"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_note(self, note_data: NoteCreate, owner: CurrentUser) -> Note:
        """Create a new note"""
        db_note = Note(
            title=note_data.title,
            content=note_data.content,
            owner_id=owner.id,
            owner_username=owner.username
        )
        
        # Add tags if provided
        if note_data.tag_names:
            tags = self._get_or_create_tags(note_data.tag_names, owner.id)
            db_note.tags = tags
        
        self.db.add(db_note)
        self.db.commit()
        self.db.refresh(db_note)
        return db_note
    
    def get_note_by_id(self, note_id: int, current_user: CurrentUser) -> Optional[Note]:
        """
        Get note by ID with permission checks:
        - Owner: can always access
        - Shared: can access if shared with them
        """
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.is_deleted == False
        ).first()
        
        if not note:
            return None
        
        # Check permissions
        if note.owner_id == current_user.id:
            return note  # Owner
        
        # Check if shared with current user
        shared = self.db.query(NoteShare).filter(
            NoteShare.note_id == note_id,
            NoteShare.shared_with_user_id == current_user.id,
            NoteShare.is_active == True
        ).first()
        
        if shared:
            return note  # Shared note
        
        return None  # No permission
    
    def update_note(self, note_id: int, note_data: NoteUpdate, current_user: CurrentUser) -> Optional[Note]:
        """
        Update note - only owner can modify
        """
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.owner_id == current_user.id,  # Only owner
            Note.is_deleted == False
        ).first()
        
        if not note:
            return None
        
        # Update fields if provided
        if note_data.title is not None:
            note.title = note_data.title
        if note_data.content is not None:
            note.content = note_data.content
        
        # Update tags if provided
        if note_data.tag_names is not None:
            tags = self._get_or_create_tags(note_data.tag_names, current_user.id)
            note.tags = tags
        
        self.db.commit()
        self.db.refresh(note)
        return note
    
    def delete_note(self, note_id: int, current_user: CurrentUser) -> bool:
        """
        Delete note (soft delete) - only owner can delete
        """
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.owner_id == current_user.id,  # Only owner
            Note.is_deleted == False
        ).first()
        
        if not note:
            return False
        
        note.is_deleted = True
        self.db.commit()
        return True
    
    def get_user_notes(self, current_user: CurrentUser, tag_names: Optional[List[str]] = None) -> List[Note]:
        """Get all notes created by user with share information and optional tag filtering"""
        # Query notes with share count using a subquery
        share_count_subquery = (
            self.db.query(
                NoteShare.note_id,
                func.count(NoteShare.id).label('share_count')
            )
            .filter(NoteShare.is_active == True)
            .group_by(NoteShare.note_id)
            .subquery()
        )
        
        # Base query with share count and tags
        query = (
            self.db.query(
                Note,
                func.coalesce(share_count_subquery.c.share_count, 0).label('share_count')
            )
            .options(joinedload(Note.tags))
            .outerjoin(share_count_subquery, Note.id == share_count_subquery.c.note_id)
            .filter(
                Note.owner_id == current_user.id,
                Note.is_deleted == False
            )
        )
        
        # Apply tag filter if provided - filter directly by tag names
        if tag_names:
            query = query.join(Note.tags).filter(
                Tag.name.in_(tag_names),
                Tag.user_id == current_user.id  # Only user's own tags
            )
        
        notes_with_shares = query.order_by(Note.updated_at.desc()).all()
        
        # Add share_count as attribute to Note objects
        notes = []
        for note, share_count in notes_with_shares:
            note.share_count = share_count
            note.is_shared = share_count > 0
            notes.append(note)
        
        return notes
    
    def get_shared_notes(self, current_user: CurrentUser) -> List[Note]:
        """Get all notes shared with user"""
        return self.db.query(Note).join(NoteShare).filter(
            NoteShare.shared_with_user_id == current_user.id,
            NoteShare.is_active == True,
            Note.is_deleted == False
        ).order_by(NoteShare.shared_at.desc()).all()
    
    def can_user_edit_note(self, note_id: int, current_user: CurrentUser) -> bool:
        """Check if user can edit note - Only owner can modify"""
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.is_deleted == False
        ).first()
        
        if not note:
            return False
        
        # Only owner can modify
        return note.owner_id == current_user.id
    
    def _get_or_create_tags(self, tag_names: List[str], user_id: int) -> List[Tag]:
        """Get existing tags or create new ones for the user"""
        tags = []
        
        for tag_name in tag_names:
            tag_name = tag_name.strip()
            if not tag_name:
                continue
                
            # Try to find existing tag for this user
            tag = self.db.query(Tag).filter(
                Tag.name == tag_name,
                Tag.user_id == user_id
            ).first()
            
            # Create new tag if doesn't exist
            if not tag:
                tag = Tag(
                    name=tag_name,
                    user_id=user_id,
                    color="#3B82F6"  # Default blue color
                )
                self.db.add(tag)
                self.db.flush()  # Get the ID without committing
            
            tags.append(tag)
        
        return tags

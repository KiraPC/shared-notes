"""
Service for note sharing
"""

import httpx
from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.note import Note, NoteShare
from app.schemas.note import NoteShareCreate
from app.schemas.user import CurrentUser
from app.core.config import settings

class NoteShareService:
    """Service for note sharing management"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def verify_user_exists(self, username: str, access_token: str) -> Optional[dict]:
        """Verify that user exists in auth-service"""
        try:
            async with httpx.AsyncClient() as client:
                # Call auth-service to search user by username
                response = await client.get(
                    f"{settings.AUTH_SERVICE_URL}/api/v1/users/search",
                    params={"username": username},
                    headers={"Authorization": f"Bearer {access_token}"},
                    timeout=5.0
                )
                
                if response.status_code == 200:
                    user_data = response.json()
                    return {
                        "id": user_data["id"],
                        "username": user_data["username"]
                    }
                    
        except Exception:
            pass
        
        return None
    
    async def share_note(self, note_id: int, share_data: NoteShareCreate, current_user: CurrentUser, access_token: str) -> Optional[NoteShare]:
        """
        Share note with another user
        """
        # Verify note exists and belongs to user
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.owner_id == current_user.id,  # Only owner can share
            Note.is_deleted == False
        ).first()
        
        if not note:
            return None
        
        # Verify target user exists
        target_user = await self.verify_user_exists(share_data.shared_with_username, access_token)
        if not target_user:
            raise ValueError("Target user not found")
        
        # Don't share with self
        if target_user["id"] == current_user.id:
            raise ValueError("Cannot share note with yourself")
        
        # Check if already shared
        existing_share = self.db.query(NoteShare).filter(
            NoteShare.note_id == note_id,
            NoteShare.shared_with_user_id == target_user["id"],
            NoteShare.is_active == True
        ).first()
        
        if existing_share:
            raise ValueError("Note already shared with this user")
        
        # Create share
        db_share = NoteShare(
            note_id=note_id,
            shared_with_user_id=target_user["id"],
            shared_with_username=target_user["username"],
            shared_by_user_id=current_user.id,
            shared_by_username=current_user.username
        )
        
        self.db.add(db_share)
        self.db.commit()
        self.db.refresh(db_share)
        return db_share
    
    def get_note_shares(self, note_id: int, current_user: CurrentUser) -> List[NoteShare]:
        """Get all shares for a note (owner only)"""
        # Verify note belongs to user
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.owner_id == current_user.id,
            Note.is_deleted == False
        ).first()
        
        if not note:
            return []
        
        return self.db.query(NoteShare).filter(
            NoteShare.note_id == note_id,
            NoteShare.is_active == True
        ).order_by(NoteShare.shared_at.desc()).all()
    
    def remove_share(self, note_id: int, share_id: int, current_user: CurrentUser) -> bool:
        """
        Remove note share
        - Owner: can remove any share
        - Recipient: can remove only their own share
        """
        share = self.db.query(NoteShare).filter(
            NoteShare.id == share_id,
            NoteShare.note_id == note_id,
            NoteShare.is_active == True
        ).first()
        
        if not share:
            return False
        
        # Check permissions
        note = self.db.query(Note).filter(Note.id == note_id).first()
        
        # Note owner can remove any share
        if note and note.owner_id == current_user.id:
            share.is_active = False
            self.db.commit()
            return True
        
        # Recipient can remove only their own share
        if share.shared_with_user_id == current_user.id:
            share.is_active = False
            self.db.commit()
            return True
        
        return False
    
    def get_user_shared_notes_with_details(self, current_user: CurrentUser) -> List[dict]:
        """
        Get notes shared with user including sharing details
        """
        shares = self.db.query(NoteShare).join(Note).filter(
            NoteShare.shared_with_user_id == current_user.id,
            NoteShare.is_active == True,
            Note.is_deleted == False
        ).all()
        
        return [
            {
                "note": share.note,
                "share_details": share,
                "shared_by": share.shared_by_username
            }
            for share in shares
        ]

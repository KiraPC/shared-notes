"""
Tag Service
"""

from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.tag import Tag
from app.schemas.tag import TagCreate, TagUpdate

class TagService:
    """Service for managing tags"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_tags(self, user_id: int) -> List[Tag]:
        """Get all tags for a specific user"""
        return self.db.query(Tag).filter(Tag.user_id == user_id).order_by(Tag.name).all()
    
    def get_user_tag_by_name(self, user_id: int, name: str) -> Optional[Tag]:
        """Get a specific tag by name for a user"""
        return self.db.query(Tag).filter(
            Tag.user_id == user_id,
            Tag.name == name
        ).first()
    
    def create_tag(self, user_id: int, tag_data: TagCreate) -> Tag:
        """Create a new tag for a user"""
        # Check if tag already exists for this user
        existing_tag = self.get_user_tag_by_name(user_id, tag_data.name)
        if existing_tag:
            return existing_tag
        
        db_tag = Tag(
            name=tag_data.name,
            user_id=user_id,
            color=tag_data.color
        )
        self.db.add(db_tag)
        self.db.commit()
        self.db.refresh(db_tag)
        return db_tag
    
    def update_tag(self, user_id: int, tag_name: str, tag_data: TagUpdate) -> Optional[Tag]:
        """Update a tag for a user"""
        tag = self.get_user_tag_by_name(user_id, tag_name)
        if not tag:
            return None
        
        # Check if new name conflicts with existing tag
        if tag_data.name and tag_data.name != tag.name:
            existing_tag = self.get_user_tag_by_name(user_id, tag_data.name)
            if existing_tag:
                raise ValueError(f"Tag '{tag_data.name}' already exists")
        
        # Update fields
        if tag_data.name is not None:
            tag.name = tag_data.name
        if tag_data.color is not None:
            tag.color = tag_data.color
        
        self.db.commit()
        self.db.refresh(tag)
        return tag
    
    def delete_tag(self, user_id: int, tag_name: str) -> bool:
        """Delete a tag for a user"""
        tag = self.get_user_tag_by_name(user_id, tag_name)
        if not tag:
            return False
        
        self.db.delete(tag)
        self.db.commit()
        return True


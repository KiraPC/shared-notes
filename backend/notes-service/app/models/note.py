"""
SQLAlchemy models for Notes Service
"""

from sqlalchemy import Column, String, Integer, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.tag import note_tags

class Note(Base):
    """Note model"""
    
    __tablename__ = "notes"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    content = Column(Text, nullable=False)
    
    # Reference to owner user (from auth-service)
    owner_id = Column(Integer, nullable=False, index=True)
    owner_username = Column(String(50), nullable=False, index=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Flags
    is_deleted = Column(Boolean, default=False)  # Soft delete
    
    # Relationships
    shares = relationship("NoteShare", back_populates="note", cascade="all, delete-orphan")
    tags = relationship("Tag", secondary=note_tags, back_populates="notes")
    
    def __repr__(self):
        return f"<Note(id={self.id}, title='{self.title}', owner='{self.owner_username}')>"

class NoteShare(Base):
    """Note sharing model between users"""
    
    __tablename__ = "note_shares"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # References
    note_id = Column(Integer, ForeignKey("notes.id"), nullable=False, index=True)
    shared_with_user_id = Column(Integer, nullable=False, index=True)  # Recipient user ID
    shared_with_username = Column(String(50), nullable=False, index=True)  # Recipient username
    shared_by_user_id = Column(Integer, nullable=False)  # Sharing user ID
    shared_by_username = Column(String(50), nullable=False)  # Sharing username
    
    # Metadata
    shared_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Flags
    is_active = Column(Boolean, default=True)  # Active sharing
    
    # Relationship
    note = relationship("Note", back_populates="shares")
    
    def __repr__(self):
        return f"<NoteShare(note_id={self.note_id}, shared_with='{self.shared_with_username}')>"

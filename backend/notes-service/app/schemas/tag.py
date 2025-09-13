"""
Pydantic schemas for Tag operations
"""

from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class TagBase(BaseModel):
    """Base tag schema"""
    name: str = Field(..., min_length=1, max_length=50, description="Tag name")
    color: Optional[str] = Field("#3B82F6", pattern=r"^#[0-9A-Fa-f]{6}$", description="Hex color code")

class TagCreate(TagBase):
    """Schema for creating a tag"""
    pass

class TagUpdate(BaseModel):
    """Schema for updating a tag"""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")

class TagResponse(TagBase):
    """Schema for tag response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

class TagWithUsageResponse(TagResponse):
    """Tag response with usage count"""
    usage_count: int = 0

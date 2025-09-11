"""
Common and generic Pydantic schemas
"""

from pydantic import BaseModel, Field

class MessageResponse(BaseModel):
    """Schema for generic messages"""
    message: str = Field(..., description="Response message")
    success: bool = Field(default=True, description="Operation status")

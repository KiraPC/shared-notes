"""
Pydantic schemas for user management
"""

from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional
from datetime import datetime

class UserRegister(BaseModel):
    """Schema for user registration"""
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")
    email: EmailStr = Field(..., description="Valid email")
    password: str = Field(..., min_length=6, max_length=100, description="Password (min 6 characters)")
    full_name: Optional[str] = Field(None, max_length=100, description="Optional full name")

class PasswordChange(BaseModel):
    """Schema for password change"""
    current_password: str = Field(..., description="Current password")
    new_password: str = Field(..., min_length=6, max_length=100, description="New password")

class UserUpdate(BaseModel):
    """Schema for user update"""
    full_name: Optional[str] = Field(None, max_length=100, description="Full name")
    email: Optional[EmailStr] = Field(None, description="Email")
    current_password: Optional[str] = Field(None, description="Current password (required for password change)")
    new_password: Optional[str] = Field(None, min_length=6, max_length=100, description="New password")

class UserResponse(BaseModel):
    """Schema for public user data"""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    username: str
    email: str
    full_name: Optional[str]
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: Optional[datetime]

class UserInDB(UserResponse):
    """Complete user schema for internal use"""
    hashed_password: str

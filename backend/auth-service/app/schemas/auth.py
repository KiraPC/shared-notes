"""
Pydantic schemas for authentication
"""

from pydantic import BaseModel, Field
from .user import UserResponse
from .token import TokenResponse

class UserLogin(BaseModel):
    """Schema for user login"""
    username: str = Field(..., description="Username or email")
    password: str = Field(..., description="Password")

class LoginResponse(BaseModel):
    """Schema for complete login response"""
    user: UserResponse
    tokens: TokenResponse
    message: str = "Login successful"

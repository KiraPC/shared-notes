"""
Pydantic schemas for JWT token management
"""

from pydantic import BaseModel, Field
from datetime import datetime

class RefreshTokenRequest(BaseModel):
    """Schema for refresh token request"""
    refresh_token: str = Field(..., description="Valid refresh token")

class TokenResponse(BaseModel):
    """Schema for JWT token response"""
    access_token: str = Field(..., description="JWT Access Token")
    refresh_token: str = Field(..., description="JWT Refresh Token") 
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Access token duration in seconds")
    session_id: str = Field(..., description="Session ID for specific logout")

class TokenPayload(BaseModel):
    """Schema for JWT token payload"""
    sub: int  # user_id
    username: str
    email: str
    type: str  # "access" or "refresh"
    exp: datetime
    iat: datetime

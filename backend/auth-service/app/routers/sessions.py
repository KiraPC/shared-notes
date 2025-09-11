"""
Sessions Router
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.auth import UserLogin, LoginResponse
from app.schemas.user import UserResponse
from app.schemas.token import TokenResponse
from app.schemas.common import MessageResponse
from app.services.user import UserService
from app.services.jwt import JWTService
from app.services.refresh_token import RefreshTokenService
from app.models.user import User
from app.core.config import settings

router = APIRouter()
security = HTTPBearer(auto_error=False)

def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Dependency for UserService"""
    return UserService(db)

def get_jwt_service() -> JWTService:
    """Dependency for JWTService"""
    return JWTService()

def get_token_service(db: Session = Depends(get_db)) -> RefreshTokenService:
    """Dependency for RefreshTokenService"""
    return RefreshTokenService(db)

def get_client_info(request: Request) -> tuple[str, str]:
    """Extract client information from request"""
    ip_address = request.client.host
    user_agent = request.headers.get("user-agent", "Unknown")
    return ip_address, user_agent

@router.post("/", response_model=LoginResponse)
async def create_session(
    user_data: UserLogin,
    request: Request,
    user_service: UserService = Depends(get_user_service),
    jwt_service: JWTService = Depends(get_jwt_service),
    token_service: RefreshTokenService = Depends(get_token_service)
):
    """Create a new session (LOGIN)"""
    
    # Authenticate user
    user = user_service.authenticate_user(user_data.username, user_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # Get client information
    ip_address, user_agent = get_client_info(request)
    
    try:
        # Create JWT tokens
        token_data = {
            "sub": user.id,
            "username": user.username,
            "email": user.email
        }
        
        access_token = jwt_service.create_access_token(token_data)
        refresh_token = jwt_service.create_refresh_token(token_data)
        
        # Save refresh token in database (represents the session)
        db_token = token_service.create_refresh_token(
            user=user,
            token_value=refresh_token,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        return LoginResponse(
            user=UserResponse.model_validate(user),
            tokens=TokenResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            )
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating session"
        )

@router.delete("/", response_model=MessageResponse)
async def delete_all_sessions(
    current_user: User = Depends(get_current_user),
    token_service: RefreshTokenService = Depends(get_token_service)
):
    """Delete all user sessions (COMPLETE LOGOUT)"""
    
    count = token_service.invalidate_all_user_tokens(current_user.id)
    
    return MessageResponse(message=f"Logged out from all devices. {count} sessions terminated.")

@router.delete("/{session_id}", response_model=MessageResponse)
async def delete_session_by_id(
    session_id: str,
    current_user: User = Depends(get_current_user),
    token_service: RefreshTokenService = Depends(get_token_service)
):
    """Delete a specific session"""
    
    # Verify that session belongs to current user
    user_tokens = token_service.get_user_active_tokens(current_user.id)
    session_token = None
    
    for token in user_tokens:
        if token.id == session_id:
            session_token = token
            break
    
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found or doesn't belong to user"
        )
    
    # Invalidate specific session
    success = token_service.invalidate_refresh_token(session_token.token_hash)
    
    if success:
        return MessageResponse(message="Session terminated successfully")
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error deleting session"
        )

@router.get("/", response_model=List[dict])
async def list_sessions(
    current_user: User = Depends(get_current_user),
    token_service: RefreshTokenService = Depends(get_token_service)
):
    """List all active user sessions"""
    
    active_tokens = token_service.get_user_active_tokens(current_user.id)
    
    sessions = []
    for token in active_tokens:
        sessions.append({
            "id": token.id,
            "created_at": token.created_at,
            "expires_at": token.expires_at,
            "ip_address": token.ip_address,
            "user_agent": token.user_agent
        })
    
    return sessions

"""
Tokens Router
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.token import RefreshTokenRequest, TokenResponse
from app.services.user import UserService
from app.services.jwt import JWTService
from app.services.session import SessionService
from app.core.config import settings

router = APIRouter()

def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Dependency for UserService"""
    return UserService(db)

def get_jwt_service() -> JWTService:
    """Dependency for JWTService"""
    return JWTService()

def get_token_service(db: Session = Depends(get_db)) -> SessionService:
    """Dependency for SessionService"""
    return SessionService(db)

@router.post("/", response_model=TokenResponse)
async def create_access_token(
    refresh_data: RefreshTokenRequest,
    jwt_service: JWTService = Depends(get_jwt_service),
    token_service: SessionService = Depends(get_token_service),
    user_service: UserService = Depends(get_user_service)
):
    """Create a new access token using refresh token"""

    # Verify refresh token JWT
    payload = jwt_service.verify_token(refresh_data.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    # Verify that refresh token exists in database
    db_token = token_service.verify_refresh_token(refresh_data.refresh_token)
    if not db_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )
    
    # Get user
    try:
        user_id = int(payload["sub"])
        user = user_service.get_user_by_id(user_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token - invalid user ID"
        )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    # Create new access token
    token_data = {
        "sub": user.id,
        "username": user.username,
        "email": user.email
    }
    
    new_access_token = jwt_service.create_access_token(token_data)
    
    return TokenResponse(
        access_token=new_access_token,
        refresh_token=refresh_data.refresh_token,  # Same refresh token
        session_id=db_token.id,  # Include the session ID
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

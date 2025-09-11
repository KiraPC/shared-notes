"""
Users Router
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.user import UserRegister, UserResponse, UserUpdate
from app.schemas.common import MessageResponse
from app.services.user import UserService
from app.services.refresh_token import RefreshTokenService
from app.models.user import User

router = APIRouter()

def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Dependency for UserService"""
    return UserService(db)

def get_token_service(db: Session = Depends(get_db)) -> RefreshTokenService:
    """Dependency for RefreshTokenService"""
    return RefreshTokenService(db)

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserRegister,
    user_service: UserService = Depends(get_user_service)
):
    """Register a new user"""
    try:
        user = user_service.create_user(user_data)
        return UserResponse.model_validate(user)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error during registration"
        )

@router.get("/search", response_model=UserResponse)
async def search_user_by_username(
    username: str,
    _: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):
    """
    Search user by username
    - Returns public user data
    - Requires authentication
    """
    
    user = user_service.get_user_by_username(username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse.model_validate(user)

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):
    """
    Get user information
    - If user_id == current_user.id: returns complete data
    - Otherwise: returns only public data
    """
    
    # If user requests their own data
    if user_id == current_user.id:
        return UserResponse.model_validate(current_user)
    
    # Otherwise search for requested user (public data)
    user = user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse.model_validate(user)

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
    token_service: RefreshTokenService = Depends(get_token_service)
):
    """
    Update user
    - Only user can update their own data
    - Supports password change, email, full_name
    """
    
    # Verify that user is updating themselves
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot modify other users' data"
        )
    
    # Handle password change
    if user_update.new_password:
        if not user_update.current_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password required for password change"
            )
        
        # Verify current password
        if not user_service.authenticate_user(current_user.username, user_update.current_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid current password"
            )
        
        # Update password
        user_service.update_password(current_user, user_update.new_password)
        
        # Invalidate all refresh tokens for security
        token_service.invalidate_all_user_tokens(current_user.id)
    
    # Update other fields
    if user_update.full_name is not None:
        current_user.full_name = user_update.full_name
    
    if user_update.email is not None:
        # Verify email is not already in use
        existing_user = user_service.get_user_by_email(str(user_update.email))
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already in use"
            )
        current_user.email = str(user_update.email)
    
    # Save changes
    user_service.db.commit()
    user_service.db.refresh(current_user)
    
    return UserResponse.model_validate(current_user)

@router.delete("/{user_id}", response_model=MessageResponse)
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
    token_service: RefreshTokenService = Depends(get_token_service)
):
    """
    Deactivate user account
    - Only user can deactivate their own account
    """
    
    # Verify that user is deactivating themselves
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot deactivate other users' accounts"
        )
    
    # Deactivate user
    user_service.deactivate_user(current_user)
    
    # Invalidate all refresh tokens
    count = token_service.invalidate_all_user_tokens(current_user.id)
    
    return MessageResponse(
        message=f"Account deactivated successfully. {count} sessions invalidated."
    )

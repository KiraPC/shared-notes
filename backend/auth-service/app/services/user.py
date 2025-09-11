"""
Service for user management
"""

from typing import Optional
from sqlalchemy.orm import Session as DBSession
from sqlalchemy import or_

from app.models.user import User
from app.schemas.user import UserRegister, UserInDB
from app.core.crypto import get_password_hash, verify_password

class UserService:
    """Service for user operations"""
    
    def __init__(self, db: DBSession):
        self.db = db
    
    def create_user(self, user_data: UserRegister) -> User:
        """Create a new user"""
        
        # Check that username and email don't already exist
        existing_user = self.db.query(User).filter(
            or_(
                User.username == user_data.username,
                User.email == user_data.email
            )
        ).first()
        
        if existing_user:
            if existing_user.username == user_data.username:
                raise ValueError("Username already exists")
            else:
                raise ValueError("Email already exists")
        
        # Create new user
        hashed_password = get_password_hash(user_data.password)
        
        db_user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_password,
            full_name=user_data.full_name
        )
        
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        
        return db_user
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authenticate user with username/email and password"""
        
        # Search by username or email
        user = self.db.query(User).filter(
            or_(
                User.username == username,
                User.email == username
            )
        ).first()
        
        if not user:
            return None
        
        if not user.is_active:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        return user
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.db.query(User).filter(
            User.id == user_id,
            User.is_active == True
        ).first()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        return self.db.query(User).filter(
            User.username == username,
            User.is_active == True
        ).first()
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return self.db.query(User).filter(
            User.email == email,
            User.is_active == True
        ).first()
    
    def update_password(self, user: User, new_password: str) -> User:
        """Update user password"""
        
        user.hashed_password = get_password_hash(new_password)
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def deactivate_user(self, user: User) -> User:
        """Deactivate a user"""
        
        user.is_active = False
        self.db.commit()
        self.db.refresh(user)
        
        return user

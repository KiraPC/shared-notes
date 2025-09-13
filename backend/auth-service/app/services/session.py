"""
Service for session management
"""

import uuid
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Optional
from sqlalchemy.orm import Session as DBSession

from app.models.user import User
from app.models.session import Session as SessionModel
from app.core.config import settings

class SessionService:
    """Service for user sessions management"""
    
    def __init__(self, db: DBSession):
        self.db = db
    
    def create_refresh_token(
        self, 
        user: User,
        token_value: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> SessionModel:
        """Create a new refresh token in database"""
        
        token_id = str(uuid.uuid4())
        token_hash = self._hash_token(token_value)
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        
        db_token = SessionModel(
            id=token_id,
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        self.db.add(db_token)
        self.db.commit()
        self.db.refresh(db_token)
        
        return db_token
    
    def verify_refresh_token(self, token_value: str) -> Optional[SessionModel]:
        """Verify if a refresh token is valid"""
        
        token_hash = self._hash_token(token_value)
        
        db_token = self.db.query(SessionModel).filter(
            SessionModel.token_hash == token_hash,
            SessionModel.is_active == True,
            SessionModel.expires_at > datetime.now(timezone.utc)
        ).first()
        
        return db_token
    
    def invalidate_refresh_token(self, token_value: str) -> bool:
        """Invalidate a specific refresh token"""
        
        token_hash = self._hash_token(token_value)
        
        db_token = self.db.query(SessionModel).filter(
            SessionModel.token_hash == token_hash
        ).first()
        
        if db_token:
            db_token.is_active = False
            self.db.commit()
            return True
        
        return False
    
    def invalidate_refresh_token_by_id(self, token_id: str) -> bool:
        """Invalidate a refresh token by its ID"""
        
        db_token = self.db.query(SessionModel).filter(
            SessionModel.id == token_id,
            SessionModel.is_active == True
        ).first()
        
        if db_token:
            db_token.is_active = False
            self.db.commit()
            return True
        
        return False
    
    def invalidate_all_user_tokens(self, user_id: int) -> int:
        """Invalidate all refresh tokens for a user"""
        
        tokens = self.db.query(SessionModel).filter(
            SessionModel.user_id == user_id,
            SessionModel.is_active == True
        ).all()
        
        count = 0
        for token in tokens:
            token.is_active = False
            count += 1
        
        self.db.commit()
        return count
    
    def cleanup_expired_tokens(self) -> int:
        """Clean up expired refresh tokens from database"""
        
        expired_tokens = self.db.query(SessionModel).filter(
            SessionModel.expires_at < datetime.now(timezone.utc)
        ).all()
        
        count = 0
        for token in expired_tokens:
            self.db.delete(token)
            count += 1
        
        self.db.commit()
        return count
    
    def get_user_active_tokens(self, user_id: int) -> list[SessionModel]:
        """Get all active tokens for a user"""
        
        return self.db.query(SessionModel).filter(
            SessionModel.user_id == user_id,
            SessionModel.is_active == True,
            SessionModel.expires_at > datetime.now(timezone.utc)
        ).all()
    
    def _hash_token(self, token: str) -> str:
        """Create hash of token for secure storage"""
        return hashlib.sha256(token.encode()).hexdigest()

"""
Service for refresh tokens management
"""

import uuid
import hashlib
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session as DBSession

from app.models.user import User
from app.models.token import RefreshToken
from app.core.config import settings

class RefreshTokenService:
    """Service for refresh tokens management"""
    
    def __init__(self, db: DBSession):
        self.db = db
    
    def create_refresh_token(
        self, 
        user: User,
        token_value: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> RefreshToken:
        """Create a new refresh token in database"""
        
        token_id = str(uuid.uuid4())
        token_hash = self._hash_token(token_value)
        expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        
        db_token = RefreshToken(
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
    
    def verify_refresh_token(self, token_value: str) -> Optional[RefreshToken]:
        """Verify if a refresh token is valid"""
        
        token_hash = self._hash_token(token_value)
        
        db_token = self.db.query(RefreshToken).filter(
            RefreshToken.token_hash == token_hash,
            RefreshToken.is_active == True,
            RefreshToken.expires_at > datetime.utcnow()
        ).first()
        
        return db_token
    
    def invalidate_refresh_token(self, token_value: str) -> bool:
        """Invalidate a specific refresh token"""
        
        token_hash = self._hash_token(token_value)
        
        db_token = self.db.query(RefreshToken).filter(
            RefreshToken.token_hash == token_hash
        ).first()
        
        if db_token:
            db_token.is_active = False
            self.db.commit()
            return True
        
        return False
    
    def invalidate_all_user_tokens(self, user_id: int) -> int:
        """Invalidate all refresh tokens for a user"""
        
        tokens = self.db.query(RefreshToken).filter(
            RefreshToken.user_id == user_id,
            RefreshToken.is_active == True
        ).all()
        
        count = 0
        for token in tokens:
            token.is_active = False
            count += 1
        
        self.db.commit()
        return count
    
    def cleanup_expired_tokens(self) -> int:
        """Clean up expired refresh tokens from database"""
        
        expired_tokens = self.db.query(RefreshToken).filter(
            RefreshToken.expires_at < datetime.utcnow()
        ).all()
        
        count = 0
        for token in expired_tokens:
            self.db.delete(token)
            count += 1
        
        self.db.commit()
        return count
    
    def get_user_active_tokens(self, user_id: int) -> list[RefreshToken]:
        """Get all active tokens for a user"""
        
        return self.db.query(RefreshToken).filter(
            RefreshToken.user_id == user_id,
            RefreshToken.is_active == True,
            RefreshToken.expires_at > datetime.utcnow()
        ).all()
    
    def _hash_token(self, token: str) -> str:
        """Create hash of token for secure storage"""
        return hashlib.sha256(token.encode()).hexdigest()

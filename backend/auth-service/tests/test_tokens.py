"""
Unit tests for tokens router
"""

from datetime import datetime, timedelta, timezone
from fastapi import status
from passlib.context import CryptContext

from app.models.user import User
from app.models.session import Session as SessionModel
from app.services.jwt import JWTService
from app.services.session import SessionService
from app.core.config import settings


class TestCreateAccessToken:
    """Test suite for POST /api/v1/tokens endpoint"""

    def test_create_access_token_success(self, client, db_session):
        """Test successful access token creation from refresh token"""
        
        # Create test user in database
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        hashed_password = pwd_context.hash("testpassword123")
        
        test_user = User(
            username="testuser",
            email="test@example.com",
            hashed_password=hashed_password,
            full_name="Test User",
            is_active=True,
            is_verified=True
        )
        db_session.add(test_user)
        db_session.commit()
        db_session.refresh(test_user)

        # Create a valid refresh token
        jwt_service = JWTService()
        refresh_token = jwt_service.create_refresh_token(
            data={
                "sub": test_user.id,
                "username": test_user.username,
                "email": test_user.email
            }
        )

        # Create a session in the database for the refresh token
        session_service = SessionService(db_session)
        session = SessionModel(
            id="test-session-id",
            user_id=test_user.id,
            token_hash=session_service._hash_token(refresh_token),
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            is_active=True,
            ip_address="127.0.0.1",
            user_agent="test-agent"
        )
        db_session.add(session)
        db_session.commit()

        # Make request with valid refresh token
        response = client.post("/api/v1/tokens/", json={
            "refresh_token": refresh_token
        })

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"

    def test_create_access_token_invalid_token(self, client):
        """Test access token creation with invalid refresh token"""

        # Make request with invalid refresh token
        response = client.post("/api/v1/tokens/", json={
            "refresh_token": "invalid.token.here"
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        data = response.json()
        assert "detail" in data

    def test_create_access_token_missing_token(self, client):
        """Test access token creation with missing refresh token"""

        # Make request without refresh token
        response = client.post("/api/v1/tokens/", json={})

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_access_token_user_not_found(self, client, db_session):
        """Test access token creation when user in token doesn't exist"""
        
        # Create a refresh token for non-existent user
        jwt_service = JWTService()
        refresh_token = jwt_service.create_refresh_token(
            data={
                "sub": 999,  # Non-existent user ID
                "username": "nonexistent",
                "email": "nonexistent@example.com"
            }
        )

        # Create a session in the database for the refresh token
        session_service = SessionService(db_session)
        session = SessionModel(
            id="test-session-id",
            user_id=999,  # Non-existent user ID
            token_hash=session_service._hash_token(refresh_token),
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            is_active=True,
            ip_address="127.0.0.1",
            user_agent="test-agent"
        )
        db_session.add(session)
        db_session.commit()

        # Make request with refresh token for non-existent user
        response = client.post("/api/v1/tokens/", json={
            "refresh_token": refresh_token
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        data = response.json()
        assert "detail" in data

    def test_create_access_token_invalid_json(self, client):
        """Test access token creation with invalid JSON"""

        response = client.post(
            "/api/v1/tokens/",
            content="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

"""
Unit tests for sessions router
"""

from fastapi import status
from passlib.context import CryptContext

from app.models.user import User


class TestCreateSession:
    """Test suite for POST /api/v1/sessions endpoint"""

    def test_create_session_success(self, client, db_session):
        """Test successful session creation (login) - Integration test"""
        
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

        # Make request with valid credentials
        response = client.post("/api/v1/sessions/", json={
            "username": "testuser",
            "password": "testpassword123"
        })

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "user" in data
        assert "tokens" in data
        assert "message" in data
        
        user_data = data["user"]
        assert user_data["username"] == "testuser"
        assert user_data["email"] == "test@example.com"
        
        tokens_data = data["tokens"]
        assert "access_token" in tokens_data
        assert "refresh_token" in tokens_data
        assert tokens_data["token_type"] == "bearer"

    def test_create_session_invalid_credentials(self, client, db_session):
        """Test session creation with invalid credentials"""
        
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

        # Make request with invalid credentials
        response = client.post("/api/v1/sessions/", json={
            "username": "testuser",
            "password": "wrongpassword"
        })

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        data = response.json()
        assert "detail" in data

    def test_create_session_missing_fields(self, client):
        """Test session creation with missing required fields"""

        # Test missing username
        response = client.post("/api/v1/sessions/", json={"password": "testpassword"})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        # Test missing password
        response = client.post("/api/v1/sessions/", json={"username": "testuser"})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_session_invalid_json(self, client):
        """Test session creation with invalid JSON"""

        response = client.post(
            "/api/v1/sessions/",
            content="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

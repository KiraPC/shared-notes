"""
Pytest configuration and fixtures for auth service tests
"""

import pytest
from unittest.mock import Mock
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.models.user import User
from app.models.session import Session as SessionModel
from app.services.user import UserService
from app.services.session import SessionService
from app.services.jwt import JWTService
from app.schemas.user import UserResponse
from main import app

# Test database URL (SQLite in memory)
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client():
    """Create test client with mocked startup"""
    # Import here to avoid circular imports
    from main import app
    from unittest.mock import patch
    
    # Mock the init_db function to prevent database initialization
    with patch('main.init_db'):
        with TestClient(app) as test_client:
            yield test_client

@pytest.fixture
def mock_user():
    return User(
        id=1,
        username="testuser",
        email="test@example.com",
        full_name="Test User",
        hashed_password="$2b$12$hashed_password_example",
        is_active=True
    )

@pytest.fixture
def mock_user_response():
    return UserResponse(
        id=1,
        username="testuser",
        email="test@example.com",
        full_name="Test User",
        is_active=True,
        is_verified=True,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )

@pytest.fixture
def valid_login_data():
    return {
        "username": "testuser",
        "password": "testpassword123"
    }

@pytest.fixture
def invalid_login_data():
    return {
        "username": "wronguser",
        "password": "wrongpassword"
    }

@pytest.fixture
def sample_access_token():
    return "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOjEsInVzZXJuYW1lIjoidGVzdHVzZXIiLCJlbWFpbCI6InRlc3RAZXhhbXBsZS5jb20iLCJ0eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzMxNDY4MDAwLCJpYXQiOjE3MzE0NjQ0MDB9"

@pytest.fixture
def sample_refresh_token():
    return "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOjEsInVzZXJuYW1lIjoidGVzdHVzZXIiLCJlbWFpbCI6InRlc3RAZXhhbXBsZS5jb20iLCJ0eXBlIjoicmVmcmVzaCIsImV4cCI6MTczMjA2OTIwMCwiaWF0IjoxNzMxNDY0NDAwfQ"

@pytest.fixture
def mock_refresh_token_db():
    return SessionModel(
        id="test-session-id",
        user_id=1,
        token_hash="hashed_refresh_token",
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        is_active=True,
        ip_address="127.0.0.1",
        user_agent="TestAgent/1.0"
    )

@pytest.fixture
def mock_user_service():
    mock = Mock(spec=UserService)
    return mock

@pytest.fixture
def mock_jwt_service():
    mock = Mock(spec=JWTService)
    return mock

@pytest.fixture
def mock_session_service():
    mock = Mock(spec=SessionService)
    return mock

"""
Pytest configuration and fixtures for notes service tests
"""

import pytest
from unittest.mock import AsyncMock, patch
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from app.core.database import Base, get_db
from app.models.note import Note
from app.models.tag import Tag
from app.schemas.user import CurrentUser

# Test Database Configuration
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    """Override database dependency for testing"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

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
def client(db_session, mock_current_user):
    """Create a test client with database override and mocked authentication"""
    # Import here to avoid circular imports
    from app.core.security import get_current_user
    
    # Mock the startup initialization function to avoid production DB connections
    with patch('main.init_db'):
        app.dependency_overrides[get_db] = override_get_db
        # Override authentication to return our mock user
        app.dependency_overrides[get_current_user] = lambda: mock_current_user
        
        with TestClient(app) as test_client:
            yield test_client
        
        app.dependency_overrides.clear()

@pytest.fixture(scope="function") 
def client_no_auth(db_session):
    """Create a test client without authentication for testing auth failures"""
    # Mock the startup initialization function to avoid production DB connections
    with patch('main.init_db'):
        app.dependency_overrides[get_db] = override_get_db
        
        with TestClient(app) as test_client:
            yield test_client
        
        app.dependency_overrides.clear()

@pytest.fixture
def mock_current_user():
    return CurrentUser(
        user_id=1,
        username="testuser",
        email="test@example.com"
    )

@pytest.fixture
def mock_auth_service():
    mock_response = AsyncMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": 2,
        "username": "shareuser",
        "email": "share@example.com"
    }
    return mock_response

@pytest.fixture
def sample_note_data():
    return {
        "title": "Test Note",
        "content": "This is a test note content",
        "tag_names": []
    }

@pytest.fixture
def sample_note_with_tags():
    return {
        "title": "Test Note with Tags", 
        "content": "This is a test note with tags",
        "tag_names": ["python", "testing", "fastapi"]
    }

@pytest.fixture
def sample_share_data():
    return {
        "shared_with_username": "shareuser"
    }

@pytest.fixture
def sample_note_in_db(db_session, mock_current_user):
    note = Note(
        title="Sample Note",
        content="Sample content",
        owner_id=mock_current_user.id,
        owner_username=mock_current_user.username,
        created_at=datetime.now(timezone.utc)
    )
    db_session.add(note)
    db_session.commit()
    db_session.refresh(note)
    return note

@pytest.fixture
def sample_tag_in_db(db_session, mock_current_user):
    tag = Tag(
        name="python",
        user_id=mock_current_user.id,
        created_at=datetime.now(timezone.utc)
    )
    db_session.add(tag)
    db_session.commit()
    db_session.refresh(tag)
    return tag

"""
Configuration tests for notes service
"""

from fastapi.testclient import TestClient


def test_client_works(client):
    """Test that test client is properly configured"""
    assert client is not None
    assert isinstance(client, TestClient)


def test_database_session_works(db_session):
    """Test that database session is working"""
    assert db_session is not None
    
    # Test basic database operations
    from app.models.note import Note
    
    note = Note(
        title="Test Note",
        content="Test Content", 
        owner_id=1,
        owner_username="testuser"
    )
    
    db_session.add(note)
    db_session.commit()
    db_session.refresh(note)
    
    assert note.id is not None
    assert note.title == "Test Note"

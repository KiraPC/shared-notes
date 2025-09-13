"""
Unit tests for notes router - POST /api/v1/notes/
"""

from fastapi import status

from app.models.note import Note
from app.models.tag import Tag


class TestCreateNote:
    """Test suite for POST /api/v1/notes/ endpoint"""

    def test_create_note_without_tags_success(self, client, db_session, mock_current_user, sample_note_data):
        """Test successful note creation without tags"""
        
        # Make request to create note
        response = client.post("/api/v1/notes/", json=sample_note_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        
        # Check response structure
        assert "id" in data
        assert data["title"] == sample_note_data["title"]
        assert data["content"] == sample_note_data["content"]
        assert data["owner_id"] == mock_current_user.id
        assert data["owner_username"] == mock_current_user.username
        assert data["is_shared"] == False
        assert data["can_edit"] == True
        assert data["share_count"] == 0
        assert data["tags"] == []
        
        # Verify note was created in database
        note = db_session.query(Note).filter(Note.id == data["id"]).first()
        assert note is not None
        assert note.title == sample_note_data["title"]
        assert note.content == sample_note_data["content"]
        assert note.owner_id == mock_current_user.id

    def test_create_note_with_tags_success(self, client, db_session, mock_current_user, sample_note_with_tags):
        """Test successful note creation with tags"""
        
        # Make request to create note with tags
        response = client.post("/api/v1/notes/", json=sample_note_with_tags)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        
        # Check response structure
        assert "id" in data
        assert data["title"] == sample_note_with_tags["title"]
        assert data["content"] == sample_note_with_tags["content"]
        assert data["owner_id"] == mock_current_user.id
        assert data["owner_username"] == mock_current_user.username
        assert len(data["tags"]) == 3
        
        # Check tags in response
        tag_names = [tag["name"] for tag in data["tags"]]
        for expected_tag in sample_note_with_tags["tag_names"]:
            assert expected_tag in tag_names
        
        # Verify note was created in database
        note = db_session.query(Note).filter(Note.id == data["id"]).first()
        assert note is not None
        assert len(note.tags) == 3
        
        # Verify tags were created in database
        for tag_name in sample_note_with_tags["tag_names"]:
            tag = db_session.query(Tag).filter(Tag.name == tag_name).first()
            assert tag is not None
            assert tag in note.tags

    def test_create_note_validation_errors(self, client):
        """Test note creation with validation errors"""
        
        # Test missing title
        response = client.post("/api/v1/notes/", json={
            "content": "Content without title",
            "tag_names": []
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        
        # Test missing content
        response = client.post("/api/v1/notes/", json={
            "title": "Title without content",
            "tag_names": []
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        
        # Test empty title
        response = client.post("/api/v1/notes/", json={
            "title": "",
            "content": "Valid content",
            "tag_names": []
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        
        # Test empty content
        response = client.post("/api/v1/notes/", json={
            "title": "Valid title",
            "content": "",
            "tag_names": []
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_note_without_authentication(self, client_no_auth, sample_note_data):
        """Test note creation without authentication"""
        
        # Make request without authentication headers
        response = client_no_auth.post("/api/v1/notes/", json=sample_note_data)
        
        # Should fail with 401 or 403
        assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]

    def test_create_note_with_existing_tags(self, client, db_session, sample_tag_in_db):
        """Test note creation with existing tags in database"""
        
        # Create note with existing tag
        note_data = {
            "title": "Test Note",
            "content": "Test content", 
            "tag_names": [sample_tag_in_db.name, "newtag"]
        }
        
        response = client.post("/api/v1/notes/", json=note_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        
        # Should have 2 tags
        assert len(data["tags"]) == 2
        tag_names = [tag["name"] for tag in data["tags"]]
        assert sample_tag_in_db.name in tag_names
        assert "newtag" in tag_names
        
        # Verify in database - should only have 2 tags total (existing + new one)
        total_tags = db_session.query(Tag).count()
        assert total_tags == 2

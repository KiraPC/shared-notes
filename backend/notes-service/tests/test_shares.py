"""
Unit tests for shares router - POST /api/v1/notes/{note_id}/shares
"""

from unittest.mock import patch
from fastapi import status

from app.models.note import NoteShare


# Mock verify_user_exists at class level to avoid HTTP calls
@patch('app.services.shares.NoteShareService.verify_user_exists')
class TestShareNote:
    """Test suite for POST /api/v1/notes/{note_id}/shares endpoint"""

    def test_share_note_success(
        self, 
        mock_verify_user, 
        client, 
        db_session, 
        mock_current_user, 
        sample_note_in_db, 
        sample_share_data
    ):
        """Test successful note sharing"""
        
        # Mock the user verification to return a valid user
        mock_verify_user.return_value = {
            "id": 2,
            "username": "shareuser"
        }
        
        # Make request to share note
        response = client.post(
            f"/api/v1/notes/{sample_note_in_db.id}/shares",
            json=sample_share_data,
            headers={"Authorization": "Bearer test-token"}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        
        # Check response structure
        assert "id" in data
        assert data["note_id"] == sample_note_in_db.id
        assert data["shared_with_user_id"] == 2  # From mock
        assert data["shared_with_username"] == sample_share_data["shared_with_username"]
        assert data["shared_by_user_id"] == mock_current_user.id
        assert data["shared_by_username"] == mock_current_user.username
        assert "shared_at" in data
        
        # Verify share was created in database
        share = db_session.query(NoteShare).filter(
            NoteShare.note_id == sample_note_in_db.id,
            NoteShare.shared_with_user_id == 2
        ).first()
        assert share is not None
        assert share.shared_by_user_id == mock_current_user.id
        
        # Verify user verification was called
        mock_verify_user.assert_called_once_with(
            sample_share_data["shared_with_username"], 
            "test-token"
        )

    def test_share_note_user_not_found(
        self, 
        mock_verify_user, 
        client,
        sample_note_in_db, 
        sample_share_data
    ):
        """Test sharing note with non-existent user"""
        
        # Mock user verification to return None (user not found)
        mock_verify_user.return_value = None
        
        # Make request to share note
        response = client.post(
            f"/api/v1/notes/{sample_note_in_db.id}/shares",
            json=sample_share_data,
            headers={"Authorization": "Bearer test-token"}
        )
        
        # Should fail with 400 Bad Request (user not found)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "not found" in data["detail"].lower()

    def test_share_note_not_found(self, mock_verify_user, client, sample_share_data):
        """Test sharing non-existent note"""
        
        # Mock user verification (won't be called since note doesn't exist)
        mock_verify_user.return_value = {
            "id": 2,
            "username": "shareuser"
        }
        
        # Make request to share non-existent note
        response = client.post(
            "/api/v1/notes/999/shares",
            json=sample_share_data,
            headers={"Authorization": "Bearer test-token"}
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_share_note_not_owner(
        self, 
        mock_verify_user,
        client, 
        db_session, 
        sample_share_data
    ):
        """Test sharing note by non-owner"""
        
        # Mock user verification (won't be called since note doesn't belong to user)
        mock_verify_user.return_value = {
            "id": 2,
            "username": "shareuser"
        }
        
        # Create note owned by different user (ID 999 instead of 1)
        from app.models.note import Note
        note = Note(
            title="Other User's Note",
            content="Content",
            owner_id=999,
            owner_username="originalowner"
        )
        db_session.add(note)
        db_session.commit()
        db_session.refresh(note)
        
        # Make request to share note (should fail - not owner)
        response = client.post(
            f"/api/v1/notes/{note.id}/shares",
            json=sample_share_data,
            headers={"Authorization": "Bearer test-token"}
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_share_note_without_authentication(self, mock_verify_user, client_no_auth, sample_share_data):
        """Test sharing note without authentication"""
        
        # Make request without authentication headers
        response = client_no_auth.post("/api/v1/notes/1/shares", json=sample_share_data)
        
        # Should fail with 401 or 403
        assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]

    def test_share_note_validation_errors(self, mock_verify_user, client, mock_current_user, sample_note_in_db):
        """Test share note with validation errors"""
        
        # Test missing shared_with_username
        response = client.post(
            f"/api/v1/notes/{sample_note_in_db.id}/shares",
            json={},
            headers={"Authorization": "Bearer test-token"}
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        
        # Test empty shared_with_username
        response = client.post(
            f"/api/v1/notes/{sample_note_in_db.id}/shares",
            json={"shared_with_username": ""},
            headers={"Authorization": "Bearer test-token"}
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_share_note_duplicate_share(
        self, 
        mock_verify_user,
        client,
        sample_note_in_db, 
        sample_share_data
    ):
        """Test sharing note with same user twice"""
        
        # Mock user verification
        mock_verify_user.return_value = {
            "id": 2,
            "username": "shareuser"
        }
        
        # First share - should succeed
        response1 = client.post(
            f"/api/v1/notes/{sample_note_in_db.id}/shares",
            json=sample_share_data,
            headers={"Authorization": "Bearer test-token"}
        )
        assert response1.status_code == status.HTTP_201_CREATED
        
        # Second share with same user - should fail
        response2 = client.post(
            f"/api/v1/notes/{sample_note_in_db.id}/shares",
            json=sample_share_data,
            headers={"Authorization": "Bearer test-token"}
        )
        assert response2.status_code == status.HTTP_400_BAD_REQUEST
        data = response2.json()
        assert "already shared" in data["detail"].lower()

    def test_share_note_self_share(
        self, 
        mock_verify_user,
        client,
        mock_current_user, 
        sample_note_in_db
    ):
        """Test sharing note with yourself"""
        
        # Mock user verification to return current user
        mock_verify_user.return_value = {
            "id": mock_current_user.id,  # Same as current user
            "username": mock_current_user.username
        }
        
        # Try to share with self
        response = client.post(
            f"/api/v1/notes/{sample_note_in_db.id}/shares",
            json={"shared_with_username": mock_current_user.username},
            headers={"Authorization": "Bearer test-token"}
        )
        
        # Should fail with 400 Bad Request
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "yourself" in data["detail"].lower()

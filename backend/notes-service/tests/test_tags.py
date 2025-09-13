"""
Unit tests for tags router - GET /api/v1/tags/
"""

from fastapi import status

from app.models.tag import Tag


class TestGetTags:
    """Test suite for GET /api/v1/tags/ endpoint"""

    def test_get_tags_empty(self, client, db_session, mock_current_user):
        """Test getting tags when none exist"""
        
        # Make request
        response = client.get("/api/v1/tags/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data == []

    def test_get_tags_with_data(self, client, db_session, mock_current_user):
        """Test getting tags when some exist"""
        
        # Create some tags in database
        tag1 = Tag(name="python", user_id=mock_current_user.id)
        tag2 = Tag(name="fastapi", user_id=mock_current_user.id)
        tag3 = Tag(name="testing", user_id=mock_current_user.id)
        
        db_session.add_all([tag1, tag2, tag3])
        db_session.commit()
        
        # Make request
        response = client.get("/api/v1/tags/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 3
        
        # Check tag names are present
        tag_names = [tag["name"] for tag in data]
        assert "python" in tag_names
        assert "fastapi" in tag_names  
        assert "testing" in tag_names
        
        # Check tag structure
        for tag in data:
            assert "id" in tag
            assert "name" in tag
            assert "created_at" in tag

    def test_get_tags_without_authentication(self, client_no_auth):
        """Test getting tags without authentication"""
        
        # Make request without authentication
        response = client_no_auth.get("/api/v1/tags/")
        
        # Should fail with 401 or 403
        assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]

"""
Test to verify the test configuration works properly
"""

from fastapi.testclient import TestClient


def test_client_works(client: TestClient):
    """Test that the test client is properly configured"""
    
    # Test health endpoint to verify app is working
    response = client.get("/health/")
    assert response.status_code == 200
    
    data = response.json()
    assert "status" in data
    assert data["status"] == "healthy"

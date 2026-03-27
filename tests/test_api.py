# tests/test_api.py
import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


class TestAPIRoot:
    """Test API root endpoints."""

    def test_root(self):
        """Test health check."""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_health(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestFontEndpoints:
    """Test font generation endpoints."""

    def test_generate_missing_file(self):
        """Test generate without file upload."""
        response = client.post("/font/generate", json={
            "charset": "common",
            "format": "otf"
        })
        # Should fail because file is required
        assert response.status_code in [400, 422, 501]

    def test_get_nonexistent_task(self):
        """Test getting non-existent task."""
        response = client.get("/font/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404

    def test_download_nonexistent_font(self):
        """Test downloading non-existent font."""
        response = client.get("/font/00000000-0000-0000-0000-000000000000/download")
        assert response.status_code == 404

    def test_list_fonts(self):
        """Test listing fonts."""
        response = client.get("/font/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_delete_nonexistent_font(self):
        """Test deleting non-existent font."""
        response = client.delete("/font/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404


class TestTasksEndpoints:
    """Test task management endpoints."""

    def test_get_nonexistent_task(self):
        """Test getting non-existent task."""
        response = client.get("/tasks/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404

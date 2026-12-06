"""Tests for CORS and security configuration."""

from fastapi.testclient import TestClient
from app.core.config import Settings


def test_cors_headers(client: TestClient):
    """Verify CORS headers are returned for allowed origins."""
    headers = {
        "Origin": "http://localhost:5173",
    }
    response = client.get("/api/v1/metrics", headers=headers)
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_cors_origins_parsing():
    """Verify CORS_ORIGINS handles comma-separated, trailing slashes, and JSON arrays."""
    csv_settings = Settings(CORS_ORIGINS="https://app.vercel.app/, http://localhost:5173 ")
    assert csv_settings.CORS_ORIGINS == ["https://app.vercel.app", "http://localhost:5173"]

    json_settings = Settings(CORS_ORIGINS='["https://prod.vercel.app/","http://localhost:3000"]')
    assert json_settings.CORS_ORIGINS == ["https://prod.vercel.app", "http://localhost:3000"]

    empty_settings = Settings(CORS_ORIGINS="")
    assert empty_settings.CORS_ORIGINS == []

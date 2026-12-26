import pytest
from fastapi.testclient import TestClient

from backend.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """API client backed by an empty temporary database."""
    monkeypatch.setenv("SCHOLARSHIP_DB", str(tmp_path / "test.db"))
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def add(client):
    """Add a record, overriding only the fields a test cares about."""

    def _add(name="Merit Scholarship", provider="Tata Trusts", date="2026-08-01", status="Applied"):
        response = client.post(
            "/applications",
            json={
                "scholarship_name": name,
                "provider": provider,
                "applied_date": date,
                "status": status,
            },
        )
        assert response.status_code == 201, response.text
        return response.json()

    return _add

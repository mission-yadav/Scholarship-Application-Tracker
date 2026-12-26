import socket
import threading
import time

import pytest
import uvicorn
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


@pytest.fixture
def server(tmp_path, monkeypatch):
    """Base URL of a real API server backed by an empty temporary database."""
    monkeypatch.setenv("SCHOLARSHIP_DB", str(tmp_path / "live.db"))
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    instance = uvicorn.Server(uvicorn.Config(app, port=port, log_level="critical"))
    thread = threading.Thread(target=instance.run)
    thread.start()
    while not instance.started:
        time.sleep(0.02)
    yield f"http://127.0.0.1:{port}"
    instance.should_exit = True
    thread.join()

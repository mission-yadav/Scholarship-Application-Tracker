"""Regression tests that need a real server: the in-process test client hides both bugs."""

import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

import pytest
import requests
import uvicorn

from backend import main
from backend.database import get_connection


@pytest.fixture
def server(tmp_path, monkeypatch):
    monkeypatch.setenv("SCHOLARSHIP_DB", str(tmp_path / "live.db"))
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    instance = uvicorn.Server(uvicorn.Config(main.app, port=port, log_level="critical"))
    thread = threading.Thread(target=instance.run)
    thread.start()
    while not instance.started:
        time.sleep(0.02)
    yield f"http://127.0.0.1:{port}"
    instance.should_exit = True
    thread.join()


def record(number):
    return {
        "scholarship_name": f"Scholarship {number}",
        "provider": "Tata Trusts",
        "applied_date": "2026-08-01",
    }


def test_parallel_requests_do_not_fail(server):
    """Failed with "SQLite objects created in a thread can only be used in that same thread"."""

    def create_and_read(number):
        created = requests.post(f"{server}/applications", json=record(number), timeout=10)
        read = requests.get(server + created.headers.get("location", "/missing"), timeout=10)
        return created.status_code, read.status_code

    with ThreadPoolExecutor(16) as pool:
        results = set(pool.map(create_and_read, range(100)))
    assert results == {(201, 200)}
    assert requests.get(f"{server}/stats/total", timeout=10).json() == {"total": 100}


def test_row_is_committed_before_the_response_is_sent(server, monkeypatch):
    """A slow commit must delay the 201 response instead of happening after it."""

    @contextmanager
    def slow_commit():
        with get_connection() as connection:
            yield connection
            time.sleep(0.3)

    monkeypatch.setattr(main, "get_connection", slow_commit)
    created = requests.post(f"{server}/applications", json=record(1), timeout=10)
    monkeypatch.setattr(main, "get_connection", get_connection)
    assert requests.get(server + created.headers["location"], timeout=10).status_code == 200

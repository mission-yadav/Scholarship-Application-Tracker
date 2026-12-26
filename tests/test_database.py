"""Unit tests: the schema protects the data even without the API in front of it."""

import sqlite3

import pytest

from backend import crud
from backend.database import get_connection, init_db

GOOD = {
    "scholarship_name": "Merit Scholarship",
    "provider": "Tata Trusts",
    "applied_date": "2026-08-01",
    "status": "Applied",
}


@pytest.fixture(autouse=True)
def database(tmp_path, monkeypatch):
    monkeypatch.setenv("SCHOLARSHIP_DB", str(tmp_path / "unit.db"))
    init_db()


def test_table_has_exactly_the_required_columns():
    with get_connection() as connection:
        columns = [row["name"] for row in connection.execute("PRAGMA table_info(applications)")]
    assert columns == ["application_id", "scholarship_name", "provider", "applied_date", "status"]


@pytest.mark.parametrize(
    "bad",
    [
        {"status": "Pending"},
        {"applied_date": "01-08-2026"},
        {"applied_date": "2026-02-30"},
        {"scholarship_name": "  "},
        {"provider": None},
    ],
)
def test_constraints_reject_bad_rows(bad):
    with pytest.raises(sqlite3.IntegrityError), get_connection() as connection:
        crud.create(connection, GOOD | bad)


def test_failed_transaction_is_rolled_back():
    with pytest.raises(RuntimeError), get_connection() as connection:
        crud.create(connection, GOOD)
        raise RuntimeError("something went wrong")
    with get_connection() as connection:
        assert crud.total(connection) == 0


def test_init_db_keeps_existing_data():
    with get_connection() as connection:
        crud.create(connection, GOOD)
    init_db()
    with get_connection() as connection:
        assert crud.total(connection) == 1

"""All SQL statements live here. Every value is bound as a parameter."""

import sqlite3

from .schemas import Status

COLUMNS = "application_id, scholarship_name, provider, applied_date, status"


def create(connection: sqlite3.Connection, record: dict) -> dict:
    cursor = connection.execute(
        "INSERT INTO applications (scholarship_name, provider, applied_date, status) "
        "VALUES (:scholarship_name, :provider, :applied_date, :status)",
        record,
    )
    return get(connection, cursor.lastrowid)


def get(connection: sqlite3.Connection, application_id: int) -> dict | None:
    row = connection.execute(
        f"SELECT {COLUMNS} FROM applications WHERE application_id = ?", (application_id,)
    ).fetchone()
    return dict(row) if row else None


def find(
    connection: sqlite3.Connection, status: str | None = None, search: str | None = None
) -> list[dict]:
    """List records, newest first, optionally filtered by status and by name/provider text."""
    conditions, values = [], []
    if status:
        conditions.append("status = ?")
        values.append(status)
    if search:
        conditions.append("(instr(lower(scholarship_name), lower(?)) OR instr(lower(provider), lower(?)))")
        values += [search, search]
    where = f"WHERE {' AND '.join(conditions)} " if conditions else ""
    rows = connection.execute(
        f"SELECT {COLUMNS} FROM applications {where}ORDER BY applied_date DESC, application_id DESC",
        values,
    )
    return [dict(row) for row in rows]


def update(connection: sqlite3.Connection, application_id: int, changes: dict) -> dict | None:
    """Update the given columns. The keys come from a Pydantic model, never from raw input."""
    assignments = ", ".join(f"{column} = :{column}" for column in changes)
    connection.execute(
        f"UPDATE applications SET {assignments} WHERE application_id = :application_id",
        {**changes, "application_id": application_id},
    )
    return get(connection, application_id)


def delete(connection: sqlite3.Connection, application_id: int) -> bool:
    cursor = connection.execute(
        "DELETE FROM applications WHERE application_id = ?", (application_id,)
    )
    return cursor.rowcount > 0


def total(connection: sqlite3.Connection) -> int:
    return connection.execute("SELECT COUNT(*) FROM applications").fetchone()[0]


def most_common_providers(connection: sqlite3.Connection) -> tuple[list[str], int]:
    """Return every provider that shares the highest application count, and that count."""
    rows = connection.execute(
        "SELECT provider, COUNT(*) AS applications FROM applications "
        "GROUP BY provider ORDER BY applications DESC, provider"
    ).fetchall()
    if not rows:
        return [], 0
    highest = rows[0]["applications"]
    return [row["provider"] for row in rows if row["applications"] == highest], highest


def status_summary(connection: sqlite3.Connection) -> dict[str, int]:
    """Count records per status; a status with no records is reported as 0."""
    counts = {status.value: 0 for status in Status}
    rows = connection.execute("SELECT status, COUNT(*) FROM applications GROUP BY status")
    counts.update({row[0]: row[1] for row in rows})
    return counts

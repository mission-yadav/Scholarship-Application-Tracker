"""FastAPI application: the only component that is allowed to touch the database."""

import sqlite3
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.responses import JSONResponse

from . import crud
from .database import get_connection, init_db
from .schemas import (
    ApplicationIn,
    ApplicationOut,
    ApplicationPatch,
    CommonProviderOut,
    Status,
    StatusSummaryOut,
    TotalOut,
)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="Scholarship Application Tracker API",
    description="Keeps track of scholarship applications and their decisions.",
    version="1.0.0",
    lifespan=lifespan,
)


def connection() -> Iterator[sqlite3.Connection]:
    with get_connection() as conn:
        yield conn


# scope="function" ends the transaction before the response is sent. With the default
# scope the client could receive "201 Created" before the row had been committed.
Connection = Annotated[sqlite3.Connection, Depends(connection, scope="function")]


def or_404(record: dict | None, application_id: int) -> dict:
    if record is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Application {application_id} not found")
    return record


@app.exception_handler(sqlite3.IntegrityError)
async def integrity_error(_: Request, error: sqlite3.IntegrityError) -> JSONResponse:
    if "UNIQUE" in str(error):
        message = "This scholarship, provider and applied date are already recorded"
        return JSONResponse({"detail": message}, status.HTTP_409_CONFLICT)
    return JSONResponse({"detail": "The record breaks a database rule"}, status.HTTP_400_BAD_REQUEST)


@app.exception_handler(sqlite3.OperationalError)
async def database_unavailable(_: Request, __: sqlite3.OperationalError) -> JSONResponse:
    return JSONResponse(
        {"detail": "The database is unavailable"}, status.HTTP_503_SERVICE_UNAVAILABLE
    )


@app.get("/health", tags=["System"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/applications", status_code=status.HTTP_201_CREATED, tags=["Applications"])
def add_application(body: ApplicationIn, conn: Connection, response: Response) -> ApplicationOut:
    record = crud.create(conn, body.model_dump(mode="json"))
    response.headers["Location"] = f"/applications/{record['application_id']}"
    return record


@app.get("/applications", tags=["Applications"])
def list_applications(
    conn: Connection,
    status: Status | None = None,
    search: Annotated[str | None, Query(max_length=150)] = None,
) -> list[ApplicationOut]:
    return crud.find(conn, status.value if status else None, search.strip() if search else None)


@app.get("/applications/{application_id}", tags=["Applications"])
def get_application(application_id: int, conn: Connection) -> ApplicationOut:
    return or_404(crud.get(conn, application_id), application_id)


@app.put("/applications/{application_id}", tags=["Applications"])
def replace_application(
    application_id: int, body: ApplicationIn, conn: Connection
) -> ApplicationOut:
    return or_404(crud.update(conn, application_id, body.model_dump(mode="json")), application_id)


@app.patch("/applications/{application_id}", tags=["Applications"])
def change_application(
    application_id: int, body: ApplicationPatch, conn: Connection
) -> ApplicationOut:
    changes = body.model_dump(mode="json", exclude_none=True)
    return or_404(crud.update(conn, application_id, changes), application_id)


@app.delete(
    "/applications/{application_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Applications"]
)
def delete_application(application_id: int, conn: Connection) -> None:
    if not crud.delete(conn, application_id):
        or_404(None, application_id)


@app.get("/stats/total", tags=["Statistics"])
def total_applications(conn: Connection) -> TotalOut:
    return {"total": crud.total(conn)}


@app.get("/stats/common-provider", tags=["Statistics"])
def common_provider(conn: Connection) -> CommonProviderOut:
    providers, applications = crud.most_common_providers(conn)
    return {"providers": providers, "applications": applications}


@app.get("/stats/status-summary", tags=["Statistics"])
def status_summary(conn: Connection) -> StatusSummaryOut:
    return crud.status_summary(conn)

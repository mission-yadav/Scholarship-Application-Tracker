# Scholarship Application Tracker

Keeps track of scholarship applications and their decisions. A Streamlit frontend talks to a
FastAPI backend, and only the backend accesses the SQLite database (`scholarship.db`).

## Features

1. Add Record (scholarship name, provider, applied date, status)
2. View Records, with search and a status filter
3. Total Scholarships Applied
4. Most Common Provider (all of them if there is a tie)
5. Status-wise Summary (Applied / Selected / Rejected)

Records can also be updated and deleted.

## Setup

Developed and tested with Python 3.13.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Run

```sh
./run.sh
```

- Application: http://127.0.0.1:8501
- API documentation: http://127.0.0.1:8010/docs

The database is created on the first start. To add sample records while the app is running:

```sh
.venv/bin/python scripts/seed.py
```

On Windows, start the two parts in separate terminals:

```bat
.venv\Scripts\python -m uvicorn backend.main:app --port 8010
.venv\Scripts\python -m streamlit run frontend/app.py
```

## API

| Method | Path | Purpose | Success | Errors |
|--------|------|---------|---------|--------|
| POST | /applications | Add a record | 201 | 409, 422 |
| GET | /applications?status=&search= | List records | 200 | 422 |
| GET | /applications/{id} | Read one record | 200 | 404, 422 |
| PUT | /applications/{id} | Replace a record | 200 | 404, 409, 422 |
| PATCH | /applications/{id} | Change some fields | 200 | 404, 409, 422 |
| DELETE | /applications/{id} | Delete a record | 204 | 404, 422 |
| GET | /stats/total | Total applications | 200 | |
| GET | /stats/common-provider | Most common provider(s) | 200 | |
| GET | /stats/status-summary | Count per status | 200 | |
| GET | /health | Is the API running? | 200 | |

## Tests

```sh
.venv/bin/python -m pytest --cov=backend --cov=frontend
```

## Project structure

```
backend/    database.py (schema), schemas.py (validation), crud.py (SQL), main.py (endpoints)
frontend/   app.py (navigation), api_client.py (HTTP), ui.py (helpers), views/ (pages)
tests/      database, API, concurrency and frontend tests
scripts/    seed.py (sample data)
docs/       AI_LOG.md (prompt, AI errors and fixes)
report/     LaTeX source of the project report
```

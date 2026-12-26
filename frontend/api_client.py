"""HTTP client for the REST API. The frontend never opens the database itself."""

import os
from datetime import date

import requests

API_URL = os.environ.get("API_URL", "http://127.0.0.1:8010")
STATUSES = ["Applied", "Selected", "Rejected"]


class ApiError(Exception):
    """An error with a message that can be shown to the user."""


def _message(response: requests.Response) -> str:
    try:
        detail = response.json()["detail"]
    except (ValueError, KeyError, TypeError):
        return f"The API returned an unexpected error ({response.status_code})."
    if isinstance(detail, str):
        return detail
    problems = []
    for item in detail:
        field = str(item["loc"][-1]).replace("_", " ").capitalize()
        problems.append(f"{field}: {item['msg'].removeprefix('Value error, ')}")
    return "; ".join(problems)


def _request(method: str, path: str, **options):
    try:
        response = requests.request(method, f"{API_URL}{path}", timeout=10, **options)
    except requests.RequestException as error:
        raise ApiError(f"Cannot reach the API at {API_URL}. Is the backend running?") from error
    if not response.ok:
        raise ApiError(_message(response))
    return response.json() if response.content else None


def add_application(name: str, provider: str, applied_date: date, status: str) -> dict:
    body = {
        "scholarship_name": name,
        "provider": provider,
        "applied_date": applied_date.isoformat(),
        "status": status,
    }
    return _request("POST", "/applications", json=body)


def list_applications(status: str | None = None, search: str | None = None) -> list[dict]:
    return _request("GET", "/applications", params={"status": status, "search": search or None})


def change_application(application_id: int, changes: dict) -> dict:
    return _request("PATCH", f"/applications/{application_id}", json=changes)


def delete_application(application_id: int) -> None:
    _request("DELETE", f"/applications/{application_id}")


def total() -> int:
    return _request("GET", "/stats/total")["total"]


def common_provider() -> dict:
    return _request("GET", "/stats/common-provider")


def status_summary() -> dict[str, int]:
    return _request("GET", "/stats/status-summary")

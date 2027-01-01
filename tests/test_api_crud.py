"""Integration tests: CRUD endpoints, validation and status codes."""

from datetime import date, timedelta

import pytest

VALID = {
    "scholarship_name": "Merit Scholarship",
    "provider": "Tata Trusts",
    "applied_date": "2026-08-01",
    "status": "Applied",
}


def test_create_returns_201_and_location(client):
    response = client.post("/applications", json=VALID)
    assert response.status_code == 201
    assert response.json() == {"application_id": 1, **VALID}
    assert response.headers["location"] == "/applications/1"


def test_created_record_can_be_read_back(client, add):
    record = add()
    response = client.get(f"/applications/{record['application_id']}")
    assert response.status_code == 200
    assert response.json() == record


def test_text_is_trimmed_and_status_defaults_to_applied(client):
    body = VALID | {"scholarship_name": "  Merit Scholarship  "}
    del body["status"]
    record = client.post("/applications", json=body).json()
    assert record["scholarship_name"] == "Merit Scholarship"
    assert record["status"] == "Applied"


@pytest.mark.parametrize(
    "bad",
    [
        {"scholarship_name": ""},
        {"scholarship_name": "    "},
        {"scholarship_name": "x" * 151},
        {"provider": "T"},
        {"provider": None},
        {"applied_date": "not a date"},
        {"applied_date": "2026-02-30"},
        {"applied_date": "1999-12-31"},
        {"applied_date": (date.today() + timedelta(days=1)).isoformat()},
        {"status": "Pending"},
        {"unknown_field": 1},
    ],
)
def test_invalid_input_is_rejected_with_422(client, bad):
    assert client.post("/applications", json=VALID | bad).status_code == 422
    assert client.get("/stats/total").json() == {"total": 0}


def test_today_is_a_valid_applied_date(client):
    body = VALID | {"applied_date": date.today().isoformat()}
    assert client.post("/applications", json=body).status_code == 201


def test_duplicate_is_rejected_with_409_ignoring_case(client, add):
    add()
    response = client.post("/applications", json=VALID | {"provider": "TATA TRUSTS"})
    assert response.status_code == 409
    assert "already recorded" in response.json()["detail"]


def test_list_is_newest_added_first_and_can_be_filtered(client, add):
    add("Added first", "Alpha Fund", "2026-05-10", "Rejected")
    add("Added second", "Beta Fund", "2026-01-10", "Selected")

    def rows(**params):
        rows = client.get("/applications", params=params).json()
        return rows

    assert [row["application_id"] for row in rows()] == [2, 1]
    assert [row["scholarship_name"] for row in rows()] == ["Added second", "Added first"]
    assert [row["scholarship_name"] for row in rows(status="Rejected")] == ["Added first"]
    assert [row["scholarship_name"] for row in rows(search="beta")] == ["Added second"]
    assert rows(status="Rejected", search="beta") == []
    assert client.get("/applications", params={"status": "Pending"}).status_code == 422


def test_search_treats_special_characters_literally(client, add):
    add("Merit 100% Waiver")
    add("Merit Half Waiver")
    assert len(client.get("/applications", params={"search": "%"}).json()) == 1
    assert client.get("/applications", params={"search": "' OR 1=1 --"}).json() == []


def test_put_replaces_the_record(client, add):
    record = add()
    body = {
        "scholarship_name": "Renamed",
        "provider": "New Provider",
        "applied_date": "2026-09-09",
        "status": "Selected",
    }
    response = client.put(f"/applications/{record['application_id']}", json=body)
    assert response.status_code == 200
    assert response.json() == {"application_id": record["application_id"], **body}


def test_patch_changes_only_the_given_field(client, add):
    record = add()
    response = client.patch(f"/applications/{record['application_id']}", json={"status": "Selected"})
    assert response.status_code == 200
    assert response.json() == record | {"status": "Selected"}


@pytest.mark.parametrize("body", [{}, {"status": None}, {"status": "Pending"}, {"provider": " "}])
def test_patch_rejects_empty_or_invalid_changes(client, add, body):
    record = add()
    assert client.patch(f"/applications/{record['application_id']}", json=body).status_code == 422


def test_update_cannot_create_a_duplicate(client, add):
    add()
    other = add(date="2026-08-02")
    response = client.patch(
        f"/applications/{other['application_id']}", json={"applied_date": "2026-08-01"}
    )
    assert response.status_code == 409


def test_delete_removes_the_record(client, add):
    url = f"/applications/{add()['application_id']}"
    response = client.delete(url)
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(url).status_code == 404


def test_missing_record_returns_404_for_every_method(client):
    url = "/applications/999"
    assert client.get(url).status_code == 404
    assert client.put(url, json=VALID).status_code == 404
    assert client.patch(url, json={"status": "Selected"}).status_code == 404
    assert client.delete(url).status_code == 404


def test_non_numeric_id_returns_422(client):
    assert client.get("/applications/abc").status_code == 422

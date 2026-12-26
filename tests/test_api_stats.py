"""Integration tests for features 3, 4 and 5."""


def test_statistics_of_an_empty_database(client):
    assert client.get("/stats/total").json() == {"total": 0}
    assert client.get("/stats/common-provider").json() == {"providers": [], "applications": 0}
    assert client.get("/stats/status-summary").json() == {
        "Applied": 0,
        "Selected": 0,
        "Rejected": 0,
    }


def test_total_follows_inserts_and_deletes(client, add):
    first = add("First")
    add("Second")
    assert client.get("/stats/total").json() == {"total": 2}
    client.delete(f"/applications/{first['application_id']}")
    assert client.get("/stats/total").json() == {"total": 1}


def test_most_common_provider_ignores_case(client, add):
    add("One", "HDFC Bank")
    add("Two", "hdfc bank")
    add("Three", "Tata Trusts")
    result = client.get("/stats/common-provider").json()
    assert result["applications"] == 2
    assert [name.lower() for name in result["providers"]] == ["hdfc bank"]


def test_most_common_provider_reports_ties(client, add):
    add("One", "Tata Trusts")
    add("Two", "HDFC Bank")
    assert client.get("/stats/common-provider").json() == {
        "providers": ["HDFC Bank", "Tata Trusts"],
        "applications": 1,
    }


def test_status_summary_counts_each_status(client, add):
    add("One", status="Applied")
    add("Two", status="Rejected")
    add("Three", status="Rejected")
    assert client.get("/stats/status-summary").json() == {
        "Applied": 1,
        "Selected": 0,
        "Rejected": 2,
    }


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}

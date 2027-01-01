"""Functional tests: the Streamlit pages driven against a running API."""

from datetime import date
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import api_client

VIEWS = Path(__file__).resolve().parent.parent / "frontend" / "views"


@pytest.fixture
def page(server, monkeypatch):
    monkeypatch.setattr(api_client, "API_URL", server)

    def _page(name):
        app = AppTest.from_file(str(VIEWS / f"{name}.py"), default_timeout=15).run()
        assert not app.exception
        return app

    return _page


def add(name="Merit Scholarship", provider="Tata Trusts", day=1, status="Applied"):
    return api_client.add_application(name, provider, date(2026, 8, day), status)


def test_add_page_saves_a_record_and_clears_the_form(page):
    app = page("add")
    app.text_input[0].input("Merit Scholarship")
    app.text_input[1].input("Tata Trusts")
    app.selectbox[0].select("Selected")
    app.button[0].click().run()
    assert "Added" in app.success[0].value
    assert app.text_input[0].value == ""
    (record,) = api_client.list_applications()
    assert (record["scholarship_name"], record["status"]) == ("Merit Scholarship", "Selected")


def test_add_page_reports_missing_fields(page):
    app = page("add")
    app.button[0].click().run()
    assert app.error[0].value == "Please fill in: Scholarship Name, Provider"
    assert api_client.total() == 0


def test_add_page_shows_api_error_and_keeps_the_input(page):
    app = page("add")
    app.text_input[0].input("ab")
    app.text_input[1].input("Tata Trusts")
    app.button[0].click().run()
    assert "Scholarship name" in app.error[0].value
    assert app.text_input[1].value == "Tata Trusts"


def test_records_page_filters(page):
    add("First", status="Applied")
    add("Second", status="Rejected")
    app = page("records")
    assert len(app.dataframe[0].value) == 2
    assert "application_id" not in app.dataframe[0].value.columns
    app.selectbox[0].select("Rejected").run()
    assert list(app.dataframe[0].value["scholarship_name"]) == ["Second"]
    app.text_input[0].input("nothing like this").run()
    assert app.info[0].value == "No records found."


def test_manage_page_updates_a_record(page):
    add()
    app = page("manage")
    app.selectbox[1].select("Selected")
    app.button[0].click().run()
    assert app.success[0].value == "Record 1 updated."
    assert api_client.list_applications()[0]["status"] == "Selected"


def test_manage_page_deletes_only_after_confirmation(page):
    add()
    app = page("manage")
    assert app.button[1].disabled
    app.checkbox[0].check().run()
    app.button[1].click().run()
    assert api_client.total() == 0


def test_layout_does_not_shift_when_the_success_message_disappears(page):
    """The delete panel closed itself after an update because its position had changed."""
    add()
    app = page("manage")
    app.selectbox[1].select("Selected")
    app.button[0].click().run()
    assert app.success
    before = len(app.main.children)
    app.checkbox[0].check().run()
    assert not app.success
    assert len(app.main.children) == before


def test_dashboard_lists_every_tied_provider(page):
    add("One", "Tata Trusts")
    add("Two", "HDFC Bank")
    app = page("dashboard")
    assert any("**Most Common Provider** (tie)" in item.value for item in app.markdown)
    assert any("HDFC Bank, Tata Trusts" in item.value for item in app.markdown)


def test_dashboard_shows_the_three_statistics(page):
    add("One", "Tata Trusts", status="Selected")
    add("Two", "Tata Trusts", status="Rejected")
    add("Three", "HDFC Bank", status="Rejected")
    app = page("dashboard")
    assert {metric.label: metric.value for metric in app.metric} == {
        "Total Scholarships Applied": "3",
        "Applied": "0",
        "Selected": "1",
        "Rejected": "2",
    }
    assert any("Most Common Provider" in item.value for item in app.markdown)
    assert any("Tata Trusts" in item.value for item in app.markdown)


def test_pages_explain_that_the_api_is_down(monkeypatch):
    monkeypatch.setattr(api_client, "API_URL", "http://127.0.0.1:9")
    app = AppTest.from_file(str(VIEWS / "dashboard.py"), default_timeout=15).run()
    assert not app.exception
    assert "Cannot reach the API" in app.error[0].value

"""Feature 1: add a record."""

from datetime import date

import streamlit as st

import api_client as api
from ui import api_errors, flash, show_flash

st.title("Add Record")
st.caption("Capture a scholarship application and keep its status up to date.")
show_flash()

# The key changes after each successful save, which gives the user an empty form.
# After an error the key stays the same, so nothing has to be typed again.
version = st.session_state.setdefault("add_form_version", 0)
with st.form(f"add_{version}"):
    name = st.text_input("Scholarship Name", max_chars=150)
    provider = st.text_input("Provider", max_chars=100)
    left, right = st.columns(2)
    applied_date = left.date_input(
        "Applied Date", value="today", min_value=date(2000, 1, 1), max_value="today"
    )
    status = right.selectbox("Status", api.STATUSES)
    submitted = st.form_submit_button("Add application", type="primary")

if submitted:
    missing = [
        label
        for label, value in (("Scholarship Name", name), ("Provider", provider))
        if not value.strip()
    ]
    if applied_date is None:
        missing.append("Applied Date")
    if missing:
        st.error("Please fill in: " + ", ".join(missing))
        st.stop()
    with api_errors():
        record = api.add_application(name, provider, applied_date, status)
    st.session_state["add_form_version"] += 1
    flash(f"Added “{record['scholarship_name']}” with ID {record['application_id']}.")
    st.rerun()

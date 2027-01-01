"""Feature 2: view records, with search and a status filter."""

import pandas as pd
import streamlit as st

import api_client as api
from ui import api_errors

st.title("View Records")
st.caption("Search and filter applications by scholarship, provider, or status.")

left, right = st.columns([3, 1])
search = left.text_input("Search by scholarship or provider", max_chars=150)
status = right.selectbox("Status", ["All", *api.STATUSES])

with api_errors():
    records = api.list_applications(None if status == "All" else status, search.strip())

if not records:
    st.info("No records found.")
    st.stop()

table = pd.DataFrame(records).drop(columns=["application_id"])
table["applied_date"] = pd.to_datetime(table["applied_date"])
st.caption(f"{len(table)} record(s), newest added first")
st.dataframe(
    table,
    hide_index=True,
    width="stretch",
    column_config={
        "scholarship_name": "Scholarship Name",
        "provider": "Provider",
        "applied_date": st.column_config.DateColumn("Applied Date", format="DD MMM YYYY"),
        "status": "Status",
    },
)

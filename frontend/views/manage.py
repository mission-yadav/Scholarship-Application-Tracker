"""Update and delete, which complete the CRUD operations."""

from datetime import date

import streamlit as st

import api_client as api
from ui import api_errors, flash, show_flash

st.title("Update / Delete")
st.caption("Update application details or remove a record you no longer need.")
show_flash()

with api_errors():
    records = {record["application_id"]: record for record in api.list_applications()}

if not records:
    st.info("No records to change.")
    st.stop()


def label(application_id: int) -> str:
    record = records[application_id]
    return f"{application_id} – {record['scholarship_name']} ({record['provider']})"


selected = st.selectbox("Select a record", list(records), format_func=label)
record = records[selected]

with st.form(f"edit_{selected}"):
    name = st.text_input("Scholarship Name", record["scholarship_name"], max_chars=150)
    provider = st.text_input("Provider", record["provider"], max_chars=100)
    left, right = st.columns(2)
    applied_date = left.date_input(
        "Applied Date",
        date.fromisoformat(record["applied_date"]),
        min_value=date(2000, 1, 1),
        max_value="today",
    )
    status = right.selectbox("Status", api.STATUSES, api.STATUSES.index(record["status"]))
    save = st.form_submit_button("Save changes", type="primary")

if save:
    if applied_date is None:
        st.error("Please fill in: Applied Date")
        st.stop()
    entered = {
        "scholarship_name": name.strip(),
        "provider": provider.strip(),
        "applied_date": applied_date.isoformat(),
        "status": status,
    }
    changes = {field: value for field, value in entered.items() if value != record[field]}
    if not changes:
        st.info("Nothing was changed.")
        st.stop()
    with api_errors():
        api.change_application(selected, changes)
    flash(f"Record {selected} updated.")
    st.rerun()

with st.expander("Delete this record"):
    st.write(f"This permanently removes **{record['scholarship_name']}**.")
    confirmed = st.checkbox("Yes, delete it", key=f"confirm_{selected}")
    if st.button("Delete", disabled=not confirmed):
        with api_errors():
            api.delete_application(selected)
        flash(f"Record {selected} deleted.")
        st.rerun()

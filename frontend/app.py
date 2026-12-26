"""Streamlit entry point: page setup and navigation."""

import streamlit as st

st.set_page_config(page_title="Scholarship Application Tracker", page_icon="🎓", layout="wide")

page = st.navigation(
    [
        st.Page("views/dashboard.py", title="Dashboard", icon="📊", default=True),
        st.Page("views/add.py", title="Add Record", icon="➕", url_path="add"),
        st.Page("views/records.py", title="View Records", icon="📋", url_path="records"),
        st.Page("views/manage.py", title="Update / Delete", icon="✏️", url_path="manage"),
    ]
)
st.sidebar.caption("Scholarship Application Tracker")
page.run()

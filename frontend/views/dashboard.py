"""Features 3, 4 and 5: total, most common provider and status-wise summary."""

import altair as alt
import pandas as pd
import streamlit as st

import api_client as api
from ui import api_errors

COLOURS = {"Applied": "#257de0", "Selected": "#0aac23", "Rejected": "#dc3c3d"}

st.title("Dashboard")
st.caption("A clear snapshot of your applications and outcomes.")

with api_errors():
    total = api.total()
    common = api.common_provider()
    summary = api.status_summary()

if total == 0:
    st.info("No applications yet. Use **Add Record** to enter the first one.")
    st.stop()

tie = len(common["providers"]) > 1
left, right = st.columns([1, 2])
left.metric("Total Scholarships Applied", total, border=True, height="stretch")
with right.container(border=True):
    st.markdown("**Most Common Provider**" + (" (tie)" if tie else ""))
    st.write(", ".join(common["providers"]))
    st.caption(
        f"{common['applications']} application(s)"
        + (" for each listed provider" if tie else "")
    )

st.subheader("Status-wise Summary")
for column, status in zip(st.columns(3), api.STATUSES):
    column.metric(status, summary[status], border=True)

data = pd.DataFrame({"Status": api.STATUSES, "Applications": [summary[s] for s in api.STATUSES]})
bars = (
    alt.Chart(data)
    .mark_bar(size=28, cornerRadiusEnd=4)
    .encode(
        x=alt.X("Applications:Q", axis=alt.Axis(tickMinStep=1, format="d", gridColor="#e7e7e7")),
        y=alt.Y("Status:N", sort=api.STATUSES, title=None),
        color=alt.Color(
            "Status:N",
            scale=alt.Scale(domain=list(COLOURS), range=list(COLOURS.values())),
            legend=None,
        ),
        tooltip=["Status", "Applications"],
    )
)
labels = bars.mark_text(align="left", dx=6, fontSize=14).encode(
    text="Applications:Q", color=alt.value("#191919")
)
st.altair_chart((bars + labels).properties(height=190), width="stretch")

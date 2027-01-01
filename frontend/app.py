"""Streamlit entry point: page setup and navigation."""

import streamlit as st

st.set_page_config(page_title="Scholarship Application Tracker", page_icon="🎓", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background: #f7f9fc;
        color: #17243b;
    }

    [data-testid="stAppViewContainer"] .main .block-container {
        max-width: 1180px;
        padding-top: 2.25rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #eef3ff 0%, #f8faff 100%);
        border-right: 1px solid #e3eaf5;
    }

    h1 {
        color: #172b4d;
        font-weight: 750;
        letter-spacing: -0.035em;
    }

    h2, h3 {
        color: #243b60;
        letter-spacing: -0.02em;
    }

    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e3eaf3;
        border-radius: 16px;
        box-shadow: 0 5px 18px rgba(31, 55, 90, 0.06);
        padding: 1rem 1.15rem;
    }

    div[data-testid="stMetricLabel"] p {
        color: #64748b;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #172b4d;
        font-size: clamp(1.35rem, 2.1vw, 2rem);
    }

    div[data-testid="stMetricValue"] > div {
        overflow-wrap: anywhere;
        white-space: normal;
        line-height: 1.2;
    }

    [data-testid="stForm"], [data-testid="stDataFrame"] {
        background: #ffffff;
        border: 1px solid #e3eaf3;
        border-radius: 16px;
        box-shadow: 0 5px 18px rgba(31, 55, 90, 0.05);
    }

    [data-testid="stForm"] {
        padding: 1.25rem;
    }

    button[kind="primary"] {
        border-radius: 10px;
        font-weight: 650;
    }

    [data-testid="stCaptionContainer"] {
        color: #64748b;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

page = st.navigation(
    [
        st.Page("views/dashboard.py", title="Dashboard", icon="📊", default=True),
        st.Page("views/add.py", title="Add Record", icon="➕", url_path="add"),
        st.Page("views/records.py", title="View Records", icon="📋", url_path="records"),
        st.Page("views/manage.py", title="Update / Delete", icon="✏️", url_path="manage"),
    ]
)
st.sidebar.markdown("### 🎓 Scholarship Tracker")
st.sidebar.caption("Applications, decisions, next steps")
page.run()

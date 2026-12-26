"""Small helpers shared by the pages."""

from collections.abc import Iterator
from contextlib import contextmanager

import streamlit as st

from api_client import ApiError


@contextmanager
def api_errors() -> Iterator[None]:
    """Show API failures as a message and stop the page instead of showing a traceback."""
    try:
        yield
    except ApiError as error:
        st.error(str(error))
        st.stop()


def flash(message: str) -> None:
    """Remember a success message so that it survives the next rerun."""
    st.session_state["flash"] = message


def show_flash() -> None:
    # The container is always created. Without it, every element below moves up when the
    # message disappears, and Streamlit then resets them (an open expander closes).
    with st.container():
        if message := st.session_state.pop("flash", None):
            st.success(message)

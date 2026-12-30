"""Web UI: streamlit run src/app.py. Sign-in and navigation; the pages are in ui.py."""
import sys
import time
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config, service, ui  # noqa: E402
from src.auth import Passwords  # noqa: E402


@st.cache_resource
def load_copilot():
    copilot = service.build_copilot()
    if copilot.index.collection.count() == 0:
        service.ingest_folder(copilot)
    return copilot


def sign_in_page(copilot, passwords) -> None:
    st.title("Enterprise Knowledge Copilot")
    st.caption("Answers from company documents, with sources. Demo on synthetic documents: sign-in is "
               "demo-only and not suitable for real data.")
    if not any(passwords.has(u) for u in copilot.directory.users()):
        st.info("No passwords yet. In a terminal run:  python -m src.cli demo-passwords")
        return
    with st.form("sign-in"):
        name = st.text_input("User")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in", type="primary"):
            if passwords.sign_in(name, password):
                st.session_state.user, st.session_state.seen = name, time.time()
                st.rerun()
            st.error("Sign-in failed. After 5 wrong tries an account locks for 5 minutes.")


st.set_page_config(page_title="Enterprise Knowledge Copilot", layout="wide")
copilot = load_copilot()

if time.time() - st.session_state.get("seen", time.time()) > config.SESSION_MINUTES * 60:
    st.session_state.clear()
    st.warning("You were signed out after being idle.")

if "user" not in st.session_state:
    # A navigation with one hidden page replaces the signed-in menu, which would otherwise stay on screen.
    page = st.Page(lambda: sign_in_page(copilot, Passwords(copilot.directory.data_dir)), title="Sign in")
    st.navigation([page], position="hidden").run()
    st.stop()

st.session_state.seen = time.time()
ui.run(copilot, st.session_state.user)

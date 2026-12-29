"""Web UI: streamlit run src/app.py"""
import sys
import tempfile
import textwrap
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config, feedback, service  # noqa: E402
from src.auth import Passwords  # noqa: E402


@st.cache_resource
def load_copilot():
    copilot = service.build_copilot()
    if copilot.index.collection.count() == 0:
        service.ingest_folder(copilot)
    return copilot


st.set_page_config(page_title="Enterprise Knowledge Copilot")
st.title("Enterprise Knowledge Copilot")
st.caption("Demo on synthetic documents. Sign-in is demo-only and not suitable for real data.")

copilot = load_copilot()
directory = copilot.directory
passwords = Passwords()

if "user" not in st.session_state:
    if not any(passwords.has(u) for u in directory.users()):
        st.info("No passwords yet. In a terminal run:  python -m src.cli demo-passwords")
        st.stop()
    with st.form("sign-in"):
        name = st.text_input("User")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in"):
            if passwords.verify(name, password):
                st.session_state.user = name
                st.rerun()
            st.error("Sign-in failed. After 5 wrong tries an account locks for 5 minutes.")
    st.stop()

user = st.session_state.user
roles = directory.roles(user)
st.sidebar.write(f"Signed in as **{user}** (demo)")
st.sidebar.write("Roles: " + ", ".join(roles))
if st.sidebar.button("Sign out"):
    st.session_state.clear()
    st.rerun()

names = ["Ask"]
if set(roles) - {"employee"}:
    names.append("Upload")
if config.ADMIN_ROLE in roles:
    names.append("Manage access")
tabs = dict(zip(names, st.tabs(names)))

REFUSAL_HELP = {
    "no_passage": "Nothing you have access to looked relevant enough to answer from.",
    "model_not_found": "The closest passages did not contain the answer.",
    "no_citation": "A draft answer could not be tied to a source, so it was withheld.",
    "unsupported": "A draft answer said more than the sources do, so it was withheld.",
}


def show_answer(question: str, answer) -> None:
    if answer.refused:
        st.warning(f"**{answer.text}**\n\n{REFUSAL_HELP.get(answer.reason, '')}")
        st.caption("Try naming the policy or using different words, or ask the team that owns the topic.")
    else:
        st.text(answer.text)  # plain text: document content is untrusted
        st.caption("Check the passage before acting: an answer can be wrong even with a citation.")
        st.subheader("Sources")
        for hit in answer.cited:
            with st.expander(f"{hit.source}, page {hit.page}: {hit.section}", expanded=len(answer.cited) == 1):
                st.text(textwrap.fill(hit.text, 90))
    st.caption(f"{answer.total_seconds:.1f}s")


def rate(question: str, answer) -> None:
    choice = st.feedback("thumbs", key=f"rating-{st.session_state.asked}")
    if choice is not None and st.session_state.get("rated") != (st.session_state.asked, choice):
        feedback.record(user, question, answer.text, answer.refused, helpful=choice == 1)
        st.session_state.rated = (st.session_state.asked, choice)
    if choice is not None:
        st.caption("Thanks. Your rating is stored on this machine.")


with tabs["Ask"]:
    with st.form("ask"):
        question = st.text_input("Your question")
        asked = st.form_submit_button("Ask")
    if asked and question.strip():
        with st.spinner("Searching your documents and checking the answer..."):
            st.session_state.last = (question, copilot.answer(user, question))
        st.session_state.asked = st.session_state.get("asked", 0) + 1
    if "last" in st.session_state:
        show_answer(*st.session_state.last)
        rate(*st.session_state.last)

if "Upload" in tabs:
    with tabs["Upload"]:
        file = st.file_uploader("Document", type=["pdf", "docx", "md", "txt"])
        grant = st.multiselect("Who can read it", sorted(set(roles) | {"employee"}))
        if st.button("Upload") and file:
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / Path(file.name).name
                path.write_bytes(file.getvalue())
                try:
                    st.success(f"Indexed {service.upload(copilot, user, path, grant)} chunks")
                except (PermissionError, ValueError) as error:
                    st.error(str(error))

if "Manage access" in tabs:
    with tabs["Manage access"]:
        source = st.selectbox("Document", sorted(directory.documents()))
        entry = directory.document(source)
        new_roles = st.multiselect("Allowed roles", config.ROLES, default=entry["roles"], key=f"r-{source}")
        status = st.radio("Status", ["current", "superseded"],
                          index=int(entry["status"] == "superseded"), key=f"s-{source}")
        if st.button("Save"):
            service.set_access(copilot, user, source, new_roles, status)
            st.success("Access updated")

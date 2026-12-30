"""Pages of the web app. Document text is untrusted, so it is only ever shown as plain text."""
import re
import tempfile
import textwrap
import uuid
from collections import Counter
from pathlib import Path

import streamlit as st

from . import audit, config, feedback, history, service

REFUSAL_HELP = {
    "no_passage": "Nothing you have access to looked relevant enough to answer from.",
    "model_not_found": "The closest passages did not seem to contain the answer.",
    "no_citation": "A draft answer could not be tied to a source, so it was withheld.",
    "unsupported": "A draft answer said more than the sources do, so it was withheld.",
}
SUGGESTIONS = ["What is the daily meal limit when travelling?",
               "How many days of annual leave do I get?",
               "What should I do if I lose my laptop?"]


def plain(name: str) -> str:
    """A file or user name that is safe inside a Markdown label."""
    return re.sub(r"([\\`*_\[\]<>#|])", r"\\\1", name)


def passage(hit) -> None:
    st.text(textwrap.fill(hit.text, 100))


def show_sources(answer) -> None:
    st.markdown("**Sources**")
    for i, hit in enumerate(answer.cited):
        with st.expander(f"{plain(hit.source)}, page {hit.page}: {plain(hit.section)}",
                         expanded=len(answer.cited) == 1):
            passage(hit)
            st.button("Open the whole document", key=f"open-{i}-{st.session_state.asked}",
                      on_click=open_document, args=(hit.source,))


def open_document(source: str) -> None:
    st.session_state.document = source
    st.session_state.go_to_documents = True


def show_answer(answer) -> None:
    if answer.refused:
        st.warning(f"**{answer.text}**\n\n{REFUSAL_HELP.get(answer.reason, '')}")
        closest = list(dict.fromkeys(h.source for h in answer.retrieved))[:3]
        if closest:  # retrieval is already permission-filtered, so these names are safe to show
            st.markdown("**Closest documents you can read:** " + ", ".join(plain(c) for c in closest))
        st.caption("Try naming the policy or asking one thing at a time, or ask the team that owns the topic.")
    else:
        with st.container(border=True):
            st.text(textwrap.fill(answer.text, 100))
        if answer.trimmed:
            st.info("Part of the draft was removed because the sources do not state it. "
                    "Check whether your whole question was answered.")
        st.caption("Check the passage before acting: an answer can be wrong even with a citation.")
        with st.popover("Copy answer"):
            st.code(answer.text, language=None, wrap_lines=True)
        show_sources(answer)
    st.caption(f"Answered in {answer.total_seconds:.1f}s")


def rate(copilot, user: str, question: str, answer) -> None:
    choice = st.feedback("thumbs", key=f"rating-{st.session_state.asked}")
    if choice is None:
        return
    comment = ""
    if choice == 0:
        comment = st.selectbox("What was wrong?", ["", "Wrong", "Not stated in the source", "Missing something",
                                                   "Should have answered", "Other"],
                               key=f"why-{st.session_state.asked}")
    rating = (st.session_state.asked, choice, comment)
    if st.session_state.get("rated") != rating:
        feedback.record(user, question, answer.text, answer.refused, choice == 1,
                        copilot.directory.data_dir, comment, st.session_state.rating_id)
        st.session_state.rated = rating
    st.caption("Thanks. Your rating is stored on this machine.")


def ask_page(copilot, user: str) -> None:
    st.header("Ask")
    with st.form("ask"):
        question = st.text_input("Your question", placeholder="Ask about a policy or procedure")
        asked = st.form_submit_button("Ask", type="primary")
    suggestions = st.empty()
    if "last" not in st.session_state:
        with suggestions.container():
            st.caption("Try one of these:")
            for column, text in zip(st.columns(len(SUGGESTIONS)), SUGGESTIONS):
                if column.button(text, width="stretch"):
                    question, asked = text, True
    if asked and question.strip():
        with st.spinner("Searching your documents and checking the answer..."):
            st.session_state.last = (question, service.ask(copilot, user, question))
        st.session_state.asked = st.session_state.get("asked", 0) + 1
        st.session_state.rating_id = uuid.uuid4().hex
    if "last" not in st.session_state:
        return
    suggestions.empty()
    question, answer = st.session_state.last
    if not history.can_still_read(copilot.directory, user, [h.source for h in answer.cited]):
        del st.session_state.last  # access changed since it was asked
        return
    st.subheader(plain(question))
    show_answer(answer)
    rate(copilot, user, question, answer)


def history_page(copilot, user: str) -> None:
    st.header("History")
    st.caption("Your own questions, stored on this machine. Each question is answered on its own.")
    entries = history.load(user, copilot.directory, copilot.directory.data_dir)
    if not entries:
        st.info("No questions yet.")
        return
    search = st.text_input("Filter")
    for entry in entries[:50]:
        if search.lower() in (entry["question"] + entry["answer"]).lower():
            label = ("Refused: " if entry["refused"] else "") + entry["question"]
            with st.expander(f"{entry['time'].replace('T', ' ')} | {plain(label)}"):
                st.text(textwrap.fill(entry["answer"], 100))
    if st.button("Clear my history"):
        history.clear(user, copilot.directory.data_dir)
        st.rerun()


def documents_page(copilot, user: str) -> None:
    st.header("Documents")
    documents = service.library(copilot, user)
    if not documents:
        st.info("You have no documents to see.")
        return
    search = st.text_input("Search by name")
    st.dataframe([{"Document": name, "Status": e["status"], "Owner": e["owner"],
                   "Who can read": ", ".join(e["roles"]), "Passages": e.get("chunks"),
                   "Indexed": e.get("indexed_at", "").replace("T", " "),
                   "Warning": "instruction-like text" if e.get("suspicious") else ""}
                  for name, e in documents.items() if search.lower() in name.lower()],
                 hide_index=True, width="stretch")
    names = list(documents)
    chosen = st.session_state.get("document")
    source = st.selectbox("Open a document", names, index=names.index(chosen) if chosen in names else None)
    if not source:
        return
    st.session_state.document = source
    entry = documents[source]
    st.subheader(plain(source))
    if entry["status"] == "superseded":
        st.warning("Superseded: not used to answer questions.")
    if entry.get("suspicious"):
        st.warning("This file contains text that reads like instructions to an AI. Review it.")
    hits = service.passages(copilot, user, source)
    if not hits:
        st.info("You can manage this document but your roles do not let you read it.")
    for hit in hits:
        st.markdown(f"**Page {hit.page}: {plain(hit.section)}**")
        passage(hit)
    owns = entry["owner"] == user and set(copilot.directory.roles(user)) - {"employee"}
    if owns or config.ADMIN_ROLE in copilot.directory.roles(user):
        with st.expander("Delete this document"):
            sure = st.checkbox("Remove it from search and the library. An uploaded copy is deleted.",
                               key=f"sure-{source}")
            if st.button("Delete", disabled=not sure):
                service.delete(copilot, user, source)
                st.session_state.pop("document", None)
                st.session_state.pop("last", None)
                st.rerun()


def upload_page(copilot, user: str) -> None:
    st.header("Upload")
    roles = copilot.directory.roles(user)
    limit = config.MAX_UPLOAD_BYTES // (1024 * 1024)
    file = st.file_uploader(f"PDF, DOCX, Markdown or text, up to {limit} MB", type=["pdf", "docx", "md", "txt"],
                            max_upload_size=limit)
    grant = st.multiselect("Who can read it", sorted(set(roles) | {"employee"}))
    st.caption("Uploading a file with the name of one you own replaces it.")
    if st.button("Upload", type="primary") and file:
        with tempfile.TemporaryDirectory() as folder, st.status("Processing...") as status:
            path = Path(folder) / Path(file.name).name
            path.write_bytes(file.getvalue())
            try:
                st.write("Checking, extracting text and indexing")
                count = service.upload(copilot, user, path, grant)
            except (PermissionError, ValueError) as error:
                status.update(label="Failed", state="error")
                st.error(str(error))
            else:
                status.update(label=f"Indexed {count} passages", state="complete")
                if copilot.directory.document(path.name)["suspicious"]:
                    st.warning("Indexed, but it contains text that reads like instructions to an AI.")


def access_page(copilot, user: str) -> None:
    st.header("Access")
    directory = copilot.directory
    source = st.selectbox("Document", sorted(directory.documents()))
    entry = directory.document(source)
    new_roles = st.multiselect("Allowed roles", config.ROLES, default=entry["roles"], key=f"r-{source}")
    status = st.radio("Status", ["current", "superseded"], index=int(entry["status"] == "superseded"),
                      key=f"s-{source}")
    if st.button("Save", type="primary"):
        service.set_access(copilot, user, source, new_roles, status)
        st.success("Access updated")


def activity_page(copilot, user: str) -> None:
    st.header("Activity")
    st.caption("From this machine's logs. Demo use only: these are not adoption figures.")
    data_dir = copilot.directory.data_dir
    events = audit.read(data_dir)
    asks = [e for e in events if e["event"] == "ask"]
    refused = [e for e in asks if e["refused"]]
    columns = st.columns(3)
    columns[0].metric("Questions", len(asks))
    columns[1].metric("Refused", len(refused))
    columns[2].metric("Failed sign-ins", sum(e["event"] == "sign_in_failed" for e in events))
    if refused:
        st.markdown("**Why questions were refused**")
        st.dataframe([{"Reason": k, "Count": v} for k, v in Counter(e["reason"] for e in refused).most_common()],
                     hide_index=True)
    st.markdown("**Audit log, newest first**")
    if not audit.intact(data_dir):
        st.error("The audit log has been altered.")
    st.dataframe([{k: str(v) for k, v in e.items() if k not in ("hash", "previous")} for e in events[::-1][:200]],
                 hide_index=True, width="stretch")


def run(copilot, user: str) -> None:
    roles = copilot.directory.roles(user)

    def page(function, title, icon):
        return st.Page(lambda: function(copilot, user), title=title, icon=icon, url_path=title.lower())

    documents = page(documents_page, "Documents", ":material/folder:")
    pages = [page(ask_page, "Ask", ":material/search:"), page(history_page, "History", ":material/history:"),
             documents]
    if set(roles) - {"employee"}:
        pages.append(page(upload_page, "Upload", ":material/upload:"))
    if config.ADMIN_ROLE in roles:
        pages += [page(access_page, "Access", ":material/lock:"), page(activity_page, "Activity", ":material/monitoring:")]
    current = st.navigation(pages)

    st.sidebar.markdown(f"Signed in as **{plain(user)}** (demo)")
    st.sidebar.caption("Roles: " + ", ".join(roles))
    if st.sidebar.button("Sign out"):
        audit.record("sign_out", user, copilot.directory.data_dir)
        st.session_state.clear()
        st.rerun()
    if config.ADMIN_ROLE in roles and any(p.lower().startswith(("onedrive", "dropbox"))
                                          for p in copilot.directory.data_dir.resolve().parts):
        st.sidebar.warning("The data folder is inside a synced folder. Set EKC_DATA_DIR elsewhere.")

    if st.session_state.pop("go_to_documents", False):
        st.switch_page(documents)
    current.run()

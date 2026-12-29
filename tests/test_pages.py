"""The library and access pages, driven the way a user would. Skipped without Streamlit."""
import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

from conftest import FakeLLM  # noqa: E402
from src import ui  # noqa: E402
from src.generation import Copilot  # noqa: E402


def documents_script(copilot, user):
    from src import ui

    ui.documents_page(copilot, user)


def access_script(copilot, user):
    from src import ui

    ui.access_page(copilot, user)


@pytest.fixture
def copilot(index, directory):
    directory.set_document("expenses.md", ["employee"], owner="hr_owner")
    return Copilot(index, directory, FakeLLM(), check_grounding=False)


def page(script, copilot, user):
    return AppTest.from_function(script, args=(copilot, user), default_timeout=60).run()


def test_owner_deletes_a_document_only_after_confirming(copilot):
    app = page(documents_script, copilot, "hr_owner")
    app.selectbox[0].set_value("expenses.md").run()
    delete = next(b for b in app.button if b.label == "Delete")
    assert delete.disabled
    app.checkbox[0].check().run()
    next(b for b in app.button if b.label == "Delete").click().run()
    assert not app.exception and "expenses.md" not in copilot.directory.documents()


def test_a_reader_gets_no_delete_button(copilot):
    app = page(documents_script, copilot, "new_hire")
    app.selectbox[0].set_value("expenses.md").run()
    assert not app.exception and not [b for b in app.button if b.label == "Delete"]


def test_admin_changes_who_can_read(copilot):
    app = page(access_script, copilot, "admin")
    app.multiselect[0].set_value(["hr"])
    app.button[0].click().run()
    assert not app.exception and copilot.directory.document("expenses.md")["roles"] == ["hr"]
    assert not any(h.source == "expenses.md" for h in copilot.index.search("meal expenses", ["employee"]))

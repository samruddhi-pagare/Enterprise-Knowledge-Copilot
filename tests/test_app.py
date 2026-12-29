"""Smoke test of the real web pages with a fake model. Skipped where Streamlit is not installed."""
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

from src import config, service  # noqa: E402
from src.generation import Copilot  # noqa: E402
from conftest import FakeLLM  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "src" / "app.py")


@pytest.fixture
def app(index, directory, monkeypatch):
    copilot = Copilot(index, directory, FakeLLM(), threshold=0.1, check_grounding=False)
    directory.set_document("expenses.md", ["employee"], owner="hr_owner")
    monkeypatch.setattr(service, "build_copilot", lambda data_dir=None: copilot)
    monkeypatch.setattr(config, "DATA_DIR", directory.data_dir)
    import streamlit as st

    st.cache_resource.clear()
    return AppTest.from_file(APP, default_timeout=60)


def test_signed_out_visitor_sees_no_pages(app):
    app.run()
    assert not app.exception and not app.header


def test_signed_in_user_can_ask(app):
    app.session_state["user"] = "new_hire"
    app.run()
    app.text_input[0].set_value("meal expenses cap per day")
    next(b for b in app.button if b.label == "Ask").click().run()
    assert not app.exception
    shown = [t.value for t in app.text] + [w.value for w in app.warning]
    assert any("Meals are capped at 40" in value for value in shown), shown

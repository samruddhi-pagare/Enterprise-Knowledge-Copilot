import pytest

from src import config

QUESTION = "meal expenses"
ALLOWED = {
    "employee": {"expenses.md"},
    "hr": {"salaries.md"},
    "it_security": {"runbook.md"},
    "manager": set(),
    "finance": set(),
    "product": set(),
}


def sources(hits):
    return {h.source for h in hits}


@pytest.mark.parametrize("role", config.ROLES)
def test_a_role_only_receives_its_own_documents(index, role):
    assert sources(index.search(QUESTION, [role], k=10)) == ALLOWED[role]


def test_multiple_roles_get_the_union(index):
    assert sources(index.search(QUESTION, ["employee", "hr"], k=10)) == {"expenses.md", "salaries.md"}


def test_no_roles_or_unknown_roles_get_nothing(index, directory):
    assert index.search(QUESTION, []) == []
    assert index.search(QUESTION, ["root"]) == []
    assert directory.roles("stranger") == []


def test_restricted_text_never_reaches_the_prompt(index, directory):
    from conftest import FakeLLM
    from src.generation import Copilot

    llm = FakeLLM()
    Copilot(index, directory, llm, threshold=0.0).answer("new_hire", "salary band for directors")
    assert "Salary band" not in llm.prompts[0]
    assert "runbook" not in llm.prompts[0]


def test_access_change_applies_to_the_next_query(index):
    index.set_access("salaries.md", ["employee"], "current")
    assert "salaries.md" in sources(index.search(QUESTION, ["employee"], k=10))
    index.set_access("salaries.md", ["hr"], "current")
    assert "salaries.md" not in sources(index.search(QUESTION, ["employee"], k=10))


def test_superseded_documents_are_not_retrieved(index):
    index.set_access("expenses.md", ["employee"], "superseded")
    assert index.search(QUESTION, ["employee"]) == []


def test_upload_rules(directory):
    directory.set_document("policy.md", ["employee"], owner="hr_owner")
    with pytest.raises(PermissionError):
        directory.check_upload("new_hire", "new.md", ["employee"])
    with pytest.raises(PermissionError):
        directory.check_upload("hr_owner", "new.md", ["finance"])
    with pytest.raises(PermissionError):
        directory.check_upload("admin", "policy.md", ["employee"])
    directory.check_upload("hr_owner", "policy.md", ["hr"])


def test_only_admin_manages_access(directory):
    directory.require_admin("admin")
    with pytest.raises(PermissionError):
        directory.require_admin("hr_owner")

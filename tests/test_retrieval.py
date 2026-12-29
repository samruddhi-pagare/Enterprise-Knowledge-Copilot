"""Threshold, refusal and citation behaviour."""
from conftest import FakeLLM

from src import config
from src.generation import Copilot, resolve_citations


def ask(index, directory, llm, threshold=0.0, user="new_hire", check=False):
    return Copilot(index, directory, llm, threshold, check).answer(user, "meal expenses cap per day")


def test_below_threshold_refuses_without_calling_the_model(index, directory):
    llm = FakeLLM()
    answer = ask(index, directory, llm, threshold=0.99)
    assert (answer.text, answer.reason) == (config.REFUSAL, "no_passage")
    assert llm.prompts == []


def test_cited_answer_names_file_and_page(index, directory):
    answer = ask(index, directory, FakeLLM())
    assert not answer.refused
    assert answer.text == "Meals are capped at 40 [expenses.md, p.1]."
    assert [h.source for h in answer.cited] == ["expenses.md"]


def test_model_not_found_refuses(index, directory):
    answer = ask(index, directory, FakeLLM("NOT_FOUND"))
    assert (answer.text, answer.reason) == (config.REFUSAL, "model_not_found")


def test_uncited_or_invented_citation_refuses(index, directory):
    for reply in ("Meals are capped at 40.", "Meals are capped at 40 [7].", "[1]", "[1]."):
        answer = ask(index, directory, FakeLLM(reply))
        assert (answer.text, answer.reason) == (config.REFUSAL, "no_citation")


def test_partial_answer_keeps_the_cited_part(index, directory):
    answer = ask(index, directory, FakeLLM("Meals are capped at 40 [1]. NOT_FOUND"))
    assert not answer.refused
    assert answer.text.endswith("The rest is not covered by your documents.")


def test_unknown_citation_numbers_are_dropped():
    text, cited = resolve_citations("A fact [3, 9].", [])
    assert (text, cited) == ("A fact .", [])

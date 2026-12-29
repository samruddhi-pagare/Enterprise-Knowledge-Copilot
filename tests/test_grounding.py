from conftest import FakeLLM
from test_retrieval import ask

from src import config, grounding


class Judge(FakeLLM):
    """Answers the question with `reply`, and fact-checks with `verdict`."""

    def __init__(self, reply, verdict):
        super().__init__(reply)
        self.verdict, self.checked = verdict, []

    def complete(self, system, user):
        if system != grounding.JUDGE_PROMPT:
            return super().complete(system, user)
        self.checked.append(user)
        return type(super().complete(system, user))(self.verdict)


def test_unsupported_answer_is_withheld(index, directory):
    answer = ask(index, directory, Judge("Meals are capped at 40 [1].", "UNSUPPORTED"), check=True)
    assert (answer.text, answer.reason) == (config.REFUSAL, "unsupported")


def test_supported_answer_is_shown(index, directory):
    assert not ask(index, directory, Judge("Meals are capped at 40 [1].", "SUPPORTED"), check=True).refused


def test_every_sentence_is_checked(index, directory):
    llm = Judge("Meals are capped at 40 [1]. Alcohol is free [1].", "SUPPORTED")
    ask(index, directory, llm, check=True)
    assert len(llm.checked) == 2


def test_a_number_absent_from_the_passage_fails_without_asking_the_model(index, directory):
    llm = Judge("Meals are capped at 90 [1].", "SUPPORTED")
    assert ask(index, directory, llm, check=True).reason == "unsupported"
    assert llm.checked == []


def test_numbers_match_across_words_and_separators():
    assert grounding.numbers("five days, 3,000 USD") == {"5", "3000"}


def test_added_clauses_are_judged_separately_and_short_ones_stay_attached():
    assert grounding.clauses("Probation lasts 6 months and can be extended once.") == [
        "Probation lasts 6 months", "can be extended once."]
    assert grounding.clauses("Rooms are booked and released.") == ["Rooms are booked and released."]


def test_a_list_of_nouns_is_not_split():
    text = "It needs written approval from HR and the line manager."
    assert grounding.clauses(text) == [text]

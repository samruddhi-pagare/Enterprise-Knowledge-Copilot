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


def test_uncited_reply_is_cited_when_supported(index, directory):
    answer = ask(index, directory, Judge("Meal expenses are capped at 40.", "SUPPORTED"), check=True)
    assert answer.text == "Meal expenses are capped at 40. [expenses.md, p.1]"


def test_uncited_reply_is_refused_when_unsupported_or_off_topic(index, directory):
    for reply, verdict in [("Meal expenses are capped at 40.", "UNSUPPORTED"), ("BANANA", "SUPPORTED")]:
        assert ask(index, directory, Judge(reply, verdict), check=True).reason == "no_citation"


def test_absence_clauses_are_replaced_by_a_standard_note(index, directory):
    llm = Judge("Meals are capped at 40 [1], and laundry is not mentioned in the sources.", "SUPPORTED")
    answer = ask(index, directory, llm, check=True)
    assert "laundry" not in answer.text and "laundry" not in llm.checked[0]
    assert answer.text.endswith("The rest is not covered by your documents.")


def test_naming_a_source_counts_as_citing_it():
    assert grounding.source_phrases_to_citations("According to source 1, meals are capped.") == "Meals are capped. [1]"


class JudgeByWord(Judge):
    """Fact-check fails for any statement containing `bad`."""

    def __init__(self, reply, bad):
        super().__init__(reply, "SUPPORTED")
        self.bad = bad

    def complete(self, system, user):
        result = super().complete(system, user)
        if system == grounding.JUDGE_PROMPT and self.bad in user.split("Statement:")[1]:
            result.text = "UNSUPPORTED"
        return result


def test_only_the_unsupported_sentence_is_removed(index, directory):
    llm = JudgeByWord("Meals are capped at 40 [1]. Alcohol is free [1].", "Alcohol")
    answer = ask(index, directory, llm, check=True)
    assert answer.trimmed and "Alcohol" not in answer.text and "capped at 40" in answer.text
    assert answer.text.endswith("the sources do not state it.")


def test_an_unsupported_first_sentence_refuses_everything(index, directory):
    llm = JudgeByWord("Alcohol is free [1]. Meals are capped at 40 [1].", "Alcohol")
    assert ask(index, directory, llm, check=True).reason == "unsupported"


def test_an_added_and_clause_is_cut_but_a_but_clause_takes_the_sentence_with_it(index, directory):
    cut = JudgeByWord("Meals are capped at 40 and alcohol is free [1].", "alcohol")
    assert "alcohol" not in ask(index, directory, cut, check=True).text
    condition = JudgeByWord("Meals are capped at 40, but alcohol is free [1].", "alcohol")
    assert ask(index, directory, condition, check=True).reason == "unsupported"


def test_a_citation_after_the_full_stop_ends_its_sentence():
    assert grounding.sentences("Meals are capped. [1] Alcohol is free. [2]") == [
        "Meals are capped. [1]", "Alcohol is free. [2]"]


def test_the_note_survives_when_the_removed_sentence_held_the_only_citation(index, directory):
    llm = JudgeByWord("Meals are capped at 40. Alcohol is free [1].", "Alcohol")
    answer = ask(index, directory, llm, check=True)
    assert answer.trimmed and answer.cited and answer.text.endswith("the sources do not state it.")


def test_a_verdict_in_bold_is_read(index, directory):
    assert not ask(index, directory, Judge("Meals are capped at 40 [1].", "**Supported**"), check=True).refused

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evals"))
from run_independent import score  # noqa: E402


def row(expect, refused, correct="", faithful="", relevant=""):
    return {"id": "q", "expect": expect, "refused": refused, "correct": correct,
            "faithful": faithful, "relevant": relevant}


def test_an_unfaithful_answer_is_not_correct():
    summary = score([row("answer", "n", "y", "n", "y"), row("answer", "n", "y", "y", "y"),
                     row("refuse", "y"), row("answer", "y")])
    assert summary["answer_correctness"]["n"] == 1
    assert summary["faithfulness"] == {"value": 0.5, "n": 1, "of": 2}
    assert summary["refusal_precision"]["n"] == 1


def test_ungraded_answers_are_not_scored():
    with pytest.raises(ValueError):
        score([row("answer", "n")])

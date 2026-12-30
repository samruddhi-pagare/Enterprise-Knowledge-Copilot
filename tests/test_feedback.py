import json

from src import feedback


def test_each_rating_is_appended(tmp_path):
    feedback.record("new_hire", "q1", "a1", False, True, tmp_path)
    feedback.record("new_hire", "q2", "a2", True, False, tmp_path)
    rows = [json.loads(line) for line in (tmp_path / "feedback.jsonl").read_text().splitlines()]
    assert [(r["question"], r["helpful"], r["refused"]) for r in rows] == [("q1", True, False), ("q2", False, True)]

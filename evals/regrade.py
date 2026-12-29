"""Re-score saved runs, counting an answer as correct only if it also makes no unsupported claim.

The original grader checked that the required fact was present, so an answer with the fact plus an
invented claim passed. Verdicts in grades.jsonl were made by hand, by Claude, for each distinct
answer shown. Original result files are not changed.

Run: python evals/regrade.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def key(question_id: str, answer: str) -> tuple[str, str]:
    """Citations are ignored, so the same claim with a different reference is graded once."""
    text = re.sub(r"\s*\[[^\]]*, p\.\d+\]( and)?", "", answer)
    return question_id, " ".join(text.split())


def score(rows: list[dict], grades: dict) -> dict:
    result = {"answerable": 0, "original_correct": 0, "strict_correct": 0, "shown": 0,
              "shown_unsupported": 0, "ungraded": []}
    for row in rows:
        verdict = None
        if not row["refused"]:
            result["shown"] += 1
            verdict = grades.get(key(row["id"], row["answer"]))
            if verdict is None:
                result["ungraded"].append(key(row["id"], row["answer"]))
            result["shown_unsupported"] += verdict is False
        if row["expect"] == "answer":
            result["answerable"] += 1
            result["original_correct"] += row["correct"]
            result["strict_correct"] += bool(row["correct"] and verdict)
    return result


def load_grades() -> dict:
    lines = (HERE / "grades.jsonl").read_text(encoding="utf-8").splitlines()
    return {(g["id"], g["answer"]): g["supported"] for g in map(json.loads, lines)}


def main() -> None:
    grades, missing = load_grades(), set()
    for path in sorted((HERE / "results").glob("*.json")):
        rows = json.loads(path.read_text(encoding="utf-8")).get("rows")
        if not rows:
            continue
        print(path.name)
        for split in dict.fromkeys(r["split"] for r in rows):
            s = score([r for r in rows if r["split"] == split], grades)
            missing.update(s["ungraded"])
            print(f"  {split:8s} correct: original {s['original_correct']}/{s['answerable']}, "
                  f"strict {s['strict_correct']}/{s['answerable']}; "
                  f"unsupported shown {s['shown_unsupported']}/{s['shown']}")
    for question_id, answer in sorted(missing):
        print("UNGRADED", question_id, answer)


if __name__ == "__main__":
    main()

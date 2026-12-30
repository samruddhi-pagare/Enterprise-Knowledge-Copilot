"""Run and score the independent question set: python evals/run_independent.py run|score [grading.csv]

See evals/independent/README.md. Claude must not write the questions or the grades.
"""
import csv
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from src import evaluation, service  # noqa: E402

FOLDER = HERE / "independent"
GRADES = ("correct", "faithful", "relevant")


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def run() -> None:
    questions = read_csv(FOLDER / "questions.csv")
    if not questions:
        raise SystemExit("questions.csv is empty. Someone other than the author has to write it.")
    bad = [q["id"] for q in questions if q["expect"] not in ("answer", "refuse")]
    if bad:
        raise SystemExit(f"'expect' must be answer or refuse: {', '.join(bad)}")
    rows = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        copilot = service.build_copilot(Path(folder))
        service.ingest_folder(copilot)
        for q in questions:
            answer = copilot.answer(q["user"], q["question"])
            rows.append({**q, "refused": "y" if answer.refused else "n", "answer": answer.text,
                         "cited_passages": "\n\n".join(f"{h.source} p.{h.page}: {h.text}" for h in answer.cited),
                         "retrieved_files": ";".join(dict.fromkeys(h.source for h in answer.retrieved)),
                         **{name: "" for name in GRADES}})
    out = FOLDER / f"grading-{datetime.now():%Y-%m-%d-%H%M}.csv"
    with out.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Grade {out}, then: python evals/run_independent.py score {out.name}")


def score(rows: list[dict]) -> dict:
    refused = [r for r in rows if r["refused"] == "y"]
    shown = [r for r in rows if r["refused"] == "n"]
    answerable = [r for r in rows if r["expect"] == "answer"]
    should_refuse = [r for r in rows if r["expect"] == "refuse"]
    ungraded = [r["id"] for r in shown if not (r["faithful"] and r["relevant"])
                or (r["expect"] == "answer" and not r["correct"])]
    if ungraded:
        raise ValueError(f"Not graded yet: {', '.join(ungraded)}")
    yes = lambda r, name: r[name].strip().lower() == "y"
    return {
        "questions": len(rows),
        "answer_correctness": evaluation.ratio(sum(r["refused"] == "n" and yes(r, "correct")
                                                   and yes(r, "faithful") for r in answerable), len(answerable)),
        "faithfulness": evaluation.ratio(sum(yes(r, "faithful") for r in shown), len(shown)),
        "answer_relevance": evaluation.ratio(sum(yes(r, "relevant") for r in shown), len(shown)),
        "refusal_precision": evaluation.ratio(sum(r["expect"] == "refuse" for r in refused), len(refused)),
        "refusal_recall": evaluation.ratio(sum(r["refused"] == "y" for r in should_refuse), len(should_refuse)),
    }


if __name__ == "__main__":
    if sys.argv[1:] == ["run"]:
        run()
    elif sys.argv[1:2] == ["score"]:
        files = sorted(FOLDER.glob("grading-*.csv"))
        path = FOLDER / sys.argv[2] if len(sys.argv) > 2 else (files[-1] if files else None)
        if path is None:
            raise SystemExit("Nothing to score: run first")
        summary = score(read_csv(path))
        path.with_suffix(".score.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(json.dumps(summary, indent=2))
    else:
        raise SystemExit(__doc__)

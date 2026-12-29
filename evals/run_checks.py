"""Measure the groundedness check on labelled answers: python evals/run_checks.py dev|test"""
import json
import re
import statistics
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from src import evaluation, grounding, service  # noqa: E402


def read(name: str) -> list[dict]:
    return [json.loads(line) for line in (HERE / name).read_text(encoding="utf-8").splitlines()]


def main(split: str) -> None:
    questions = {q["id"]: q for q in read("questions.jsonl")}
    pairs = read(f"check_pairs_{split}.jsonl")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        copilot = service.build_copilot(Path(folder))
        service.ingest_folder(copilot)
        for pair in pairs:
            q = questions[pair["question_id"]]
            hits = copilot.index.search(q["question"], copilot.directory.roles(q["user"]))
            gold = [h for h in hits if h.source in q["gold"]]
            # The passage a correct answer would cite: the expected document's chunk with the fact.
            best = [h for h in gold if any(re.search(p, h.text) for p in q["required"])] or gold[:1]
            evidence = "\n".join(f"{h.section}. {h.text}" for h in best)
            start = time.perf_counter()
            pair["passed"] = all(grounding.supported(copilot.llm, part, evidence, q["question"])
                                 for s in grounding.sentences(pair["answer"]) for part in grounding.clauses(s))
            pair["seconds"] = time.perf_counter() - start

    bad = [p for p in pairs if not p["supported"]]
    good = [p for p in pairs if p["supported"]]
    by_kind = {k: evaluation.ratio(sum(not p["passed"] for p in bad if p["kind"] == k),
                                   sum(p["kind"] == k for p in bad)) for k in dict.fromkeys(p["kind"] for p in bad)}
    summary = {"split": split, "date": datetime.now().isoformat(timespec="seconds"),
               "unsupported_caught": evaluation.ratio(sum(not p["passed"] for p in bad), len(bad)),
               "supported_wrongly_blocked": evaluation.ratio(sum(not p["passed"] for p in good), len(good)),
               "caught_by_kind": by_kind, "latency": evaluation.latency([p["seconds"] for p in pairs]),
               "median_seconds": round(statistics.median(p["seconds"] for p in pairs), 2)}
    out = HERE / "results" / f"check-{split}-{datetime.now():%Y-%m-%d-%H%M}.json"
    out.write_text(json.dumps({"summary": summary, "pairs": pairs}, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])

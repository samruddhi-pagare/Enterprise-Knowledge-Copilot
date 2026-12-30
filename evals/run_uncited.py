"""If each labelled answer arrived without a citation, would it be shown? python evals/run_uncited.py dev|test

Measures what accepting uncited replies rescues and what it lets through.
"""
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from run_evals import HERE, evaluation, service
from src import grounding
from src.generation import Completion


class Reply:
    def __init__(self, live):
        self.live, self.text = live, ""

    def complete(self, system, user):
        return self.live.complete(system, user) if system == grounding.JUDGE_PROMPT else Completion(self.text)


def read(name: str) -> list[dict]:
    return [json.loads(line) for line in (HERE / name).read_text(encoding="utf-8").splitlines()]


def main(split: str) -> None:
    questions = {q["id"]: q for q in read("questions.jsonl")}
    pairs = read(f"check_pairs_{split}.jsonl")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        copilot = service.build_copilot(Path(folder))
        service.ingest_folder(copilot)
        copilot.llm = reply = Reply(copilot.llm)
        for pair in pairs:
            q = questions[pair["question_id"]]
            reply.text = pair["answer"]
            answer = copilot.answer(q["user"], q["question"])
            pair["shown"], pair["text"] = not answer.refused, answer.text
    bad = [p for p in pairs if not p["supported"]]
    good = [p for p in pairs if p["supported"]]
    summary = {"split": split, "supported_rescued": evaluation.ratio(sum(p["shown"] for p in good), len(good)),
               "unsupported_let_through": evaluation.ratio(sum(p["shown"] for p in bad), len(bad))}
    out = HERE / "results" / f"uncited-{split}-{datetime.now():%Y-%m-%d-%H%M}.json"
    out.write_text(json.dumps({"summary": summary, "pairs": pairs}, indent=1), encoding="utf-8")
    print(split, {k: f"{v['n']}/{v['of']}" for k, v in summary.items() if k != "split"})
    for p in bad:
        if p["shown"]:
            print("  LET THROUGH", p["question_id"], p["text"])


if __name__ == "__main__":
    main(sys.argv[1])

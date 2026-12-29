"""Re-apply the current answer rules to saved model replies: python evals/replay.py RUN.json LABEL

The model's replies are read from the run, so differences come from the code, not from the model
varying between runs. Only the fact-check calls the model. Latency here is the check alone.
"""
import json
import statistics
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import run_evals
from run_evals import HERE, config, evaluation, service
from src import grounding
from src.generation import Completion


class Recorded:
    def __init__(self, live):
        self.live, self.reply = live, None

    def complete(self, system, user):
        return self.live.complete(system, user) if system == grounding.JUDGE_PROMPT else self.reply


def main(run: str, label: str) -> None:
    source = json.loads(Path(run).read_text(encoding="utf-8"))
    manifest = json.loads((config.SAMPLE_DIR / "manifest.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        copilot = service.build_copilot(Path(folder))
        service.ingest_folder(copilot)
        copilot.llm = recorded = Recorded(copilot.llm)
        rows, mismatched = [], 0
        for old in source["rows"]:
            recorded.reply = Completion(old["raw_model_output"], old["prompt_tokens"], old["output_tokens"])
            question = {k: old[k] for k in ("id", "split", "category", "user", "question", "expect",
                                            "gold", "required", "forbidden")}
            rows.append(run_evals.run_question(copilot, question, manifest))
            mismatched += rows[-1]["retrieved_files"] != old["retrieved_files"]
        config_used = run_evals.run_config(copilot)
    seconds = [r["check_seconds"] for r in rows if r["check_seconds"]]
    result = {"config": config_used, "replay_of": Path(run).name, "retrieval_mismatches": mismatched,
              "check_latency": evaluation.latency(seconds), "rows": rows,
              "summary": {s: evaluation.summarise([r for r in rows if s in ("all", r["split"])])
                          for s in ["all", *dict.fromkeys(r["split"] for r in rows)]}}
    out = HERE / "results" / f"replay-{label}-{datetime.now():%Y-%m-%d-%H%M}.json"
    out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    before = {r["id"]: r for r in source["rows"]}
    for r in rows:
        if r["refused"] != before[r["id"]]["refused"]:
            print(r["id"], r["split"], "now refused" if r["refused"] else "now shown",
                  r["refusal_reason"], "|", (r["raw_model_output"] if r["refused"] else r["answer"])[:200])
    print(out.name, "mismatched retrieval:", mismatched, "check:", result["check_latency"])
    for split, s in result["summary"].items():
        print(split, {k: f"{s[k]['n']}/{s[k]['of']}" for k in ("answer_correctness", "refusal_precision", "refusal_recall")})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

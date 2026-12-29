"""Run the 16 frozen questions: python evals/run_holdout.py <label>

For before and after reporting only. Never use the output to change prompts or thresholds.
"""
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import run_evals
from run_evals import HERE, config, evaluation, service


def main(label: str) -> None:
    lines = (HERE / "holdout_questions.jsonl").read_text(encoding="utf-8").splitlines()
    manifest = json.loads((config.SAMPLE_DIR / "manifest.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        copilot = service.build_copilot(Path(folder))
        service.ingest_folder(copilot)
        copilot.answer("new_hire", "warm up: annual leave")
        rows = [run_evals.run_question(copilot, json.loads(line), manifest) for line in lines]
        result = {"config": run_evals.run_config(copilot), "summary": evaluation.summarise(rows), "rows": rows}
    out = HERE / "results" / f"holdout-{label}-{datetime.now():%Y-%m-%d-%H%M}.json"
    out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    for r in rows:
        print(r["id"], "pass" if r["passed"] else "FAIL", r["refusal_reason"], "|", r["answer"][:200])
    print({k: result["summary"][k] for k in ("answer_correctness", "refusal_precision", "refusal_recall",
                                              "latency_end_to_end")})


if __name__ == "__main__":
    main(sys.argv[1])

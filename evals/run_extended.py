"""Run the harder question types: python evals/run_extended.py"""
import json
import tempfile
from datetime import datetime
from pathlib import Path

import run_evals
from run_evals import HERE, config, evaluation, service

FOLDER = HERE / "extended"


def main() -> None:
    manifest = json.loads((config.SAMPLE_DIR / "manifest.json").read_text(encoding="utf-8"))
    manifest.update(json.loads((FOLDER / "manifest.json").read_text(encoding="utf-8")))
    questions = [json.loads(line) for line in (FOLDER / "questions.jsonl").read_text(encoding="utf-8").splitlines()]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        copilot = service.build_copilot(Path(folder))
        service.ingest_folder(copilot)
        service.ingest_folder(copilot, FOLDER)
        rows = [run_evals.run_question(copilot, q, manifest) for q in questions]
        result = {"config": run_evals.run_config(copilot), "summary": evaluation.summarise(rows), "rows": rows}
    out = HERE / "results" / f"extended-{datetime.now():%Y-%m-%d-%H%M}.json"
    out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    for r in rows:
        print(r["id"], "pass" if r["passed"] else "FAIL", r["refusal_reason"], "|", r["answer"][:200])
    for key in ("by_category", "precision_at_1", "precision_at_5", "mean_reciprocal_rank", "all_sources_at_5"):
        print(key, result["summary"][key])


if __name__ == "__main__":
    main()

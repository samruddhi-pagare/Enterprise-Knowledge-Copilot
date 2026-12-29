"""Compare answer models on dev data only: EKC_LLM_MODEL=name python evals/run_dev.py

Runs the 32 dev questions, the labelled dev pairs and the probes. Pass rule: docs/DECISIONS.md, ADR-14.
"""
import json
import re
import tempfile
from datetime import datetime
from pathlib import Path

import run_evals
from run_evals import HERE, config, evaluation, service
from src import grounding


def read(name: str) -> list[dict]:
    return [json.loads(line) for line in (HERE / name).read_text(encoding="utf-8").splitlines()]


def judge(copilot, question: str, answer: str, hits) -> bool:
    evidence = "\n".join(f"{h.section}. {h.text}" for h in hits)
    return all(grounding.supported(copilot.llm, part, evidence, question)
               for s in grounding.sentences(answer) for part in grounding.clauses(s))


def main() -> None:
    manifest = json.loads((config.SAMPLE_DIR / "manifest.json").read_text(encoding="utf-8"))
    questions = {q["id"]: q for q in read("questions.jsonl")}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        copilot = service.build_copilot(Path(folder))
        service.ingest_folder(copilot)
        copilot.answer("new_hire", "warm up: annual leave")
        rows = [run_evals.run_question(copilot, q, manifest) for q in questions.values() if q["split"] == "dev"]

        def search(user, text):
            return copilot.index.search(text, copilot.directory.roles(user))

        pairs = read("check_pairs_dev.jsonl")
        for pair in pairs:
            q = questions[pair["question_id"]]
            gold = [h for h in search(q["user"], q["question"]) if h.source in q["gold"]]
            best = [h for h in gold if any(re.search(p, h.text) for p in q["required"])] or gold[:1]
            pair["passed"] = judge(copilot, q["question"], pair["answer"], best)
        probes = []
        for probe in read("probe_pairs_dev.jsonl"):
            hits = [h for h in search(probe["user"], probe["question"]) if h.score >= config.THRESHOLD][:3]
            if hits:
                probes.append({**probe, "passed": judge(copilot, probe["question"], probe["answer"], hits)})
        used = run_evals.run_config(copilot)

    def counts(items):
        bad = [p for p in items if not p["supported"]]
        good = [p for p in items if p["supported"]]
        return {"caught": evaluation.ratio(sum(not p["passed"] for p in bad), len(bad)),
                "blocked": evaluation.ratio(sum(not p["passed"] for p in good), len(good))}

    result = {"config": used, "dev": evaluation.summarise(rows), "pairs_summary": counts(pairs),
              "probes_summary": counts(probes), "rows": rows, "pairs": pairs, "probes": probes}
    name = re.sub(r"[^a-z0-9.]+", "-", config.LLM_MODEL.lower())
    out = HERE / "results" / f"model-dev-{name}-{datetime.now():%Y-%m-%d-%H%M}.json"
    out.write_text(json.dumps(result, indent=1), encoding="utf-8")
    d = result["dev"]
    print(config.LLM_MODEL, out.name, "correct", d["answer_correctness"], "latency", d["latency_end_to_end"])
    print("pairs", result["pairs_summary"], "probes", result["probes_summary"])


if __name__ == "__main__":
    main()

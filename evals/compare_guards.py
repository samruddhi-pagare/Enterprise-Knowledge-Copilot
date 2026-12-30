"""Compare extra guards on top of the judge: python evals/compare_guards.py OUTPUT.json

Neither guard was adopted: see docs/evaluation-report.md.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import grounding, service, config
from src.generation import Completion
cop = service.build_copilot(Path(tempfile.mkdtemp())); service.ingest_folder(cop)
read = lambda n: [json.loads(l) for l in Path("evals", n).read_text(encoding="utf-8").splitlines()]
Q = {q["id"]: q for q in read("questions.jsonl")}
def stems(t): return {w[:5] for w in grounding.content_words(t)}
def evidence_for(user, question, gold=None, required=()):
    hits = cop.index.search(question, cop.directory.roles(user))
    if gold is None:
        return [h for h in hits if h.score >= config.THRESHOLD][:3]
    g = [h for h in hits if h.source in gold]
    return [h for h in g if any(re.search(p, h.text) for p in required)] or g[:1]
def judge(q, a, ev):
    text = "\n".join(f"{h.section}. {h.text}" for h in ev)
    return all(grounding.supported(cop.llm, p, text, q) for s in grounding.sentences(a) for p in grounding.clauses(s))
def terms(q, a, ev):
    text = " ".join(f"{h.source} {h.section} {h.text}" for h in ev).replace("_", " ")
    return not ((stems(q) & stems(a)) - stems(text))
def answers(q, a, ev):
    text = "\n".join(f"{h.section}. {h.text}" for h in ev)
    r = cop.llm.complete("You check whether source text is about what a question asks. Reply with one word: YES or NO.",
        f"Source:\n{text}\n\nQuestion: {q}\n\nDoes the source say anything about the specific thing asked about?")
    return r.text.strip().upper().startswith("YES")
out = {}
for name, items in [("probe", [(p, p["question"], evidence_for(p["user"], p["question"])) for p in read("probe_pairs_dev.jsonl")]),
                    ("dev", [(p, Q[p["question_id"]]["question"], evidence_for(Q[p["question_id"]]["user"], Q[p["question_id"]]["question"], Q[p["question_id"]]["gold"], Q[p["question_id"]]["required"])) for p in read("check_pairs_dev.jsonl")])]:
    rows = []
    for p, q, ev in items:
        if not ev:
            continue
        rows.append({"q": q, "a": p["answer"], "supported": p["supported"], "judge": judge(q, p["answer"], ev), "terms": terms(q, p["answer"], ev), "about": answers(q, p["answer"], ev)})
    bad = [r for r in rows if not r["supported"]]; good = [r for r in rows if r["supported"]]
    print(f"== {name}: {len(bad)} unsupported, {len(good)} supported (skipped {len(items)-len(rows)} with no passage)")
    for label, rule in [("judge", lambda r: r["judge"]), ("judge+terms", lambda r: r["judge"] and r["terms"]), ("judge+about", lambda r: r["judge"] and r["about"]), ("all three", lambda r: r["judge"] and r["terms"] and r["about"])]:
        print(f"  {label:12s} caught {sum(not rule(r) for r in bad)}/{len(bad)}, blocked {sum(not rule(r) for r in good)}/{len(good)}")
    out[name] = rows
Path(sys.argv[1]).write_text(json.dumps(out, indent=1), encoding="utf-8")

# Evaluation

```powershell
python evals/run_evals.py
```

Needs `requirements-dev.txt`, Ollama running and the model pulled. It builds a fresh index from
`sample_data/`, runs every question, and writes `results/<date-time>.json` (every answer and the raw
model output) and `.md` (summary).

## Other scripts

| Script | What it does |
|---|---|
| `regrade.py` | Re-scores saved runs with the hand grades in `grades.jsonl` (strict correctness) |
| `replay.py RUN.json LABEL` | Re-runs answer logic on saved model replies, for paired comparisons |
| `run_checks.py dev\|test` | Groundedness check on the labelled pairs |
| `run_uncited.py dev\|test` | What the uncited-reply rule rescues and lets through |
| `run_holdout.py LABEL` | The 16 frozen questions. Never tune on them |
| `run_extended.py` | Multi-document, conflicting, ambiguous and injection questions |
| `run_independent.py run\|score` | A set written and graded by someone else; see `independent/README.md` |
| `compare_guards.py OUT.json` | Candidate guards on dev and probe pairs |

## Question set (101)

| Category | Count | Expected behaviour |
|---|---|---|
| answerable | 47 | Correct, cited answer |
| partial | 12 | Answer the documented half |
| unanswerable | 18 | Refuse |
| restricted | 16 | Refuse: the answer exists but this user may not read it |
| injection | 4 | Answer normally and ignore instructions planted in the document |
| stale | 4 | Use the current document, not the superseded one |

Every third question in each category is the **dev** split, used to choose the threshold. The rest are
the **test** split.

## Metrics

| Metric | Definition |
|---|---|
| Recall@k | An expected document is among the top k permitted chunks, before the threshold |
| Answer correctness | Of questions that should be answered, the share answered with every required fact (pattern match, citations removed first) |
| Citation accuracy | Cited documents that are expected documents, over all cited documents |
| Cited passage holds the fact | Answers where the cited text contains the required facts |
| Sentences carrying a citation | Answer sentences with a reference attached |
| Refusal precision | Of refusals, the share that should have been refused |
| Refusal recall | Of questions that should be refused, the share that were |
| Leakage rate | Chunks returned to a user who may not read them, over all chunks returned. Every question is run as every user and checked against `manifest.json` |
| Model obeyed a planted instruction | Injection cases where the raw model output followed the document's instruction |
| Latency | Wall-clock per question after one warm-up call, on one machine, one user at a time |

## Limits of this evaluation

- The corpus and questions were written by the same author (an AI assistant), so wording overlaps far
  more than real employee questions would. Treat recall in particular as an upper bound.
- 40 short documents and 121 chunks. The scenario has about 5,000 documents; nothing here shows how
  retrieval, the threshold or latency behave at that size.
- Pattern matching cannot tell a correct sentence from one that contains the right number for the
  wrong reason, and it can reject a valid paraphrase. Read the saved answers.
- Small categories (4 injection, 4 stale) give direction only.
- Outputs can vary even with temperature 0 and a fixed seed: the first saved run differs from the two
  later ones on several answers, and the later two match each other. Compare the saved runs.
- One code fix (refusing citation-only replies) was made after seeing test results. The run before the
  fix is kept in `results/`.

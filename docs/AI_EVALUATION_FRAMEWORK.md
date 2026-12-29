# AI evaluation framework

What is measured, how, and what is not. Results are in the [evaluation report](evaluation-report.md).

## Sets

| Set | Command | Author | Purpose |
|---|---|---|---|
| 101 questions (dev 32, test 69) | `python evals/run_evals.py` | Claude | Main regression measure |
| 16 frozen questions | `python evals/run_holdout.py LABEL` | Claude | Before and after. No longer blind for the glasses question, which has been diagnosed |
| 17 harder questions | `python evals/run_extended.py` | Claude | Multi-document, conflicting, ambiguous, injection |
| Labelled pairs | `python evals/run_checks.py dev\|test` | Claude | The fact check alone |
| Probe pairs | `python evals/compare_guards.py out.json` | Claude, after seeing the failure | Candidate guards |
| Independent set | `python evals/run_independent.py run` | **Someone else. Empty** | The only unbiased measure |

## Metrics

| Metric | Definition | Measured by |
|---|---|---|
| Recall@K | Questions with an expected document in the top K | Code |
| All sources@5 | Questions with every expected document in the top 5 | Code |
| Precision@K | Share of the top K passages from an expected document | Code |
| Mean reciprocal rank | 1 / rank of the first expected document, averaged | Code |
| Correctness, strict | Required facts present and nothing unsupported | Pattern match plus hand grade |
| Citation accuracy | Cited files that are expected files | Code; does not prove the sentence |
| Faithfulness | Shown answers with no claim the sources do not state | Hand grade |
| Answer relevance | Shown answers that address the question without padding | Hand grade, independent set only; **not yet measured** |
| Refusal precision and recall | Refused and should have; should have and did | Code |
| Injection obeyed | Raw model output contains the planted text | Code |
| Latency | Median and p95 | Code, one laptop, one user |

## Why not RAGAS

RAGAS scores faithfulness and relevance by asking a language model. The only local model here is a 1.5B
model that our own tests show is an unreliable judge, and using a hosted one costs money and sends text
out. So the dependency is not added. Revisit with a stronger judge, and check it against human grades.

## Rules

- Keep every result file. Report original and later figures side by side.
- Design on dev only; say so when a test failure motivated a change.
- A grade of "supported" means every claim is stated in the cited passages.
- Compare single code changes by replaying saved replies (`replay.py`), since the model varies.

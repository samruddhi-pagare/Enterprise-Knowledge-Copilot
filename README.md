# Enterprise Knowledge Copilot

Ask questions about company documents and get answers that cite the file and page, limited to what you
are allowed to read. A portfolio MVP built on **synthetic documents**; not ready to deploy.

![The web app answering a question with a citation](assets/screenshot/ask.jpg)

## Problem

In the project scenario, a company has about 5,000 internal documents and employees waste time searching
them. The daily user is any employee, most acutely a new hire. The buyer is the head of IT or
Operations, and IT security can veto the purchase. See the [PRD](docs/PRD.md) and
[personas](docs/user-personas.md). No user research has been done.

## The key product decision: safety before coverage

One leaked salary file ends the rollout, and one confident wrong answer ends an employee's trust. So:

- **Permissions are applied inside the search query.** A restricted passage is never a candidate, so no
  prompt can talk the model into revealing it.
- **The copilot refuses rather than guesses.** No relevant passage, no answer. No citation, no answer.
- **The cost:** some answerable questions are refused. The numbers below show how many.

## How it works

```mermaid
flowchart LR
    D[PDF / DOCX / MD / TXT] --> C[Chunk by page and section] --> E[Local embeddings] --> V[(Chroma + role flags)]
    Q[Question + user] --> R[Search only permitted, current chunks]
    V --> R
    R --> T{Score above threshold?}
    T -- no --> X[Refuse]
    T -- yes --> L[Local LLM, sources only]
    L --> K{Cites a retrieved source?}
    K -- no --> X
    K -- yes --> A[Answer with file and page]
```

## Quick start

Needs Python (tested on 3.14) and [Ollama](https://ollama.com). No API keys, no paid services.

```powershell
pip install -r requirements.txt; ollama pull qwen2.5:1.5b
```

```powershell
streamlit run src/app.py
```

The first start downloads the embedding model and indexes the sample documents. Or use the CLI:

```powershell
python -m src.cli ingest
```

```powershell
python -m src.cli ask --user new_hire "What is the daily meal limit when travelling?"
```

Tests: `pip install -r requirements-dev.txt`, then `python -m pytest`.

## Results

Measured on the held-out test split (69 of [101 questions](evals/README.md)), 40 synthetic documents,
121 chunks, `bge-small-en-v1.5` and `qwen2.5:1.5b` on a CPU-only Ryzen 7 laptop.
[Full report](evals/results/2026-12-28-2301.md). Reproduce with `python evals/run_evals.py`.

| Metric | Result | Target set beforehand |
|---|---|---|
| Permission leakage (606 searches, every question as every user) | **0 of 6,060 chunks** | 0 |
| Retrieval recall@5 | 100% (46/46) | 90% |
| Answer correctness | 80.4% (37/46) | 75% |
| Citation accuracy (cited file is an expected one) | 100% (38/38) | 90% |
| Refusal recall | 95.7% (22/23) | 90% |
| Refusal precision | **73.3% (22/30), missed** | 80% |
| Latency, median / p95, all 101 questions | 3.4 s / 4.7 s | p95 under 30 s |
| Paid API cost per query | 0 USD | 0 |

Hardware and energy cost were not measured. Recall is flattered by a small corpus whose questions were
written by the same author as the documents.

## What failed

- **A confident wrong answer.** Asked who approves expenses above 500 USD, it named the line manager.
  The cited page says the department head is also needed. A citation shows where to check, not that the
  answer is right.
- **An unsupported answer.** A user without finance access asked about payment approvers. Nothing
  restricted leaked, but the model stitched an answer out of unrelated policies instead of refusing.
- **Prompt injection is not solved.** The model obeyed an instruction planted in a document. The
  citation requirement happened to block it; a cleverer instruction would pass.
- **Over-refusal.** 8 answerable test questions were refused. Three were correct answers the model
  did not cite; see the [evaluation report](docs/evaluation-report.md).

## Known limitations

- **No authentication.** The user is picked from a list. The web app listens on localhost only.
- DOCX has no fixed pages: only explicit page breaks are counted. Scanned PDFs are not read.
- Headings in PDF and text files are detected by a heuristic (numbered or all capitals).
- English only, one question at a time, no handling of two current documents that disagree.
- Nothing has been tested at 5,000 documents or with concurrent users.
- [KPIs](docs/KPIS.md) such as adoption and time saved are a measurement plan. None is measured.

## What I would build next

1. **Fix uncited answers** (the largest single cause of over-refusal): try a stricter output format, then a
   larger model. Judge it on new held-out questions, since the current ones have now been seen.
2. **A groundedness check** before showing an answer, to catch unsupported and injected text.
3. **Sign-in and access lists synced from the source system**, required before any pilot.
4. **A test set from real user questions**, plus a 5,000-document load test.

## More

[Problem statement](docs/problem-statement.md) · [PRD](docs/PRD.md) · [Personas](docs/user-personas.md) ·
[User stories](docs/user-stories.md) · [Architecture](docs/architecture.md) · [Decisions](docs/DECISIONS.md) ·
[Evaluation report](docs/evaluation-report.md) · [Evaluation method](evals/README.md) ·
[Risks](docs/risk-assessment.md) · [KPIs](docs/KPIS.md) · [Competitors](docs/competitor-analysis.md) ·
[Roadmap](docs/product-roadmap.md) · [Audit](docs/AUDIT.md) · [Plan](docs/PLAN.md) · [MIT license](LICENSE)

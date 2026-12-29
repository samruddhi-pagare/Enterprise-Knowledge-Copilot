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
    L --> K{Cites, or can be tied to, a passage?}
    K -- no --> X
    K -- yes --> G{Does the passage say it?}
    G -- no --> X
    G -- yes --> A[Answer with file, page and passage]
```

## Quick start

Needs Python (tested on 3.14) and [Ollama](https://ollama.com). No API keys, no paid services.

```powershell
pip install -r requirements.txt; ollama pull qwen2.5:1.5b
```

```powershell
python -m src.cli demo-passwords
```

```powershell
streamlit run src/app.py
```

The first command prints a random password for each demo user, once. Sign-in is **demo-only**.
The first web start downloads the embedding model and indexes the sample documents. Or use the CLI:

```powershell
python -m src.cli ingest
```

```powershell
python -m src.cli ask --user new_hire "What is the daily meal limit when travelling?"
```

The `ask` command prompts for that user's password. Keep `data/` out of synced folders such as OneDrive, or
set `EKC_DATA_DIR`.

Tests: `pip install -r requirements-dev.txt`, then `python -m pytest`.

## Results

101 questions on 40 synthetic documents, CPU only. Test split of 69, strict grading (an answer with an
invented claim does not count). Claude wrote the documents and questions and graded the answers, so none
of this is independent. [Full report](docs/evaluation-report.md).

| Metric | v1 | Now | Target |
|---|---|---|---|
| Permission leakage, all questions as all users | 0 of 6,060 | **0 of 6,060** | 0 |
| Unsupported answers shown, all 101 | 8 of 58 | **2 of 53** | none set |
| Correct | 33/46 | **32/46, missed** | 75% |
| Refusal recall | 22/23 | 22/23 | 90% |
| Refusal precision | 22/30 | **22/35, missed** | 80% |
| Latency, median / p95 | 3.4 / 4.7 s | 5.5 / 8.8 s | p95 under 30 s |

v1 was first reported as 80.4% correct. That grader ignored invented claims.

## What still fails

- **It can still invent.** On 16 frozen questions it made up a rule about claiming glasses, as it did
  before the check existed.
- **It over-refuses.** A two-part answer with one unsupported claim is withheld entirely.
- **Prompt injection is not solved.** The raw model obeyed a planted instruction in 1 of 3 cases.

## Known limitations

- Sign-in is demo-only: no SSO, MFA or audit log. Do not use real data.
- DOCX has no fixed pages. Scanned PDFs are not read. PDF and text headings are guessed.
- English only, single questions, no handling of current documents that disagree.
- Not tested at 5,000 documents or with concurrent users. No [KPI](docs/KPIS.md) has been measured.

## What I would build next

See the [project audit](docs/PROJECT_AUDIT.md): an independent test set, a larger model, then a pilot's
prerequisites.

## More

[Architecture options](docs/ARCHITECTURE_OPTIONS.md) · [Problem statement](docs/problem-statement.md) · [PRD](docs/PRD.md) · [Personas](docs/user-personas.md) ·
[User stories](docs/user-stories.md) · [Architecture](docs/architecture.md) · [Decisions](docs/DECISIONS.md) ·
[Evaluation report](docs/evaluation-report.md) · [Evaluation method](evals/README.md) ·
[Risks](docs/risk-assessment.md) · [KPIs](docs/KPIS.md) · [Competitors](docs/competitor-analysis.md) ·
[Roadmap](docs/product-roadmap.md) · [Project audit](docs/PROJECT_AUDIT.md) · [First audit](docs/AUDIT.md) · [Plan](docs/PLAN.md) · [MIT license](LICENSE)

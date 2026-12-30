# Enterprise Knowledge Copilot

Ask questions about company documents and get answers that cite the file and page, limited to what you
are allowed to read. A portfolio MVP built on **synthetic documents**; not ready to deploy.

## Read this first

- **The results are self-graded.** Claude wrote the documents and questions and also marked the answers.
  Nobody independent has checked them.
- **The system still invents a rule.** Asked whether new glasses can be claimed on expenses, it says yes.
  No document says that.
- **Sign-in is demo-only.** It is not real authentication. Do not use real data.
- **It was built with [Claude Code](https://claude.com/claude-code),** which wrote the code, documents,
  test questions and grading under my direction.

![The signed-in web app answering a question with a citation](assets/screenshot/ask.jpg)

*The signed-in demo app answering a sample question. Captured by Claude Code.*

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

## Running locally, without the internet

After setup the copilot itself made no outside connection in testing. **The Ollama desktop app does
connect to `ollama.com`**, so quit it and run `ollama serve` if nothing should leave the machine. Keep the
data folder out of OneDrive, and set `EKC_OFFLINE=1` to forbid downloads. Details, limits and a Wi-Fi-off
test: [docs/LOCAL_DEPLOYMENT.md](docs/LOCAL_DEPLOYMENT.md).

## Results

101 questions on 40 synthetic documents, CPU only. Test split of 69, strict grading (an answer with an
invented claim does not count). Claude wrote the documents and questions and graded the answers, so none
of this is independent. [Full report](docs/evaluation-report.md).

| Metric | v1 | Now | Target |
|---|---|---|---|
| Permission leakage, all questions as all users | 0 of 6,060 | **0 of 6,060** | 0 |
| Correct | 33/46 | **36/46** | 75% |
| Unsupported answers shown, all 101 | 8 of 58 | **3 of 61** | none set |
| Refusal recall | 22/23 | 22/23 | 90% |
| Refusal precision | 22/30 | **22/29, missed** | 80% |
| Latency, median / p95 | 3.4 / 4.7 s | 5.6 / 11.1 s | p95 under 30 s |

v1 was first reported as 80.4% correct. That grader ignored invented claims.

## What still fails

- **It can still invent.** It makes up that new glasses can be claimed on expenses.
- **Questions needing two documents:** 2 of 6 handled. **Conflicting documents:** it usually picks one
  value without saying there is another.
- **Vague questions** sometimes get a confident answer.
- **Prompt injection is not solved.**

## Features

Ask with cited passages, partial answers flagged as partial, refusal with the closest documents you can
read, personal history, document library, upload, delete, duplicate check, access management, ratings,
audit log and an activity page. Status of each: [implementation status](docs/IMPLEMENTATION_STATUS.md).

```powershell
python -m src.cli audit --user security_admin
```

## Known limitations

- Demo-grade security only: see [security and privacy](docs/SECURITY_AND_PRIVACY.md). Do not use real data.
- DOCX has no fixed pages. Scanned PDFs are not read. PDF and text headings are guessed.
- English only, single questions, no follow-ups.
- Not tested at 5,000 documents or with concurrent users. No [KPI](docs/KPIS.md) has been measured.

## What I would build next

An independent test set ([how to write one](evals/independent/README.md)), then conflict detection. Two larger
local models were tried and did not pass the adoption rule ([decision log](docs/DECISIONS.md), ADR-14). See the [roadmap](docs/product-roadmap.md).

## More

[Architecture options](docs/ARCHITECTURE_OPTIONS.md) · [Implementation status](docs/IMPLEMENTATION_STATUS.md) ·
[Security and privacy](docs/SECURITY_AND_PRIVACY.md) · [AI evaluation framework](docs/AI_EVALUATION_FRAMEWORK.md) · [Problem statement](docs/problem-statement.md) · [PRD](docs/PRD.md) · [Personas](docs/user-personas.md) ·
[User stories](docs/user-stories.md) · [Architecture](docs/architecture.md) · [Decisions](docs/DECISIONS.md) ·
[Evaluation report](docs/evaluation-report.md) · [Evaluation method](evals/README.md) ·
[Risks](docs/risk-assessment.md) · [KPIs](docs/KPIS.md) · [Competitors](docs/competitor-analysis.md) ·
[Roadmap](docs/product-roadmap.md) · [Project audit](docs/PROJECT_AUDIT.md) · [First audit](docs/AUDIT.md) · [Plan](docs/PLAN.md) · [MIT license](LICENSE)

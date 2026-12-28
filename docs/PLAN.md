# Delivery plan

Work happens on the `build/mvp` branch in small commits. Nothing is pushed without approval.

| Phase | Deliverables | Done when |
|---|---|---|
| 0. Audit | `AUDIT.md`, this plan | Every existing file has a verdict |
| 1. Product | `PRD.md`, `user-personas.md`, `user-stories.md`, `DECISIONS.md` | Scope, non-goals, permission and refusal stories are explicit |
| 2. MVP | Ingestion, chunking, Chroma index, permission-filtered retrieval, refusal, cited generation, CLI, web UI, tests | A test proves a user never receives a disallowed chunk |
| 3. Evaluation | Synthetic corpus, 60+ questions split into dev and test, one-command eval, saved results | Every reported number comes from a saved run |
| 4. Risk and KPIs | `risk-assessment.md`, `KPIS.md` | Each risk names a mitigation and the test that covers it, or says none does |
| 5. Repo quality | Case-study README, `.env.example`, `.gitignore`, CI | A new reader can run it from the README |

## Stack (free and local, no paid services)

| Layer | Choice |
|---|---|
| Embeddings | `sentence-transformers` with a small English model |
| Vector store | Chroma, persisted locally |
| LLM | Ollama `qwen2.5:1.5b`, behind a swappable interface |
| Interface | CLI, plus a small Streamlit app for upload and Q&A |

Reasons and rejected alternatives are in `DECISIONS.md`.

## Evaluation discipline

- The refusal threshold is chosen on the dev split only. Headline numbers come from the test split.
- Anything not measured is reported as not measured.

## Open decisions for the owner

- Whether to delete the empty placeholder files listed in `AUDIT.md`.

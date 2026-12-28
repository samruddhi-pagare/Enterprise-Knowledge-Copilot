# Repository audit

Date: 2026-12-28. Audited commit: `6617071` on `main`. Nothing was changed before this audit was written.

This is a record of that day. File names below are the ones that existed or were proposed then; the
personas, user stories and risk register now live in `user-personas.md`, `user-stories.md` and
`risk-assessment.md`.

## Summary

The repository is a **scaffold with no content**. It has two commits, a license, a two-line README, a
`.gitignore`, and 16 empty (0-byte) files. There is no code to run, so nothing works or fails yet.

## Repository map

| Item | Finding |
|---|---|
| History | `b30db9b` Initial commit; `6617071` create initial project structure |
| Branches | `main` and `origin/main` only |
| Remote | `origin` on GitHub |
| Dependencies | `requirements.txt` is empty |
| Config files | `.gitignore`, `.gitattributes` |
| Empty folders (untracked) | `assets/screenshot/`, `sample_data/` |

## File by file

| File | What it is | Works? | Verdict |
|---|---|---|---|
| `README.md` | Title and a one-sentence description | Accurate but not a case study | **Rewrite** |
| `LICENSE` | MIT | Yes | **Keep** |
| `.gitattributes` | LF normalisation | Yes | **Keep** |
| `.gitignore` | GitHub Python template, trimmed, plus `*.db`, `chroma_db/`, `faiss_index/`, `uploads/` | Yes. Misses a general local-data folder and Streamlit secrets | **Fix** |
| `requirements.txt` | Empty | No | **Rewrite** |
| `src/ingestion.py`, `retrieval.py`, `generation.py`, `app.py`, `evaluation.py` | Empty | No | **Rewrite** (keep names) |
| `tests/test_retrieval.py` | Empty | No | **Rewrite** |
| `docs/PRD.md` | Empty | No | **Rewrite** |
| `docs/user-personas.md`, `user-stories.md`, `risk-assessment.md` | Empty. The brief names these `PERSONAS.md`, `USER_STORIES.md`, `RISKS.md` | No | **Replace** with the brief's names; removal needs owner approval |
| `docs/architecture.md`, `competitor-analysis.md`, `evaluation-report.md`, `problem-statement.md`, `product-roadmap.md` | Empty, not requested by the brief | No | **Remove** (needs owner approval) or write later |

## Secrets, data and large files

- Secrets: none found. Searched the full history for key, token, password and private-key patterns.
- `.env` files: none.
- Large binaries: none. The object store is under 5 KiB.
- Personal data: no email addresses in tracked files. The `LICENSE` carries the owner's GitHub handle, which is expected.

## Gaps against the brief

Everything in the brief is missing: ingestion, chunking, embeddings, retrieval, refusal, generation,
citations, access control, interface, corpus, evaluation, product documents, risk register, KPIs,
tests, CI, and a case-study README.

## Low quality

Empty documents with impressive names (for example `evaluation-report.md`) are the main quality
problem. A reviewer who opens one will assume the rest is also unfinished.

## Environment constraints that shape the design

- Windows 11, Python 3.14, AMD Ryzen 7 PRO 5850U, about 15 GB RAM, no NVIDIA GPU.
- Ollama is installed with one model, `qwen2.5:1.5b`.
- No hosted LLM API key is configured.

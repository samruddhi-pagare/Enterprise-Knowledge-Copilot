# Project audit against the expanded enterprise brief

Date: 2026-12-29. Branch `build/mvp` (not pushed; `main` still holds the empty scaffold).
`AUDIT.md` is the earlier audit of that scaffold and is kept as history.

**Status words.** *Verified*: exercised in the running product or a saved evaluation run. *Tested*: covered
by automated tests only. *Partial*: some of it exists. *Missing*: not there.

> **Update, later on 2026-12-29:** several gaps below were then addressed under Option A. Current state:
> [implementation status](IMPLEMENTATION_STATUS.md). The audit itself is left as written.

## Executive summary

The repository is a working, evaluated RAG prototype with permission-filtered retrieval. It is **not**
an enterprise SaaS product. The brief asks for 13 screens, 37 documents, real authentication,
analytics and deployment; most of the screens and about half of the documents do not exist, and nothing
is deployed.

The three things that matter most, in order:

1. **Answers can still be wrong or unsupported.** The groundedness check reduces this but does not stop
   it (see [evaluation report](evaluation-report.md)).
2. **The security model is demo-grade.** Sign-in is local, there is no audit log, and whoever can read
   the machine's files can read every document.
3. **No user evidence.** The problem, personas and targets are assumptions.

A new front end would not fix any of these.

## Existing architecture

Streamlit app and CLI → `service.py` → ingestion (PDF, DOCX, MD, TXT) → Chroma with role flags →
local `bge-small-en-v1.5` embeddings and `qwen2.5:1.5b` through Ollama → citation and groundedness
checks. Users, access lists, password hashes and feedback are files under `data/`. No server API and
no database. Details: [architecture.md](architecture.md).

## Feature inventory

| Capability | Status | Note |
|---|---|---|
| Ingest PDF, DOCX, MD, TXT with page and section | Tested | No OCR; DOCX pages only from explicit breaks |
| Permission-filtered retrieval | Verified | Leakage sweep in every full run |
| Superseded documents excluded | Verified | Someone must mark them |
| Answers with file and page citations | Verified | |
| Refusal when unsupported | Partial | Works often, not always |
| Groundedness check | Verified | Misses some false claims, blocks some true ones |
| Demo sign-in (web) | Verified | Wrong and right password tried in the browser; lockout only in tests |
| Demo sign-in (CLI) | Tested | |
| Source passage preview, refusal message, rating | Verified | One question of each kind, in the browser |
| Upload a document | Tested | Web upload tab not exercised in the browser |
| Change who can read a document | Tested | Web admin tab not exercised in the browser |
| Change a user's roles | Partial | CLI only |
| Delete a document | Missing | A removed file stays in the index |
| Duplicate and version handling | Partial | Same name replaces; same content under a new name is indexed twice |
| Processing status, document metadata | Missing | |
| Conversation history, multi-turn | Missing | |
| Analytics, audit log | Missing | Ratings are stored but nothing reads them |
| Server API | Missing | |
| Deployment | Missing | Runs on one laptop, localhost only |

## Assessment by area

| Area | Works | Gap or weakness | Recommended | Priority |
|---|---|---|---|---|
| Product completeness | Ask, cite, refuse, restrict | Most enterprise workflows | Build by user need, not by screen list | High |
| Front end and UI/UX | Usable single-task page | See below | Depends on architecture choice | Medium |
| Back-end architecture | Small separated modules | No API; UI process holds the model; JSON files with no locking | API and a database if more than one user | High |
| RAG | Recall@5 100% on a small corpus | No reranking or hybrid search; 121 chunks only; conflicting documents ignored | Test at realistic size before adding methods | High |
| LLM integration | Local, free | 1.5B model omits citations, invents, varies between runs; no timeout handling in the UI | Compare a larger model on the same questions | **Critical** |
| Ingestion | Four formats | No delete, re-process, status or OCR | Delete and re-index first | High |
| Citation accuracy | Cited file is correct in runs so far | A correct file does not prove the sentence | Keep hand grading; add more graded data | High |
| Authentication | Password, hash, lockout | No SSO, MFA, expiry or sessions | Identity provider before any real data | **Critical** |
| Authorization | Enforced in the query, default deny | CLI `ingest` needs no sign-in; service functions trust the user id they are given | Authorise in an API layer | High |
| Data security | Nothing sent to a hosted model | No encryption, retention or audit; see below | See security gaps | **Critical** |
| Performance | Seconds per answer on a laptop | One user; no streaming; the check adds a second model call | Load test; stream the draft only if unchecked text may be shown (it should not) | Medium |
| Error handling | Upload and permission errors are shown | Ollama being down gives a raw error | Catch and explain | High |
| Testing | 42 automated tests, fake model | No UI, load or security tests; CI never run | Run CI; add browser tests | High |
| Code quality | Short modules, one config file | No lint or type check | Add ruff and a type checker | Low |
| Documentation | Core PM set | Many requested documents absent | See below | Medium |
| Repository | README, licence, small commits | Nothing pushed; no CONTRIBUTING or changelog | Push after your approval | High |
| Deployment readiness | None | Everything | See below | Medium |

## Security gaps

- `data/` is inside a OneDrive folder on this machine, so password hashes, ratings (with question and
  answer text), uploads and the index **are synced to cloud storage**. Git ignores them; OneDrive does
  not. Set `EKC_DATA_DIR` to a folder outside OneDrive.
- Anyone at the terminal can run `demo-passwords` or `set-password` for a user who has no password yet.
- Lockout lets anyone lock another user out for 5 minutes.
- Uploads are checked by file extension only. No content inspection, malware scan or app-level size
  limit (only Streamlit's default).
- Prompt injection is reduced, not solved.
- No audit log, so misuse cannot be investigated. No PII detection.
- Dependencies are pinned but not scanned for vulnerabilities.

## UI and UX gaps

Of the 13 requested screens:

| Exists in part | Missing |
|---|---|
| Login, question workspace, upload, source inspection, access admin | Dashboard, document library, document detail, search results, history, profile and settings, admin dashboard, user and role management, analytics |

The workspace has no history, follow-ups, suggested questions, copy button or streaming. Refresh signs
you out. No design system. Accessibility and small screens were not tested.

## Product management gaps

| Exists | Partly covered inside another document | Missing |
|---|---|---|
| Problem statement, personas, competitor analysis, PRD, user stories, roadmap (RICE), KPIs, risk register, decisions, architecture, evaluation report | Target customers, functional and non-functional requirements, acceptance criteria, MVP scope, prioritisation, RAG architecture, data flow, retrieval, hallucination and citation testing, latency and cost, success metrics | Product vision, strategy, journey map, value proposition, definition of done, API specification, database schema, security and privacy, analytics plan, feedback strategy, assumptions and constraints, release notes, implementation status |

The API specification and database schema should wait: neither exists to be described. No user
interviews, time-on-task baseline, North Star definition or MoSCoW pass.

## Evaluation gaps

- Documents, questions, grades and labelled pairs were written by an AI assistant. **No independent
  person has checked any of it.** This is the largest weakness.
- Faithfulness is hand graded only. Answer relevance, precision@K and mean reciprocal rank are not
  measured. RAGAS is not used.
- No multi-document, conflicting-document, ambiguous or follow-up questions.
- The model's output varies between runs; most comparisons use one run.
- The test questions have been read during fixing, so they are no longer unseen.

## Deployment requirements

For a public demo with synthetic data: a host with enough memory for PyTorch and the model (or a hosted
model API, which has a cost or rate limit and sends text to a third party), HTTPS, persistent storage,
per-visitor isolation or a read-only demo, and rate limiting. For real company data, additionally: SSO,
synced access lists, encrypted storage, audit log, retention rules, backups, monitoring and a security
review.

## Risks and dependencies

Ollama and two model downloads; Python 3.14 locally while CI uses 3.12; a single laptop for all latency
figures; no independent reviewer. Product risks: [risk-assessment.md](risk-assessment.md).

## Not verified

Quick start from a fresh clone; CI on GitHub; web upload and admin tabs; lockout in the browser; more
than one simultaneous user; anything at 5,000 documents.

## Recommended sequence

1. Independent check of a sample of questions and grades; a new unseen question set.
2. Compare a larger local model (quality and latency).
3. Fresh-clone check, push, CI green.
4. Data folder outside synced storage; delete and re-index; friendly model-down error.
5. Five user interviews and a time-on-task baseline.
6. Then the architecture step you choose.

# PRD: Enterprise Knowledge Copilot

Status: portfolio MVP, updated 2026-12-29. The company is a scenario from the project brief, not a real customer.
Targets below are goals set before evaluation, not results. Results are in `../evals/results/`.

## Problem

A company holds about 5,000 internal documents. Employees lose time searching them, cannot tell which
version is current, and ask policy owners questions the documents already answer.

This is an assumption of the scenario. No user research has been done. Before building past v1,
validate it with interviews and a time-on-task baseline (see `KPIS.md`).

## Customer

| Role | Who | What they care about |
|---|---|---|
| Economic buyer | Head of IT or Operations | Time saved, adoption, predictable cost |
| Gatekeeper (can veto) | IT/security lead | No permission leaks, data stays controlled, auditability |
| Daily user | Any employee, most acutely new hires | A correct answer with a link to proof |
| Content owner | HR, finance, security and product policy owners | Their current document is the one quoted |

The buyer is not the user, and the gatekeeper is neither. A copilot that is useful but leaks one
restricted document does not get deployed, so permission safety outranks answer coverage.

## Product principles, in priority order

1. Never show a user content they are not allowed to see.
2. Refuse rather than guess.
3. Every answer is checkable: it points to a file and page.
4. Then maximise the share of questions answered.

## Scope

Built (status of each in [implementation status](IMPLEMENTATION_STATUS.md)):

- Ingest PDF, DOCX, Markdown and text files, with page and section metadata.
- Ask single questions and get answers with citations and the cited passages.
- Refuse when permitted documents do not support an answer. If only part is unsupported, remove that part
  and say so.
- Role-based access enforced inside retrieval, including in history and the document library.
- Demo sign-in, document library, upload, delete, exact-duplicate check, access administration.
- Personal history, ratings, audit log, activity counts.
- Web app, CLI and a reproducible evaluation harness.

## Non-goals for now

- SSO, MFA, encryption and retention. **Not safe for real data.**
- A separate front end and API (Option B, deferred; see [options](ARCHITECTURE_OPTIONS.md)).
- Connectors to SharePoint, Drive, Confluence or Slack.
- OCR, tables as structured data, images.
- Follow-up questions and streaming. Streaming would show text before it has been checked.
- Non-English documents, and answering from general knowledge.

## Requirements found by evaluation, not yet met

| Requirement | Acceptance | Now |
|---|---|---|
| Say when current documents disagree | Both values shown with their sources | 1 of 3 |
| Answer questions needing two documents | At least 75% on an independent set | 2 of 6 |
| Ask for clarification of vague questions | No confident answer to a question with no subject | 3 of 5 |
| Never invent an entitlement | 0 on an independent set | Fails (glasses) |

## Success metrics for the MVP

Measured offline on the synthetic corpus. The first is a release gate; the others are targets.

| Metric | Target |
|---|---|
| Permission leakage rate | 0 (gate) |
| Retrieval recall@5 | at least 90% |
| Refusal recall (should refuse, did) | at least 90% |
| Refusal precision (refused, should have) | at least 80% |
| Answer correctness, answerable questions | at least 75% |
| Citation accuracy | at least 90% |
| p95 end-to-end latency on a CPU-only laptop | under 30 s |
| Paid API cost per query | 0 |

Online adoption and time-saved metrics are defined in `KPIS.md`. None has been measured.

## Release criteria beyond the MVP

Real identity from SSO, document ACLs synced from the source system, a tamper-proof audit store, a
security review, an independent evaluation, and a pilot with a time-on-task baseline.

Measured results against these targets are in the [evaluation report](evaluation-report.md). Targets above
are unchanged from before the first evaluation.

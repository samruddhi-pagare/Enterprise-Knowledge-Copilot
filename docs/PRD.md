# PRD: Enterprise Knowledge Copilot

Status: v1 (portfolio MVP). The company is a scenario from the project brief, not a real customer.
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

## Scope for v1

- Ingest PDF, DOCX, Markdown and text files, with page and section metadata.
- Ask natural-language questions and get answers with citations.
- Refuse when the permitted documents do not support an answer.
- Role-based access control enforced inside retrieval.
- Administer access: set who can read a document, and what roles a user has.
- Upload a document and choose who can read it.
- Exclude documents marked superseded.
- CLI and a small web UI.
- A reproducible evaluation harness.

## Non-goals

- Real authentication or SSO. v1 takes the user identity as given, so it is not safe to deploy.
- Connectors to SharePoint, Drive, Confluence or Slack.
- OCR of scanned documents, tables as structured data, images.
- Multi-turn conversation memory.
- Non-English documents.
- Answering from general knowledge.
- Production scale, high availability and audit logging.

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

Real identity from SSO, document ACLs synced from the source system, an audit log, a security review,
and a pilot with a time-on-task baseline.

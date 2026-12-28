# Risk register

Likelihood and impact are judgements for a real deployment of this design. Evidence comes from the runs
in `../evals/results/`, on a small synthetic corpus.

| # | Risk | Likelihood | Impact | Mitigation in v1 | Tested by | What the evidence says |
|---|---|---|---|---|---|---|
| R1 | **Hallucination or unsupported answer** | High | High | Sources-only prompt, threshold, `NOT_FOUND`, citation required, code-written references | Correctness, `restricted` and `unanswerable` categories | **Open.** Cited answers can still be wrong: "who approves above 500 USD" was answered with the wrong approver, and a restricted question got an invented chain of reasoning from unrelated policies |
| R2 | **Leakage across permissions** | Low for retrieval, unknown elsewhere | Critical | Role filter inside the query, default deny, post-query check, same refusal for restricted and missing | `test_permissions.py`, leakage sweep, `restricted` category | 0 disallowed chunks in the sweep. Does not cover authentication, the upload folder, logs or ACL sync |
| R3 | **Impersonation (no authentication)** | Certain if deployed as is | Critical | None. Web app listens on localhost only | Not tested | **Blocks any deployment.** Anyone can claim any user id |
| R4 | **Prompt injection through documents** | Medium | High | Sources marked untrusted in the prompt, citation required, plain-text rendering, upload limited to content owners | `injection` category (4 cases) | **Open.** The model followed a planted instruction in at least one case; the citation check happened to block it. An injection that adds a citation would pass |
| R5 | **Stale documents** | High | High | `superseded` status excluded inside the query | `stale` category | Superseded files are excluded. Depends on someone marking them; deleted files are not removed from the index |
| R6 | **Conflicting current documents** | Medium | High | None | Not tested | Open. The model may pick one silently |
| R7 | **PII exposure** | Medium | High | Access lists only; local models, so no text leaves the machine | Not tested | Open. No PII detection, redaction or retention control |
| R8 | **Over-refusal** | High | Medium: users stop using it | Threshold chosen on dev data | Refusal precision, correctness | **Open.** Roughly a quarter of refusals on the test split were wrong, mostly correct answers the model left uncited |
| R9 | **Cost blowout** | Low with local models, high if moved to a hosted API | Medium | Top 5 chunks, capped output, no model call below the threshold | Token counts only | No paid cost today. Hardware, energy and hosted-API cost not measured |
| R10 | **Latency at scale** | Medium | Medium | Small model, local index | Latency on 121 chunks, one user | Not measured at 5,000 documents or with concurrent users |
| R11 | **Poisoned or wrong uploads** | Medium | High | Only content owners upload, only to roles they hold, cannot replace another owner's file | `test_upload_rules` | No review step, and any content owner can publish to all employees |

## Before a pilot

1. Real sign-in and access lists synced from the source system (R2, R3).
2. A stronger model or a groundedness check, measured on a larger question set (R1, R4).
3. A named owner and review date per document (R5, R6).

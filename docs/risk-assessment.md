# Risk register

Likelihood and impact are judgements for a real deployment of this design. Evidence comes from the runs
in `../evals/results/`, on a small synthetic corpus.

| # | Risk | Likelihood | Impact | Mitigation in v1 | Tested by | What the evidence says |
|---|---|---|---|---|---|---|
| R1 | **Hallucination or unsupported answer** | High | High | Sources-only prompt, threshold, citation, groundedness check | Strict grading, labelled pairs | **Open, reduced.** Unsupported answers shown fell from 8/59 to 2/53; an invented rule still appeared on the frozen questions |
| R2 | **Leakage across permissions** | Low for retrieval, unknown elsewhere | Critical | Role filter inside the query, default deny, post-query check, same refusal for restricted and missing | `test_permissions.py`, leakage sweep, `restricted` category | 0 disallowed chunks in the sweep. Does not cover authentication, the upload folder, logs or ACL sync |
| R3 | **Impersonation (weak authentication)** | High if deployed | Critical | Demo-only password sign-in with lockout; localhost only | `test_auth.py`, `test_cli.py` | **Blocks any deployment.** No SSO, MFA or audit; file access on the machine bypasses it |
| R4 | **Prompt injection through documents** | Medium | High | Sources marked untrusted in the prompt, citation required, plain-text rendering, upload limited to content owners | `injection` category (4 cases) | **Open.** The model followed a planted instruction in at least one case; the citation check happened to block it. An injection that adds a citation would pass |
| R5 | **Stale documents** | High | High | `superseded` status excluded inside the query | `stale` category | Superseded files are excluded. Depends on someone marking them; deleted files are not removed from the index |
| R6 | **Conflicting current documents** | Medium | High | None | Not tested | Open. The model may pick one silently |
| R7 | **PII exposure** | Medium | High | Access lists only; local models, so no text leaves the machine | Not tested | Open. No PII detection, redaction or retention control |
| R8 | **Over-refusal** | High | Medium: users stop using it | Uncited replies rescued when supported | Refusal precision | **Worse with the check:** test precision 22/35 (target 80%) |
| R9 | **Cost blowout** | Low with local models, high if moved to a hosted API | Medium | Top 5 chunks, capped output, no model call below the threshold | Token counts only | No paid cost today. Hardware, energy and hosted-API cost not measured |
| R10 | **Latency at scale** | Medium | Medium | Small model, local index | Latency on 121 chunks, one user | Not measured at 5,000 documents or with concurrent users |
| R11 | **Poisoned or wrong uploads** | Medium | High | Only content owners upload, only to roles they hold, cannot replace another owner's file | `test_upload_rules` | No review step, and any content owner can publish to all employees |

## Before a pilot

1. Single sign-on and access lists synced from the source system (R2, R3).
2. A stronger model, and questions and grading by someone independent (R1, R4).
3. A named owner and review date per document (R5, R6).

# Architecture decision records

Alternatives marked "not tested" were rejected on reasoning, not on a measurement.

## ADR-1: Embedding model: `BAAI/bge-small-en-v1.5`, run locally

**Why:** free, small enough for a CPU, accepts 512 tokens so a chunk is not truncated, and no document
text leaves the machine.

**Rejected:** `all-MiniLM-L6-v2` (truncates at 256 word pieces; not tested). Larger BGE or E5 models
(slower on CPU; not tested). Hosted embedding APIs (cost, and every document would be sent out).

**Revisit if:** recall@5 misses its target, or non-English documents are added.

## ADR-2: Vector store: Chroma, persisted locally

**Why:** applies a metadata filter inside the query, which ADR-5 depends on. No server to run.

**Rejected:** FAISS (no built-in metadata filtering, so permissions would need a second system).
pgvector (better for production because ACLs can live beside the data, but needs a database server).
Managed vector databases (paid, data leaves the machine).

**Revisit if:** moving to production; pgvector would be the first candidate.

## ADR-3: LLM: `qwen2.5:1.5b` through Ollama

**Why:** free, private, runs on a CPU-only laptop. The client is one small class, so another model is a
configuration change.

**Rejected:** hosted LLM APIs (paid, and passages from restricted documents would leave the company).
Larger local models (more memory and latency; not tested).

**Consequence:** a 1.5-billion-parameter model is weak. The design compensates with code-level checks
(ADR-6, ADR-7), and the evaluation reports what still fails.

## ADR-4: Chunking: by page and section, 180 words with 40 words of overlap

**Why:** a chunk never crosses a page or a heading, so its citation is exact. The file name and section
title are embedded with the text so short chunks keep their context. Overlap keeps a rule and its
exception together when a section is split.

**Rejected:** fixed character windows (citations would span pages). Whole pages (diluted matches).
Model-based semantic chunking (extra cost and harder to explain; not tested).

**Revisit if:** retrieval misses cluster on split sections.

## ADR-5: Access control: role filter inside the vector query

**Why:** disallowed chunks are never candidates, so they cannot reach the prompt, the answer or a log of
retrieved passages. Each chunk carries one boolean per role. No roles means no access. A second check
after the query fails closed if the filter is ever wrong.

**Rejected:** filtering in the UI (the data has already been retrieved). Filtering after top-k (restricted
chunks take up result slots and one bug leaks them). Asking the model to respect permissions (not a
control). One index per role (duplicated data, painful when access changes).

**Limit:** this is authorisation only. v1 has no authentication.

## ADR-6: Refusal: three gates

1. No permitted chunk above the similarity threshold: refuse without calling the model.
2. The model replies `NOT_FOUND`: refuse.
3. The answer cites no retrieved passage: refuse.

**Why:** a threshold alone cannot separate "same topic" from "contains the answer".

**Rejected:** threshold only. A second model call to verify groundedness (roughly doubles latency on
this hardware; the first candidate if unsupported answers remain high).

## ADR-7: Citations: the model cites numbers, code writes the reference

**Why:** the model sees passages labelled `[1]`, `[2]` and cites those. Code turns them into
`[file, p.N]`. The model cannot invent a file name or page, and unknown numbers are dropped.

**Limit:** this proves the cited passage was retrieved, not that it supports the sentence. The
evaluation measures whether cited files are the expected ones.

## ADR-8: Interface: CLI and a small Streamlit app

**Why:** the CLI is scriptable for tests; Streamlit shows upload, roles and citations with little code.

**Rejected:** FastAPI with a custom frontend (more code, no new evidence about the product).

## What the evaluation has shown so far

- **ADR-3:** the small model often omits citations and can follow instructions planted in documents. A
  larger model is the first experiment to run. *Run on 2026-12-30: see ADR-14.*
- **ADR-6:** requiring a citation blocks some bad replies but also rejects correct uncited ones. The
  threshold rejected one correct passage on the test split (score 0.638 against 0.64).

## ADR-14: Only commercially usable model licences

**Decided by the product owner, 2026-12-29.** A model may be used only if its maker's licence allows
commercial use, checked at the official source before download. `qwen2.5:3b` is **rejected**: it is under
the Qwen Research License, which grants non-commercial use only
([licence](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct/blob/main/LICENSE)). It had been proposed
without checking this. Never downloaded.

| Model | Use | Licence | Checked at | Download |
|---|---|---|---|---|
| `qwen2.5:1.5b` | Current | Apache 2.0 | [LICENSE](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/main/LICENSE) | 986 MB |
| `bge-small-en-v1.5` | Current embeddings | MIT | [model card](https://huggingface.co/BAAI/bge-small-en-v1.5) | already present |
| `granite4.1:3b` | Approved, tested, not adopted | Apache 2.0 | [IBM repository](https://github.com/ibm-granite/granite-4.1-language-models), [Ollama](https://ollama.com/library/granite4.1:3b) | 2.1 GB |
| `phi4-mini` | Approved, tested, not adopted | MIT | [LICENSE](https://huggingface.co/microsoft/Phi-4-mini-instruct/blob/main/LICENSE), [tags](https://ollama.com/library/phi4-mini/tags) | 2.5 GB |

Licence names describe what the maker publishes; this is not legal advice.

**Comparison rule, fixed before any download:**

1. Dev only first: the 32 dev questions, the 105 dev labelled pairs and the 28 probes, each model both
   answering and fact-checking, with the same prompts.
2. A model qualifies if, on dev: no unsupported answer is shown; strict correct is at least 20 of 21;
   pairs are no worse than 60 of 63 caught and 1 of 42 blocked; probes catch at least 12 of 13 and block
   no more than 3 of 12; and median latency is at most twice the current model's.
3. Dev questions already score 21 of 21, so pairs, probes and latency will decide.
4. Then report the 16 frozen and 101 questions, before and after, with latency. They do not change the
   choice or the prompts.

**Details added before any download:**

- Run order: current model, then each candidate, one at a time on the same laptop with a warm-up call.
  Latency is the median end-to-end time over the 32 dev questions.
- Claude grades the dev answers by hand with the same definition as before.
- If both qualify, propose the one with more dev questions correct, then more probes right, then lower
  latency. If only one qualifies, propose it. **The default is not changed without the owner's approval.**
- The 16 and 101 are run once for the qualifier, or if none qualifies, for the candidate with the best
  dev figures, for information only.
- If neither qualifies, `qwen2.5:1.5b` stays and no further models are tried.
- The only code change for the comparison: the fact-check reply is read after stripping markdown marks,
  so a bold "SUPPORTED" is not misread.

**Result, 2026-12-30: neither model passed. `qwen2.5:1.5b` stays the default and no further models will be tried.**

Dev, the only data the rule uses:

| | `qwen2.5:1.5b` (current) | `granite4.1:3b` | `phi4-mini` |
|---|---|---|---|
| Unsupported answers shown | 0 of 21 | 1 of 19 | 0 of 21 |
| Strict correct | 21/21 | 18/21 | 21/21 |
| Labelled pairs: unsupported caught / true blocked | 61/63, 0/42 | 63/63, 1/42 | 61/63, 1/42 |
| Probes: caught / true blocked | 12/13, 3/12 | 11/13, 3/12 | **10/13**, 1/12 |
| Latency, median / p95 | 6.0 / 11.4 s | 6.8 / 10.0 s | 7.9 / 13.7 s |
| Passes the rule | reference | **No** | **No** |

- Granite showed one wrong figure ("30 days" for an investigation that must open within 5 working days) and missed 3 answerable questions.
- Phi met every condition except the probes: it caught 10 of 13, and the rule asked for 12.

For information only, as the rule allows, Phi was also run once on the other sets. Granite was not.

| Strict grading | 101: before (`qwen2.5:1.5b`) | 101: `phi4-mini` | 16: before | 16: `phi4-mini` |
|---|---|---|---|---|
| Correct, answerable | 36/46 | 44/46 | 7/9 | 6/9 |
| Refusal precision | 22/29 | 23/25 | 6/8 | 6/9 |
| Refusal recall | 22/23 | 23/23 | 6/7 | 6/7 |
| Unsupported answers shown | 3/61 | 0/65 | 1/8 | 1/7 |
| Questions passed | | | 13/16 | 12/16 |
| Latency, median | 5.6 s | 7.5 s | 4.3 s | 4.4 s |
| Latency, p95 | 11.1 s | 16.0 s | 23.1 s | 39.5 s |

Phi's 101 figures are clearly better than the current model's; its figures on the 16 frozen questions are
slightly worse, and it still invents the glasses rule. Its "correct" count also includes one answer
(stale-04) that repeats part of the prompt back to the user. These figures do not change the decision: the
rule was fixed beforehand, and choosing on test questions would make them useless as a test. Latency on the
16 rests on a handful of answers; p95 there is in effect the single slowest.

One grade was corrected after first marking: Phi's USB-storage answer was marked unsupported, but both of
its sentences are in the policy.

## ADR-13: Improve the Streamlit app before any rebuild (Option A)

**Decided by the product owner, 2026-12-29.** The measured weaknesses are in answers, not screens.
Business rules stay in `service.py` so a later API (Option B) can reuse them and their tests.

## ADR-12: Personal history and an audit log as local files

**Why:** users need to find past answers, and an admin needs to see who did what. History is re-checked
against current permissions on every display, so revoked access also hides old answers. The audit log
keeps no question text and chains hashes so edits show. **Limits:** demo-grade; see
[security](SECURITY_AND_PRIVACY.md).

## ADR-11: Remove only the unsupported part of an answer

**Why:** refusing a whole two-part answer for one bad claim hid true information and was the biggest
cause of wrong refusals. **Guards:** the first sentence must hold or everything is refused; only clauses
added with "and" or ";" are cut; the user is told. **Risk:** a partial answer may be read as complete.
**Rejected:** extra guards against stretched rules (see the evaluation report).

## ADR-10: A second model call checks each answer

**Why:** a citation shows where to look, not that the passage says it. Numbers must appear in the cited
passage, and the local model must judge every clause as supported, or the answer is withheld. Uncited
replies are accepted only if each sentence passes against the closest passage.

**Rejected, on dev pairs:** number matching alone (caught 22 of 63); word overlap (caught 7 to 55 and
blocked 2 to 21 true answers depending on the cut-off); a second judge prompt (more complexity for little
gain). A dedicated entailment model was not downloaded or tried.

**Cost:** about 2 s more per answer, more refusals, and it still misses some claims
(see the [evaluation report](evaluation-report.md)). Set `EKC_CHECK_GROUNDING=0` to turn it off.

## ADR-9: Demo-only local sign-in

**Why:** before this, anyone could pick any user from a list, so the permission model could be skipped
with one click. Passwords are set on the machine, stored as salted scrypt hashes in the gitignored
`data/` folder, and an account locks for 5 minutes after 5 failures.

**Rejected:** SSO or an identity provider (the right answer for real use; needs a tenant and setup).
Passwords in a config file (would end up committed). A sign-in library (more dependency for a demo).

**Limits:** no MFA, expiry, password recovery or audit trail. Anyone with access to the machine's files
can read the documents or reset passwords. A refresh of the web page signs you out.

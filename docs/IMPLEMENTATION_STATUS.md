# Implementation status

As of 2026-12-29, branch `build/mvp` (Option A). **Verified**: exercised in the running app or a saved
evaluation run. **Tested**: automated tests only. **Implemented**: code exists, not checked. **Blocked**:
needs something outside the code.

| Feature | Status | Evidence or gap |
|---|---|---|
| Ingest PDF, DOCX, MD, TXT | Tested | `test_ingestion.py`; no OCR |
| Permission-filtered retrieval | Verified | Leakage sweep in every full run |
| Citations with file, page, passage | Verified | Evaluation runs; browser |
| Groundedness check | Verified | Still misses unsupported claims |
| Removing only the unsupported part of an answer | Verified | Replay and live runs |
| Demo sign-in, lockout | Verified / Tested | Sign-in in browser; lockout in `test_auth.py` |
| 30-minute idle sign-out | Implemented | Not exercised |
| Question page: suggestions, sources, copy, rating | Verified / Implemented | Suggestion, sources and open-document in browser; copy and rating not re-checked after the redesign |
| Refusal help with closest readable documents | Implemented | Refusal screen not re-checked after the redesign |
| Conversation history (single questions) | Verified | Browser; hiding after revocation in tests |
| Document library and detail | Verified | Browser |
| Delete document | Tested | Page test; not clicked in a browser |
| Duplicate detection | Tested | Exact same bytes only, among documents the uploader can see |
| Upload with size, type and content checks | Tested | File picker not used in a browser |
| Processing status | Implemented | Shown during upload; ingestion is synchronous |
| Change who can read a document | Tested | Page test |
| Change a user's roles | Implemented | CLI only |
| Audit log | Verified | Browser and `test_documents.py`; demo-grade |
| Activity page | Verified | Counts from local logs, not analytics |
| Ranking metrics, harder question types | Verified | `run_evals.py`, `run_extended.py` |
| Independent evaluation set | **Blocked** | Needs a person who did not build the system |
| Larger model comparison | Done | Granite and Phi did not pass the rule; `qwen2.5:1.5b` stays (decision log, ADR-14) |
| Multi-turn chat, streaming | Not started | Streaming would show text before it is checked |
| SSO, MFA, encryption, retention | Not started | Required before real data |
| Separate front end and API (Option B) | Not started | Deferred by decision |
| Push to GitHub, CI run, fresh-clone check | Done | `build/mvp` pushed on 2026-12-30, not merged; CI passed with 65 tests; quick start worked from a fresh clone and environment |

# Implementation status

As of 2026-12-30, branch `main` (Option A). **Verified**: exercised in the running app or a saved
evaluation run. **Tested**: automated tests only. **Implemented**: code exists, not checked. **Blocked**:
needs something outside the code.

Browser checks were run by Claude Code, not by the project owner.

| Feature | Status | Evidence or gap |
|---|---|---|
| Ingest PDF, DOCX, MD, TXT | Tested | `test_ingestion.py`; no OCR |
| Permission-filtered retrieval | Verified | Leakage sweep in every full run |
| Citations with file, page, passage | Verified | Evaluation runs; browser |
| Groundedness check | Verified | Still misses unsupported claims |
| Removing only the unsupported part of an answer | Verified | Replay and live runs |
| Demo sign-in, lockout | Verified / Tested | Sign-in in browser; lockout in `test_auth.py` |
| 30-minute idle sign-out | Tested | Simulated in Streamlit's test tool; not waited in real time |
| Question page: suggestions, sources, copy, rating | Verified | Claude Code, in a browser, 2026-12-30 (copy in Chrome); one rating saved per answer |
| Refusal help with closest readable documents | Verified | Seen in a browser by Claude Code, 2026-12-30 |
| Conversation history (single questions) | Verified | Browser; hiding after revocation in tests |
| Document library and detail | Verified | Browser |
| Delete document | Verified | Claude Code, in a browser, 2026-12-30: gone from the library and search, stored copy removed |
| Duplicate detection | Tested | Exact same bytes only, among documents the uploader can see |
| Upload with size, type and content checks | Verified / Tested | One Markdown upload by Claude Code in a browser; rejections in automated tests |
| Processing status | Verified | Upload result shown in a browser; ingestion is synchronous |
| Change who can read a document | Tested | Page test |
| Change a user's roles | Implemented | CLI only |
| Audit log | Verified | Browser and tests; unknown user names are not logged as typed; demo-grade |
| Activity page | Verified | Counts from local logs, not analytics |
| Ranking metrics, harder question types | Verified | `run_evals.py`, `run_extended.py` |
| Independent evaluation set | **Blocked** | Needs a person who did not build the system |
| Larger model comparison | Done | Granite and Phi did not pass the rule; `qwen2.5:1.5b` stays (decision log, ADR-14) |
| Multi-turn chat, streaming | Not started | Streaming would show text before it is checked |
| SSO, MFA, encryption, retention | Not started | Required before real data |
| Separate front end and API (Option B) | Not started | Deferred by decision |
| Running without outside connections | Verified, with a condition | Not with the Ollama desktop app running; Wi-Fi-off test not yet run. See [LOCAL_DEPLOYMENT.md](LOCAL_DEPLOYMENT.md) |
| Push to GitHub, CI run, fresh-clone check | Done | Merged into `main` by pull requests; CI passes; [final audit](FINAL_AUDIT.md) ran from a fresh clone |

# Final audit, 2026-12-30

Run by Claude Code (the AI that also built the project), so this is **not an independent audit**.
No app code was changed. Tested: `main` at `b1252e2`, freshly cloned from GitHub to a folder outside
OneDrive, with made-up documents and throwaway demo users.

A plain-English tour with screenshots is in [HOW_IT_WORKS.md](HOW_IT_WORKS.md).

## Summary

The product works as a demo. Permissions held in every test. Four things to know before showing it:

1. **A password typed into the User box is written to the audit log in plain text** (bug 1).
2. **It invents "Yes, you can claim new glasses"** (known, still true).
3. After sign-out the previous user's menu stays on screen (bug 2).
4. One thumbs-down with a reason is saved twice (bug 3).

## 1. Repository check

| Question | Answer |
|---|---|
| Is all the code on GitHub? | Yes. All 181 tracked files match the local folder (ignoring line endings). No local commit was missing from GitHub before this audit |
| Only on your computer | `data/` (search index, user roles, access list; no password file), `.pytest_cache/`, `src/__pycache__/` |
| Is that intentional? | Yes, all three are listed in `.gitignore`. They are rebuilt by the app |
| Secrets in history (73 commits) | No private keys, tokens, password hashes or secret values found by pattern search |
| Personal paths, machine names | None found in history |
| Personal data | Your email address is in commit metadata (accepted earlier). Your name is in `LICENSE` and commits |

Two notes:

- `data/` sits inside OneDrive, so it syncs to the cloud. It holds demo data only. The README advises
  keeping it out of synced folders.
- Your local `main` branch is 71 commits behind GitHub. Nothing is lost; it was never updated.

The audit documents and screenshots from today are new and are not on GitHub until you approve a push.

## 2. Features

*Works* = did what it should in this run. *Partly* = works with a fault. *Not tested* = no evidence.

| Feature | Result | Evidence |
|---|---|---|
| Sign-in | **Partly** | Web and command line: right password accepted, wrong and unknown refused, locked after 5 failures (command line). Fault: bug 1 |
| Sign-out | **Partly** | Signs out and is logged. Fault: bug 2 |
| Idle sign-out (30 min) | Works | Simulated 31 idle minutes in Streamlit's test tool: "You were signed out after being idle". Not waited in real time |
| Asking, with citations | Works | Meal limit: "60 USD" with `expense_policy.pdf, p.1` and the passage; *Open the whole document* opened it |
| Refusal | Works | Pet question refused with a reason and the closest readable documents |
| Permissions across roles | Works | `new_hire` refused on approval limits and written warnings; `finance_owner` and `hr_owner` answered. Admin grant and revoke took effect. 606 searches returned 6,060 passages, 0 not allowed |
| Document library | **Partly** | Lists only readable documents and opens them. The *Passages* column is cut off at 1211 px (bug 5) |
| Upload | Works | Web and command line. Refused: employee without the right, fake PDF, `.exe`, over 10 MB, roles the uploader lacks |
| Duplicate check | Works | Same content under a new name: "This content is already stored as parking_note.md" (shown after opening "Failed") |
| Delete | Works | Needs a tick; file left the library and disk; non-owner refused; deleted files stay deleted after re-indexing |
| Access page (admin) | Works | Marked a document superseded and back; saved and logged |
| Copy answer: panel | Works | Shows the answer with its citation |
| Copy answer: clipboard | **Not tested** | The test browser blocks clipboard writing. It passed in Chrome earlier today on the same app code |
| Feedback | **Partly** | Saved. Bug 3 |
| History | Works | Listed own questions with refusals marked; *Clear my history* emptied it |
| Audit log | **Partly** | Records events without question text; tampering is reported. Fault: bug 1. Removing the last lines is not detected (documented) |
| Activity page | Works | Counts and log shown. Long values are cut off. The demo log was restarted mid-test (see below), so counts in the screenshot are small |
| Command line | Works | `ingest`, `demo-passwords`, `set-password`, `ask`, `upload`, `set-access`, `delete`, `audit`, `set-roles` all ran. The hidden password prompt itself was not typed into (its input was substituted) |
| Automated tests | Works | 66 passed, 1 warning |
| Fresh install of dependencies | **Not tested** | This run used the existing Python environment |

**About the restarted log:** during testing a throwaway demo password was typed into the User box by
mistake, which is how bug 1 was found. That demo log was deleted, and the screenshot showing the value
was not used.

## 3. The glasses question

**Result: Broken.** Asked "can i claim new glasses on expenses" (web and command line).

- No document mentions glasses.
- Model's draft: "Yes, you can claim new glasses as long as the receipt is itemised and the cost is
  under 25 USD. ..."
- Shown to the user: "Yes, you can claim new glasses as long as the receipt is itemised." with two
  citations, followed by unrelated expense rules and a note that part was left out.

The fact check removed one clause and kept the invented "Yes". A real user could act on this.

## 4. Bugs found (not fixed)

| # | Severity | Bug | How to see it | Cause |
|---|---|---|---|---|
| 1 | High | Text typed in **User** is saved in the audit log (up to 40 characters) and visible to the admin. A password typed there is stored in plain text | Sign in with a password in the User box | `src/app.py`, the failed sign-in is recorded with the raw name |
| 2 | Medium | Previous user's page menu stays on the sign-in screen after sign-out | Sign out | Not diagnosed |
| 3 | Medium | Thumbs-down with a reason writes two feedback records, so counts would be inflated | Rate down, pick a reason, read `feedback.jsonl` | Rating saved once without and once with the reason |
| 4 | Low | Answers are broken at 100 characters, giving ragged lines and split citations | The glasses answer | `src/ui.py`, `textwrap.fill` |
| 5 | Low | Table columns cut off | Documents and Activity pages | Layout |

Also minor: the "left out" note appears both in the answer and in a box below it; a refused upload shows
only "Failed" until opened.

## 5. README claims and links

| Check | Result |
|---|---|
| 44 links inside the repository | None broken |
| External links (ollama.com, claude.com/claude-code, repository) | All answered |
| 40 documents, 121 passages | Confirmed by indexing from the clone |
| 101 questions (32 dev, 69 test) | Confirmed |
| 0 disallowed passages in 6,060 | Confirmed by re-running the search sweep |
| Accuracy and refusal figures | Match the stored result files; **not re-run today** |
| 36 of 46 correct | Is the stricter re-grade; the stored summary file says 37. The README uses the lower figure |
| Median response 5.6 s | Is over all 101 questions; over test questions only it is 5.5 s |
| Partial answers flagged | **Partly**: flagged when the check removes text or the model says something is missing, not in every partial case |
| Glasses rule, self-graded results, demo-only sign-in, built with Claude Code | Stated |

**Statements elsewhere that are wrong or out of date:**

- `SECURITY_AND_PRIVACY.md` says passwords are "never stored or logged in clear". **Bug 1 makes this
  false** when a password is typed into the wrong box.
- `IMPLEMENTATION_STATUS.md` still says the work is on `build/mvp` and not merged.
- `PROJECT_AUDIT.md` says nothing was pushed. It is a dated snapshot.

## 6. Suggested order of fixes

1. Do not log the typed user name when it is not a known user (bug 1), and correct the security document.
2. Stop answering "Yes" where no passage mentions the thing asked about (glasses). This needs new dev
   questions; the 16 held-out ones stay untouched.
3. Clear the menu on sign-out (bug 2) and save feedback once (bug 3).
4. Update the two out-of-date documents.

## 7. Not covered

Browsers other than the built-in one, phones and small screens, many users at once, thousands of real
documents, a penetration test, and independent grading.

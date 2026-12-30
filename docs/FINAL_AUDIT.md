# Final audit, 2026-12-30

Run by Claude Code (the AI that also built the project), so this is **not an independent audit**.
The audit itself changed no app code. Tested: `main` at `b1252e2`, freshly cloned from GitHub to a folder outside
OneDrive, with made-up documents and throwaway demo users.

A plain-English tour with screenshots is in [HOW_IT_WORKS.md](HOW_IT_WORKS.md).

**Update, later the same day:** bugs 1, 2 and 3 were then fixed (section 4). The tables below show the
result after the fixes; section 4 keeps what was found.

## Summary

The product works as a demo. Permissions held in every test.

| Found by the audit | Now |
|---|---|
| A password typed into the User box was written to the audit log in plain text | **Fixed** |
| The previous user's menu stayed on screen after sign-out | **Fixed** |
| One thumbs-down with a reason was saved twice | **Fixed** |
| It invents "Yes, you can claim new glasses" | **Still true.** Not attempted |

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

**Logged passwords on this computer:** `data/` contains no audit log, so no password was logged there.
Nothing was deleted from it.

## 2. Features

*Works* = did what it should in this run. *Partly* = works with a fault. *Not tested* = no evidence.

| Feature | Result | Evidence |
|---|---|---|
| Sign-in | Works (fixed) | Web and command line: right password accepted, wrong and unknown refused, locked after 5 failures (command line). Bug 1 fixed |
| Sign-out | Works (fixed) | Signs out, is logged, and the menu is cleared (checked in the browser from the History page). An empty side panel can remain |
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
| Feedback | Works (fixed) | Thumbs-down then a reason left one saved rating |
| History | Works | Listed own questions with refusals marked; *Clear my history* emptied it |
| Audit log | Works (fixed) | Records events without question text; tampering is reported; unknown names are not logged as typed. Removing the last lines is not detected (documented) |
| Activity page | Works | Counts, refusal reasons and log shown; a failed sign-in appears as "(unknown user)". Long values are cut off |
| Command line | Works | `ingest`, `demo-passwords`, `set-password`, `ask`, `upload`, `set-access`, `delete`, `audit`, `set-roles` all ran. The hidden password prompt itself was not typed into (its input was substituted) |
| Automated tests | Works | 70 passed (66 before the fixes; the 4 new tests fail without them), 1 warning |
| Fresh install of dependencies | **Not tested** | This run used the existing Python environment |

**How bug 1 was found:** during testing a throwaway demo password was typed into the User box by
mistake. That demo log was deleted, and the screenshot showing the value was not used.

## 3. The glasses question

**Result: Broken.** Asked "can i claim new glasses on expenses" (web and command line).

- No document mentions glasses.
- Model's draft: "Yes, you can claim new glasses as long as the receipt is itemised and the cost is
  under 25 USD. ..."
- Shown to the user: "Yes, you can claim new glasses as long as the receipt is itemised." with two
  citations, followed by unrelated expense rules and a note that part was left out.

The fact check removed one clause and kept the invented "Yes". A real user could act on this.

## 4. Bugs found

| # | Severity | What was found | Cause | Status |
|---|---|---|---|---|
| 1 | High | Text typed in **User** was saved in the audit log (up to 40 characters) and visible to the admin, so a password typed there was stored in plain text | The failed sign-in was recorded with the raw name, in the web app and the command line | **Fixed:** unknown names are logged as `(unknown user)`. Test in `tests/test_auth.py` |
| 2 | Medium | Previous user's page menu stayed on the sign-in screen after sign-out | The sign-in screen declared no menu of its own, so the browser kept the old one | **Fixed:** it now declares a hidden one. Test in `tests/test_app.py` |
| 3 | Medium | Thumbs-down with a reason wrote two feedback records | The rating was saved once without and once with the reason | **Fixed:** one record per answer, replaced when the reason or thumb changes. Tests in `tests/test_feedback.py` and `tests/test_app.py` |
| 4 | Low | Answers are broken at 100 characters, giving ragged lines and split citations | `src/ui.py`, `textwrap.fill` | Open |
| 5 | Low | Table columns cut off on Documents and Activity | Layout | Open |

Limits of the fixes: logs written by the earlier version are not cleaned. Feedback saved before the fix
may still contain duplicates. Saving a rating now rewrites the feedback file, which is fine for a demo
but could lose a rating if two people saved at the same moment.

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

- `SECURITY_AND_PRIVACY.md` said passwords were never logged in clear, which bug 1 made false. It is
  now corrected and records the flaw.
- `IMPLEMENTATION_STATUS.md` still says the work is on `build/mvp` and not merged.
- `PROJECT_AUDIT.md` says nothing was pushed. It is a dated snapshot.

## 6. Suggested order of fixes

1. Stop answering "Yes" where no passage mentions the thing asked about (glasses). This needs new dev
   questions; the 16 held-out ones stay untouched.
2. Fix the line breaks and cut-off columns (bugs 4 and 5).
3. Update the two out-of-date documents.

## 7. Not covered

Browsers other than the built-in one, phones and small screens, many users at once, thousands of real
documents, a penetration test, and independent grading.

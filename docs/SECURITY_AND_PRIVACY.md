# Security and privacy

**This is a demo. Do not put real company or personal data in it.**

## What is demo-grade and what production needs

| Area | What exists | What production needs |
|---|---|---|
| Sign-in | Local passwords, salted scrypt hashes, lockout after 5 failures, 30-minute idle sign-out | SSO with MFA from the identity provider |
| Password handling | Minimum 10 characters, not containing the user name; never stored or logged in clear (see the fixed flaw below) | Leaves with SSO |
| Document permissions | Role list per document, applied inside the search query, default deny, fail-closed check | Access lists synced from the source system |
| Managing vs reading | An admin can change access and delete, but sees content only with a matching role | The same, plus approval for access changes |
| User data isolation | History is per user and re-checked against current permissions when shown | Server-side storage with enforced ownership |
| Audit | Sign-ins, questions (no text), uploads, deletes, access and role changes; hash chain | Write-only central log; retention; alerting |
| Storage | Plain files under `data/` | Encryption at rest, backups, retention and erasure |
| Uploads | Extension, size (10 MB) and file-signature checks | Malware scanning, content review |
| Network | Web app listens on localhost only | TLS, rate limiting, security review |

## Known weaknesses

- Anyone with access to this machine's files can read the documents and history, reset passwords, or
  rebuild the audit chain.
- The terminal commands `ingest`, `demo-passwords` and `set-password` (for a user without a password)
  need no sign-in.
- Service functions trust the user name they are given; the web app and CLI are the boundary.
- Lockout lets someone lock another user out for 5 minutes.
- Removing lines from the end of the audit log is not detected.
- If `data/` is in a synced folder, its contents leave the machine. Set `EKC_DATA_DIR` elsewhere.

## Flaw found and fixed, 2026-12-30

Until this date the web app and command line wrote whatever was typed as the user name into the audit
log when sign-in failed. A password typed into the **User** box was therefore stored in plain text and
shown to the administrator. Now a name that is not a user is logged as `(unknown user)`, and a test
checks it. The trade-off: the log no longer shows which unknown names were tried.

**Old logs are not cleaned.** If you ran an earlier version, check `audit.jsonl` in your data folder.
Deleting the file removes the whole history; editing a line makes the app report the log as altered.

## Data flow

The copilot does not send documents, questions or answers off the machine: embeddings and the language
model run locally. Two things can: a `data/` folder inside OneDrive or Dropbox, which gets uploaded, and
the Ollama desktop app, which connects to `ollama.com` (see [LOCAL_DEPLOYMENT.md](LOCAL_DEPLOYMENT.md)).
Model weights are downloaded once from Hugging Face and Ollama. Streamlit usage statistics are off.

| Stored in `data/` | Contains |
|---|---|
| `index/`, `uploads/` | Document text |
| `history/`, `feedback.jsonl` | Questions, answers, comments: may contain personal data |
| `audit.jsonl` | Who did what, and file names |
| `passwords.json` | Password hashes |

There is no retention limit. A user can clear their own history; ratings and audit entries remain.

## Prompt injection

In place: documents are marked untrusted in the prompt and cannot close their source block, answers need
support in a passage, output is shown as plain text, and files with instruction-like text are flagged in
the library. **None of this stops injection.** The flag is a simple pattern that rewording avoids, and
the fact check treats a planted statement as supported because the document does state it.

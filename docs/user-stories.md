# User stories

P0 = required for v1. P1 = in v1 if cheap. P2 = later.

## Asking questions

**US-1 (P0).** As a new hire, I want to ask a question in plain language so that I do not need to know
the document's name.
- The answer uses only documents I can read.
- It is returned with at least one citation.

**US-2 (P0).** As an employee, I want each claim cited with file and page so that I can verify it.
- Every citation refers to a passage that was retrieved for this question.
- An answer with no valid citation is not shown; I get the refusal message instead.

## Refusal

**US-3 (P0).** As an employee, I want the copilot to say when it cannot find something so that I do not
act on a guess.
- If no permitted passage passes the relevance threshold, the model is not called.
- The message is "I can't find this in your documents."

**US-4 (P0).** As an employee asking something only partly covered, I want the covered part answered and
the gap stated so that I know what to check elsewhere.

## Permissions

**US-5 (P0).** As a security admin, I want restricted passages excluded inside the retrieval query so
that they never reach the model or the user.
- A test queries as each role and finds no passage outside that role.
- An unknown user gets nothing.

**US-6 (P0).** As a security admin, I want a refusal for restricted content to look the same as for
missing content so that the copilot does not reveal what exists.

**US-7 (P0).** As a security admin, I want to change a user's roles or a document's access and have it
apply to the next question, without re-embedding.

**US-8 (P0).** As a security admin, I want documents without an access list hidden from everyone.

## Content

**US-9 (P0).** As a policy owner, I want to upload a document and choose who can read it.
- I can only grant access to roles I hold, or `employee`.

**US-10 (P1).** As a policy owner, I want superseded documents excluded from answers.

**US-11 (P1).** As a security admin, I want instructions written inside documents to be ignored.

## Later

**US-12 (P2).** As an employee, I want to rate an answer so that wrong ones get fixed.

**US-13 (P2).** As a policy owner, I want to see questions that were refused so that I can fill gaps.

**US-14 (P2).** As an employee, I want to be warned when two current documents disagree.

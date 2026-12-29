# Architecture

Why each choice was made, and what was rejected: `DECISIONS.md`.

## Components

| Component | File | Job |
|---|---|---|
| Ingestion | `src/ingestion.py` | Read PDF, DOCX, MD, TXT; keep page and section; chunk (180 words, 40 overlap) |
| Index | `src/retrieval.py` | Embed with `bge-small-en-v1.5`; store in Chroma; search with a role filter |
| Permissions | `src/access.py` | Users, roles, document access lists, upload and admin rules (JSON files) |
| Answering | `src/generation.py` | Threshold, prompt, local model call, citation check |
| Operations | `src/service.py` | Ingest, upload, change access |
| Interfaces | `src/app.py`, `src/cli.py` | Streamlit web app and command line |
| Evaluation | `src/evaluation.py`, `evals/` | Metrics, corpus, questions, runners |

Everything runs on one machine. The model is served by Ollama on localhost.

## RAG flow

```mermaid
flowchart TD
    subgraph Ingest
        F[Document] --> X[Extract text, page, section] --> C[Chunk] --> E[Embed] --> V[(Chroma: text, vector, role flags, status)]
        M[Access list] --> V
    end
    subgraph Ask
        U[User and question] --> R[Look up the user's roles]
        R --> S[Search: only chunks for those roles, only current documents]
        V --> S
        S --> T{Similarity at least 0.64?}
        T -- no --> N[Refuse, model not called]
        T -- yes --> G[Model sees numbered sources only]
        G --> K{Cites a real source, with text?}
        K -- no --> N
        K -- yes --> A[Code writes file and page]
    end
```

## Checking an answer (added in Step 2)

1. Sentences saying the sources lack something are removed and replaced by one standard note.
2. Cited replies: every number must appear in the cited passages, and the local model must judge every
   clause supported.
3. Uncited replies: each sentence must share a word with the question as a whole reply, and pass the same
   check against its closest passage, which then becomes its citation.
4. An unsupported part is removed and the user told. If the first sentence fails, the whole answer is
   refused.

The web app is `src/app.py` (sign-in) and `src/ui.py` (pages). `service.py` holds the rules for upload,
delete, library, history and audit, so an API could reuse them.

Code: `src/grounding.py`. Sign-in (`src/auth.py`, demo-only) sits in front of the CLI and web app.

## Permission model

- Six roles: `employee`, `manager`, `hr`, `finance`, `it_security`, `product`.
- A user may read a document if they hold at least one of its roles. No roles means nobody can.
- Each chunk stores one true/false flag per role. The filter is part of the search itself, so a
  disallowed chunk is never a candidate. A second check after the search stops the request if a
  disallowed chunk ever appears.
- Only `it_security` changes roles and access. That does not grant it HR or finance documents, though
  an administrator could give itself a role: a real system needs approval and an audit log for that.
- Uploading needs a content-owner role. Owners can grant only roles they hold, or `employee`.

**Not covered:** v1 takes the user's identity on trust. Uploaded files and the index are unencrypted on
disk, so anyone with access to the machine can read them.

## Limits at 5,000 documents

Measured with `python evals/scale_check.py` on 50,000 chunks, which **assumes** about 10 chunks per
document. Search used random vectors, so it shows speed, not answer quality.
Result file: `../evals/results/scale-2026-12-28-2324.json`.

| Measure | Result | Meaning |
|---|---|---|
| Embedding speed, CPU | 17.3 chunks per second | A full index takes about 48 minutes (estimate from that rate) |
| Writing to the index, without embedding | 68 s | Not the bottleneck |
| Filtered search, one role (median / p95) | 0.16 s / 0.18 s | Acceptable; about 4 times the whole retrieval step on 121 chunks |
| Filtered search, two roles | 0.24 s / 0.27 s | Cost grows with the filter |

Problems visible from the code, not measured:

- **Re-ingesting re-embeds everything.** It needs change detection.
- **Deleted files stay in the index.** It needs a delete step.
- **Access lists are one JSON file**, rewritten on each change with no locking. Concurrent edits can be
  lost. Use a database.
- **The admin screen lists every document in one dropdown.**
- **One model instance on a CPU.** Concurrent users would queue; not load-tested.

Unknown: whether recall and the 0.64 threshold hold when thousands of documents resemble each other.
This is the largest open question, and it needs a realistic larger corpus.

## Path to production

SSO identity, access lists synced from the source system, Postgres with pgvector, a queue for
incremental ingestion, a served model sized for the load, and an audit log.

# Architecture options (awaiting a decision)

Date: 2026-12-29. Nothing here has been built. Based on [the audit](PROJECT_AUDIT.md).

## The question

The audit's three biggest problems are answer reliability, demo-grade security and no user evidence.
Which architecture helps the product goal (finding reliable information) and shows AI product
management, for a zero budget?

## Options

- **A. Improve the Streamlit app.** Add a document library, document detail, delete and re-index,
  history, analytics from logged events and an admin page as Streamlit pages.
- **B. Migrate gradually.** Put a FastAPI service around the existing `service.py`, move permissions and
  sign-in into it, then build a React front end one screen at a time. Streamlit keeps working meanwhile.
- **C. Rebuild.** Next.js, FastAPI, PostgreSQL, proper sessions, job queue for ingestion, containers.

## Comparison

Times are rough guesses for my working time with you reviewing; they are not measurements and exclude
your review time.

| | A. Improve | B. Migrate | C. Rebuild |
|---|---|---|---|
| Advantages | Fastest; no new language; effort stays on AI quality | Real API and server-side authorisation; enterprise look; each step is releasable | Clean design; closest to the brief |
| Disadvantages | Limited layout and navigation; no real sessions; looks like a data app | Two front ends for a while; TypeScript to maintain | Longest time with nothing new working; rewrites what works |
| Complexity | Low | Medium to high | High |
| My time | 3 to 6 hours | 10 to 20 hours | 25 to 45 hours |
| Maintenance | One Python codebase | Python and TypeScript | Python, TypeScript, database, containers |
| Security | Weak: the UI process is the security boundary | Good: authorisation in the API, proper sessions | Best if done well; most surface to get wrong |
| Effect on RAG | None | Small: same engine behind an API | Risk of regressions; re-run every evaluation |
| Value for an AI PM portfolio | Good if evaluation and decisions lead the story | Higher: better demo, shows phased delivery and trade-offs | Mostly shows engineering; easy to leave half done |
| Meets the 13 screens | About half, roughly | All, over time | All |

## Cost and free hosting

Running locally costs nothing under all three. A public live demo is the hard part, and it is the same
problem for all three: the model, embeddings and PyTorch need several GB of memory.

| Host | What I found (checked 2026-12-29 by web search) | Fit |
|---|---|---|
| Streamlit Community Cloud | Sleeps after 12 hours without traffic; reports of the memory limit disagree (1 GB to 2.7 GB), with no official figure found ([docs](https://docs.streamlit.io/knowledge-base/deploy/resource-limits)) | Unlikely to hold a local model |
| Hugging Face Spaces, CPU Basic | Listed as free, 2 vCPU and 16 GB ([pricing](https://huggingface.co/pricing)); user reports say new accounts may now need a paid plan ([forum](https://discuss.huggingface.co/t/free-cpu-basic-quota-is-0-on-new-account/180764)) | Would fit if your account is allowed; speed on 2 vCPU not measured |
| Vercel Hobby (front end only, B and C) | Non-commercial personal use only ([docs](https://vercel.com/docs/plans/hobby)) | Fine for a portfolio front end; cannot host the model |

A hosted model API would avoid the memory problem, but has a cost or rate limit and sends text to a
third party, so it needs your approval. A recorded walkthrough costs nothing and is what I would do first.
A managed database would be needed only for C; I did not check free tiers for one.

## Recommendation: A now, and decide on B after evidence

1. The measured weaknesses are in answers, not screens. On the 16 frozen questions Step 2 gained
   nothing, and test correctness is below target. Time spent on a new front end does not change that.
2. For an AI PM role, an independent test set, a model comparison and five user interviews show more
   judgement than a larger front end.
3. A does not block B. To keep that true, new logic goes in `service.py`, not in the UI.

**Move to B when** quality meets the targets on an independent test set and either a second person needs
to use it or a reviewer's main criticism is the interface. **Choose B now instead** if the main goal is
a polished live demo for applications; that is a legitimate reason, and it is your call.

**Not recommended: C.** It rewrites working, tested code before there is any evidence of need.

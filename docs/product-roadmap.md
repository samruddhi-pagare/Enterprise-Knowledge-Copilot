# Product roadmap

**Every score below is my assumption.** There are no users and no usage data. The point is to make the
reasoning visible and easy to challenge.

## How it is scored

RICE = Reach x Impact x Confidence / Effort.

- **Reach:** share of pilot users affected, 1 to 10 (10 = everyone).
- **Impact:** 3 large, 2 medium, 1 small, 0.5 minimal.
- **Confidence:** 100%, 80% or 50%.
- **Effort:** person-weeks to pilot quality, not for a demo.

**Gates override scores.** An item marked "gate" must ship before any pilot with real documents,
however it ranks.

## Current plan (Option A), reprioritised 2026-12-29 from evaluation evidence

| Priority | Item | Why now | R | I | C | E | RICE |
|---|---|---|---|---|---|---|---|
| Must | Independent question set and grading | Every current figure is self-graded | 10 | 3 | 100% | 0.5 | 60 |
| Must | Compare a stronger local model | Invention, missed citations and mix-ups are model behaviour | 10 | 3 | 80% | 1 | 24 |
| Should | Warn when current documents disagree | 1 of 3 handled | 5 | 3 | 50% | 2 | 3.8 |
| Should | Handle vague questions | Confident answers to "Can I claim it?" | 6 | 2 | 50% | 1 | 6 |
| Must | Five user interviews and a time-on-task baseline | The problem is still an assumption | 10 | 3 | 80% | 2 | 12 |
| Could | Semantic duplicate detection, re-indexing on change | Stale and repeated content | 4 | 1 | 50% | 1 | 2 |
| Won't yet | Option B, follow-up questions, connectors | No evidence they are the constraint | | | | | |

MoSCoW sets the order where it differs from RICE: the interviews are a "Must" because they could cancel
other work. Reassess Option B when quality targets hold on the independent set.

## Now: make the demo trustworthy

Built in Step 2 (scores kept as set beforehand). Groundedness and false refusals are only partly solved:
see the [evaluation report](evaluation-report.md).

| Item | R | I | C | E | RICE | Note |
|---|---|---|---|---|---|---|
| New unseen test questions | 10 | 2 | 100% | 0.5 | 40 | Do first: without it, no change below can be judged |
| Local sign-in (gate) | 10 | 3 | 100% | 1 | 30 | Stops picking another user. Not a substitute for SSO |
| Source passage preview, refusal state, thumbs up/down | 10 | 1 | 80% | 0.5 | 16 | Feedback is also the first real usage signal |
| Fewer false refusals | 10 | 2 | 50% | 1 | 10 | Must not let unsupported answers through |
| Groundedness check | 10 | 3 | 50% | 1.5 | 10 | Targets the worst failure: cited but wrong |

## Next: ready for a pilot

| Item | R | I | C | E | RICE | Note |
|---|---|---|---|---|---|---|
| User interviews and time-on-task baseline | 10 | 3 | 80% | 2 | 12 | Could cancel everything below it |
| Try a larger local model | 10 | 2 | 50% | 1 | 10 | Measure quality and latency together |
| Owner and review date per document; delete and re-index | 8 | 2 | 80% | 2 | 6.4 | Stale content |
| SSO and access lists synced from the source (gate) | 10 | 3 | 80% | 6 | 4 | Scores low on effort, required anyway |
| Audit log and retention rules (gate) | 10 | 1 | 80% | 2 | 4 | Required by the gatekeeper |

## Later: after a pilot shows value

| Item | R | I | C | E | RICE | Note |
|---|---|---|---|---|---|---|
| Refused-question report for content owners | 3 | 2 | 80% | 1 | 4.8 | Turns refusals into better documents |
| Warn when current documents disagree | 5 | 2 | 50% | 3 | 1.7 | |
| Multi-turn questions | 8 | 1 | 50% | 3 | 1.3 | |
| Source connectors | 8 | 2 | 50% | 8 | 1 | Where suite vendors are strongest |
| OCR for scanned files | 4 | 2 | 50% | 4 | 1 | Depends on how much content is scanned |

## What would change the order

- Interviews show lookups are not painful: stop.
- The buyer's suite already covers it: stop, or narrow to the evaluation method.
- A larger model fixes citation behaviour cheaply: "fewer false refusals" shrinks.

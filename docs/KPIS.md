# KPIs and measurement plan

**No KPI here has been measured: there are no users.** The app now logs some events on one machine (see
below), which is instrumentation, not evidence. This remains a proposed plan. Targets are hypotheses to revisit after a pilot.

## Events to log

One record per question: pseudonymous user id, role set, timestamp, answered or refused, refusal
reason, cited document ids, latency, token counts, rating, and whether a citation was opened.
Question text can contain personal data, so store it separately with restricted access and a short
retention period.

## Adoption

| KPI | Definition | Proposed pilot target |
|---|---|---|
| Weekly active users | Distinct users asking at least one question in a week, as a share of pilot users | 40% by week 8 |
| Queries per active user | Questions per week divided by weekly active users | 3 |
| Week-4 retention | Share of first-week users who ask again in week 4 | 50% |

## Trust and quality

| KPI | Definition | How to read it |
|---|---|---|
| Answer acceptance rate | Answers rated helpful, or with a citation opened and no rephrased question within 5 minutes, divided by answers shown | Report rating coverage beside it; silent users are not happy users |
| Refusal rate | Refusals divided by all questions | Not good or bad alone. Split by reason and review a weekly sample |
| Wrong-answer rate | Answers judged wrong in a weekly sample of 50, reviewed by content owners | Release guardrail |
| Permission incidents | Confirmed cases of content shown to a user without access | Must be 0; one pauses the pilot |

## Time saved

**Method (proposed):**

1. Before launch, pick 10 realistic lookup tasks with known answers.
2. Recruit pilot users from at least three roles. Each does half the tasks with current tools and half
   with the copilot, with task sets and order counterbalanced.
3. Record time to a correct answer. Failed or wrong attempts are recorded, not dropped.
4. Time saved per lookup = median baseline time minus median copilot time, on correct answers, reported
   with the success rate of each arm.
5. Monthly estimate = saved per lookup x accepted answers per month. Label it an estimate.

Survey-based "minutes saved" is kept as a sentiment signal only.

## Cost

| KPI | Definition |
|---|---|
| Cost per query | Infrastructure and model spend divided by questions |
| Cost per accepted answer | The same spend divided by accepted answers |

## What is logged today

| Event field | Logged | Where |
|---|---|---|
| User, role changes, sign-ins | Yes | Audit log |
| Asked, refused, refusal reason, cited documents | Yes | Audit log |
| Rating and reason | Yes | Feedback file |
| Latency, token counts, citation opened | No | Needed for cost and acceptance measures |
| Pseudonymous ids, retention | No | Needed before a pilot |

## North Star (proposed)

**Weekly successful knowledge resolutions per active employee.** A resolution is an answer shown, not
rated unhelpful, with no rephrased question from the same user within 5 minutes. It cannot yet be
computed: rephrasing is not detected and there are no users.

## Offline quality, kept separate from the KPIs above

Targets and measured values are in the [evaluation report](evaluation-report.md). They describe the system
on synthetic questions, not value to anyone.

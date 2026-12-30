# Problem statement

**Evidence level: hypothesis.** The scenario comes from the project brief. I have not interviewed any
user or buyer, and I have measured nothing in a real company.

## Problem

In a company with about 5,000 internal documents, employees spend time finding the right one, cannot
tell which version is current, and ask policy owners questions the documents already answer. When
they give up and guess, the cost shows up later as rejected claims, missed deadlines or unsafe habits.

**Job to be done:** "When I need to know a rule, give me the answer and show me where it is written, so
that I can act without asking a colleague."

## Who has it

| | Who | Why they care |
|---|---|---|
| Daily user | Any employee, most acutely a new hire | Does not know which document exists or what it is called |
| Economic buyer | Head of IT or Operations | Pays for it and has to show it was worth it |
| Gatekeeper | IT/security lead | Can veto it over data access |
| Content owner | HR, finance, security and product owners | Answers the repeated questions today |

## Assumptions, riskiest first

| # | Assumption | If it is false |
|---|---|---|
| A1 | Looking things up costs enough time to be worth paying to fix | There is no product |
| A2 | The answers are in documents, not mainly in people's heads or chat | A document copilot cannot help |
| A3 | Documents are current and have sensible access rights | The copilot spreads stale or overshared content faster |
| A4 | Employees accept "I can't find this" and do not give up on the tool | Refuse-first fails on adoption |
| A5 | A buyer will add a tool beside the search their suite already includes | See `competitor-analysis.md` |
| A6 | Citations make people trust answers, and check them | Wrong answers go unnoticed |

## How I would validate them

Success and failure lines are proposals, chosen before collecting data.

| Test | Covers | Method | Continue if | Stop or rethink if |
|---|---|---|---|---|
| Interviews | A1, A2 | 8 to 10 employees across at least three roles. Ask about the last time they needed a rule, not whether they would like a tool | Most describe a recent, costly lookup | Most just ask a colleague and are content |
| Question log | A1, A2 | Policy owners record every question they receive for two weeks | At least half are answered by an existing document | Most need judgement or are undocumented |
| Time-on-task baseline | A1 | The method in `KPIS.md`, without the tool first | Median lookup takes minutes, or often fails | Lookups are already quick |
| Content audit | A3 | Sample 100 documents for owner, date, duplicates and access | Problems are few and fixable | Many are stale or overshared |
| Wizard-of-Oz pilot | A4, A6 | Let 10 people ask questions with a person checking answers before they are sent | People return after a refusal, and open citations | They stop after one or two refusals |
| Buyer conversations | A5 | 5 IT or operations leads: what they own already and where it fails them | A named gap their suite does not close | "Our suite already does this" |

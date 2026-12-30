# Independent evaluation set

Every other question set here was written and graded by Claude, which also wrote the code. This one must
be written and graded by someone else. **It is empty until a person fills it in.**

## Who

One person writes the questions. Ideally a second person grades. Neither should read `evals/`, `src/` or
the results first. Another AI model is not a substitute.

## Writing questions (about an hour for 30)

1. Read some of the documents in `sample_data/docs/`. `sample_data/manifest.json` says which roles can
   read each one, and whether it is current.
2. Fill in `questions.csv` (opens in Excel; save as CSV UTF-8). Write the way you would really ask.

| Column | Meaning |
|---|---|
| `id` | Anything unique, such as `q1` |
| `user` | `new_hire`, `team_manager`, `hr_owner`, `finance_owner`, `security_admin` or `product_owner` |
| `question` | The question |
| `expect` | `answer` if this user should get an answer, `refuse` if not |
| `expected_answer` | In your own words; empty for `refuse` |
| `source_files` | Files holding the answer, separated by `;` |

Aim for about 60% `answer`, and include some questions nothing covers, some this user may not see, some
needing two documents, and some vague ones.

## Running and grading

```powershell
python evals/run_independent.py run
```

This writes `grading.csv` with each answer and the passages it cited. The grader fills three columns with
`y` or `n`:

| Column | Question to ask | Leave empty when |
|---|---|---|
| `correct` | Does it give the expected answer? | refused, or `expect` is `refuse` |
| `faithful` | Is every claim stated in the cited passages? | refused |
| `relevant` | Does it answer what was asked, without padding? | refused |

```powershell
python evals/run_independent.py score
```

## Rules

- Do not change code, prompts or thresholds in response to these questions. Once someone has used the
  failures to fix something, the set is no longer independent: keep it, and get new questions.
- Keep every `grading.csv` and score file; do not overwrite old ones.

# Personas

Hypothetical personas built from the scenario. They have not been validated with real users.

## 1. New hire

- **Roles:** `employee`
- **Goals:** get unblocked in the first weeks without interrupting colleagues.
- **Pain points:** does not know which document exists, what it is called, or whether it is current.
- **Can see:** company-wide policies, onboarding and general IT guidance.
- **Cannot see:** HR case procedures, salary bands, incident runbooks, finance controls, roadmap.
- **Success looks like:** a short answer with a page reference, or a clear "not in your documents".

## 2. HR policy owner

- **Roles:** `employee`, `hr`
- **Goals:** employees get the current policy; fewer repeated questions.
- **Pain points:** old copies keep circulating; answers given from memory drift from the policy.
- **Can see:** company-wide documents and HR-restricted documents.
- **Cannot see:** security runbooks, finance controls, product roadmap.
- **Needs:** upload a new version, restrict it, and have the superseded one stop being quoted.

## 3. IT/security administrator

- **Roles:** `employee`, `it_security`
- **Goals:** prove restricted content cannot reach the wrong person; control access changes.
- **Pain points:** search tools that index everything and filter only in the interface.
- **Can see:** company-wide documents and security-restricted documents.
- **Cannot see:** HR-restricted documents. Administering the tool does not grant read access to everything.
- **Needs:** change roles and document access, and see a test that proves enforcement.

## Permission model

| Role | Extra content it unlocks |
|---|---|
| `employee` | Company-wide documents |
| `manager` | Performance and hiring guidance for managers |
| `hr` | HR case procedures and compensation |
| `finance` | Finance controls and close procedures |
| `it_security` | Incident runbooks and security internals |
| `product` | Roadmap and product specifications |

A user sees a document if they hold at least one of its allowed roles. A document with no roles is
visible to nobody.

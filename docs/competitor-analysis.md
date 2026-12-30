# Competitor analysis

**Checked 2026-12-28.** Only official vendor pages, paraphrased. These are the vendors' own claims: I
have not used or tested any of these products. This is a selection, not the whole market.

## What the vendor pages say

| Product | Respects source permissions | Shows sources | Connects to | Pricing or availability | Page date |
|---|---|---|---|---|---|
| Microsoft 365 Copilot | Yes: only data the user can at least view [1] | Yes: stores citations used to ground a response [1] | External sources through Copilot connectors [1][2] | Published per-user plans; see [2] | [1] updated 2026-12-09; [2] none shown |
| Glean | Yes [3] | Yes [3] | Not stated on page read | Not stated on page read | 2026-08-27 |
| Google Gemini Enterprise | Yes [4] | Not stated on page read | Google Workspace, Microsoft 365, Salesforce, Slack, ServiceNow, Jira and more [4] | Seat-based or pay-as-you-go; enterprise plans via sales [4] | None shown |
| Atlassian Rovo Search | Yes [5] | Yes [5] | Atlassian apps and connected apps such as Google Drive and Slack [5] | Not stated on page read | None shown |
| Onyx (open source) | Yes, but syncing permissions from the source system is an Enterprise feature [6][7] | Not stated on pages read | Connectors; in the free edition their documents are public to all users or private to the credential owner [6] | Free Community Edition; Enterprise via sales [7] | None shown |
| Amazon Q Business | Not assessed | Not assessed | Not assessed | **Closed to new customers**; AWS points to Amazon Quick [8] | None shown |

Sources:

1. [Microsoft Learn: data, privacy and security for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-365-copilot-privacy)
2. [Microsoft 365 Copilot pricing](https://www.microsoft.com/en-us/microsoft-365-copilot/pricing)
3. [Glean docs: AI Answers](https://docs.glean.com/user-guide/assistant/ai-answers)
4. [Google Cloud: Gemini Enterprise FAQ](https://cloud.google.com/gemini-enterprise/faq)
5. [Atlassian Support: Rovo Search](https://support.atlassian.com/rovo/docs/search/)
6. [Onyx docs: access controls](https://docs.onyx.app/security/architecture/access_controls)
7. [Onyx docs: Enterprise Edition](https://docs.onyx.app/admins/getting_started/enterprise_edition)
8. [AWS: Amazon Q Business availability change](https://docs.aws.amazon.com/amazonq/latest/qbusiness-ug/qbusiness-availability-change.html)

## What I take from it

These are my judgements.

- **Permission-aware answers and citations are table stakes.** Vendors advertise them, so "it cites and
  respects access" would not win a sale.
- **The hardest competitor is what the buyer already pays for.** A company on Microsoft 365, Google
  Workspace or Atlassian has an assistant in its own suite.
- **Possible gaps, all untested hypotheses:** organisations that cannot send document text to a hosted
  model; content spread across suites; buyers who want to see refusal and leakage results measured on
  their own documents before buying.
- **This project does not compete with these products.** It has no connectors and no sign-in. Its value
  is showing how to specify and measure the behaviour a buyer should demand from any of them.

## Not covered

Answer quality, total cost, contract terms, data residency and security certifications. Comparing
quality would need the same question set run through each product.

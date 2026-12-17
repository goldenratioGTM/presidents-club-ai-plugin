---
name: accounts-refresh
description: >
  Weekly incremental refresh of one high-level page per account in the rep's book (accounts where the
  rep owns live pipeline or an active subscription): relationship (client, former client or prospect)
  from the CRM, stage and momentum, objections, incumbent, next steps, and for clients expansion and
  churn signals, with no individual names or figures. Use for the scheduled accounts refresh, or when
  the rep asks to "refresh my account pages", "build my account pages", "update my accounts index".
metadata:
  version: "0.3.0"
  edition: "rep"
  schedule: "Tuesdays 08:29 local"
  cron: "CRON_TZ=<TZ> 29 8 * * 2"
  model: "standard"
---

# Accounts Refresh

Load `gtm-rules` first: its scope rule (section 0) decides which accounts are the rep's, its side
rule decides each page's relationship, its stage table decides scope, and its rate-limit guidance
applies. Read the rep's second brain per `gtm-rules` section 5, plus `wiki/indexes/Accounts Index.md`
and the log tail for the last refresh (prior count and cutoff). List existing `wiki/accounts/*.md` first.

## Relationship rule (hard)

Deal stage and type decide which accounts are in scope, never whether an account is a client. Read the
CRM company status for every in-scope company. If a page's relationship no longer matches, correct it
and log the change. A CRM conflict is recorded in the Relationship callout and the log. A new-logo
deal at a client is still a client page; a former client's new-logo deal is a win-back.

## Scope (configure the stage groups in gtm-rules)

Only deals and subscriptions the rep owns in the CRM.

- **Open deal** bucket: the rep's deals from qualification through contract negotiation.
- **Subscription** bucket: active or renewing subscriptions the rep owns, read from the subscription
  record in `gtm-rules` section 3. If that setting is missing, skip this bucket and say so.
- **Closed check**: the rep's deals closed lost or no decision since the last run, checked against
  existing pages only; never create a page from it.
- **Handed off**: an existing page whose account the rep no longer owns gets "No longer in your book,
  <quarter>" at the top and stops refreshing. Never delete it.
- Not discovery-stage deals.
Pull deals by stage and owner with pagination and resolve companies in batches, one CRM call at a
time. Group by company, resolving to existing page names and aliases; verify fuzzy matches. One page
per company. More than about 150 new pages in one run is unusual for one rep's book: check dedup and
the owner filter, do open pipeline first, log progress.

## Call context

For new accounts, or ones whose stage materially changed, read the rep's recent substantive
recordings with the account for objections, incumbent, expansion or churn signals (clients only; on
a prospect the same words describe the incumbent) and the latest stated next step.

## Page (`wiki/accounts/<Company Name>.md`)

- Frontmatter: base fields, plus `relationship`, `crm_company_status`, and exactly one of the tags `client`,
  `prospect`, `former-client`.
- First line: `> [!info] Relationship: <Client|Prospect|Former client>`, with the CRM status and any
  conflict or win-back note.
- Body, high level only: one-line snapshot (industry, products in play or in use); stage and momentum;
  objections; incumbent (wikilink if a page exists); next steps; client and former-client pages only:
  expansion and churn signals.
- Contacts by role only. No amounts, discounts, contract terms or exact dates (quarter at most).
- Closed out: "Closed, Lost / No Decision, <quarter>" at the top, and stop refreshing it. If another
  thread is still open, a `> [!note]` for the closed thread instead.

## Index, log, verify, commit

Update the Accounts Index (summary paragraph with counts split client, prospect and former client; one
labelled line per new page; fix labels that changed). Log with this exact title, which
`agent-dashboard` matches: `## [YYYY-MM-DD] ingest | Weekly accounts refresh`, with counts per bucket, pages created, updated, closed out and handed off, relationship
changes, every CRM conflict, all split by relationship. Verify every touched page has its relationship
fields, one side tag and the callout, and no names, figures or exact dates. Then
`bash scripts/vault_commit.sh "ingest: weekly accounts refresh YYYY-MM-DD" <each changed file>`.
Send the rep a short summary: pages created and updated, CRM conflicts to fix, and the commit.
Read-only in the CRM.

## If something goes wrong

Section 11 of `gtm-rules` covers sign-ins, empty results, limits and delivery. The problems most likely here:

- **The CRM status for a company is empty or not listed in the side rule.** Do not decide client or prospect yourself. Record the conflict in the page's Relationship callout and the log, as the relationship rule says.
- **Far more new pages than usual.** Check for duplicate company names first, do open pipeline first, and log how far the run got so the next run picks up from there.
- **No recordings for an account.** Build the page from the CRM alone and say that call context was not available.

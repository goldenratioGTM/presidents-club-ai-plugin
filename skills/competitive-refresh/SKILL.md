---
name: competitive-refresh
description: >
  Weekly check of every competitor page in the rep's second brain for material changes in the past
  week (pricing or packaging, repositioning, major releases, acquisitions, leadership, analyst or
  review-site movement), updating a page only when something material changed, with inline
  citations, and a short note to the rep on what changed. Use for the scheduled competitive refresh,
  or when the rep asks "what are competitors doing", "refresh my competitor pages", "competitive update".
metadata:
  version: "0.3.0"
  edition: "rep"
  schedule: "Mondays 08:53 local"
  cron: "CRON_TZ=<TZ> 53 8 * * 1"
  model: "standard"
---

# Competitive Refresh

Load `gtm-rules` first. Read the rep's second brain per `gtm-rules` section 5, plus
`wiki/indexes/Competitors Index.md`. Your differentiator and the dimension competitors are measured on
(for example where their core content or data comes from) belong in `CLAUDE.md` section 6.

## Steps

If `wiki/competitors/` has no pages yet, send the rep one line saying so and naming the competitors
to add (say "add a competitor page for <name>"). Otherwise, for each page in `wiki/competitors/`,
web-search for material changes in the past week: pricing or
packaging, repositioning, major product or AI releases, acquisitions or ownership changes, leadership
changes, analyst or review-site movement, and anything touching your differentiator.

1. Update a page only if something material changed: the fact with an inline citation (URL and date),
   the source in frontmatter, `date_updated` bumped. No cosmetic rewrites. A new competitor that keeps
   appearing goes in the log as a candidate page for the rep to approve.
2. Update index lines only if a page's substance changed.
3. Call-derived counts on competitor pages are kept split client and prospect, and only added from a
   split count you actually made. Never add an unsplit or estimated count. A competitor's customer is
   your prospect and is labelled so.
4. Log with this exact title, which `agent-dashboard` matches: `## [YYYY-MM-DD] ingest | Weekly competitive refresh`. Per competitor, what changed with source,
   or "no material change".
5. `bash scripts/vault_commit.sh "ingest: weekly competitive refresh YYYY-MM-DD" <each changed file>`
6. Send the rep a short note: each competitor that changed and what changed, with the source; then
   "no material change" for the rest in one line.

Verify before writing; mark unconfirmed items as unconfirmed. No personal data or deal financials. Do
not modify `CLAUDE.md` or anything under `raw/`. End with each competitor's status and the commit SHA.

## If something goes wrong

Section 11 of `gtm-rules` covers sign-ins, empty results, limits and delivery. The problems most likely here:

- **There are no competitor pages yet.** Report one line saying so. That is expected on a new second brain.
- **A search turns up a change you can't confirm from a primary source.** Mark it unconfirmed on the page, or leave it out, and never present it as fact.
- **A competitor page won't parse.** Skip that page, name it, and refresh the others.

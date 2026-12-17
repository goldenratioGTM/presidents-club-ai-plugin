---
name: market-scan
description: >
  Weekday scan of the market or regulatory changes the rep's buyers care about, from an internal
  alerts channel first and primary-source web search second, filed into the rep's second brain as a
  dated digest, folded into the standing topic pages, and summarized for the rep. Use for the
  scheduled market scan, or when the rep asks "what changed in the market this week", "regulatory
  scan", "industry news for my calls".
metadata:
  version: "0.3.0"
  edition: "rep"
  schedule: "Weekdays 06:31 local (Monday covers Friday to Sunday)"
  cron: "CRON_TZ=<TZ> 31 6 * * 1-5"
  model: "standard"
---

# Market Scan

Keeps the rep's market and regulatory pages current so calls and outreach work from what changed
this week, cited to the primary source.

Load `gtm-rules` first. Read the rep's second brain per `gtm-rules` section 5, plus
`wiki/indexes/Regulatory Topics Index.md` (or your market index), the log tail for the last scan, and
`wiki/playbooks/Market Scan Operating Notes.md` (scope, filtering lessons, source behavior).

## Configure once

- **Scope**: the agencies, standards bodies, publications or market events that matter to the rep's
  buyers. `gtm-rules` setup asks for it and `second-brain-setup` writes it into the operating notes
  page. Saying "change my market scan scope" edits that page.
- **Internal feed** (optional): a chat channel where your company's experts post alerts and the rep
  can read. It is authoritative and read first. Read-only; never post there.

## Sources

1. **Internal feed** since the last scan. "No alerts" posts are also signal.
2. **Web search** since the last scan, primary sources first (official registers, agency sites,
   standards bodies), dates verified, every claim cited inline with URL and date.

## Write

1. `raw/market/YYYY-MM-DD-scan.md`: a dated digest marking which items came from
   the internal feed versus the web. Nothing material: a short digest saying so, then log, tell the
   rep in one line, and stop.
2. Update affected standing topic pages: newer source wins, add the digest to `sources`, bump
   `date_updated`. New pages only for a genuinely new standing topic. Never hand-edit call counts.
3. Update index lines if substance changed.
4. Log with this exact title, which `agent-dashboard` matches: `## [YYYY-MM-DD] ingest | Daily market scan`.
   The body lists what changed and from which sources.
5. Method notes (how a source behaved, filters that worked) go to the operating notes page under a
   dated bullet, never in the log.
6. `bash scripts/vault_commit.sh "ingest: daily market scan YYYY-MM-DD" <each changed file>`
7. Send the rep the digest's headlines: each change in one line with its source.

Calm and quantified, no alarmism. Never edit existing raw files except to correct a wrong figure. Do not
modify `CLAUDE.md`. End with a one-line result and the commit SHA.

## If something goes wrong

Section 11 of `gtm-rules` covers sign-ins, empty results, limits and delivery. The problems most likely here:

- **The alerts feed can't be read.** Run the web search anyway and say the internal feed was not checked. The feed is optional.
- **The web search finds nothing material.** That is a normal result: write the short digest saying so, log it and stop.
- **A source page won't load or has no date.** Leave that item out rather than cite it undated, and list it under unconfirmed.
- **The scope list is still a placeholder.** Name it in the first line, say "change my market scan scope" fills it, and stop, because there is nothing to scan against.

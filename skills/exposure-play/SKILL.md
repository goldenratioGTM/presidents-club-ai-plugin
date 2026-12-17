---
name: exposure-play
description: >
  Second-buyer play for the rep's own single-threaded deals: when one of their deals reaches the
  solution or demo stage, finds the account's economic buyer, writes three short emails built only
  on sourced figures, and hands them to the rep as drafts to send alongside their champion thread.
  A sequence mode, off by default, enrolls the buyer in an approved sequence instead, for reps whose
  accounts allow it. Use for the scheduled exposure play, or when the rep asks to "multi-thread my
  demo-stage deals", "reach the economic buyer", "run the second-buyer play".
metadata:
  version: "0.3.0"
  edition: "rep"
  schedule: "Weekdays 08:41 local (disabled by default; turn on only after the rep has reviewed a first run)"
  cron: "CRON_TZ=<TZ> 41 8 * * 1-5"
  model: "strong"
  status: "Ships disabled. Email verification can spend enrichment credits. Sequence mode sends email to prospects."
---

# Second-Buyer Exposure Play

Deals that end in no decision are usually single-threaded, with no cost figure in front of anyone who
controls budget. This play puts one in front of the economic buyer directly, in parallel with the
rep's champion thread.

Load `gtm-rules` first. Only deals whose owner is the rep's CRM member id are in scope.

## Two modes

Most reps cannot enroll contacts in sequences or write to the CRM without an admin. So the play has
two modes, chosen in the exposure-play rows of the routine settings table in `gtm-rules` section 6
and allowed by section 3 ("What the rep can do in the CRM"):

| Mode | Default | What it does | Needs |
|---|---|---|---|
| **Draft** | on | Finds the buyer, writes the three emails, saves them as drafts in the rep's mailbox (or puts them in the report if the mail tool cannot save drafts), and logs the deal as processed in the second brain. Sends nothing, enrolls no one, writes nothing to the CRM. | CRM read, web search, email drafts or the report |
| **Sequence** | off | The original play: enrolls the buyer in an existing approved sequence with per-contact steps, records it in the CRM, stops the sequence on close. | Rep allowed to enroll and to edit their deals; a human-approved sequence |

Use sequence mode only when the mode setting says sequence, `gtm-rules` section 3 says the rep's
account may enroll and edit their deals, and the routine settings name the approved sequence. Otherwise run draft mode, and say once in the
report that sequence mode was not available.

**This routine can spend enrichment credits, and in sequence mode it sends email to prospects.
Schedule it disabled. Before enabling it, the rep reviews one interactive run, the email patterns
and the credit cap; for sequence mode, whoever owns the sequence approves it too.**

## Inputs (roles)

- **CRM**: the rep's deals at the trigger stage, company and people records, deal notes (read).
- **Sales engagement tool** (optional in draft mode): people search and email verification
  (credits); in sequence mode, one pre-built, human-approved 3-step sequence.
- **Web search**: the public sources the "where figures may come from" setting names.
- **Email**: the rep's drafts folder, in draft mode.
- **Story catalog** (optional, from `gtm-rules` section 6): a fitting customer story.
- **Second brain**: `ops/exposure-play-processed.md`, the list of deals already processed (both
  modes). This is why the task runs in Claude Code on the second brain repo.
- **Chat tool** (optional): the rep's self-DM, for the report.

## Settings

From the exposure-play rows of the routine settings table in `gtm-rules` section 6: mode, trigger
stage, excluded deal types, per-run deal cap, credit cap, economic-buyer titles, the champion's title
pattern (never emailed or enrolled), where figures may come from, the gaps before steps 2 and 3, and
in sequence mode the sequence name. Email patterns for the three steps (opening observation with a
sourced figure; how the cost compounds; a fitting customer story and the "no decision is the
expensive outcome" close) come from section 6's second-buyer emails, in the rep's voice.

## Steps

1. **Safety gate, every run.** Sequence mode: find the sequence and read it; if it is not active,
   tell the rep in one line and stop. Never activate, approve, edit or delete the sequence. Draft
   mode: confirm the processed list can be read; if not, stop rather than draft twice.
2. **Candidates**: the rep's deals at the trigger stage not already on the processed list; exclude
   configured types, deals with no company, close dates more than 30 days past. Oldest close date
   first, up to the cap.
3. **Account picture**: company record (status for the side rule), associated people, the champion.
4. **Economic buyer**: an associated person with a configured title, else search by the company's exact
   domain and verify the email, within the credit cap. No verified buyer: draft nothing; add the deal
   to the processed list with a note saying why. Never pick anyone the rep's mailbox shows they are
   already emailing about this deal, or in sequence mode anyone already in or replying to the sequence.
5. **Numbers, never invented**: only from the sources the "where figures may come from" setting
   names (public pages with their URL and date, and the CRM fields it lists), plus one fitting story
   using its approved description (name only clients approved for naming). No source read this run,
   no number.
6. **Write the three emails** (60 to 110 words each, first person, the buyer's first name, the champion's
   first name only, no signature, no placeholders left in). Mark each with the day it is meant to go:
   step 1 now, step 2 and step 3 on the gaps in the settings (default 4 and 10 business days).
7. **Deliver.**
   - Draft mode: save step 1 as a draft addressed to the buyer in the rep's mailbox, with steps 2 and
     3 as separate drafts labelled with their send day. If the mail tool cannot save drafts, put all
     three in the report. Then add the deal to `ops/exposure-play-processed.md`: deal record id,
     date, "drafted" or "skipped: <reason>". No names, emails or figures in that file.
   - Sequence mode: enroll with per-contact step overrides; create the contact and account if missing.
     A skip reported by the tool counts as not enrolled. Then record in the CRM: create the person if
     missing and append them to the deal's people (never replace the list); add the deal to the
     processed list; a deal note with the buyer, the three emails and the source for every figure.
8. **Watch for close**: for processed deals now closed won, lost or no decision, say so in the
   report. Draft mode: tell the rep not to send any remaining step and mark the deal "closed" in the
   processed list. Sequence mode: stop the contact in the sequence and add a line to the note.
9. **Log and commit**: append `## [YYYY-MM-DD] ingest | Second-buyer play` to `wiki/log.md` with counts
   drafted, skipped and closed (no names or figures), then
   `bash scripts/vault_commit.sh "ingest: second-buyer play YYYY-MM-DD" ops/exposure-play-processed.md wiki/log.md`.
10. **Report to the rep**: drafted or enrolled (deal, buyer's role and first name, figures used with
   their sources, credits spent), skipped with reasons, closed, waiting over the cap, credits used.

## If something goes wrong

Section 11 of `gtm-rules` covers sign-ins, empty results, limits and delivery. The problems most likely here:

- **The rep's CRM account can't enroll or write.** Run draft mode and say once that sequence mode was not available.
- **No verified economic buyer.** Do not draft or enroll. Add the deal to the processed list with the reason, so it is not retried every day.
- **The processed list can't be read.** Stop and say so. Without it the play cannot tell which deals it already handled.
- **No figure could be sourced this run.** Leave the number out of the email. Never write one from memory.

## Hard rules

Draft mode never sends email, never enrolls anyone and never writes to the CRM. In both modes: never
contact the champion or anyone outside the deal's company; never change stage, owner, value or close
date; only the rep's own deals. Sequence mode may only add contacts to and stop contacts in the
sequence, and write only the processed list, a new person, the deal's people list and the play note.
Verify before each draft or enrollment: buyer at the company today, email verified, every figure
sourced, no placeholders, and in sequence mode the sequence active.

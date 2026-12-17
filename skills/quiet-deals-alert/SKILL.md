---
name: quiet-deals-alert
description: >
  Weekly list of the rep's own open late-stage deals that have gone quiet (no reply from the account
  and no meeting held or booked for 10+ business days), each with the next step of a re-engagement
  play, sent privately to the rep. Read-only in the CRM. Use for the scheduled quiet-deals routine,
  or when the rep asks "which of my deals have gone quiet", "ghosted deals", "who needs a nudge" or
  "run my quiet deals list".
metadata:
  version: "0.3.0"
  edition: "rep"
  schedule: "Mondays 08:03 local"
  cron: "CRON_TZ=<TZ> 3 8 * * 1"
  model: "standard"
---

# Quiet Deals Alert

Most lost deals go quiet before anyone says no. This routine finds the rep's quiet deals early and
says what to do next on each.

Load `gtm-rules` first. Its scope rule (section 0), side rule, metric rules, stack and delivery
table apply here. Only deals whose owner is the rep's CRM member id are in scope.

## Inputs (roles)

- **CRM**: the rep's open deals in the late stages, type, associated people and company, stage
  entry date.
- **Email** (or the CRM's synced email): inbound replies from anyone at the account.
- **Calendar** (or the CRM's meeting records): last meeting held, next meeting booked.
- **Sales engagement tool** (optional): whether the main contact is in the re-engagement sequence.
- **Chat tool** (optional): the rep's self-DM. Without one, the report is the run's result.
- **Last week's message** (the self-DM or the task's previous result), to show what changed.

## Settings

Stages in scope, silence threshold and the optional saved view come from the quiet-deals rows of the
routine settings table in `gtm-rules` section 6. The re-engagement play comes from section 6 too:
name, sequence link and its steps. Example structure (replace with yours):
  - Day 0: send the main contact something new and specific to their situation.
  - Day 4: reach a second contact at the account; one call to the main contact.
  - Day 10: say the file closes on a set date and ask for a one-word reply.
  - Day 15, no reply: close the deal as no decision with a "went quiet" reason.

## Steps

1. **Deals in scope.** List the rep's open deals in each in-scope stage, one stage at a time,
   paginating until done. Keep only id, name, stage, type, company, people, main contact, next
   step, close date, created date. Never print deal value, probability or pricing.
2. **Which deals are quiet.** All three must be true:
   a. No email received from anyone at the account (deal people or anyone on the company's domain)
      in the threshold window. Outbound email from your own domain does not count as a reply.
   b. No meeting held in the window and none booked ahead.
   c. The deal entered its stage, or was created, before the window.
   If email direction cannot be read for a deal, do not guess: list it under "could not verify".
   If the calendar cannot be read, use the CRM's meeting records; if neither can be read, list the
   deal under "could not verify" and name the missing source in the first line.
   For each quiet deal record: business days since last inbound reply (or "no reply on record"),
   last meeting date, main contact's role, and whether a second contact is on the deal.
3. **Where each deal is in the play** (if a sales engagement tool is connected): not started, in
   play (which step is next), or past the last step and still open. No enrichment or credit-spending
   calls. If the tool cannot be read, mark "play status not available" once.
4. **Send the rep one message**, longest silence first, at most 10 deals:
   ```
   *Your quiet deals, week of <Mon D>*
   N of your M late-stage deals have had no reply in <threshold>+ business days.
   • <deal linked to CRM> · type · stage · days since last reply · last meeting · next action · new | still quiet
   <sequence link> · Every touch carries something new. No checking in.
   ```
   Then, below the list:
   - since last week: deals that went quiet, deals that got a reply or a meeting (recovered), and
     deals that closed. If last week's message can't be read, say "no comparison this week";
   - quiet deals with only one contact on them;
   - counts split by deal type with new business first, and client-side apart from prospect-side;
     no rate on a base under 3;
   - could not verify: count and reason.
   No quiet deals: one line saying so, so the rep knows the run happened.

## Failure

If the CRM cannot be reached after a few attempts, send the rep one line naming the source and
error, and send no list built on partial data.

## If something goes wrong

Section 11 of `gtm-rules` covers sign-ins, empty results, limits and delivery. The problems most likely here:

- **Email direction can't be read.** List the deal under "could not verify" rather than call it quiet or active.
- **Neither the calendar nor the CRM's meeting records can be read.** List those deals under "could not verify" and name the missing source in the first line.
- **The re-engagement play is still a placeholder.** Send the list anyway and say the next steps are missing until "set up gtm-rules" fills in the play.
- **The sales engagement tool can't be read.** Mark "play status not available" once and send the rest.

## Guardrails

Read-only in the CRM and sales engagement tool. Never enrolls anyone, never sends email, never
changes a deal. Never reads or mentions another rep's deals. The only write is the rep's message.

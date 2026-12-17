---
name: weekly-rep-call-review
description: >
  Weekly private coaching for the rep on their own prospect and client calls from the prior week,
  graded on the rubric for each kind of call, delivered as one message to the rep, with last week's
  item checked against their private coaching ledger. Use for the scheduled Monday review, or when
  the rep asks to "review my calls", "coach me on last week's calls", "grade my calls" or "run my
  call review".
metadata:
  version: "0.3.0"
  edition: "rep"
  schedule: "Mondays 07:33 local"
  cron: "CRON_TZ=<TZ> 33 7 * * 1"
  model: "strong"
---

# Weekly Rep Call Review

Private coaching written TO the rep about their own calls. One run covers prospect-side and
client-side calls, grades each against its own rubric, and sends the rep ONE message. Nobody else
receives it.

Load `gtm-rules` first. Its scope rule (section 0), side rule, metric rules, stack tables and
writing rules apply here. Never run this review from memory: if `gtm-rules` cannot be loaded, put one
line in the task's own result saying the review could not start and why, and stop.

## Inputs (roles)

- **Call recorder**: the week's recordings and transcripts where the rep was a speaker, recorder or
  invitee, plus their meetings (a meeting with no recording is a finding).
- **Dialer** (if the rep calls by phone): the rep's dialer conversations. Phone work is invisible
  without this. An auth failure is reported, never turned into silence.
- **CRM**: company and deal records for every account the rep touched (status, stage, value, close
  date; for clients, contract end, health, renewal deals) and the member list.
- **Chat tool** (optional): the rep's self-DM for delivery. If `gtm-rules` section 6 names a team
  call-report channel, read the reports covering the rep's calls and never contradict one without
  re-reading the transcript.
- **Coaching ledger**: the rep's private ledger, at the location in `gtm-rules` section 6.

## Window

Previous Monday 00:00 through Sunday 23:59 local. State it in the message.

## Method

This determines whether the output is worth reading.

- **Read every transcript yourself, end to end.** Batching transcripts to subagents with a rubric
  produces the cheapest observation repeated for every call (usually "no date on the next step") and
  misses the expensive moments: a price floor given away, a trial handed over for nothing, a
  decision-maker offered and not taken, a renewal date nobody raised. Subagents only for arithmetic.
- **Read in priority order.** If the week holds more transcripts than one run can read in full,
  read late-stage prospect calls first, then renewal and at-risk client calls, then the rest. List
  every call left unread under coverage, by side and type.
- **Confirm identity on every fetch**: the meeting title must match the company.
- **Report coverage honestly**: recordings found, transcripts usable, how many failed transcription.
  Exclude internal meetings and no-shows.
- **Route each call by side** with the side rule. Dialer calls to prospects are prospect-side.
- **Only the rep's calls.** A call counts when the rep is a speaker on the transcript, or the
  recorder or invitee and the record owner. If the rep's part is unclear, leave the call out and say
  so under coverage. Never grade a teammate's calls, even if the rep was on them as a listener.
- **Talk share**: words per speaker per call. Above 60% on prospect discovery or a demo means the
  rep presented and asked too little. On a client training session a high share can be correct; on
  a check-in it means the customer was not asked anything. State the standard applied.
- **Check every number against the CRM.** A mismatch between record and call is often the most
  valuable line. Data-quality findings go in their own short block, so the rep can fix their records.
- **Catch errors of fact**: a capability described wrongly, a promise the product cannot keep, a
  commitment that conflicts with the contract.
- **Find what repeated** across the rep's week: the same giveaway or skipped question on two or more
  calls. A single call review cannot see it.
- **Check last week's ledger item**: stuck, partly stuck, or did not change, with evidence.

## Rubric: AE prospect calls

**Strong:** discovery reaches current state before capability (how it is done today, who owns it,
what breaks, scale); a compelling event named and dated; risk or cost quantified; your
differentiator tied to an outcome the buyer named; a second stakeholder named and a path to the
economic buyer; budget, approval chain and timing established; the incumbent identified with the
real displacement driver; objections answered with evidence, ideally a same-industry reference; a
next step with a date and named attendees.

**Weak, roughly by cost:** naming a price before holding the incumbent's number; a trial or scope
given with nothing asked in return; a decision-maker offered and not requested; not interrogating the
incumbent (including an in-house build); positioning as a supplement to the incumbent; volunteering a
reason not to buy; promising capability the product lacks; discussing another prospect's internals;
talk share above 60%; a next step with no date.

## Rubric: SDR dialer calls

Grade on SDR craft; the AE rubric on a 90-second cold call is a category error.
**Strong:** an opener that earns ten seconds; permission asked; one specific researched reason for the
call; a real question in the first 30 seconds; an objection handled once, gracefully; a clear small
ask; CRM notes before handoff. **Weak:** pitching before permission; arguing an objection; no question
in the first minute; a handoff with no notes. Report for the rep: dials, connects, connect rate,
conversations over 60 seconds.

## Rubric: client calls

**Strong:** adoption measured with real numbers; usage anchored to the customer's stated goal; risk
surfaced early (sponsor turnover, staffing cuts, a competitor entering, contract end approaching);
prior commitments closed by name before new ones; new commitments with owner and date; product
friction escalated with a ticket; expansion surfaced where the customer's own plans create it; praise
captured verbatim.
**Weak, roughly by cost:** a renewal or contract-end date the customer raises and the rep does not
engage; a staffing change acknowledged and not qualified; the same workaround accepted a third time
with no ticket; a status recap with no adoption signal and no risk read; single-threaded in a
multi-site account; deliverables without dates; CRM notes that contradict the call.
Never apply prospect standards to a client working session.

## The message (250 to 450 words)

If the rep worked both sides, one message with both sides, each labelled.

1. **Your week**: calls reviewed by side and type, dates, anything unreviewable and why.
2. **Last week's item**: stuck / partly stuck / did not change, with evidence. Omit if no prior row.
3. **What worked**: two or three items, each naming the call and quoting the moment verbatim.
4. **The easiest thing to change**: exactly one, as a behavior for the next call, with the moment it
   would have applied. A larger structural problem goes in a short separate block.
5. **What to know going into this week**: context that changes how they run calls, including their
   own talk share.
6. **Deals needing attention**: the rep's deals with close date past and stage open, or no close
   date at a late stage. Each with deal type, name, stage, close date and one action. Omit if none.
   Silent deals are left to the quiet-deals message that follows at 08:03, so no deal is listed twice.
7. **Records to fix**: CRM conflicts and record-versus-call mismatches, one line each. Omit if none.

Voice: written to one named person before their week starts. Direct, specific, unhedged. No praise
sandwich. Do not soften a real problem, do not manufacture criticism when the week was clean.

## Deliver

1. Send the message to the rep's self-DM, or leave it as the run's result if no chat tool is set.
2. Append the week to the rep's coaching ledger: one row per side (PROSPECT CALLS and CLIENT CALLS),
   starting with the Monday's date (`YYYY-MM-DD`), with the assigned item and evidence, verdict
   pending. `agent-dashboard` looks for this dated row. The ledger is a private doc the rep owns.
   It never goes in the second brain: the vault's governance bars performance records.

No reviewed calls: tell the rep in one line why (no recordings, transcription failed, a source
could not be read). Never send coaching built on data you could not read.

## Verify before sending

Every quote verbatim in its transcript; every recording confirmed to belong to the account named; the
rep credited or faulted only for calls they were on; nothing about another rep; exactly one "easiest
thing to change"; each call on its own rubric; every figure matches the CRM or the mismatch is called
out; writing rules applied. Read-only in the CRM.

## If something goes wrong

Section 11 of `gtm-rules` covers sign-ins, empty results, limits and delivery. The problems most likely here:

- **A meeting has no recording.** It is a finding: list it, never skip it.
- **The dialer can't be read.** Say so in the first line. Missing calls are never reported as no calls made.
- **The coaching ledger can't be read or written.** Send the review anyway and say the ledger was not updated.
- **No calls found.** Check the window and the recorder ids once, as section 11 rule 3 says, then send one line saying no calls were found and what was checked.

---
name: daily-todo-digest
description: >
  Weekday digest for one rep that reads their last day of calls and email, extracts the to-dos
  they own (commitments they made, direct asks of them, emails awaiting their reply), adds new ones
  to their own task list, and closes open ones on its own when sent mail or a call shows them done,
  keeping the evidence link. A ledger stops the same commitment being added twice. Includes a setup
  mode that configures the rep's sources and task list, or creates one. Use for "set up my daily
  to-do digest", "run my to-do digest", "what did I commit to yesterday", or to change, pause or
  remove the digest.
metadata:
  version: "0.4.0"
  edition: "rep"
  schedule: "Weekdays 08:17 in the rep's time zone (Monday covers from Friday)"
  cron: "CRON_TZ=<rep's TZ> 17 8 * * 1-5"
  model: "standard"
---

# Daily To-Do Digest

Runs under the rep's own accounts, so it only ever reads the rep's calls and mail and writes to the
rep's own list. The rep never has to tick an item the sources already prove done. It reads section 0
of `gtm-rules` for who the rep is if that is filled in; it does not need the second brain.

Two references hold the detail: `references/reconcile-and-dedupe.md` (the ledger, dedupe and
completion rules) and `references/destinations.md` (what each task app can do, and setup when the
rep has none). `scripts/todo_ledger.py` applies those rules.

## Setup mode (once)

1. **Existing digest?** List scheduled tasks. If one named "Daily To-Do Digest" exists, ask whether
   to change, pause or remove it. Never create a second one.
2. **Who they are**: name, work email, IANA time zone (it sets the run time). Take these from
   `gtm-rules` section 0 if filled in, otherwise look them up and confirm.
3. **Call sources**: ask which tools record their calls (any subset of the call recorder, a meeting
   recorder, the dialer; or email only), plus anything to always ignore (senders, domains, meeting types).
4. **Destination and ledger**: ask what they use for to-dos. Follow `references/destinations.md`:
   test what it can do, or offer to create a list if they have none, and never claim a create
   worked without reading it back. Record where the ledger lives. An HTTP endpoint key goes in the
   task's cloud environment as a secret, never in the prompt, and should only reach the rep's list.
5. **Verify every source** with one small read: inbox and **sent** mail for the last day (sent mail
   is what proves items done), one recording search per recorder, a profile call for the rep's member
   or user id. Fix or drop a broken source, with their OK, before scheduling.
6. **Schedule** a task named "Daily To-Do Digest" at the time above, in the cloud with **Require this
   computer** off, failure notifications on, and this prompt filled in. Use the cron with `CRON_TZ`
   in front if your scheduler supports it; otherwise convert to UTC and recheck at daylight-saving changes.

```
Run the daily-todo-digest skill (run mode) with the config below. Unattended: do not ask questions.

DIGEST_CONFIG
name: <full name>
email: <work email>
timezone: <IANA>
call_sources: <comma list, or none>
member_ids: <recorder / dialer ids for this rep>
ignore: <free text, or none>
destination: <connector name, or endpoint URL + secret name>
destination_caps: mark_done=<yes|no> store_evidence=<yes|no>
ledger: <destination | sheet id + tab | none>
```

7. **Test run** now against the last 24 hours, then run it again: the second run must add nothing.
8. **Confirm** run time, sources, where items land, which closings are automatic and which need a
   tick by hand (from step 4), and the task's approval setting: if runs must ask before acting, the
   morning run will stall, so tell them how to allow it to run unattended.

## Run mode

1. **Window**, in the rep's time zone: from 08:17 yesterday (Monday: from 08:17 Friday) to now.
2. **Load the ledger** from where the config says. If it cannot be read, add nothing this run.
   If it comes back empty, read it again; pass `first_run: true` only when it truly has no rows.
3. **Calls** from each configured source where the rep was a speaker, recorder or invitee. Read the
   transcripts; a tool's own action-item list only points to candidates. Merge the same meeting seen
   in two tools (start within 10 minutes, overlapping attendees). Skip calls under 2 minutes and voicemail.
4. **Email**: inbound (excluding promotions, social, forums, automated senders and `ignore`) and sent,
   paging fully; open each candidate thread before judging it.
5. **Extract** to-dos the rep owns and has not done: a commitment they made ("I'll send", "let me
   check"), a direct ask of them, an inbound email awaiting their reply, a deliverable assigned to them
   on a call. Not: what others committed to, FYIs, CCs where someone else owns the ask, anything already
   closed later in the thread or call. When unsure, leave it out. For each, keep the verbatim quote,
   the date it was said, the counterparty's email, 1 to 3 object terms and the fields below.

| field | rule |
|---|---|
| title | Verb first, specific, under 120 characters, for example "Send Acme the security report" |
| for_whom | Person and company, or null |
| due_date | Only if stated or clearly implied; never invented |
| priority | High: due today or overdue, or a customer or prospect waiting. Low: internal, no date. Else Medium |
| source | email or call; "Email: subject" or "Call: title, date"; the thread or timestamp link if the tool gave one |

6. **Find completion evidence** for every open ledger item, per the completion rules in
   `references/reconcile-and-dedupe.md`: sent mail to the counterparty and calls with them since the
   item was created.
7. **Decide**: run `python3 scripts/todo_ledger.py` with today, the ledger, the candidates, the
   evidence, each source's state and the destination's caps. Without a shell, apply the same rules by
   hand and say so in the finish line.
8. **Write**: create each new item with the tag `[td-<id>]` in its title and the line
   `ledger: <key>` last in its notes; close each proved item and add its evidence link where the
   destination can hold one; save the updated ledger. At most 100 items per call. Build payloads in
   a file, never inside a shell string. Validation error: fix and retry once. Auth error: stop, the
   key needs replacing. Network error: retry once after 30 seconds, then stop.
9. **Finish** with: added; closed, each with its evidence link; "Tick these" (proved done, the app
   could not be ticked); "Check these" (possible completions and possible repeats, with both links);
   sources read or failed; and each limitation the script returned.

## If something goes wrong

Section 11 of `gtm-rules` covers sign-ins, empty results, limits and delivery. The problems most likely here:

- **A call source or mail fails.** One "Reconnect <tool>" item, kept open until the tool reads
  again. It is added once per outage.
- **The same to-do keeps coming back.** Check the ledger is being saved after each run; a run that
  cannot save it must say so in its first line.
- **Something was closed that was not done.** Reopen it in the app and set its ledger status to
  open; note the evidence that misled the run in the finish line so `ignore` can be tuned.
- **Too many items, or obvious noise.** Suggest a sender or domain to add to `ignore`, in the finish line.
- **The digest runs at the wrong hour.** The time zone in its task prompt is wrong or missing. Say
  which time zone the run used.

## Guardrails

Writes only to the rep's own list and ledger. Never sends or drafts email, never posts to chat,
never writes to the CRM's deals or contacts. Never closes an item without clear evidence.

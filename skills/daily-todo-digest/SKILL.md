---
name: daily-todo-digest
description: >
  Weekday digest for one rep that reads their last day of calls and email, extracts the to-dos
  they own (commitments they made, direct asks of them, emails awaiting their reply), and writes them
  to their own task list with source links and a stable dedupe key. Includes a setup mode that
  configures the rep's sources and schedules their run. Use for "set up my daily to-do digest",
  "run my to-do digest", "what did I commit to yesterday", or to change, pause or remove the digest.
metadata:
  version: "0.3.0"
  edition: "rep"
  schedule: "Weekdays 08:17 in the rep's time zone (Monday covers from Friday)"
  cron: "CRON_TZ=<rep's TZ> 17 8 * * 1-5"
  model: "standard"
---

# Daily To-Do Digest

Runs under the rep's own accounts, so it only ever reads the rep's calls and mail and writes to the
rep's own list. It reads section 0 of `gtm-rules` for who the rep is if that is filled in; it does
not need the second brain.

## Setup mode (once)

1. **Existing digest?** List scheduled tasks. If one named "Daily To-Do Digest" exists, ask whether
   to change, pause or remove it. Never create a second one.
2. **Who they are**: name, work email, IANA time zone (it sets the run time). Take these from
   `gtm-rules` section 0 if filled in, otherwise look them up and confirm.
3. **Call sources**: ask which tools record their calls (any subset of the call recorder, a meeting
   recorder, the dialer; or email only), plus anything to always ignore (senders, domains, meeting types).
4. **Destination task app**: any task tool with an API or connector (Asana, Todoist, Linear, a
   spreadsheet, the CRM's own task list, or a custom endpoint). Prefer a connector. If it is an HTTP
   endpoint with a personal key, schedule the digest as a Claude Code task instead, store the key as
   an environment variable in its cloud environment, and test it with a harmless ping. Never paste
   the key into a prompt. The key should only be able to add to the rep's own list. The destination
   must let a run search open tasks by text, so the dedupe check in run mode works.
5. **Verify every source** with one small read (mail search for the last day, one recording search per
   recorder, a profile call to save the rep's member or user id). A broken source is fixed or dropped
   with their OK before scheduling.
6. **Schedule** a task named "Daily To-Do Digest" at the time above, in the cloud with **Require this
   computer** off, with failure notifications on, and this prompt filled in. Use the cron with
   `CRON_TZ` in front if your scheduler supports it; otherwise convert to UTC and recheck at
   daylight-saving changes.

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
```

7. **Test run** now against the last 24 hours, and tune `ignore` if the list is noisy.
8. **Confirm** run time, sources, where items land, and the task's approval setting: if runs must
   ask before acting, the morning run will stall, so tell them how to allow it to run unattended.

## Run mode

1. **Window**, in the rep's time zone: from 08:17 yesterday (Monday: from 08:17 Friday) to now.
2. **Calls** from each configured source where the rep was a speaker, recorder or invitee. Read the
   transcripts; a tool's own action-item list only points to candidates. Merge the same meeting seen
   in two tools (start within 10 minutes, overlapping attendees). Skip calls under 2 minutes and voicemail.
3. **Email**: inbound (excluding promotions, social, forums, automated senders and `ignore`) and sent,
   paging fully; open each candidate thread before judging it.
4. **Extract** to-dos the rep owns and has not done: a commitment they made ("I'll send", "let me
   check"), a direct ask of them, an inbound email awaiting their reply, a deliverable assigned to them
   on a call. Not: what others committed to, FYIs, CCs where someone else owns the ask, anything already
   closed later in the thread or call. When unsure, leave it out. Merge duplicates, preferring email as
   the source.
5. **Build each item**:

| field | rule |
|---|---|
| title | Verb first, specific, under 120 characters, for example "Send Acme the security report" |
| for_whom | Person and company, or null |
| due_date | Only if stated or clearly implied; never invented |
| priority | High: due today or overdue, or a customer or prospect waiting. Low: internal, no date. Else Medium |
| source_type / source_label / source_url | email or call; "Email: subject" or "Call: title, date"; the thread or timestamp link if the tool gave one |
| dedupe_key | `<source_type>:<thread or call id>:<3 to 5 word slug of the action>`, built the same way every day, and written as the last line of the task's notes: `dedupe: <key>` |

   A source that failed (auth expired, tool missing) becomes one High item: "Reconnect <tool> so your
   to-do digest can read it", with a dedupe key per day.
6. **Write** to the destination. First search the rep's open tasks for each item's `dedupe: <key>`
   line and skip any item already there; most task apps do not dedupe on their own. Then insert the
   rest, at most 100 items per call. Build the payload in a file, never inside a shell string. Handle:
   success (inserted vs skipped as already present); validation error (fix and
   retry once); auth error (stop, report that the key needs replacing); network error (retry once after
   30 seconds, then stop). No to-dos and no failed sources: write nothing.
7. **Finish** with one line: found, inserted vs skipped, sources read or failed.

## If something goes wrong

Section 11 of `gtm-rules` covers sign-ins, empty results, limits and delivery. The problems most likely here:

- **A call source or mail fails.** Its run mode already turns this into one High item: "Reconnect <tool> so your to-do digest can read it". Keep it that way.
- **The task app rejects the items.** Fix and retry once on a validation error. On an auth error, stop and say the key needs replacing.
- **The digest runs at the wrong hour.** The time zone in its task prompt is wrong or missing. Say which time zone the run used.
- **Too many items, or obvious noise.** Suggest a sender or domain to add to `ignore`, in the finish line.

## Guardrails

Writes only to the rep's own list. Never sends or drafts email, never posts to chat, never writes to
the CRM's deals or contacts.

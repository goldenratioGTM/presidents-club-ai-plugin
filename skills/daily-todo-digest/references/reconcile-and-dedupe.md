# Ledger, dedupe and automatic completion

The digest keeps a **ledger**: every to-do it has ever issued for this person, open or closed. Each
run reconciles open items against the person's sources, then adds only items the ledger has never
seen. `scripts/todo_ledger.py` makes every decision below from a JSON input, so the rules give the
same answer every day. Run it when the run has a shell or code execution; otherwise apply the same
rules by hand and say so in the finish line.

## Item identity

| Field | Rule |
|---|---|
| key | `<source_type>:<thread, call or message id>:<8 hex>`, where the 8 hex are the first 8 of the sha1 of the **verbatim source words** that made the commitment (lower case, each run of anything but a-z and 0-9 turned into one space). Never built from the generated title, so a reworded title keeps its key. |
| id | First 8 hex of the sha1 of the key. Shown as the tag `[td-<id>]` on every item. |
| aliases | Keys of later sightings judged to be the same commitment. A rerun then matches exactly. |
| counterparty_email | The person the to-do is for, from the source headers or attendee list. Never guessed. |
| object_terms | 1 to 3 nouns naming the deliverable ("security report", "SOC 2"). |
| said_on | On each new candidate only: the date the words were written or spoken, from the message or call itself, as YYYY-MM-DD. It tells a new request from an old one read again. |
| kind | commitment, ask, reply (an inbound email awaiting their reply), deliverable, or reconnect. |
| status | open, done, done_unsynced (proved done; the destination could not be ticked), dropped. |
| evidence_url, closed | Set when an item is closed. Kept for 180 days after closing. Open items are never pruned. |

A failed source gets one item per outage, key `system:reconnect:<tool>`, which stays open until the
tool reads again and then closes itself. Never one per day. If the tool breaks again later, that is a
new item.

## Dedupe: checked against the whole ledger, closed items included

In order, first match wins:

1. **Exact**: the key or an alias is already in the ledger, in any status. Skip.
2. **Same source, reworded**: same thread or call, and the object terms overlap by half or more.
   Skip and record the new key as an alias.

   For 1 and 2, when the ledger item is closed and the words are dated on or after the day it closed,
   this may be a new request in an old thread: surface it as ambiguous. Do the same for a reworded
   match to a closed item when said_on is missing.
3. **Same person, another source, within 21 days**: same counterparty (same email, or the same name
   when one side has no email), object terms overlap by 60
   percent or more. If the ledger item is open, skip and alias it. If it is closed, this may be a
   new request: surface it as ambiguous. A partial name ("Dana, Acme" and "Dana Lee, Acme") is also
   ambiguous.
4. **Partly similar** (same source 25 to 50 percent, or same person 40 to 60 percent): do not
   create. List it under "Check these" with both links so the person can add it in one step.
5. Otherwise create it.

Ambiguous candidates are never created and never dropped silently.

## Completion: clear evidence only

Each run, for every open item, look in the configured sources from the item's creation date:

- **Sent mail** to the counterparty: the same thread, or a new message naming the object.
- **Call or meeting transcripts** with the counterparty: the person says it was sent or done, or the
  counterparty confirms they received it.
- **Slack** (where the edition reads it): the person's own reply delivering it.

Describe each piece of evidence with: kind, authored by the person (yes or no), recipient is the
counterparty (yes or no), object match (exact, partial, none), dated after the commitment (yes or
no), link.

| Verdict | When |
|---|---|
| **Done** | Sent message, thread reply, transcript statement or Slack message by the person, or a confirmation from the counterparty; to or from the counterparty; exact object; after the commitment. A `reply` item closes on any reply by the person in that thread. |
| **Possible** | Authored by the person or confirmed, but the object only partly matches or the recipient differs. Stays open. Listed under "Check these" with the link. |
| **Not evidence** | Drafts, scheduled sends not yet sent, a repeated promise ("I'll send it tomorrow"), a calendar invite, anything by someone else, anything dated before the commitment. |

When unsure, leave the item open. A closed item keeps its evidence link in the ledger, and in the
destination where the destination can hold one.

## When something is missing

| Situation | What the run does |
|---|---|
| A source cannot be read | One "Reconnect <tool>" item, kept open until the tool reads again. Items only that source could prove stay open. |
| A source is not configured | Named once in the finish line. Items it would prove stay open. |
| The destination cannot mark tasks done | Item set to done_unsynced in the ledger, so it is never recreated. The summary lists it under "Tick these" with the evidence link for 7 days. The task stays open in the app. |
| The destination cannot hold a link | Closes the task; the link stays in the ledger and in the run summary. |
| The ledger comes back empty | The script refuses it. Read it again. Set `first_run` to true only when it truly has no rows, as on the setup test run. |
| No ledger can be read | Write nothing new. One line: "Ledger unreadable: no items added to avoid duplicates." |

## Migrating from version 1

Version 1 tasks carry a `dedupe: <source>:<id>:<slug>` line. On the first version 2 run, read every
task that has that line, open or done, into the ledger with its old key, title, source and
created date. The same-source rule then matches them. Do not rewrite old tasks.

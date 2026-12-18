# Destinations and where the ledger lives

The ledger has to be readable by a scheduled run with nobody watching. It lives in the destination
when the destination can hold it, otherwise in a ledger sheet the person owns.

## What each destination can do

"Checked" means the capability appears in that connector's published tools, read on 17 Dec 2026.
It was not exercised with a live write. Every capability is confirmed again at setup with one
harmless call on the person's own account, because an admin or a plan can switch tools off.

| Destination | Create the list | Find items, done included | Mark done | Hold the evidence link | Ledger lives in |
|---|---|---|---|---|---|
| Notion database | Checked: create a database with a set schema | Checked: query rows by a "Ledger id" property | Checked: set Status | Checked: "Evidence" URL property | The database |
| Google Sheet | Checked through the Google Drive connector (creates an empty spreadsheet), then the Sheets connector writes the header row. The Sheets connector cannot create a file on its own. | Checked: read the whole tab | Checked: update the Status cell | Checked: Evidence column | The sheet |
| Attio tasks | Nothing to create: every workspace has tasks | Checked, slowly: pages of 10 by assignee and status, no text search; the run reads the ledger line in each task's text | Checked: mark complete | Not possible: a task's text cannot be edited after creation through the connector | A "Ledger" tab in a Google Sheet, or the database or second brain if they have one |
| Slack self-DM (Executive Edition) | Nothing to create | Checked: read their own DM history, 100 messages a page | No edit tool: the run adds a ✅ reaction and a thread reply with the link | Thread reply | A ledger sheet, or the second brain; without either, the last 30 days of the DM (older items can come back) |
| Asana, Todoist, Linear, Microsoft To Do, a custom endpoint | Not checked | Not checked | Not checked | Not checked | Setup tests each column; whatever fails is switched off with the fallback below |

A ledger sheet is a Google Sheet with one tab `Ledger` and these columns, in order:
`id, key, aliases, status, created, closed, kind, title, for_whom, counterparty_email, source_type,
source_id, source_url, object_terms, due_date, priority, evidence_url, dest_ref`. A Notion database
uses the same names as properties, with Status as a status property (Open, Done, Done unsynced,
Dropped) and `evidence_url` and `source_url` as URL properties. Write dates as `YYYY-MM-DD` and lists
(`aliases`, `object_terms`) as one cell separated by `; `. For a reconnect item, `source_id` is the tool.

## Setup: when they have no task destination

1. Ask what they use to track to-dos today. If they name a tool, test the four columns above with
   one harmless call each and record which work.
2. If they use nothing, offer what their connected tools can actually make, in this order, and make
   it only after they say yes:
   - **Notion connected**: a private "To-dos" database with the ledger properties.
   - **Google Drive and Google Sheets connected**: a "To-dos" spreadsheet in their own Drive with the
     ledger columns. It is both the destination and the ledger.
   - **Executive Edition with Slack**: their self-DM, plus a ledger sheet if Drive is connected.
3. If none of those connectors is available, or a create call is refused, do not claim it worked.
   Walk them through it by hand: create a Google Sheet named "To-dos", paste the header row above
   into row 1, then connect Google Drive and Google Sheets in Claude's connector settings (on Team and
   Enterprise an admin may need to add them first), and run setup again. Until then the digest
   delivers into the run's own result and says so in its first line.
4. After creating anything, read it back once and show them the link.

## Capability fallbacks

| Missing capability | Fallback |
|---|---|
| Find items, done included | Keep a ledger sheet. Without one, the digest cannot promise no repeats: say so at setup and in every finish line. |
| Mark done | done_unsynced plus "Tick these" with the evidence link for 7 days. |
| Hold the evidence link | Link in the ledger and the run summary. |
| Create the list | Step 3 above. |

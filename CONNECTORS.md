# Connectors

Every skill in this plugin names a **role** ("the CRM", "the call recorder", "the second brain"),
never a product. Connect any tool that fills the role and the skill works the same way. Record your
choices once in the `gtm-rules` skill (sections 0 and 3), so every routine reads the same answer.

Connect each tool with the rep's own account. On a Team or Enterprise account, a connector your
organization hasn't added may need your Claude admin first. The routines only ever read what that account can see,
and they only act on the rep's own deals, calls and mail.

## Roles

| Role | What the routines need from it | Used by | Common options |
|---|---|---|---|
| **CRM** (required, or a sheet) | The rep's deals with stage, type, owner and close date; companies with a relationship status; people; the member list. Read-only by default. With no CRM, a Google Sheet or a CSV in Google Drive with Companies, People and Deals tabs; some routines run in part or skip, see `skills/gtm-rules/references/crm-sources.md`. | weekly-rep-call-review, quiet-deals-alert, accounts-refresh, exposure-play; daily-todo-digest only if its tasks go to the CRM | Salesforce, HubSpot, Attio (suggested if you have none), Pipedrive, Zoho CRM, Close, Dynamics 365; Google Sheets |
| **Call recorder** (required) | List the rep's recordings in a window, fetch a transcript with speakers, link a recording to a company. | daily-todo-digest, weekly-rep-call-review, accounts-refresh | Gong, Fathom, Zoom, Chorus, Fireflies, Otter, Granola, Attio call recordings, Avoma |
| **Email** (required for three routines) | Search the rep's sent and received mail, read a thread, save a draft. | daily-todo-digest, quiet-deals-alert, exposure-play | Gmail, Outlook / Microsoft 365 |
| **Calendar** (required for one routine) | Meetings held and booked with an account. | quiet-deals-alert | Google Calendar, Outlook |
| **Second brain** (required for four routines) | A private git repo of Markdown that runs clone, read, write and push. | accounts-refresh, competitive-refresh, market-scan, exposure-play (processed list) | A private GitHub repo, written by Claude Code (Claude's GitHub connector only reads). Setup walks you through it |
| **Web search** (required for scans) | Search and fetch public pages with dates. | market-scan, competitive-refresh, exposure-play | Built-in web search |
| **Task app** (required for the to-do digest) | A place to drop the rep's to-dos through an API; to find items including done ones, mark them done and hold a link, so the digest never adds a to-do twice and closes finished ones itself. Setup tests each and can create a list in Notion or Google Sheets if the rep has none; see `skills/daily-todo-digest/references/destinations.md`. | daily-todo-digest | Asana, Todoist, Linear, Microsoft To Do, Notion, the CRM's task list |
| **Docs** (required for the call review) | A private doc the rep owns, for their coaching ledger. | weekly-rep-call-review | Google Docs, Microsoft Word, Notion |
| **Dialer / sales engagement** (optional) | The rep's outbound call recordings; sequence status for a contact; email verification. | weekly-rep-call-review, quiet-deals-alert, exposure-play | Apollo, Outreach, Salesloft, Orum, Nooks, Aircall |
| **Chat tool** (optional) | A DM to the rep themselves; read an internal alerts channel. Without one, each report is the scheduled run's own result. | all, for delivery; market-scan, for alerts; agent-dashboard, to read past reports | Slack, Microsoft Teams, Google Chat |

## Mapping concepts across CRMs

| Concept | Salesforce | HubSpot | Attio | Pipedrive |
|---|---|---|---|---|
| Company relationship (client, former client, prospect) | Account `Type` or a custom status field | Company `lifecyclestage` or a custom property | A select attribute on Companies | Organization label or custom field |
| Deal stage | Opportunity `StageName` | Deal `dealstage` | Deal `stage` | Deal `stage_id` |
| Deal type (new logo, renewal, expansion) | Opportunity `Type` | Deal `dealtype` | A select or multiselect on Deals | Custom field |
| Deal source (first touch, last touch) | `LeadSource` on the Opportunity, or Campaign Influence | Deal `Original source` / custom | Custom attributes on Deals | Custom field |
| Deal owner | `OwnerId` | `hubspot_owner_id` | `owner` | `user_id` |

## Mapping concepts across call recorders

| Concept | Gong | Fathom | Zoom | Attio |
|---|---|---|---|---|
| List calls in a window | `calls` by date range | `list_meetings` with `created_after` | Cloud recordings by date | `search-call-recordings-by-metadata` |
| Transcript | `calls/transcript` | `get_meeting_transcript` | Recording transcript file | `get-call-recording` |
| Link to company | CRM-linked account on the call | Invitee domains | Invitee domains | Linked company on the meeting |

If the recorder cannot link a call to a company, the routines match on attendee email domains
against CRM company domains. Say so in `gtm-rules` so every routine uses the same fallback.

## Permissions for scheduled runs

Scheduled runs have nobody watching. Give each connector the narrowest setting the routine needs:

- CRM: read. Only `exposure-play` in sequence mode writes, and that mode ships off.
- Email: read, plus saving drafts for `exposure-play`. No routine sends email in draft mode.
- Chat tool: posting only to the rep's own DM.
- Docs: edit only the rep's own coaching-ledger doc.
- Task app: add to, search and mark done on the rep's own list.
- Second brain: push.

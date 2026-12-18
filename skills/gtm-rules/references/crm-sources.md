# CRM sources: a connected CRM, Attio, or a sheet

Every routine that needs "the CRM" reads it through section 3 of `gtm-rules`. That section names one
CRM source. This page says how to choose it, what a sheet must hold, and what each routine does
when the source is a sheet.

## 1. Choose the source (setup asks once)

1. **A CRM is already connected.** Use it. Nothing on this page applies.
2. **A CRM exists but is not connected.** Connect it in Claude's connector settings (on Team and
   Enterprise an admin may need to add it first), then run setup again.
3. **No CRM.** Suggest Attio first: its Claude connector reads companies, people, deals and call
   recordings, which covers every routine here. The rep or their admin creates the Attio workspace
   and connects it; no routine creates a CRM account. Until then, or if they prefer, use a sheet.
4. **A sheet**: a Google Sheet with three tabs, `Companies`, `People` and `Deals`, read through the
   Google Sheets connector. A CSV export works when it is uploaded to Google Drive (each file read
   through the Google Drive connector) or imported into the sheet. A CSV on someone's laptop or
   attached to one chat cannot be read by a scheduled run.

Write the choice in section 3: `CRM: sheet <spreadsheet id>` or `CRM: csv <Drive file ids>`.

## 2. What the sheet holds

Header names can differ: setup maps each one below to a header in the sheet and records the map in
section 3. Columns marked required stop the routines that need them when missing; nothing else does.

| Tab | Column | Required for | Maps to |
|---|---|---|---|
| Companies | company_id, name, domain | every CRM routine | company record; domain matches call attendees |
| Companies | status | the side rule (section 1) | company status field |
| Companies | owner_email | whose account it is | account owner |
| Companies | subscription_status, subscription_end | accounts-refresh | subscription record |
| Companies | updated_at | stale checks | last edit |
| People | person_id, company_id, full_name, email | people lookups | person record |
| People | title | exposure-play (draft mode) | job title |
| People | updated_at | stale checks | last edit |
| Deals | deal_id, company_id, name, stage, owner_email | every deal routine | deal record, stage, owner |
| Deals | type | the deal metric rules (section 2) | deal type |
| Deals | amount, close_date, created_at | pipeline and quiet-deal routines | value, close date, created |
| Deals | first_touch_source, last_touch_source | source credit | deal source fields |
| Deals | last_activity_at | quiet deals when mail and calendar cannot show it | last touch |
| Deals | updated_at | stale checks | last edit |
| Stage history (optional tab) | deal_id, stage, entered_at | stage movement and conversion | field history |

Stage names in the sheet must match the stage table in section 3. A stage the table does not list
is reported, never guessed into a bucket.

## 3. Checks every run makes on a sheet

1. **Columns.** Name each required column that is missing and skip only the steps that need it.
2. **Gaps.** Count rows missing a required value (a deal with no stage, owner or company). Leave
   them out of every figure and report the count: "4 deals had no stage and were left out".
3. **Stale rows.** An open deal whose `updated_at` is older than `<30>` days, or a company older than
   `<90>` days, is listed as stale in the report. Without `updated_at`, say once that staleness could
   not be checked.
4. **Broken links.** A deal or person whose `company_id` matches no company is reported.
5. **Never invent.** A missing value is never filled from a call, an email or a guess. Section 2 of
   `gtm-rules` still applies: no figure is printed that the data cannot support.

## 4. What a sheet cannot do

- **Writes.** Routines treat the sheet as read-only, the same as a CRM.
- **Member list.** There is none. Staff are anyone on the company's email domain; deal owners are
  matched by `owner_email`.
- **Synced email and meetings.** A sheet holds no activity. Routines that need it use the connected
  person's own mail and calendar, which show only that person's activity, or skip, as the table says.
- **History.** Without the Stage history tab, stage movement and time in stage are not reported.

## 5. Each routine on a sheet

| Routine | On a sheet | Needs |
|---|---|---|
| weekly-rep-call-review | Runs | Companies (status, domain), Deals |
| quiet-deals-alert | Runs | Deals (stage, owner_email, company_id), People emails; silence measured from the rep's own mail and calendar |
| accounts-refresh | Runs if the subscription columns are filled, otherwise skipped with that reason | Companies (status, subscription_status) |
| exposure-play, draft mode | Runs | Deals at the trigger stage, People with title and email |
| exposure-play, sequence mode | Skipped: it records people and steps in the CRM, and a sheet is read-only | a CRM with write access |
| daily-todo-digest | The CRM task list is not available as a destination; pick another in its setup | none |
| market-scan, competitive-refresh, agent-dashboard | Unaffected | none |

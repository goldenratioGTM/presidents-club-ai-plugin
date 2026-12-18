---
name: gtm-rules
description: >
  Shared rules and configuration for every routine in the President's Club AI Plugin: who the rep is, how to
  tell a client call from a prospect call, how deal metrics may be computed, where the rep's stack
  keeps each thing, where routines may deliver, how the rep's second brain is reached, writing rules
  and what an unattended run does when a source fails. Load this first in any scheduled rep routine,
  and whenever the rep asks to "change my GTM rules", "update my deal stages", "change where my
  reports go", "set up gtm-rules" or "set me up".
metadata:
  version: "0.3.0"
  edition: "rep"
---

# GTM Rules (rep edition)

One copy of the rules every routine in this plugin follows, set up for one rep: an AE or an SDR who
runs these routines on their own calls, deals, email and accounts. A routine's prompt says "load
gtm-rules" and then carries only its own steps. When a rule changes, change it here, once.

If a routine's prompt disagrees with this skill, this skill wins, unless the prompt says it is
deliberately overriding a named rule. The second brain's own `CLAUDE.md` stays authoritative for
vault-only schema (frontmatter, page types, governance).

> **Installer:** every `<ANGLE BRACKET>` value below is the rep's to fill in. Run this skill once
> interactively ("set up gtm-rules"). The assistant asks which routines the rep wants, walks only the
> sections those routines need, looks up what it can in the rep's connected tools, and asks only for
> the rest.

**Where the rep's answers live.** This skill is the template and the rules. The rep's answers never go
into the installed plugin, because a plugin update replaces its files and would wipe them. They live
in two places:

- **Each scheduled task's prompt** carries the settings that one routine needs (section 10 lists
  them), copied in by `schedule-routines`. That is what a run reads first, so a routine runs without
  the second brain unless section 10 says it writes there.
- **`ops/gtm-rules.md` in the second brain** is the full master copy, if the rep has a second brain.
  Saying "update my GTM rules" changes the master copy and then refreshes the affected task prompts.

A run uses the settings in its own prompt, then `ops/gtm-rules.md` for anything the prompt leaves out.
A missing or unfilled setting never stops every routine: section 10 says what happens.

## 0. The rep

Every routine runs for this one person and reads only what they own or attended.

| Field | Value |
|---|---|
| Name | `<full name>` |
| Role | `<AE | SDR | other>` |
| Work email | `<email>` |
| Time zone (IANA) | `<e.g. America/New_York>` |
| CRM member or user id | `<id>` |
| Call recorder user id(s) | `<id per recorder or dialer>` |
| Chat user id (if a chat tool is connected) | `<id, or "none">` |
| Self-DM channel id (found by the setup test post) | `<D... id, or "none">` |
| Manager (name only, for context; routines never write to them) | `<name>` |

**Scope rule.** A deal is the rep's when the CRM deal owner is the rep's member id. A call is the
rep's when the rep was a speaker, the recorder or an invitee. An account is the rep's when the rep
owns its open deal or its subscription in the CRM. Routines never read, count, grade or mention
another rep's calls, deals or email, even when a tool returns them.

## 1. Side of a call (client or prospect)

Client, prospect or former client comes from one field on the CRM company record:
`<COMPANY STATUS FIELD>`. The call itself never decides the side.

| Side | Status values |
|---|---|
| Client | `<e.g. Customer, Partner Customer>` |
| Former client | `<e.g. Churned Customer>` |
| Prospect | `<e.g. Prospect, Disqualified>`, or no status |
| Out of scope | `<e.g. Competitor, Partner, Vendor>` |

A call's side is fixed by the relationship **on the call date**:

- A new-logo discovery, demo or proposal call at a company whose first subscription win came after
  the call is prospect-side.
- A win-back sales call at a former client is prospect-side, labelled "win-back".
- Client motions (check-in, onboarding, training, renewal, support, adoption or expansion working
  sessions, offboarding) at a client, or at a former client inside its subscription, are client-side.
- A cross-sell or new-division sales call at a client stays client-side; say it is an expansion motion.
- **One override.** Live evidence of a subscription (an open renewal or existing-business deal, an
  onboarding or check-in call) at a company the CRM marks Prospect or leaves unset makes the call
  client-side. Report it as a "CRM conflict" naming the company, so the rep can fix the record or
  ask whoever owns it.

Consequences:

- Client and prospect counts are never pooled. A total appears only next to its split.
- Praise on a prospect call is demo reception, never customer proof.
- Churn, renewal, adoption and support findings are client-side by definition. The same words on a
  prospect call describe the prospect's incumbent and are labelled that way.
- Every call-derived example names its side, or says "side not recorded".

## 2. Deal metric rules

A figure that breaks one of these is wrong and does not get printed anywhere.

1. **Split by deal type.** New business types `<e.g. New Logo, New Logo Pilot>` on their own lines,
   always first. Existing-client types `<e.g. Renewal, Expansion, Services>` are reported apart.
   Untyped deals are reported as untyped. Never a rate across types. Never a total without its split.
2. **Source credit reads the deal, never the person.** Only `<DEAL FIRST-TOUCH FIELD>` and
   `<DEAL LAST-TOUCH FIELD>`. Never a lead-source field on the contact joined through the deal's
   people: a contact's source is write-once and stamps itself onto every deal that account ever had,
   renewals included. Neither field set = "unattributed".
3. **Client and prospect never pooled.** Deal side follows its company's status as in section 1. A
   new-logo deal at a former client is a win-back, prospect side of pipeline.
4. **Minimum base.** No rate on fewer than 3 closed deals, and no rate whose own denominator is
   under 3. Print raw counts and say "base too small". One rep's book is small, so expect this often.
5. **Win rate** = won / (won + lost + no decision), with the no-decision count and share printed
   next to it.
6. **Never estimate.** If a figure cannot be computed correctly, say so instead of printing it.

## 3. The rep's stack

Fill this in once. Routines read it instead of carrying their own copies.

**AI plan:** `<Team or Enterprise>`. This plugin supports only those two. `schedule-routines` picks
each task's model from it (section 12).

**CRM:** `<Salesforce | HubSpot | Attio | ... | sheet <spreadsheet id> | csv <Drive file ids>>`. With no
CRM, `references/crm-sources.md` says how to choose (Attio is the suggested CRM), what a Google Sheet
or CSV must hold, the column map to record below, and which routines run, run in part or skip on a
sheet. A run on a sheet makes the checks in its section 3 and reports missing and stale data.

| Concept | Field or id |
|---|---|
| Company status field | `<field>` |
| Deal type field (single or multi-select?) | `<field>` |
| Deal first-touch / last-touch source | `<field>` / `<field>` |
| Deal owner | `<field>` |
| Workspace members / users lookup | `<tool or endpoint>` |
| Record URL pattern | `<e.g. https://app.example.com/deals/{id}>` |
| Subscription record (what marks an active or renewing subscription the rep owns) | `<object, field and values>` |

Deal stages, in order. Mark which count as open pipeline and which are closed:

| Order | Stage name | Stage id | Open / closed won / closed lost / no decision / post-sale |
|---|---|---|---|
| 1 | `<Discovery booked>` | `<id>` | pre-pipeline |
| 2 | `<Qualification>` | `<id>` | open |
| ... | | | |

Open pipeline = orders `<x to y>`. A record is a deal only from order `<x>`.

**What the rep can do in the CRM:** `<read only | can edit own deals | can enroll in sequences>`.
Routines never write to the CRM unless their own prompt names the exact write and this line says
the rep's account is allowed to make it.

**Call recorder:** `<Gong | Fathom | Zoom | ...>`. How to list a window: `<tool>`. How to fetch a
transcript: `<tool>`. How to search by meaning: `<tool or "not available">`. How a call links to a
company: `<linked record | attendee domain match>`.

**Dialer (if any):** `<tool>`. The rep's phone calls live only here: `<yes/no>`.

**Staff roster.** Never hardcode it. Pull the CRM's member list once per run and treat any speaker
on `<@yourdomain.com>` as staff.

**Rate limits and quirks.** `<e.g. one report call at a time, 1 second apart>`.

**Read-only by default.** No routine writes to the CRM unless its own prompt names the exact write.

## 4. Where routines deliver

Everything goes to the rep and only the rep.

| Destination | ID | Use |
|---|---|---|
| Rep's own DM (self-DM in the chat tool) | `<D... channel id from section 0, or "none">` | every routine's report, failures |
| The scheduled run's own result | n/a | used when no chat tool is connected, and always as a copy |
| `<#internal-alerts channel>` (optional) | `<channel id>` | read-only feed for `market-scan`; never post there |

Post by channel id, never by name. A self-DM post goes in by the `D...` id that the setup test post
returned. The posts arrive from the rep's own account, and Slack does not notify anyone about their
own messages, so the rep stars the self-DM and opens it each morning. Never post to a team channel, a manager, a teammate or anyone outside
this table. No routine in this plugin sends email except `exposure-play` in sequence mode, and that
mode ships off.

## 5. Second brain access

Set up with the `second-brain-setup` skill. Then:

1. Attach or clone the repo `<owner>/<repo>`, branch `<main>`: write access if the routine writes,
   read if it only reads. Clone shallow, with a long timeout.
2. Read `CLAUDE.md` first, then `wiki/index.md`, then only the section index under `wiki/indexes/`
   the routine needs. Never bulk-read the vault.
3. Large pages: read and edit only the section you will change. `wiki/log.md` holds the current
   month; read its tail only.
4. Commit only the files you changed:
   `bash scripts/vault_commit.sh "<prefix>: <message> YYYY-MM-DD" <path> <path> ...`
   Never `git add -A`. Prefixes: `ingest:`, `lint:`, `report:`, `query:`, `schema:`, `ops:`.
   If the run has no shell that can push, write the same files through a connected git tool that
   can write files. If neither works, put the page changes in the run's result, say plainly that
   nothing was committed, and do not report the run as a success.
5. Every vault run appends one log entry: `## [YYYY-MM-DD] ingest|lint|query|schema|ops | <Log title>`.
   `agent-dashboard` matches these exact titles, so never reword them:

   | Routine | Log title |
   |---|---|
   | market-scan | Daily market scan |
   | competitive-refresh | Weekly competitive refresh |
   | accounts-refresh | Weekly accounts refresh |
   | exposure-play | Second-buyer play |
   | second-brain-setup | Second brain setup |
6. Governance (hard): no individual names at client or prospect accounts, role only; no deal
   values, pricing, discounts or contract terms; no transcripts.

## 6. The rep's references

List anything more than one routine points at:

- Rep's coaching ledger (a private doc the rep owns, never in the second brain): `<doc id or URL>`
- Customer story catalog: `<URL>`, with which customers may be named to prospects: `<list>`
- Re-engagement play for quiet deals: `<name, sequence link, steps>`
- Second-buyer emails for `exposure-play`: `<approved patterns, or "draft fresh each time">`
- Product lines and modules: `<list>`; retired products never mentioned: `<list>`
- Tools no routine may call: `<e.g. credit-spending enrichment beyond the cap, a retired sending tool>`

### Routine settings

Settings only one routine uses. `schedule-routines` copies a routine's rows into its task prompt.

| Routine | Setting | Value |
|---|---|---|
| quiet-deals-alert | Stages in scope | `<from the solution or demo stage through contract negotiation>` |
| quiet-deals-alert | Silence threshold | `<10>` business days |
| quiet-deals-alert | CRM saved view the rep can open (optional) | `<view name, or none>` |
| exposure-play | Mode | `<draft>` or `<sequence>` (sequence only if section 3 allows enrolling and editing deals) |
| exposure-play | Trigger stage; excluded deal types | `<stage>`; `<types, or none>` |
| exposure-play | Per-run deal cap; credit cap per run | `<5>`; `<n>` |
| exposure-play | Economic-buyer titles, in priority order | `<CFO, COO, VP Finance, ...>` |
| exposure-play | Champion title pattern (never emailed) | `<pattern>` |
| exposure-play | Where figures may come from | `<public sources (e.g. a regulator's register, filings, the company's own site) and CRM fields the emails may cite>` |
| exposure-play | Gap before steps 2 and 3 | `<4>` and `<10>` business days |
| exposure-play | Approved sequence (sequence mode only) | `<name>` |
| market-scan | Scope | kept in the second brain at `wiki/playbooks/Market Scan Operating Notes.md`; setup fills it |
| weekly-rep-call-review | Team daily call-report channel (optional) | `<channel id, or none>` |
| agent-dashboard | Other automations under your name (optional) | `<e.g. Apollo sequences, a Zapier zap, a CRM workflow: name, platform, what it can send>` |

## 7. Writing rules

Every output (chat posts, vault pages, docs, drafts) follows `<YOUR BRAND VOICE SKILL, if any>` and
these defaults. Replace or extend them with your own house rules.

- Quantify, do not dramatize. No hype, no motivational language.
- Lead with the point. Short lines. One idea per bullet.
- Specific subject lines and titles, never clever ones.
- Write for one named person.
- Every claim specific enough to survive a CFO reading it.
- `<Your banned punctuation, phrases and preferred terms>`

## 8. Unattended runs

Scheduled runs have no one watching. Make reasonable calls, state assumptions, never ask
questions. If a source is unreachable after a few attempts, deliver what you can, name the gap,
and never present a figure built on data you could not read. A failed run says it failed: in the
rep's DM or the run's result, one line naming the source and the error. An auth failure never
becomes silence.

## 9. Verify before sending

Every quote verbatim and checked for speaker and company. Every count one you actually made.
Client and prospect never pooled. Deal figures split by type with new business first. Nothing about
another rep. Writing rules applied. Then send.

## 10. What each routine needs

Sections 7, 8 and 9 apply to every routine. "Brain" says what a routine does with the second brain.

| Routine | Settings it needs | Brain | Reads another routine's output |
|---|---|---|---|
| market-scan | 0, 4 (alerts feed, optional), 6 (market-scan scope) | writes | none |
| daily-todo-digest | none (its own task prompt) | none | none |
| weekly-rep-call-review | 0, 1, 2, 3, 4, 6 (coaching ledger; call-report channel) | none | the team's daily call reports, if section 6 names a channel |
| quiet-deals-alert | 0, 1, 2, 3, 4, 6 (re-engagement play; quiet-deals settings) | none | its own message from last week |
| competitive-refresh | 0, 1 | writes | competitor pages made in `second-brain-setup` |
| accounts-refresh | 0, 1, 3 (with the subscription record) | writes | none |
| exposure-play | 0, 1, 3, 4, 6 (second-buyer emails; exposure-play settings) | writes (its processed list) | none |
| agent-dashboard | 0, 3 (plan), 4, 6 (other automations) | reads | every routine, by design |

Before every run, check only this routine's row:

1. **A setting is missing or still a `<placeholder>`.** Name it in the first line of the output and
   skip only the steps that need it. Run everything else. If nothing can run without it, send one
   line naming the missing settings and saying "set up gtm-rules" fills them in.
2. **The routine writes to the second brain and there is none, or it cannot be reached.** Send the
   rep the routine's report as usual and say once that nothing was saved to the second brain and
   why. `exposure-play` is the exception: without its processed list it cannot tell which deals it
   already handled, so it stops and says so rather than draft twice.
3. **Another routine's output is missing.** Name it, carry on with what is there, and never present
   a count as complete when an input was missing.

A routine never stops silently, and one routine's missing setting never stops another routine.

## 11. When something goes wrong

Each routine has its own "If something goes wrong" section for the problems most likely in that
routine. The rules below apply to all of them. Try the fix first. If it does not work, tell the rep
three things: what happened, what was still delivered, and the one step that fixes it. In a run
someone started by asking, ask that one question and carry on. In a scheduled run, never ask: put it
in the failure line from section 8.

1. **A connector is not connected, or its sign-in expired.** The tool errors, asks for a sign-in or
   says access was denied. Try once more, then stop using that source for this run. Name the role
   (CRM, call recorder, chat tool) and the tool, and say that reconnecting it in the app's connector
   settings fixes it. Setup help covers this under "A routine says a connector isn't working".
2. **The account can't read one field, record or channel.** Skip only what was refused, name it, and
   say that whoever runs that tool can grant access. Never reach the same data another way.
3. **It came back empty.** Before saying nothing was found, check the window, the time zone, the
   owner or channel id and the filters once. Then say what was checked, for example "no calls from
   Dec 12 to Dec 13, America/New_York". An empty result is a finding, and a wrong filter looks the same.
4. **Too many results, or the run is running out of time.** Page through to the end. If the run
   cannot finish, deliver what it covered and say how much, for example "38 of 63 deals". Never
   present a partial count as the total.
5. **Rate limits and timeouts.** Wait and retry up to three times, waiting longer each time. Then
   treat the source as unreachable, as section 8 says.
6. **A setting looks wrong rather than missing.** An id that matches nothing, a channel that does not
   exist, a stage name the CRM does not use. Name the setting and its value, skip the steps that need
   it, and say "set up gtm-rules" corrects it. Never guess a replacement.
7. **A post can't be delivered.** Put the whole output in the run's own result, and say in its first
   line where it was meant to go and why that failed. Never post anywhere section 4 does not list.
8. **The second brain can't be saved to.** The push is rejected or the repo can't be reached. Pull,
   apply the change again and push once more. If it still fails, deliver the report as usual and say
   that nothing was saved, with the error. Setup help covers this under "A routine says nothing was
   saved to the second brain".
9. **A second brain file is missing or won't parse.** A page the routine writes to: create it with
   the frontmatter from `ops/page-frontmatter.md` and carry on. A file it only reads: name it and carry
   on without it. Never rewrite a file just to make it parse.
10. **It already ran.** Before writing or posting, look for this run's own log entry, dedupe key or
    post. If the work is already there, say so in one line and do not do it twice.
11. **A run stopped at the usage limit.** The run can't report this itself. When the person asks,
    or `agent-dashboard` finds it, check each task's model against section 12 before suggesting the
    rep ask their admin about usage. Setup help covers this under "I keep hitting my usage limit".
12. **Someone asks why a routine didn't run.** Run `agent-dashboard`, which looks for each
    routine's output, and answer from what it found.

Failures go to the rep's DM, or the run's result when there is no chat tool.

## 12. Which model runs what

Every routine's `model` setting names a tier: light, standard or strong. `schedule-routines` turns
the tier and the plan in section 3 into a model and an effort level for each scheduled task, from
its model table. Use the cheapest model that does the job well. A bigger model uses up the usage
limit faster and gives the same answer on simple work. Scheduled runs draw on the same limit as the
rep's chats.

- Light covers scripts, lookups, counts, table refreshes and the agent dashboard.
- Standard covers summaries and rule-following over CRM, mail, docs and web data. Setup and the
  fix-it prompts in setup help are standard work too.
- Strong is for reading call transcripts to make judgment calls that reach a person, and for
  writing email to a buyer.

1. **Set the model on every scheduled task.** Never leave a task on the app's default model, which
   can be the most expensive one.
2. **Keep effort at the table's level.** Higher effort spends more of the limit and often gives the
   same result.
3. **Interactive work.** A skill can't change the model of the chat it runs in. At the start of
   setup, say once which standard model to pick in the chat's model menu, from the model table in
   `schedule-routines`.
4. **Move one routine up one tier only when its output keeps missing what it should catch.** Record
   it under Overrides with the date and the reason, and move it back when the reason is gone. Never
   move every routine up to fix one.

Overrides:

| Routine | Tier now | Since | Why |
|---|---|---|---|
| none yet | | | |

## Setting this up interactively

When run by the rep rather than a schedule:

1. Confirm the account is on Team or Enterprise, unless section 3 says, and save it there. On any
   other plan, say this plugin isn't supported there and stop. Then say once which model to pick in
   the chat's model menu for setup (the standard row of the model table in `schedule-routines`).
2. Ask which routines the rep wants, then use section 10 to list only the settings those routines
   need that are still unfilled, including their rows in the routine settings table in section 6.
   Skip everything else; it can be filled in later.
3. **CRM source.** If no CRM connector answers, follow section 1 of `references/crm-sources.md`:
   ask what they use, suggest Attio, or map a Google Sheet or a CSV in Drive. With a sheet, read its
   headers, record the column map in section 3, run the section 3 checks once and show the rep
   which routines will run, run in part or skip. Never invent a missing column or value.
   Then look up what you can before asking: the rep's own CRM member id and chat user id by their email,
   the CRM's objects and fields, the company status field and its options, deal stages in order,
   how a subscription is recorded. A rep's CRM account often cannot read field settings. If a lookup
   is refused, say so and ask the rep for the value, or suggest they ask whoever runs the CRM.
4. Ask only for decisions a tool cannot answer: which statuses mean client, which deal types are new
   business, whether reports go to a self-DM or stay in the run's result, what the rep's CRM
   account is allowed to change, and each chosen routine's settings. For `market-scan`, ask for the
   scope (agencies, standards bodies, publications or events) and keep it for the operating notes
   page that `second-brain-setup` writes.
5. **Test the self-DM** if a chat tool is connected and the rep wants reports there. Send one short
   test post to the rep's own DM, record the `D...` channel id it returns in sections 0 and 4, and
   ask the rep to confirm they see it. Tell them their own posts will not notify them, and to star
   the DM. If the post fails, set the DM to "none" and say reports stay in each run's result.
6. Save the answers. Never write them into the installed plugin, which an update replaces. If the
   rep has a second brain, write them to `ops/gtm-rules.md` there and commit it with
   `bash scripts/vault_commit.sh "ops: gtm-rules YYYY-MM-DD" ops/gtm-rules.md`. If not, show the rep
   the filled sections and say that `schedule-routines` copies each routine's settings into its own
   task, so nothing is lost.
7. If routines are already scheduled, refresh the settings block in each affected task's prompt
   (section 10 says which), then tell the rep which tasks changed.
8. **"Set me up" runs the whole setup from here, GitHub last.** After saving, carry on in the same
   chat, one step at a time. First set up the routines that need no second brain
   (`daily-todo-digest`'s setup mode if they chose it, then `schedule-routines` for those), so the rep
   gets their first reports without touching GitHub. Then, only if they chose a routine that reads
   or writes the second brain, offer `second-brain-setup` as an optional next step they can take now
   or later by saying "set up my second brain". End with `agent-dashboard` on request, so the rep
   sees every routine and what it is allowed to do. Say at each step what is left, so the rep never
   has to remember a phrase.

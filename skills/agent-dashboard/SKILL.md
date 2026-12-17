---
name: agent-dashboard
description: >
  One view of every agent working for the rep: this plugin's routines, any other Claude scheduled
  task or Claude Code routine, and other automations under the rep's name (sequences, Zapier zaps,
  CRM workflows). For each: what it does, when it runs, whether its last run left the output it
  should, and what it is allowed to read, write, send or spend. Checks the past week every Monday
  and messages the rep only when something needs them; builds a full page on request. Use for the
  scheduled Monday check, or when the rep asks "show my agents", "show my setup dashboard", "what's
  set up", "is everything working", "what ran this week" or "why didn't <routine> run".
metadata:
  version: "0.3.0"
  edition: "rep"
  schedule: "Mondays 09:07 local, after every Monday routine (checks the last 7 days)"
  cron: "CRON_TZ=<TZ> 7 9 * * 1"
  model: "light"
---

# Agent Dashboard

A run that reports success can produce nothing. This routine looks for the work itself and shows the
rep, in one place, what each agent did and what each is allowed to do. Every value is something read
in this run. Anything that could not be read says **Couldn't check** and what would let it check.
Never fill a gap from memory or from what a setup "should" look like.

Load `gtm-rules` first. Attach the second brain read-only if it exists.

## Modes

| Mode | When | Window | Delivers |
|---|---|---|---|
| Weekly | Scheduled, Mondays | last 7 days | A self-DM message only if something needs the rep; otherwise one line in the run's result |
| On request | The rep asks | last 7 days, unless they name one | The full page and a three-line answer |

## 1. Build the inventory

1. **Plugin routines.** From `gtm-rules` section 10 and each routine skill's `metadata.schedule`.
2. **Other Claude tasks.** If you have a tool that lists scheduled tasks or Claude Code routines,
   list every one: name, the skill its prompt names, schedule, on or off, where it runs, model and
   effort, and run history. A task whose prompt says "Run the <skill-name> skill" is that routine.
   Every other task is an agent too. On request with no such tool, ask once: "Open your scheduled
   tasks and paste each task's name, schedule, model and whether it's on, or say skip." In a
   scheduled run, never ask: mark the schedule **Couldn't check** and use the evidence in step 2.
3. **Other automations under your name.** Each row in the `agent-dashboard` routine setting in
   `gtm-rules` section 6, plus every automation a connected tool lists for the rep (active sequences
   in the engagement tool, zaps, CRM workflows they own). Many platforms keep schedules in UTC: show
   every time in the rep's time zone, after checking the platform's zone against a last-run time.

## 2. Look for each routine's evidence

Match each routine by the skill its task prompt names, never by display name. Log entries match the
exact titles in `gtm-rules` section 5.

| Routine | Log title in `wiki/log.md` | Expected evidence in the window |
|---|---|---|
| market-scan | Daily market scan | `raw/market/YYYY-MM-DD-scan.md`, a log entry and a commit per weekday |
| weekly-rep-call-review | none | A Monday self-DM message or run result, and a new dated row in the coaching ledger |
| quiet-deals-alert | none | A Monday self-DM message or run result, even when no deals are quiet |
| daily-todo-digest | none | Its task's run history, and tasks in the task app whose notes carry a `dedupe:` key dated in the window, or a finish line saying none were found |
| accounts-refresh | Weekly accounts refresh | A log entry and a commit on Tuesday |
| exposure-play | Second-buyer play | A log entry, a commit and new lines in `ops/exposure-play-processed.md` per run; "Off" while it ships off |
| competitive-refresh | Weekly competitive refresh | A log entry and a commit on Monday |

A routine missing from this table is reported as "no check defined", never as passing. Also scan the
log in the window for FAILED, failure, unauthorized, "could not", "push failed", and read the
self-DM for failure lines from `gtm-rules` section 8. A vault routine with a log entry and no commit,
or a commit and no log entry, is **Silent**.

## 3. Give each agent one status

| Status | Means |
|---|---|
| Healthy | Ran in every window it should have and left its evidence |
| Quiet | Ran and said there was nothing to report. Counts as healthy |
| Silent | Reported success but left no evidence. The failure this check exists for |
| Failed | The run errored, or its own message or log says it failed |
| Late | No run in a window it should have run in, and no failure recorded |
| Waiting on you | Stalled for an approval, or a missing setting blocks its main output |
| Off | Turned off. Say "ships off" for `exposure-play` while it is off by design |
| Couldn't check | Nothing readable from here. Say what would let it check |

Record what each agent **can** do: reads, writes, sends (as whom), spends. Compare each task's model
with its tier in the model table in `schedule-routines`: a bigger model is a "needs you" item that
saves usage; a smaller one on a strong routine is a risk to name.

## 4. What needs the rep

One item per problem, worst first: Failed and Silent, then Waiting on you, then Late, then setup gaps
(a chosen routine not scheduled, a missing setting, a missing connector, a model mismatch), then
anything **Couldn't check** that hides a likely problem. Each item gets one fix: a phrase to say
("set up gtm-rules", "schedule my routines"), a `SETUP-HELP.md` heading, or the exact place to click.
If nothing needs the rep, say so. Never invent a problem.

## 5. Deliver

- **Weekly:** only when "needs you" has items, send the self-DM (`gtm-rules` section 4) up to 6
  lines, worst first, each with its fix. Otherwise put one line in the run's result: "N agents
  checked, all healthy".
- **On request:** fill `templates/agent-dashboard.html` by replacing `__DASHBOARD_DATA__` with one
  JSON object (escape `</` as `<\/`), save it as `agent-dashboard.html`, and show it as a page if
  this app can show HTML, otherwise attach it. Add three lines: agents checked, things that need the
  rep, and the first fix. If the page can't be shown or attached, give the same sections as text.

```json
{
  "sample": false,
  "plugin": "President's Club AI Plugin",
  "owner": "<rep's first name>",
  "platform": "<app and surface>",
  "checked_at": "<day, date and time, rep's time zone>",
  "window": "<last 7 days>",
  "needs_you": [{"agent": "<name>", "status": "<status>", "title": "<what>", "fix": "<one line>"}],
  "today": [{"time": "<8:03 AM>", "agent": "<name>", "status": "<status>", "note": "<optional>"}],
  "agents": [{"name": "<plain name>", "kind": "Plugin routines | Other Claude tasks | Other automations",
              "platform": "<Claude scheduled task | Claude Code routine | Apollo | ...>",
              "purpose": "<one line>", "schedule": "<Mondays 8:03 AM>", "status": "<status>",
              "status_note": "<optional>", "last_run": "<date, time and result, or Couldn't check>",
              "evidence": "<what was found, or not>", "can": ["<Read ...>", "<Send ...: off>"],
              "posts_to": "<optional>", "model": "<Claude tasks only>", "missing": ["<setting>"]}],
  "capabilities": [{"label": "Sends outside your DM", "agents": []}, {"label": "Writes to other tools", "agents": []},
                   {"label": "Spends credits or money", "agents": []}, {"label": "Only reads and reports to you", "agents": []}],
  "connections": [{"role": "<role>", "status": "Connected here | Not connected | Couldn't check", "tool": "<if seen>", "used_by": ["<agent>"]}],
  "brain": {"status": "Set up | None | Couldn't check", "where": "<owner/repo>", "note": "<when none>",
            "stored": [{"what": "<section>", "count": 0, "last_saved": "<date>"}]}
}
```

Use plain names, for example "Quiet deals". Map connectors to the roles in `CONNECTORS.md`.
Keep `sample` false.

## 6. Rules

- Read only, everywhere, except the one message. Never change a task, a setting or an automation
  while checking. Fixes are the rep's to run.
- Counts, times and statuses. No names of people at accounts, no deal values, no quotes.
- If one source fails, the dashboard still gets built, with that part **Couldn't check** and the
  error as a "needs you" item.

## If something goes wrong

Section 11 of `gtm-rules` covers sign-ins, empty results, limits and delivery. The problems most likely here:

- **The scheduled task list can't be read.** Build each routine's status from its evidence alone and mark schedule and model **Couldn't check**.
- **Every routine shows no output.** Check the chat tool and second brain connectors first. One broken connector looks like every routine failing.
- **The self-DM post fails.** Put the message in the run's result, with the error in its first line.
- **An automation's platform isn't connected.** Show it as **Couldn't check** and name the connector that would let it check.

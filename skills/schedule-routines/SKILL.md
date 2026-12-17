---
name: schedule-routines
description: >
  Schedules the rep's routines in this plugin as unattended cloud runs: checks prerequisites, picks
  the routines to turn on, creates one scheduled task per routine with a short standard prompt, the
  right model and the connectors it needs, and runs each once to prove it works. Use when the rep
  says "schedule my routines", "turn on my call review", "set up my GTM schedule", "add a routine",
  or "change when a routine runs".
metadata:
  version: "0.3.0"
  edition: "rep"
  platform: "Claude"
---

# Schedule Routines (rep edition, Claude)

Each routine is a skill. A scheduled task is just a schedule, a model, the connectors it may use and
a short prompt that says "load gtm-rules, then run this skill". All the logic stays in the skills, so
changing a routine never means editing its schedule.

## Prerequisites (check, do not assume)

1. The account is on Claude Team or Enterprise, and an admin has turned on **Scheduled tasks** under
   Organization settings > Capabilities > Remote sessions. On Enterprise, the rep's role also needs
   the scheduled-tasks permission. If the option to schedule is missing, point to the setup help
   heading "There's no option to schedule a task".
2. The rep's tools are connected in Claude for the account the routines run as: at least the CRM and
   call recorder, plus email and calendar for the routines that need them (see the table below).
3. The settings each chosen routine needs are filled in (`gtm-rules` section 10 lists them). If not,
   run `gtm-rules` interactively first. Nothing else has to be finished.
4. A second brain is needed only by the routines whose row in `gtm-rules` section 10 says it reads or
   writes there. Offer `second-brain-setup` if the rep picks one of those and has none. The others
   can be scheduled without it.
5. For `daily-todo-digest`: its own setup mode creates its schedule. Run that instead of creating it here.

## Where to schedule

Use Claude's scheduled tasks (the **Scheduled** page in Claude, or describe the task and how often it
should run in any conversation and select **Schedule**). They can use the rep's connectors, skills
and installed plugins. Keep each task in the cloud: do not pick a folder or turn on **Require this
computer**, or the task only runs while the laptop is awake and Claude is open. Set the approval mode
so the task can act without approval, or the first run will stall, and set any connector tool the
routine needs to something other than **Always ask**. Turn on failure notifications.

**Routines that save to the second brain go somewhere else.** A task on the Scheduled page cannot
push to GitHub: Claude's GitHub connector only reads. Every routine whose row in `gtm-rules` section
10 says it writes to the second brain (`exposure-play` included, for its processed list) is created
as a Claude Code scheduled task instead:

1. Check the second brain has this plugin's skills in `.claude/skills/` and that its
   `.claude/skills/VERSION` matches the installed plugin's version (in its `plugin.json`). If not, ask
   the rep to upload the new `presidents-club-ai-plugin-second-brain-starter.zip` as
   `second-brain-setup` describes.
2. Go to claude.ai/code/routines and select **New task**. If a menu offers **Set up manually**,
   pick it.
3. Name the task as in Steps below and paste the standard prompt, with this line added at the end:
   `Work on main. Commit and push with scripts/vault_commit.sh; do not create a branch.`
4. In **Trigger**, choose **Schedule** and set the time from the table below.
5. In **Repository**, pick the second brain. In **Cloud environment**, keep **Default**.
6. Set the model and effort from the model table below. Under **Advanced settings > Connectors**,
   keep only the connectors the routine needs (the table's Needs column) and remove the rest.
7. Select **Create**.

These are Claude Code's cloud scheduled tasks, still marked research preview by Anthropic, on Team
and Enterprise behind the same Scheduled tasks setting. They run with the laptop shut. They see only
the skills committed in the repo they clone, never the plugin installed in the Claude account, which
is why the second brain carries a copy in `.claude/skills/`.

## The standard prompt

```
Run the <skill-name> skill from the presidents-club-ai-plugin plugin for <REP NAME>, <ROLE> at <ORG>.
Fresh session, unattended: make reasonable calls, state assumptions, never ask questions.
Second brain: <where it lives, or "none">.
Load the gtm-rules skill first. This routine's settings, copied from gtm-rules section 10 on <date>:
<only the settings rows this routine's section 10 row lists, with its routine settings rows>
Use these settings first and ops/gtm-rules.md for anything they leave out. If a setting is missing,
follow gtm-rules section 10. If gtm-rules itself cannot be loaded, put one line in this task's result
saying the run could not start and why, and stop. Never run from memory.
```

Keep the first line as written: `agent-dashboard` matches each task by the skill it names. Add only
run-specific overrides below it (for example a different window for a one-off backfill).

## Recommended schedule

Times are the rep's local time. Odd minutes spread load, and no two runs share a minute. The call
review runs before quiet deals so the two messages never list the same deal twice, and the agent
dashboard runs after every Monday routine.

| Routine | Model | When | Cron | Needs | Default |
|---|---|---|---|---|---|
| market-scan | standard | Weekdays 06:31 | `31 6 * * 1-5` | brain, web, chat (read, optional) | on |
| weekly-rep-call-review | strong | Mondays 07:33 | `33 7 * * 1` | recorder, dialer, CRM, ledger doc | on |
| quiet-deals-alert | standard | Mondays 08:03 | `3 8 * * 1` | CRM, email, calendar | on |
| daily-todo-digest | standard | Weekdays 08:17 | `17 8 * * 1-5` | recorder, email, task app | set up by its own setup mode |
| accounts-refresh | standard | Tuesdays 08:29 | `29 8 * * 2` | CRM, recorder, brain | on |
| exposure-play | strong | Weekdays 08:41 | `41 8 * * 1-5` | brain, CRM, web, email drafts | **off** (spends credits; review a first run) |
| competitive-refresh | standard | Mondays 08:53 | `53 8 * * 1` | brain, web | on |
| agent-dashboard | light | Mondays 09:07 | `7 9 * * 1` | scheduled task list, brain (read), chat | on |

Write each cron with the zone in front, `CRON_TZ=<Area/City> <cron>`, if your scheduler supports it;
otherwise convert to UTC and recheck at daylight-saving changes. After the first run, compare its
run time with the rep's clock.

The rep's own chat tool is optional for every routine. Without one, each report is the scheduled
task's own result, which Claude keeps on the Scheduled page.

## Which model each task uses

Set every task's model and effort from its routine's tier (the Model column above) and the plan in
`gtm-rules` section 3. If section 3 has no plan, ask once and save it there.

| Tier | Model and effort |
|---|---|
| light | Haiku, medium effort |
| standard | Sonnet, medium effort |
| strong | Opus, medium effort |

- On the Scheduled page, set the task form's model field; never leave it blank. In
  claude.ai/code/routines, the model selector in the prompt box also sets **Effort**; never leave it
  on **Default**.
- Never schedule Fable. It uses the limit fastest, and a task that runs out of usage skips runs.
- Scheduled runs draw on the same usage limit as the rep's chats. Check usage in Settings after the
  first week, and turn on `exposure-play`, the daily strong routine, last.
- For setup and fix-it chats, Sonnet is enough. Say so at the start.
- Model names change. If the menu doesn't offer a model named here, pick the closest cheaper one it
  does offer and tell the person which. Names as of December 2026.

## Steps

1. Confirm prerequisites and show the rep the table with what you recommend turning on, and why any
   row is off. Ask which to schedule.
2. For each chosen routine: check no task with that name already exists (update rather than
   duplicate); create it with the schedule, model, connectors and standard prompt, and copy in the
   settings that routine's row in `gtm-rules` section 10 lists; name it after the routine with its
   cadence, for example "Weekly call review (Mondays)".
3. **Prove each one.** Run it once, read what it produced (the message, the log entry, the commit),
   and fix anything before the first real morning. A run that reports success and produced nothing
   is the failure mode this plugin is built to catch.
4. For `exposure-play`: create it paused. Tell the rep to run it once by hand first ("run the
   second-buyer play"), read the three drafts it writes, and turn the task on only after that.
5. Run `agent-dashboard` once so the rep sees every new task, then report the schedule back as a
   short list: routine, when it runs, where its output lands.

## If something goes wrong

Section 11 of `gtm-rules` covers sign-ins, empty results, limits and delivery. The problems most likely here:

- **The app refuses to create a task, or a task limit is reached.** Say which routines were scheduled and which were not, and suggest which to run by asking instead.
- **The test run fails.** Leave the task created but say it failed and why, using section 11 of `gtm-rules`. Never call a routine scheduled until its test run worked.
- **A task stops to ask for approval.** Tell the person how to let it run unattended. A morning run that waits for a click never delivers.
- **A run lands at the wrong hour.** The scheduler used UTC. Convert the time and say which zone it now uses.
- **A connector the routine needs is not attached to its task.** Attach it before the test run, or name it in the result.

# Setup help: copy, paste, done

Each problem below has a prompt you can copy and paste, and Claude does the work. A few steps only
you can do, because GitHub or Claude asks the account owner to confirm in the browser. Those are
listed first, as clicks.

Where to paste:

- A **Claude chat** is a new chat on claude.ai or in the Claude app, where this plugin is installed.
- **Claude Code** means claude.ai/code in your browser. Pick your second brain repo before you paste.

## I can't upload the plugin, or its skills don't show up

Only your Claude admin can fix this. Send them this list:

1. Organization settings > Plugins & skills > Policy: turn on **Skills** and **Cloud code execution
   and file creation**. To let members upload plugins themselves, turn on member-created plugins too.
2. Or upload it for you: Organization settings > Plugins & skills > Add > Upload a plugin, pick
   `presidents-club-ai-plugin.zip`, and set access to **Available to install**. One purchase covers
   one named rep, so not Installed by default.
3. Cowork must be on for the organization.

Upload the zip as it came. Don't unzip it first.

## There's no option to schedule a task

Your admin turns on Organization settings > Capabilities > Remote sessions > **Scheduled tasks**. On
Enterprise, your role also needs the scheduled-tasks permission.

## A connector I need isn't in the list

Your organization may allow only connectors an admin has added. Ask your Claude admin to add it,
then connect it under **Customize > Connectors** with your own account.

## claude.ai/code won't open for me

The routines that save to the second brain run in Claude Code on the web. Your admin controls
whether your account can use it. Ask them to turn it on for you, or skip the second brain: the
to-do digest, quiet deals and call review run without it.

## I don't have a GitHub account

Only you can do this, because GitHub asks you to verify your email address and accept its terms.

1. Go to github.com/signup, or choose Continue with Google.
2. Follow the prompts and verify your email.

A free account is enough. GitHub Free includes unlimited private repositories. Then go to the next
problem.

## I don't have a second brain repo yet

Three things only you can click, because GitHub asks the account owner to confirm them:

1. **Make the repo.** On github.com, open the **+** menu at the top right and choose **New
   repository**. Name it `gtm-vault-<your first name>`, choose **Private**, turn **Add README** on,
   and select **Create repository**.
2. **Let Claude write to it.** Open github.com/apps/claude/installations/new, pick your account,
   choose **Only select repositories**, pick the new repo and confirm. If the repo is in your
   company's GitHub organization, this sends a request to the organization's owners; wait for their
   approval.
3. **Drag in the starter.** Double-click `presidents-club-ai-plugin-second-brain-starter.zip` from
   your download. It holds a `claude/skills/` folder (the plugin's skills plus a `VERSION` file) and
   `START HERE.md`. On the repo's page, open **Add file**, choose **Upload files**, drag everything
   from the starter folder onto the page, commit directly to `main`, and select the green commit
   button.

Then paste this in **Claude Code**, with the new repo picked:

```
Read claude/skills/second-brain-setup/SKILL.md and set up my second brain.
```

## My routines that save to the second brain aren't scheduled

Paste this in **Claude Code**, with your second brain repo picked:

```
Read .claude/skills/schedule-routines/SKILL.md. Create a Claude Code scheduled task, as it describes,
for each routine whose row in .claude/skills/gtm-rules/SKILL.md section 10 says it writes to the
second brain and that I have chosen. Use /schedule if you can; if you can't, walk me through
claude.ai/code/routines one screen at a time.
```

## A routine says nothing was saved to the second brain

Paste this in **Claude Code**, with your second brain repo picked:

```
My scheduled routine said nothing was saved to the second brain. Check that this repo has the
plugin's skills in .claude/skills, that scripts/vault_commit.sh is there, and that a test commit to
main pushes. Tell me in plain words what was wrong, fix what you can, and tell me any click only I
can do.
```

Two causes only you can fix:

- The Claude GitHub App isn't on this repo. Open github.com/apps/claude/installations/new and add it.
- Your GitHub connection to Claude Code expired. Open claude.ai/code and approve GitHub again, then
  check at claude.ai/code/routines that each task is still on.

## A routine says a connector isn't working

Only you can reconnect a connector, because the tool asks you to sign in. In Claude, open
**Customize**, then **Connectors**, and select the connector the routine named. If it shows
**Reconnect** or **Connect**, select it and sign in again. Then paste this in a **Claude chat**,
with the routine's first line pasted where shown:

```
My routine reported this: <paste the line>. Check each connector that routine needs with one small
read, tell me in plain words which one still fails and why, then run the routine once now.
```

If only one field or channel was refused, the connector works but your account can't see that part.
Ask whoever runs that tool to give you access.

## A routine ran but I got nothing

Paste this in a **Claude chat**, with the routine's name where shown:

```
Show my agents. Then tell me why <routine name> didn't send me anything on its last run,
and the one step that fixes it.
```

## I keep hitting my usage limit

Paste this in a **Claude chat**:

```
Read the schedule-routines skill's model table and gtm-rules section 12. Check the model and effort
on each of my scheduled tasks against them, list any that run on a bigger model than their tier
needs, and tell me exactly what to change on each task's page.
```

## A routine says a setting is missing

Paste this in a **Claude chat**, with the routine's first line pasted where shown:

```
My routine reported this: <paste the line>. Fill in that setting with gtm-rules, then update the
settings block in that routine's scheduled task so the next run has it.
```

## A scheduled routine is stuck waiting for me

Open the task on the Scheduled page in Claude, or at claude.ai/code/routines for a routine that
saves to the second brain. Approve the waiting step, then paste this in a **Claude chat**:

```
My scheduled routine stopped to ask for approval. Read the schedule-routines skill and tell me which
setting to change so it runs without stopping, one step at a time.
```

## The routines post to my Slack DM, but Slack never tells me

The routines post through your own Slack account, and Slack never notifies you about your own
messages. Star your self-DM and open it first each morning. If nothing arrives there at all, paste
this in a **Claude chat**:

```
Read gtm-rules sections 0 and 4. Send one test post to my own Slack DM, record the D... channel id
it returns, and update the settings block in each of my scheduled tasks that posts to me.
```

## I updated the plugin

Upload the new `presidents-club-ai-plugin-second-brain-starter.zip` to your repo the same way as
before, then paste this in **Claude Code**, with the repo picked:

```
Update my second brain skills: replace .claude/skills with the uploaded claude/skills folder, remove
the uploaded copy, and commit to main.
```

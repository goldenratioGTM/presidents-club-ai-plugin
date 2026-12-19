# President's Club AI Plugin

Seven routines for one AE or SDR, written as Claude skills, plus four setup and check skills. They
read your own calls, deals, email and accounts on a schedule and hand you what to do next: your
to-dos from yesterday's calls, your quiet deals, a second buyer on your single-threaded deals, a
weekly review of your calls, one page per account, competitor changes and market changes.

Everything goes to you and only you. No routine posts to a team channel, messages your manager or
reads a teammate's deals.

**For Claude Team and Enterprise accounts only.** Your organization's Claude admin turns on a few
settings before you start (step 2 below).

## What's inside

| Skill | When it runs | What you get |
|---|---|---|
| `market-scan` | Weekdays, 6:31 AM | A dated digest of the market or regulatory changes your buyers care about |
| `weekly-rep-call-review` | Mondays, 7:33 AM | One private coaching message on last week's calls, graded on the rubric for each call type |
| `quiet-deals-alert` | Mondays, 8:03 AM | Your late-stage deals with no reply in 10+ business days, what changed since last week, and a next step for each |
| `daily-todo-digest` | Weekdays, 8:17 AM | To-dos you promised on yesterday's calls and email, in your task app; ones your sent mail or calls show done are closed for you, with the link |
| `accounts-refresh` | Tuesdays, 8:29 AM | One high-level page per account in your book |
| `exposure-play` | Weekdays, 8:41 AM (ships off) | Three drafted emails to the economic buyer on each single-threaded demo-stage deal |
| `competitive-refresh` | Mondays, 8:53 AM | Competitor pages updated when pricing, positioning or ownership changes |
| `agent-dashboard` | Mondays, 9:07 AM, and on request | Every routine and automation working for you: what it did, what it can do, what needs you |
| `gtm-rules` | Setup | Who you are, your CRM fields and stages, and the rules every routine follows |
| `second-brain-setup` | Setup | Your private notes repo on GitHub |
| `schedule-routines` | Setup | Turns the routines on as scheduled tasks and runs each once to check it |

Times are your own time zone.

## Install

1. **Download two files** from the
   [latest release](https://github.com/goldenratioGTM/presidents-club-ai-plugin/releases/latest): `presidents-club-ai-plugin.zip` (the plugin)
   and `presidents-club-ai-plugin-second-brain-starter.zip` (only for routines that save notes). Use these, not the
   green **Code** button's zip, which is laid out differently.
2. **Ask your Claude admin (an Owner) to turn on these settings** in Organization settings:
   - **Plugins & skills > Policy:** Skills, and Cloud code execution and file creation.
   - **Capabilities > Remote sessions:** Scheduled tasks. On Enterprise, your role also needs the
     scheduled-tasks permission.
   - **Cowork**, if your organization has it off.
   - The connectors you need (`CONNECTORS.md`), if your organization only allows connectors an
     admin has added.
3. **Install the plugin** for yourself at **Customize > Plugins > Add > Upload plugin** and pick
   `presidents-club-ai-plugin.zip` (keep it zipped). This works if your admin allows members to
   upload plugins. If not, your admin uploads it at **Organization settings > Plugins & skills > Add
   > Upload a plugin** and sets it to **Available to install**, so each rep who wants it installs it
   and runs their own setup. Menu names vary a little between accounts.
4. **Connect your tools** in Claude (see `CONNECTORS.md`): CRM and call recorder at minimum.
5. **Say "set me up".** Claude asks which routines you want, reads what it can from your CRM and
   asks only what it can't. It sends one test message to your own Slack DM, if you use Slack.
   Routines that need no GitHub go first, so your first reports arrive on day one. GitHub comes
   later and only if you want the routines that save notes: say "set up my second brain" and Claude
   walks you through a free account, a private repo and one drag-in upload of
   `presidents-club-ai-plugin-second-brain-starter.zip`. It schedules your picks and runs each one
   once.

`daily-todo-digest`, `quiet-deals-alert` and `weekly-rep-call-review` need no second brain. Your
answers never go into the plugin itself, so an update never wipes them.

**Your own Slack DM won't notify you.** The routines post through your own Slack account, and Slack
never notifies you about your own messages. Star your self-DM and open it each morning.

If a step goes wrong, `SETUP-HELP.md` has a prompt to copy for each problem, so Claude fixes it for you.

## Install from GitHub (for an organization)

Most people should use the zip above. If your Claude Owner prefers to sync plugins from GitHub, Claude
accepts only private or internal repositories, so your organization needs its own private copy.

1. Your admin turns on the settings in step 2 above.
2. Copy this repository into a new private one at github.com/new/import. A fork won't work, because a
   fork of a public repository is public too.
3. Your Claude Owner goes to **Organization settings > Plugins & skills > Add > Sync from GitHub**,
   connects GitHub, picks the private copy, and installs the Claude GitHub app on it if asked.
4. Set the plugin to **Available to install**.

A private copy does not update itself. When a new release comes out, copy the new version into it. The
second-brain starter still comes as a zip, on the release page.

## The second-buyer play

`exposure-play` ships off. In its default draft mode it finds the economic buyer, writes three short
emails built only on figures from the sources you allow, and saves them as drafts in your mailbox.
It sends nothing and writes nothing to the CRM. Email verification can spend enrichment credits, so
set a cap. A sequence mode enrolls the buyer in an approved sequence instead, and only runs if your
CRM account is allowed to enroll contacts and edit your deals.

## Data

The routines read your CRM, call recorder, email and calendar through the connectors you add, using
your own access. They write only to your task app, your email drafts, your own chat DM, your private
coaching-ledger doc and your second brain repo. Sequence mode, which ships off, also enrolls buyers
in a sequence that emails them. The second brain never holds transcripts, names of people at your
accounts, deal values, pricing or your coaching. This plugin stores nothing itself.

Free to use, edit and share. Not for resale. See `LICENSE`.

Made by Golden Ratio GTM.

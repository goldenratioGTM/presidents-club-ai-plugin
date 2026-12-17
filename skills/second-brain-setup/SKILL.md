---
name: second-brain-setup
description: >
  Sets up the rep's second brain that the routines read and write: a private GitHub repository
  of Markdown, set up step by step for someone who has never used GitHub. Creates the
  folder schema, the CLAUDE.md operating rules, frontmatter and naming conventions, the commit script
  and the governance rules, then checks that a scheduled run can clone, write and push. Use when the
  rep says "set up my second brain", "set up the vault", "create my account wiki", or before scheduling any routine that writes to the vault.
metadata:
  version: "0.3.0"
  edition: "rep"
---

# Second Brain Setup (rep edition)

The second brain is a folder of plain Markdown under git. Routines run in the cloud, clone it,
read the few pages they need, write what they learned, and push. The rep reads it on github.com. The pattern: **raw sources are immutable, the wiki is
agent-owned, `CLAUDE.md` is the schema.**

Four routines write to it: `accounts-refresh` (account pages), `competitive-refresh` (competitor
pages), `market-scan` (market or regulatory pages) and `exposure-play` (its processed list in
`ops/`). `agent-dashboard` reads it. The other routines do not need it.

## How it works in Claude

Claude's own GitHub connector only reads. The part of Claude that can write to a repo on a schedule
is Claude Code on the web (claude.ai/code). Before starting, ask the rep to open claude.ai/code. If it
doesn't open for them, their admin controls access to it on their Team or Enterprise account, and
they should ask the admin before going on. The steps below set it up. Nothing here needs the rep to
type a command.

## Choose a host

In Claude, ask two questions before anything is created.

**1. "Does your company allow you to keep notes derived from customer calls and CRM records in a
repo you create?"** The vault holds no names, figures or transcripts, but it is still derived from
company data. If the answer is no or unsure, stop and tell the rep to check with their manager or
whoever owns the CRM before going on. Do not create the repo until they confirm.

**2. "Where should the vault live?"**

| Option | Pick it when | Notes |
|---|---|---|
| **Private repo in your company's GitHub organization** (recommended) | Your company has one and lets you create repos | Survives a laptop change and stays with company data. Scheduled runs attach and push without anyone's laptop being awake. |
| Private repo in your own GitHub account | Your company has approved it and has no org you can use | Same layout. If you change jobs, the vault holds your old employer's derived data: archive or hand it over, do not take it with you. |

## Steps

### 1. Get a GitHub account and a private repo

Walk the rep through it one step at a time, and wait for each step to be done before the next. Ask
first whether they already have a GitHub account; skip what they have.

1. **Account.** Go to github.com/signup, or choose Continue with Google, and follow the prompts.
   GitHub asks them to verify their email address. A free account is enough: GitHub Free includes
   unlimited private repositories.
2. **Private repo.** On github.com, open the **+** menu at the top right and choose **New
   repository**. Name it, for example `gtm-vault-<first name>`. Under visibility choose
   **Private**. Turn **Add README** on. Select **Create repository**. Ask them to paste the repo's
   address back to you.
3. **Let Claude write to it.** Open the Claude GitHub App installation page,
   github.com/apps/claude/installations/new, pick their account, choose to install it on **only
   select repositories**, pick the new repo, and confirm. Claude Code can work in a private repo only
   when this app is installed on it. On a repo in a company GitHub organization, GitHub sends the
   install to the organization's owners as a request; the rep waits for their approval before step 5.
4. **Link Claude Code once.** Open claude.ai/code while signed in to Claude and approve the GitHub
   authorization it asks for.

5. **Drag in the starter.** Their download included
   `presidents-club-ai-plugin-second-brain-starter.zip`, which holds `claude/skills/` (this plugin's
   skills plus a `VERSION` file) and `START HERE.md`. Ask them to double-click it so it opens into a
   folder, open the new repo on github.com, open the **Add file** menu above the file list and choose
   **Upload files**. They drag everything inside the starter folder onto the
   page, choose to commit directly to the `main` branch, and select the green commit button.
6. **Finish in Claude Code.** Ask them to open claude.ai/code, pick the new repo, and send this
   message: `Read claude/skills/second-brain-setup/SKILL.md and set up my second brain.` The rest of
   this skill runs there, because a Claude Code session on the repo can write to it and a normal
   chat cannot.

If their company has a GitHub organization they can use, the repo can live there instead (see the
table above). Steps 2 to 4 are the same with the organization picked as the owner.

## In the Claude Code session on the repo

Everything from here runs in that session, on `main`, without creating a branch. This session cannot
see the chat, so first confirm in one line that the rep has their company's OK to keep these notes.

### 2. Lay down the schema

First move the uploaded `claude/` folder to `.claude/` (the starter uses a visible name so it can be
dragged in from a Mac or Windows folder). Then copy the contents of
`.claude/skills/second-brain-setup/templates/` into the repo root, and move `page-frontmatter.md`
into `ops/`:

```
CLAUDE.md                     schema and operating rules (fill in the placeholders)
scripts/vault_commit.sh       commit named paths, push, rebase and retry
raw/                          immutable sources, one dated file per run
  market/  competitors/
wiki/                         agent-owned pages
  index.md                    short top index linking the section indexes
  indexes/                    one "<Section> Index.md" per section, one line per page
  accounts/  competitors/  regulatory/  playbooks/
  playbooks/archive/          dated pages rolled off large living pages
  log.md                      append-only log, current month only
  log-archive/                previous months, "Log YYYY-MM.md"
reports/                      run outputs, no frontmatter needed
ops/
  gtm-rules.md                the rep's filled-in settings (master copy)
  page-frontmatter.md         frontmatter every wiki page carries
  exposure-play-processed.md  deals the second-buyer play has handled (record ids only)
.obsidian/                    optional: shared Obsidian settings
.gitignore
```

Create each empty folder with a `.gitkeep`. Seed `wiki/index.md`, `wiki/log.md`, one index per
section, `wiki/playbooks/Market Scan Operating Notes.md` and `ops/exposure-play-processed.md` from
the templates. Rename `templates/gitignore` to `.gitignore`.

The plugin's skills now sit in `.claude/skills/`. Claude Code scheduled runs load the skills committed
to the repo they clone, so this is how a run that saves to the second brain finds `gtm-rules` and its
own steps. After a plugin update, the rep uploads the new starter the same way and says "update my
second brain skills" in Claude Code: replace `.claude/skills/` with the uploaded `claude/skills/`,
remove the uploaded copy, and commit.

### 3. Fill in CLAUDE.md

Walk the placeholders in `templates/CLAUDE.md` with the rep. The ones that matter most:

- **Company context**: what you sell, to whom, your category, your main competitors (section 6).
  Create one page per main competitor in `wiki/competitors/` so `competitive-refresh` has pages to check.
- **Side rule**: point at `gtm-rules` section 1 so the vault and the routines use one definition.
- **Naming rules**: which names may appear on which surface (section 5.3). The default is strict:
  client and prospect individuals never, company names permitted, staff names permitted but never
  with performance language.
- **Consent** (section 5.7): who at the company confirmed the rep may use recorded calls for these
  notes, and when. Do not read calls into the vault until this is written down.

Then fill the Scope section of `wiki/playbooks/Market Scan Operating Notes.md` with the market-scan
scope the rep gave during `gtm-rules` setup, or ask for it now if they chose `market-scan`.

### 4. Reading it (optional)

The rep can read every page on github.com, in the repo's file list. Nothing else is needed.

### 5. Prove a routine can write

Run a smoke test the same way a scheduled run will: in a Claude Code session on this repo
(claude.ai/code, pick the repo). A normal chat cannot push.

1. Clone the repo shallow and stay on `main`; do not create a branch.
2. Append a log entry: `## [YYYY-MM-DD] schema | Second brain setup`, listing what was created.
3. `bash scripts/vault_commit.sh "schema: second brain setup YYYY-MM-DD" wiki/log.md`
4. Read the commit back from the remote. If the push fails, fix access now, before the first
   scheduled run.

### 6. Save the settings here

Write the second brain's location, branch and commit command into section 5 of `ops/gtm-rules.md`. If
`gtm-rules` was already filled in, save the whole filled-in copy to `ops/gtm-rules.md` now, so the
master copy lives in the second brain and never in the installed plugin. Commit it with
`bash scripts/vault_commit.sh "ops: gtm-rules YYYY-MM-DD" ops/gtm-rules.md`.

## How routines use the vault

- **Read order**: `CLAUDE.md`, then `wiki/index.md`, then the one section index the job needs, then
  only the pages it touches. Never bulk-read.
- **Ingest** (what the refresh and scan routines do): file the source to `raw/` where the routine
  says to, update the pages it touches, update the section index, append to the log, commit the
  named paths.
- **Query**: answer from the index and pages with citations; if outside research was needed and the
  answer is reusable, file it back as an ingest.
- **Lint**: this edition has no lint routine. Once a month, ask "check my vault" and the assistant
  can look for missing frontmatter, orphan pages and pages untouched for 90 days, and propose fixes
  in `reports/` without applying them.

## File naming and frontmatter

- Wiki filenames are Title Case matching the page title, so `[[wikilinks]]` resolve.
- Raw and report files are dated: `YYYY-MM-DD-<slug>.md`.
- Every wiki page carries the frontmatter in `templates/page-frontmatter.md`.
- Link generously; orphan pages are hard to find.
- Plain Markdown, YAML frontmatter, wikilinks and Obsidian callouts only. Nothing that breaks in a
  plain-text editor.

## Governance (hard rules, copy into CLAUDE.md)

1. **Raw records never enter the vault**: no transcripts or excerpts, no individual names, emails,
   phone numbers or titles bound to a named account, no contracts, pricing, discounts or deal
   values, no personnel or performance records (the rep's own coaching ledger included).
2. **Derived intelligence is admissible** when it is de-identified, pattern-level (recurred across
   accounts, or stands alone as a competitor, gap or regulatory point), a pointer rather than a copy
   (the CRM and recorder stay the system of record), and leak-safe (would survive a competitor
   reading it).
3. **Extraction is gated**: before writing, reject anything containing an email, a phone number, an
   account-linked figure or a person's name matched against the CRM contact roster pulled at run
   time. Rejected items are logged with a reason, never silently omitted.
4. **Provenance and expiry**: derived facts carry their source and date range; pages untouched for
   90 days are stale candidates.
5. **No wrong numbers anywhere.** A wrong figure is corrected in place, even in `raw/`, with a
   `> [!warning] Corrected` banner. Never estimate a replacement.
6. **Consent**: record in CLAUDE.md who confirmed that recorded calls may be used for these notes,
   and when. Do not ingest calls until this is written down.

## Known failure modes

- **Two runs push at once.** The commit script rebases and retries; never replace it with
  `git add -A && git push`.
- **The log grows without bound.** Rotate monthly to `wiki/log-archive/`; large living pages roll
  dated sections to `wiki/playbooks/archive/`.
- **A vault write step fails silently and the routine still reports success.** Every vault routine
  ends by printing the commit SHA. If there is no SHA, the run did not write, and its report says so.

## If something goes wrong

Section 11 of `gtm-rules` covers sign-ins, empty results, limits and delivery. The problems most likely here:

- **The person has no GitHub account or repo yet.** Point to the matching problem in setup help, which walks through the clicks only they can do.
- **The smoke-test commit doesn't push.** Check that the Claude GitHub App is on this repo and that GitHub is linked in Claude Code. Those two cause nearly every failure here.
- **The starter wasn't uploaded, or was uploaded into a subfolder.** Look for `claude/skills` and `claude/skills/VERSION` at the repo's top level, and say exactly where they should be.
- **The Claude GitHub App install is waiting on an organization owner.** Nothing can push until they approve it. Say who to ask, or offer a repo in the rep's own account if the company allows it.

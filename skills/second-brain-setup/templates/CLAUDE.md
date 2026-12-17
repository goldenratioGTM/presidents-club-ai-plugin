# <REP NAME>'s GTM Vault: Schema and Operating Rules

An agent-maintained knowledge vault for one rep at <ORG>. Raw sources are immutable, the wiki is
agent-owned, this file is the schema. The rep reads it on github.com (or in Obsidian); the
assistant writes it.

**Read order for every session: this file, then `wiki/index.md`, then only the section index under
`wiki/indexes/` the task needs. Never bulk-read the vault.**

## 1. Layers

- `raw/`: immutable sources. Read, never edit or delete, with one exception: a wrong figure is
  corrected in place with a `> [!warning] Corrected` banner. No wrong number stays anywhere.
  - `raw/market/`: one dated market or regulatory scan digest per run
  - `raw/competitors/`: clipped competitor pages and review-site extracts
- `wiki/`: agent-owned pages. The rep directs changes through the assistant.
  - `accounts/`: one page per account in the rep's book
  - `competitors/`, `regulatory/` (standing market or regulatory topics), `playbooks/`
  - `index.md` (short) and `indexes/<Section> Index.md` (one line per page)
  - `log.md` (current month, append-only) and `log-archive/`
  - `playbooks/archive/`: dated sections rolled off large living pages
- `reports/`: run outputs, no frontmatter.
- `ops/gtm-rules.md`: the rep's filled-in settings, the master copy.
- `ops/page-frontmatter.md`: the frontmatter every wiki page carries.
- `ops/exposure-play-processed.md`: deals the second-buyer play has handled, record ids only.
- `scripts/vault_commit.sh`: the only way runs commit.

## 2. Frontmatter

See `ops/page-frontmatter.md`. All base fields are required on every wiki page.

## 3. Markdown conventions

- `[[Wikilinks]]` between pages; link generously.
- Filenames Title Case matching the page title.
- External claims cite inline: `([Source, YYYY-MM-DD](url))`.
- Plain YAML, standard Markdown, wikilinks, Obsidian callouts. Nothing proprietary.
- Prose follows the writing rules in `gtm-rules` section 7.

## 4. Operations

### Ingest
1. Read the new source in `raw/` (or the research just done).
2. Read `wiki/index.md` and the relevant section index; list the existing pages the source touches.
3. Update those pages: integrate facts, newer dated sources win, add the source to `sources`, bump
   `date_updated`.
4. Update the section index and append to the log.
5. Commit only the changed paths with `scripts/vault_commit.sh`.

### Client and prospect separation
The side rule lives in `gtm-rules` section 1. Every account page carries `relationship`, every
count is split client and prospect, every call-derived example names its side, every playbook
carries `audience`.

### Query
Answer from the index and pages, citing pages and their sources. Check the vault before
researching from scratch. File reusable answers back as an ingest, logged as `query`.

### Log format
```
## [YYYY-MM-DD] ingest|query|lint|schema|ops | <Log title from gtm-rules section 5>
- what changed, which pages, from which source. Any assumption made without asking.
```

## 5. Governance (hard rules)

### 5.1 Raw records never enter the vault
No transcripts or excerpts, no individual names, emails, phone numbers or titles bound to a named
account, no contracts, account pricing, discounts or deal values, no personnel or performance
records, the rep's own coaching included. Absolute. No other section overrides it.

### 5.2 Derived intelligence is admissible
When it is de-identified, pattern-level or inherently generalizable, a pointer not a copy, and
leak-safe. Admissible: competitor mentions and displacement reasons, objection patterns and what
resolved them, industry pain points, product gaps, buying-process mechanics, renewal, expansion
and churn patterns, adoption friction. Inadmissible even after abstraction: ticket-level support
detail, anything about an individual's employment or performance, named-account commercial terms,
anything from a conversation the customer asked not be reused.

### 5.3 Naming rules
| Surface | Client and prospect companies | Their individuals | Your staff | Competitors |
|---|---|---|---|---|
| `wiki/` | <Permitted / archetype only> | Never. Role only. | <Permitted, never with performance language> | Named |
| `wiki/log.md`, `reports/` | Permitted for auditability | Never | Named | Named |

### 5.4 Extraction is gated
Deterministic check before writing: reject emails, phone numbers, account-linked figures, and
names matched against the CRM contact roster pulled at run time. Rejected items are logged with a
reason. Preserve hedges as hedges, mark which side of the call a quote came from, assert no
ranking the speaker did not make.

### 5.5 Provenance and expiry
Derived facts carry their source and date range. Unobserved for a year: removal candidate.

### 5.6 Process
Only the assistant writes to `wiki/`. Every write session ends with a commit. Raw files are immutable.

### 5.7 Consent
Use of recorded client and prospect calls for these notes was confirmed by <NAME, ROLE> on <DATE>.
Company approval to keep this vault in <REPO LOCATION> was confirmed by <NAME, ROLE> on <DATE>.

## 6. Company context the agent needs

- What we sell: <one paragraph>
- Category we compete in and how we describe it: <...>
- Primary buyers: <roles>. Secondary: <roles>.
- Main competitors: <list, each with a page in wiki/competitors/>
- Our differentiator, and the dimension competitors are measured on: <...>
- Sales motion: <deal size bands, cycle length, typical stakeholders>
- Product lines and modules: <list>

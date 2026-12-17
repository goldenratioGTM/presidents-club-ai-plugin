# Wiki page frontmatter

Required on every page under `wiki/`. Saying "check my vault" lists pages missing a field.

```yaml
---
type: account | competitor | regulatory-topic | playbook | system
title: Human-readable page title (matches the filename)
tags: [lowercase-kebab, 2-6 items]
date_created: YYYY-MM-DD
date_updated: YYYY-MM-DD        # bump on every edit
owner: GTM
sources:                        # raw files or URLs the page was built from
  - raw/market/YYYY-MM-DD-scan.md
  - https://example.com/page
status: draft | reviewed | stale
---
```

Extra fields by type:

| Type | Extra required fields |
|---|---|
| account | `relationship: client | prospect | former-client`, `crm_company_status: "<value>"`, exactly one side tag (`client`, `prospect` or `former-client`). First line under the frontmatter: `> [!info] Relationship: <Client|Prospect|Former client>` |
| regulatory-topic | `client_calls`, `prospect_calls` (counts kept split, never one total) |
| playbook | `audience: prospect | client | both | internal`, with a matching line at the top |

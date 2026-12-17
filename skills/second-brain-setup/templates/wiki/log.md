# Log

Append-only, current month. On the first run of a month, move the previous month unchanged to
`wiki/log-archive/Log YYYY-MM.md`. Read only the tail.

Format:

    ## [YYYY-MM-DD] ingest|query|lint|schema|ops | <Log title from gtm-rules section 5>
    - what changed, which pages, from which source. Any assumption made without asking.

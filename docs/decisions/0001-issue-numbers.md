# 0001 - Per-project issue numbers

## Status
Accepted

## Decision
Issues get a per-project sequential `number` (WEB-1, WEB-2 ...), computed as
MAX(number)+1 for the project on insert.

## Consequences
Numbers are stable and human-friendly; a unique (project_id, number) constraint
could be added if concurrent inserts become frequent.

# issuehub

A project and issue tracker: projects with members, issues with status/priority,
labels, milestones, comments, attachments, watchers, issue links, time tracking
and an activity log. A kanban board, issue list and dashboard.

## Stack
Python + Flask, SQLite. A 14-table relational schema is applied via per-table SQL
migrations (`db/migrations/`). The data layer in `lib/issuehub.py` uses stdlib
`sqlite3` and is unit tested.

## Run

    pip install flask
    python scripts/seed.py
    python app.py            # http://localhost:5000

## Test

    python test_issuehub.py

## Docs
`docs/architecture.md`, `docs/schema.md`, `docs/migrations.md`, `docs/spec.md`,
`docs/testing.md`, `docs/api.md` and the ADR in `docs/decisions/`.

## Screenshots

| Dashboard | Board |
| --- | --- |
| ![dashboard](docs/screenshots/dashboard.png) | ![board](docs/screenshots/board.png) |

| Issues | Issue |
| --- | --- |
| ![issues](docs/screenshots/issues.png) | ![issue](docs/screenshots/issue.png) |

| Milestones |
| --- |
| ![milestones](docs/screenshots/milestones.png) |

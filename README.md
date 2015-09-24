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

| Dashboard | Kanban board |
|-----------|--------------|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Board](docs/screenshots/board.png) |

| Issue list | Issue detail |
|------------|--------------|
| ![Issues](docs/screenshots/issues.png) | ![Issue](docs/screenshots/issue.png) |

| Milestones | Database schema (14 tables) |
|------------|------------------------------|
| ![Milestones](docs/screenshots/milestones.png) | ![ER diagram](docs/screenshots/er-diagram.png) |

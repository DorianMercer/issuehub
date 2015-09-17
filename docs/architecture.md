# Architecture

```
db/migrations/   per-table SQL migrations (schema source of truth)
lib/issuehub.py  sqlite3 data layer (applies migrations, all queries), tested
app.py           Flask routes: dashboard, board, issues, issue, milestones
templates/       Jinja views; static/style.css the UI
scripts/seed.py  sample data; test_issuehub.py data-layer tests
```

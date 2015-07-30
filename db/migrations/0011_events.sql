CREATE TABLE events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  issue_id INTEGER REFERENCES issues(id),
  actor_id INTEGER REFERENCES users(id),
  kind TEXT NOT NULL,
  detail TEXT,
  at TEXT NOT NULL
);

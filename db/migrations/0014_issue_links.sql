CREATE TABLE issue_links (
  issue_id INTEGER NOT NULL REFERENCES issues(id),
  target_id INTEGER NOT NULL REFERENCES issues(id),
  kind TEXT NOT NULL DEFAULT 'relates_to',
  PRIMARY KEY (issue_id, target_id, kind)
);

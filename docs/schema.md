# Database schema (14 tables)

users, projects, project_members (M:N), milestones, labels, issues,
issue_labels (M:N), comments, attachments, watchers (M:N), events, notifications,
issue_links, time_entries. See `docs/screenshots/er-diagram.png`.

Issues belong to a project and carry status/priority enums, a reporter and an
assignee, an optional milestone, labels (M:N), comments, attachments, watchers
(M:N), links to other issues and time entries; all changes append to `events`.

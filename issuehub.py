import sqlite3
import os
import datetime

STATUSES = ['open', 'in_progress', 'review', 'done', 'closed']
PRIORITIES = ['low', 'medium', 'high', 'urgent']


def _migrations_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, 'db', 'migrations'),
                 os.path.join(here, '..', 'db', 'migrations')):
        if os.path.isdir(cand):
            return cand
    return os.path.join(here, 'db', 'migrations')


def connect(path=':memory:'):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    mdir = _migrations_dir()
    for name in sorted(os.listdir(mdir)):
        if name.endswith('.sql'):
            with open(os.path.join(mdir, name)) as fh:
                conn.executescript(fh.read())
    conn.commit()
    return conn


def _now():
    return datetime.datetime(2015, 6, 1, 12, 0, 0).isoformat(' ')


def add_user(conn, name, email, role='member'):
    cur = conn.execute("INSERT INTO users (name, email, role) VALUES (?, ?, ?)",
                       (name, email, role))
    conn.commit()
    return cur.lastrowid


def get_user(conn, user_id):
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return dict(row) if row else None


def add_project(conn, key, name, description=''):
    cur = conn.execute("INSERT INTO projects (key, name, description, created_at) VALUES (?, ?, ?, ?)",
                       (key, name, description, _now()))
    conn.commit()
    return cur.lastrowid


def list_projects(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM projects ORDER BY name")]


def add_member(conn, project_id, user_id, role='developer'):
    conn.execute("INSERT OR REPLACE INTO project_members (project_id, user_id, role) VALUES (?, ?, ?)",
                 (project_id, user_id, role))
    conn.commit()


def project_members(conn, project_id):
    rows = conn.execute(
        "SELECT u.*, pm.role AS project_role FROM project_members pm "
        "JOIN users u ON u.id = pm.user_id WHERE pm.project_id = ? ORDER BY u.name", (project_id,))
    return [dict(r) for r in rows]


def add_milestone(conn, project_id, title, due_on=None):
    cur = conn.execute("INSERT INTO milestones (project_id, title, due_on) VALUES (?, ?, ?)",
                       (project_id, title, due_on))
    conn.commit()
    return cur.lastrowid


def milestone_progress(conn, milestone_id):
    row = conn.execute(
        "SELECT COUNT(*) AS total, SUM(CASE WHEN status IN ('done','closed') THEN 1 ELSE 0 END) AS done "
        "FROM issues WHERE milestone_id = ?", (milestone_id,)).fetchone()
    total = row['total'] or 0
    done = row['done'] or 0
    return {'total': total, 'done': done, 'pct': (round(done * 100.0 / total) if total else 0)}


def create_issue(conn, project_id, title, body='', reporter_id=None,
                 priority='medium', assignee_id=None, milestone_id=None):
    row = conn.execute("SELECT COALESCE(MAX(number), 0) AS m FROM issues WHERE project_id = ?",
                       (project_id,)).fetchone()
    number = row['m'] + 1
    cur = conn.execute(
        "INSERT INTO issues (project_id, number, title, body, status, priority, reporter_id, "
        "assignee_id, milestone_id, created_at, updated_at) "
        "VALUES (?, ?, ?, ?, 'open', ?, ?, ?, ?, ?, ?)",
        (project_id, number, title, body, priority, reporter_id, assignee_id, milestone_id, _now(), _now()))
    conn.commit()
    return cur.lastrowid


def get_issue(conn, issue_id):
    row = conn.execute("SELECT * FROM issues WHERE id = ?", (issue_id,)).fetchone()
    return dict(row) if row else None


def list_issues(conn, project_id, status=None, assignee_id=None):
    sql = ("SELECT i.*, u.name AS assignee FROM issues i "
           "LEFT JOIN users u ON u.id = i.assignee_id WHERE i.project_id = ?")
    params = [project_id]
    if status:
        sql += " AND i.status = ?"
        params.append(status)
    if assignee_id:
        sql += " AND i.assignee_id = ?"
        params.append(assignee_id)
    sql += " ORDER BY i.number DESC"
    return [dict(r) for r in conn.execute(sql, params)]


def add_label(conn, project_id, name, color='#888888'):
    cur = conn.execute("INSERT INTO labels (project_id, name, color) VALUES (?, ?, ?)",
                       (project_id, name, color))
    conn.commit()
    return cur.lastrowid


def label_issue(conn, issue_id, label_id):
    conn.execute("INSERT OR IGNORE INTO issue_labels (issue_id, label_id) VALUES (?, ?)",
                 (issue_id, label_id))
    conn.commit()


def issue_labels(conn, issue_id):
    rows = conn.execute(
        "SELECT l.* FROM issue_labels il JOIN labels l ON l.id = il.label_id WHERE il.issue_id = ?",
        (issue_id,))
    return [dict(r) for r in rows]


def update_status(conn, issue_id, status):
    if status not in STATUSES:
        raise ValueError("invalid status")
    conn.execute("UPDATE issues SET status = ?, updated_at = ? WHERE id = ?", (status, _now(), issue_id))
    conn.commit()


def assign(conn, issue_id, user_id):
    conn.execute("UPDATE issues SET assignee_id = ?, updated_at = ? WHERE id = ?", (user_id, _now(), issue_id))
    conn.commit()


def add_comment(conn, issue_id, author_id, body):
    cur = conn.execute("INSERT INTO comments (issue_id, author_id, body, created_at) VALUES (?, ?, ?, ?)",
                       (issue_id, author_id, body, _now()))
    conn.commit()
    return cur.lastrowid


def comments_for(conn, issue_id):
    rows = conn.execute(
        "SELECT c.*, u.name AS author FROM comments c LEFT JOIN users u ON u.id = c.author_id "
        "WHERE c.issue_id = ? ORDER BY c.id", (issue_id,))
    return [dict(r) for r in rows]


def add_attachment(conn, issue_id, filename, size):
    cur = conn.execute("INSERT INTO attachments (issue_id, filename, size) VALUES (?, ?, ?)",
                       (issue_id, filename, size))
    conn.commit()
    return cur.lastrowid


def attachments_for(conn, issue_id):
    return [dict(r) for r in conn.execute("SELECT * FROM attachments WHERE issue_id = ?", (issue_id,))]


def watch(conn, issue_id, user_id):
    conn.execute("INSERT OR IGNORE INTO watchers (issue_id, user_id) VALUES (?, ?)", (issue_id, user_id))
    conn.commit()


def watchers_for(conn, issue_id):
    rows = conn.execute(
        "SELECT u.* FROM watchers w JOIN users u ON u.id = w.user_id WHERE w.issue_id = ?", (issue_id,))
    return [dict(r) for r in rows]


def log_event(conn, issue_id, actor_id, kind, detail=''):
    conn.execute("INSERT INTO events (issue_id, actor_id, kind, detail, at) VALUES (?, ?, ?, ?, ?)",
                 (issue_id, actor_id, kind, detail, _now()))
    conn.commit()


def recent_events(conn, limit=20):
    rows = conn.execute(
        "SELECT e.*, u.name AS actor FROM events e LEFT JOIN users u ON u.id = e.actor_id "
        "ORDER BY e.id DESC LIMIT ?", (limit,))
    return [dict(r) for r in rows]


def board(conn, project_id):
    cols = {}
    for status in ['open', 'in_progress', 'review', 'done']:
        cols[status] = list_issues(conn, project_id, status=status)
    return cols


def search_issues(conn, project_id, query):
    like = '%' + query + '%'
    rows = conn.execute(
        "SELECT * FROM issues WHERE project_id = ? AND (title LIKE ? OR body LIKE ?) ORDER BY number DESC",
        (project_id, like, like))
    return [dict(r) for r in rows]


def stats(conn, project_id):
    def one(sql, params=()):
        return conn.execute(sql, params).fetchone()[0]
    return {
        'total': one("SELECT COUNT(*) FROM issues WHERE project_id = ?", (project_id,)),
        'open': one("SELECT COUNT(*) FROM issues WHERE project_id = ? AND status NOT IN ('done','closed')", (project_id,)),
        'in_progress': one("SELECT COUNT(*) FROM issues WHERE project_id = ? AND status = 'in_progress'", (project_id,)),
        'done': one("SELECT COUNT(*) FROM issues WHERE project_id = ? AND status IN ('done','closed')", (project_id,)),
        'urgent': one("SELECT COUNT(*) FROM issues WHERE project_id = ? AND priority = 'urgent' AND status NOT IN ('done','closed')", (project_id,)),
    }


def notify(conn, user_id, issue_id, message):
    cur = conn.execute(
        "INSERT INTO notifications (user_id, issue_id, message, read, created_at) VALUES (?, ?, ?, 0, ?)",
        (user_id, issue_id, message, _now()))
    conn.commit()
    return cur.lastrowid


def user_notifications(conn, user_id):
    return [dict(r) for r in conn.execute(
        "SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC", (user_id,))]


def link_issues(conn, issue_id, target_id, kind='relates_to'):
    conn.execute("INSERT OR IGNORE INTO issue_links (issue_id, target_id, kind) VALUES (?, ?, ?)",
                 (issue_id, target_id, kind))
    conn.commit()


def links_for(conn, issue_id):
    rows = conn.execute(
        "SELECT il.kind, i.id, i.number, i.title FROM issue_links il "
        "JOIN issues i ON i.id = il.target_id WHERE il.issue_id = ?", (issue_id,))
    return [dict(r) for r in rows]


def log_time(conn, issue_id, user_id, minutes):
    conn.execute("INSERT INTO time_entries (issue_id, user_id, minutes, logged_at) VALUES (?, ?, ?, ?)",
                 (issue_id, user_id, minutes, _now()))
    conn.commit()


def time_for(conn, issue_id):
    return conn.execute("SELECT COALESCE(SUM(minutes), 0) AS m FROM time_entries WHERE issue_id = ?",
                        (issue_id,)).fetchone()['m']


def save_view(conn, project_id, name, filter_json):
    cur = conn.execute("INSERT INTO saved_views (project_id, name, filter_json, created_at) VALUES (?, ?, ?, ?)",
                       (project_id, name, filter_json, _now()))
    conn.commit()
    return cur.lastrowid


def list_views(conn, project_id):
    return [dict(r) for r in conn.execute(
        "SELECT * FROM saved_views WHERE project_id = ? ORDER BY name", (project_id,))]


def burndown(conn, milestone_id):
    rows = conn.execute(
        "SELECT substr(updated_at, 1, 10) AS day, COUNT(*) AS closed FROM issues "
        "WHERE milestone_id = ? AND status IN ('done', 'closed') GROUP BY day ORDER BY day",
        (milestone_id,))
    return [dict(r) for r in rows]

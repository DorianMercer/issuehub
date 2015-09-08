from flask import Flask, render_template, request
from lib import issuehub

app = Flask(__name__)
DB = 'instance/issuehub.db'
PROJECT = 1


def db():
    return issuehub.connect(DB)


@app.route('/')
def dashboard():
    conn = db()
    ctx = dict(stats=issuehub.stats(conn, PROJECT), events=issuehub.recent_events(conn, 8))
    conn.close()
    return render_template('dashboard.html', **ctx)


@app.route('/board')
def board():
    conn = db()
    cols = issuehub.board(conn, PROJECT)
    conn.close()
    return render_template('board.html', cols=cols)


@app.route('/issues')
def issues():
    conn = db()
    rows = issuehub.list_issues(conn, PROJECT, status=request.args.get('status'))
    conn.close()
    return render_template('issues.html', issues=rows)


@app.route('/issues/<int:issue_id>')
def issue(issue_id):
    conn = db()
    ctx = dict(issue=issuehub.get_issue(conn, issue_id),
               labels=issuehub.issue_labels(conn, issue_id),
               comments=issuehub.comments_for(conn, issue_id),
               watchers=issuehub.watchers_for(conn, issue_id))
    conn.close()
    return render_template('issue.html', **ctx)


@app.route('/milestones')
def milestones():
    conn = db()
    rows = [dict(m, progress=issuehub.milestone_progress(conn, m['id']))
            for m in conn.execute("SELECT * FROM milestones WHERE project_id = ?", (PROJECT,))]
    conn.close()
    return render_template('milestones.html', milestones=rows)


if __name__ == '__main__':
    app.run(debug=True)

import issuehub


def check(cond, msg):
    if not cond:
        print("FAIL: " + msg)
        raise SystemExit(1)


conn = issuehub.connect()
alice = issuehub.add_user(conn, 'Alice', 'alice@example.com', 'admin')
bob = issuehub.add_user(conn, 'Bob', 'bob@example.com')
proj = issuehub.add_project(conn, 'WEB', 'Website')
issuehub.add_member(conn, proj, alice, 'lead')
issuehub.add_member(conn, proj, bob, 'developer')
check(len(issuehub.project_members(conn, proj)) == 2, 'two members')
ms = issuehub.add_milestone(conn, proj, 'v1.0', '2015-09-01')
check(issuehub.milestone_progress(conn, ms)['total'] == 0, 'empty milestone')
bug = issuehub.add_label(conn, proj, 'bug', '#d64545')
i1 = issuehub.create_issue(conn, proj, 'Login is broken', 'steps...', reporter_id=alice, priority='high', milestone_id=ms)
i2 = issuehub.create_issue(conn, proj, 'Add dark mode', reporter_id=bob, priority='low')
check(issuehub.get_issue(conn, i1)['number'] == 1, 'first issue number')
check(issuehub.get_issue(conn, i2)['number'] == 2, 'second issue number')
check(len(issuehub.list_issues(conn, proj)) == 2, 'list issues')
issuehub.label_issue(conn, i1, bug)
check(len(issuehub.issue_labels(conn, i1)) == 1, 'issue has a label')
issuehub.assign(conn, i1, bob)
issuehub.update_status(conn, i1, 'in_progress')
check(issuehub.get_issue(conn, i1)['status'] == 'in_progress', 'status updated')
check(issuehub.list_issues(conn, proj, assignee_id=bob)[0]['id'] == i1, 'filter by assignee')
issuehub.add_comment(conn, i1, bob, 'on it')
check(len(issuehub.comments_for(conn, i1)) == 1, 'comment added')
issuehub.add_attachment(conn, i1, 'screenshot.png', 20480)
check(len(issuehub.attachments_for(conn, i1)) == 1, 'attachment added')
issuehub.watch(conn, i1, alice)
issuehub.watch(conn, i1, alice)
check(len(issuehub.watchers_for(conn, i1)) == 1, 'watch is idempotent')
print("all tests passed")

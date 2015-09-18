import os
from lib import issuehub

os.makedirs('instance', exist_ok=True)
conn = issuehub.connect('instance/issuehub.db')
alice = issuehub.add_user(conn, 'Alice', 'alice@example.com', 'admin')
bob = issuehub.add_user(conn, 'Bob', 'bob@example.com')
proj = issuehub.add_project(conn, 'WEB', 'Website')
issuehub.add_member(conn, proj, alice, 'lead')
ms = issuehub.add_milestone(conn, proj, 'v1.0', '2015-09-01')
bug = issuehub.add_label(conn, proj, 'bug', '#d64545')
i = issuehub.create_issue(conn, proj, 'Login is broken', reporter_id=alice, priority='high', milestone_id=ms)
issuehub.label_issue(conn, i, bug)
print('seeded instance/issuehub.db')

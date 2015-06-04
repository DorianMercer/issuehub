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
print("all tests passed")

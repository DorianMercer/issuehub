# Runbook

## Restore
Replace `instance/issuehub.db` from backup and restart.

## Re-apply schema
Migrations run on connect; delete the db and re-seed for a clean slate.

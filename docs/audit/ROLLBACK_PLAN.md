# Rollback decision and rehearsal

- [x] A local SQLite rehearsal migrated the baseline, wrote a synthetic upload, verified candidate migration compatibility, wrote a second upload, reopened with the baseline and verified both records. This used a shared local runtime and a disposable database. No production rollback was performed.
- [ ] Before release the release manager must identify prior healthy Render and Vercel deploys, preserve the signed mobile build and record environment versions. The DBA owns recovery. Security and privacy leads must approve handling exposed data. Named owners remain unassigned.
- [ ] Stop promotion for broken login or filing, permission regressions, data loss, exposure, elevated errors, severe latency or missing evidence. Preserve logs privately and restrict writes if needed under incident authorization.
- [ ] With approval, restore the known-good frontend deployment and compatible API deployment through provider rollback controls. Avoid reverting privacy fixes without containment. Check trusted origins, migration compatibility, /healthz, /readyz and synthetic login, tracking and media. Mobile client rollback requires distribution approval.
- [ ] Restore data only into a separate database, reconcile all newer writes, validate a cutover plan and obtain authorization before switching. Never use a destructive restore on the active database.

Local source recovery without changing the current checkout, from the repo root, uses an unused destination.

~~~sh
git worktree add --detach ../civic-baseline 6c81637d5f95084a021eb4768a9eab0c69fd6ca2
~~~

See [restore commands](BACKUP_AND_RESTORE.md). Provider rollback IDs and access were not verified. Do not assume the baseline is the current production version.

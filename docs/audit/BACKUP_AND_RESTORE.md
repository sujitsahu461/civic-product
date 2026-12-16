# Backup and restore

- [x] tools/postgres_smoke.py initializes a scratch loopback cluster with a temporary password, migrates an empty application database, inserts synthetic HostedUpload bytes, runs pg_dump -Fc, restores to a different empty database with pg_restore --exit-on-error, checks migrations and compares bytes. This verifies mechanics only.
- [ ] BLOCKED for release. DBA to record provider snapshot ID, branch, encryption, access list, retention, time of recovery point and a successful isolated restore. Check uploads separately for filesystem or object storage deployments. Preserve encrypted environment configuration and build identifiers outside Git.
- [ ] Obtain agreed recovery point and recovery time objectives from the service owner. Measure elapsed restore and lost-write interval in staging. No contractual targets were supplied.

Run from an isolated checkout with Nginx, PostgreSQL 18, Python dependencies, requests, cryptography and services/common importable. Use a throwaway environment with no real provider credentials.

~~~powershell
python tools/postgres_smoke.py $NginxExe $PostgresBin
~~~

For an authorized backup use separate libpq service profiles and a protected encrypted destination. Confirm the restore profile references a newly created empty database on an isolated cluster. Use an approved credential store. Do not put passwords on the command line.

~~~sh
pg_dump --dbname=service=civic_source --format=custom --file=release.dump
pg_restore --list release.dump > release.contents
pg_restore --exit-on-error --no-owner --dbname=service=civic_restore release.dump
~~~

Configure the candidate to use only the isolated target, verify migrate --check, compare counts, relationships, checksums and representative signed uploads, and verify no outbound messages. Failure means a release hold. A successful dump alone is insufficient.

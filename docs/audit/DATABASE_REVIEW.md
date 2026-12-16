# Database and consistency

- [x] Django detected no migration drift. The change contains no migration. PostgreSQL 18 tests, fresh migrations, repeat split import and a separate database restore passed. See [recovery](BACKUP_AND_RESTORE.md).
- [x] Complaint model uses unique public UUID and tracking code. A unique constraint remains the final arbiter of simultaneous writes. The existing standalone index on the unique tracking field needs an execution-plan review before removal. No indexes were dropped.
- [x] Dashboard aggregation uses filtered Count over the already scoped queryset. Lists join feedback and prefetch images and attachments. Five-record query bounds are tested in test_dashboard_query_budget.
- [x] Asia/Kolkata display setting, timezone-aware timestamps and default DRF page size 20 are configured. Audit page size is 25, capped at 100. Notification list is limited to 50. Confirm local-day reporting expectations because the summary computes midnight from timezone.now().
- [x] Hosted uploads serialize capacity checks with PostgreSQL advisory locking. Current storage is limited to 100 MiB total. A signed link may be shared while valid. Production capacity, retention and malware processing are NOT VERIFIED.
- [ ] The citizen FK cascades on deletion. Assigned authority uses SET_NULL. Suspension is distinct from erasure. Review deletion across audit, backups, drafts and copies before approving any deletion request.
- [ ] Confirm Neon grants, pooling endpoint, peak connection budget, slow queries and rollback plans for historical migrations. Render uses TLS, CONN_MAX_AGE=0 and disabled server-side cursors. No production plan or grant inspection was performed.
- [ ] Verify duplicate prevention under interrupted mobile retry and concurrent submissions. A unique reference does not guarantee business idempotency.

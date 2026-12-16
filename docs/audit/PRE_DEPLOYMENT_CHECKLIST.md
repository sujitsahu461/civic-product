# Release gates

- [x] Source recovery and candidate isolated build, lint, type checks and regressions. See [evidence](BUILD_AND_TEST_REPORT.md).
- [x] Local schema validation, synthetic restore and source reversal. See [database](DATABASE_REVIEW.md) and [rollback](ROLLBACK_PLAN.md).
- [ ] BLOCKED by P1 findings in [register](REMAINING_ISSUES.md).
- [ ] Confirm real host HTTPS, renewal, DNS, exact CORS and CSRF origins, headers, redirects, signed media access, database role and secret versions.
- [ ] Approve MFA, identity verification, password recovery and incident handling. Recheck dependencies and review each unresolved risk.
- [ ] Approve notices, retention, processor terms, accessibility and hosting. Verify owner contacts.
- [ ] Verify production backup evidence, restore timing, artifact rollback, migrations and named decision maker.
- [ ] Run CI on a protected staging commit. Verify container images if selected, native builds, cross-browser end-to-end journeys and the supported language matrix.
- [ ] Confirm service metrics, alerts, on-call rotation, performance, sitemap and crawler behavior. Record release artifact IDs, approvals and explicit deployment authority.

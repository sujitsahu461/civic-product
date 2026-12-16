# Post-release evidence log

BLOCKED until an approved release. All intervals are pending. Record UTC start/end, release ID, observer and evidence links for each interval.

- [ ] First 15 minutes. Verify versions, health, database readiness, HTTPS, headers, redirects, homepage, dashboard, static files, authentication, API, critical filing and tracking, error logs and rollback availability.
- [ ] First hour. Review availability, 4xx and 5xx trends, API latency, CPU, memory, database connections and query timing, sign-in failures, notifications, scheduled work, browser errors and security alerts. Compare with baseline and review rollback triggers.
- [ ] First 24 hours. Verify storage, backups, queue delivery, critical flow completion, incidents, user reports, privacy alerts, analytics accuracy if enabled, crawler configuration and client performance.
- [ ] First week. Review uptime, errors, field vitals where available, indexing, crawl failures, broken links, accessibility feedback, costs, database growth, restore history, security notifications and outstanding compliance actions. Publish a stability report and maintenance backlog only after the observation window.

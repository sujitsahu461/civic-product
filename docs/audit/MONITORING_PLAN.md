# Monitoring plan

No monitors were enabled. Assign an on-call engineer, privacy contact, DBA and release manager. Route test alerts to an approved private channel before release. Verify the receiver acknowledges a simulated outage.

| Signal | Operator response |
|---|---|
| External homepage, /healthz and /readyz | Distinguish process failure from database failure. Compare host events and release IDs. Escalate sustained outage immediately. |
| API 4xx, 5xx, latency, CORS, sign-in failure and filing completion | Compare to staged traffic baseline by route template and client build. Investigate abrupt change. Block promotion on broken critical journeys. |
| CPU, memory, PostgreSQL connections, slow queries, quota, backup age | Review capacity against approved budgets. Alert before storage exhaustion and on any missed backup. |
| Email, notifications, refresh errors, outbox age and replay | Check approved mail sink and queue consumers, guard duplicate processing and escalate failed delivery. |
| Browser exceptions, mobile crashes, LCP, INP, CLS, indexing | Separate synthetic and consented field metrics. Investigate browser and release-specific differences. |

Never send request bodies, full URLs, identity details, precise locations, signed links or tokens into alert labels. Confirm log retention, access and geographical requirements. Operator must approve thresholds, cadence and incident contacts. See [post-release checks](POST_DEPLOYMENT_CHECKLIST.md).

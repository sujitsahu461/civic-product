# Functional verification

| Journey | Evidence | Limits |
|---|---|---|
| Registration, authentication, profiles, token claims and recovery | Django and service suites, synthetic gateway login and sign-out | Real mailbox, verification, MFA and session expiry in a client pending |
| Guest report, photo, tracking, officer assignment and access boundaries | tools/smoke_test_services.py via Nginx, owner and stranger API tests on both databases | Physical camera, large media and mobile retries pending |
| Status, notes, notifications, feedback, audit | Gateway script checks transitions, inbox, rating and outbox visibility. Tests also cover migrated records after repeat import. | Production scheduling, delivery provider and dead-letter alerts pending |
| Public web | tools/web_smoke.py checks /, /login/citizen, /signup/citizen, /track, /citizen/submit, /map, /reset-password, two protected redirects and a missing path | Offline browser test uses intercepted API responses. It checks rendering, not form completion against a real backend. |
| Super admin | Synthetic role shell, audit populated, empty and offline, Escape, successful and unavailable readiness responses | End-to-end privileged operations and large exports pending |
| Mobile | 13 Vitest checks, TS and bundle generation | Device, permissions, deep links, screen rotation and offline replay remain unverified |

- [x] Static comparison of literal web navigation targets to declared routes found no unmatched paths. Two broken signup fragments were addressed separately.
- [ ] For each unchecked [route](ROUTE_INVENTORY.md) exercise authorized and denied roles, keyboard, back, forward, reload, empty data, timeouts, invalid input, duplicate submission, persistence, filters, pagination and localized copy. Record build, browser, width, expected and actual result. Use synthetic identities and a mail sink.
- [ ] Verify deployment-specific media links, cross-origin cookies, denial and recovery on a real mobile network. No real notifications or payments were initiated.

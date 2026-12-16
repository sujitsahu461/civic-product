# Repair run - 15 December 2026

Started from clean main de683b4a05529ec72ce8f03235a9db4e029d0c87 on repair/civicsetu-audit.
- [x] 0 Inventory, history, baseline and branch
- [x] 1-3 Compare sources, consolidate and repair account boundaries
- [x] 4-7 Website, asset delivery, mobile and synchronization
- [x] 8-12 Workflow, services, data, privacy and performance
- [x] 13-18 Browser, translations, deployment and automation
- [x] 19-22 Evidence, readiness, packaging and clean extraction

## 16 December 2026 - Initial tracking checks

- Web searches isolate the result, timeline and feedback form by code and viewer. Mobile ignores late search responses and refreshes the complaint after a rating.
- The monolith and grievance service withhold feedback comments and note text from public viewers. Regression tests cover anonymous visitors, unrelated citizens and the owner.
- All 11 checks passed on this run (462 Django tests, 10 mobile tests, both type checks, web build and lint with 42 warnings).
- Headless Edge with mocked API responses passed delayed timeline, failed lookup and browser Back checks. Native device and live gateway behavior remain unverified.


## 16 December 2026 - Local completion checks

Checked items describe local work. Production rollout and physical device certification remain outside these results.

| Area | Evidence |
| --- | --- |
| 4. Website | Web lint has zero warnings. TypeScript and the production build pass. Headless Edge checked a delayed timeline, a failed lookup and Back navigation with mocked responses. |
| 5. Asset delivery | All 100 production files matched the Nginx responses byte for byte. Missing JS, CSS and WebP paths returned 404. Web pages use the existing 106 KB WebP logo in place of the 952 KB PNG. |
| 6. Mobile | TypeScript and 13 Vitest tests pass. Expo exported Android, iOS and web bundles. The Expo web build passed a tracking lookup in Edge at 390 x 844. |
| 7. Synchronization | Draft writes are serialized and scoped by owner. Tests cover concurrent updates, unreadable data and failed writes. Unknown submissions require confirmation before retry. |
| 8. Workflow | Live checks covered guest and signed-in filing, routing, resolution notes, status updates, feedback, notifications and audit delivery. |
| 9. Services | 49 HTTP checks passed against the Nginx gateway, five Django services and three outbox workers. The smoke client uses rotated refresh tokens and checks rejection after rotation and logout. |
| 10. Data | A temporary SQLite monolith with a synthetic citizen, complaint, history and default departments was split and imported twice into all five services. The public tracking ID survived. No existing user database was migrated. |
| 11. Privacy | Anonymous users and unrelated citizens cannot read feedback comments or private note text through tracking. Owner visibility is covered by tests in both backends. |
| 12. Performance | Notification polling is shared in the citizen layout. Background refreshes skip hidden pages. Authority analytics no longer fetches unused priority data. Translation resources build separately from the main JS bundle. No load benchmark was run. |

Django test totals were 225 monolith, 64 identity, 57 department, 87 grievance, 15 notification and 14 audit. Together with mobile tests, 475 passed. The 49 HTTP checks are counted separately.

### PostgreSQL and distribution checks

- A temporary PostgreSQL 18 cluster passed all 462 Django tests. A second run of the 49 gateway checks used PostgreSQL for the five services, RSA-signed tokens, Nginx, and three live outbox workers. The migration source remained an isolated SQLite sample. The server stopped after the run.
- Docker Compose 2.39.4 validated all ten service definitions without starting containers. The Compose stack targets PostgreSQL 16, while the native database check used 18.
- A clean installation with no package registry access completed for the root, web and mobile npm projects and all Python runtime requirements. The 462 Django tests passed in that clean Python environment.
- The Django build now keeps Vite's assets directory, including lazy chunks and module preloads. The standalone gateway build remains in frontend/web/dist.

### Remaining environment coverage

- A follow-up [Android debug build](mobile/ANDROID_BUILD.md) passed guest complaint tracking and timeline checks on an API 26 x86_64 emulator with a local Django server. Physical devices, iOS, native camera, audio, geolocation and offline behavior still need validation.
- The first local gateway exercise used temporary SQLite databases and development JWT settings. Running the containers, real data migration, external email and production deployment were not exercised.
- The migration sample had no legacy uploads, ratings, notifications or audit rows. The live workflow tested newly created records and an uploaded photo.

See [the local smoke test instructions](../tools/README.md) to repeat the live checks.

# Architecture and trust boundaries

The active hosted design follows README.md and render.yaml. Historical reports describe earlier stacks. Repository discovery covered 618 tracked files, 43 Markdown documents and extracted text from three historical PDFs (seven pages). Automated indexing and targeted review do not establish a manual review of every line.

| Client or subsystem | Data and dependencies | Boundary |
|---|---|---|
| Web | React 19, Vite 8, TS/JS, Zustand, Axios, i18next, React Router, Leaflet | Vercel SPA, localStorage JWTs, public Vite environment |
| Mobile | Expo 58, React Native 0.88, TypeScript, React Navigation, SecureStore, device media and location | Native citizen client and web preview, local drafts and queued work |
| API | Django 6.0.11, DRF, SimpleJWT, django-environ, Gunicorn, WhiteNoise | Render process, Django admin, REST v1, schema and docs |
| Persistence | Django ORM, PostgreSQL via psycopg2, SQLite for isolated checks | Neon configuration. HostedUpload records hold bytes on Render. Development uses local media. |
| Optional stack | Nginx routes identity, department, grievance, notification and audit APIs. Separate databases and shared civic_common library. | Internal tokens, JWT claims, outbox relay and consumers. Production scheduling unverified. |
| External | Google Fonts, OpenStreetMap, Esri, Nominatim, BigDataCloud, configurable SMTP | Browser sends network metadata and sometimes coordinates. Provider terms and data regions require review. |

## Features

Residents and guests can file and track reports. Signed-in citizens can view history, update profiles, attach evidence, read notifications and rate outcomes. Officers handle scoped queues, priority, assignment, status, notes and analytics. Super admins manage users, departments, officers, complaints and audit events. The website includes English, Hindi and Odia resources. Mobile includes guest tracking, authenticated reporting, drafts and complaint details.

Service path ownership is in ../../services/README.md. The monolith and optional stack must not share a database. The site uses client rendering. Server rendering and hydration are NOT APPLICABLE to the current build. No verified payment provider, analytics consent platform, SMS or WhatsApp delivery, government affiliation, automatic escalation scheduler, reopening contract or public notices workflow was established. Treat these as unverified or proposed capabilities. See [inventory](FEATURE_INVENTORY.md) and [routes](ROUTE_INVENTORY.md).

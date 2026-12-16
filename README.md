# CivicSetu

CivicSetu lets residents report municipal problems, attach evidence and follow a complaint from submission to resolution. Officers manage their department’s queue, and administrators manage users, routing and audit records. The website and Expo app share the Django REST API.

## Project layout

| Directory | Purpose |
| --- | --- |
| [backend](backend/) | Django API, migrations, admin and local development server |
| [frontend/web](frontend/web/) | React, TypeScript and Vite website for residents and staff |
| [frontend/mobile](frontend/mobile/) | Expo and React Native citizen app |
| [services](services/) | Optional five-service implementation and Nginx gateway |
| [tools](tools/) | Local setup, smoke tests, migration utilities and report generators |
| [docs](docs/) | Architecture, API, mobile design, deployment notes and historical reports |

Use **backend/** for the single Render web service. The Docker Compose stack is an alternative deployment with separate databases. Run only one backend on port 8000 at a time.

## Local setup

Use Python 3.14, Node.js 24.3 or newer in the Node 24 series, npm and Git. The commands below run in PowerShell from the repository root. Start with a clean checkout and keep your virtual environment active.

~~~powershell
git clone https://github.com/sujitsahu461/civic-product.git
cd civic-product
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
npm ci
npm --prefix frontend/web ci
npm --prefix frontend/mobile ci
~~~

Create a local configuration once. This command uses exclusive creation to protect an existing configuration. Use [backend/.env.example](backend/.env.example) for the available settings.

~~~powershell
python -c "import secrets; open('backend/.env','x',encoding='utf-8').write('SECRET_KEY='+secrets.token_urlsafe(48)+'\nDB_ENGINE=django.db.backends.sqlite3\n')"
python backend/manage.py migrate
npm run dev
~~~

| Local address | What to open |
| --- | --- |
| [localhost:5173](http://localhost:5173) | Website with Vite forwarding API and media requests to Django |
| [127.0.0.1:8000/healthz](http://127.0.0.1:8000/healthz) | Backend health check |
| [127.0.0.1:8000/api/docs/](http://127.0.0.1:8000/api/docs/) | Interactive API documentation |
| [127.0.0.1:8081](http://127.0.0.1:8081) | Mobile browser preview |

To run just the website, start **npm run dev:backend** and **npm run dev:website** in separate terminals. Create a local administrator with **python backend/manage.py createsuperuser**. Use only synthetic reports and test accounts during development.

The web source lives in `frontend/web`. To serve a built website from Django, run `npm --prefix frontend/web run deploy` and restart Django. This generates the static files and HTML entry point locally. Rebuild after web changes.

## Android

For an Expo Go preview, use a compatible Expo SDK 58 client. Set `EXPO_PUBLIC_CIVICSETU_API_URL` in `frontend/mobile/.env` to a backend the phone can reach, then run `npm --prefix frontend/mobile start`. Stop the browser preview on port 8081 first.

For a **standalone APK**, configure the production HTTPS API origin in EAS, authenticate with Expo and run the following from the repository root.

~~~powershell
cd frontend/mobile
npx eas-cli build --platform android --profile phone
cd ../..
~~~

The phone profile produces an installable APK. The production profile produces an Android App Bundle for the Play Store. Expo Go is unnecessary for a standalone installation. Use the [Android build guide](docs/mobile/ANDROID_BUILD.md) for emulator setup and Windows path limits.

For a separate Windows USB demo, place a locally built loopback-enabled `CivicSetu-Phone-USB.apk` and its matching `.apk.sha256` file in the repository root. Connect one authorized phone and run `python tools/civic_phone.py`. The demo uses its own SQLite database in `.local/phone` and requires port 8000 to be free. Keep local test packages separate from public releases.

## Hosted testing

The [Render blueprint](render.yaml) and [Vercel configuration](frontend/web/vercel.json) target the Django application and the website. A checkout contains no live credentials or public APK.

| Service | Configuration |
| --- | --- |
| Neon | Create a PostgreSQL database and copy the TLS connection string directly into Render as `DATABASE_URL`. |
| Render | Use the root blueprint or select `backend` as the web service root. Set `FRONTEND_URL` to the Vercel HTTPS origin. The blueprint generates `SECRET_KEY` and runs migrations on startup. |
| Vercel | Select `frontend/web`, Vite, `npm run build` and output `dist`. Set `VITE_API_URL` to the Render HTTPS origin and redeploy after changing it. |
| Expo | Set `EXPO_PUBLIC_CIVICSETU_API_URL` to that same Render origin in the EAS production environment. The clients add `/api/v1` themselves. |
| Android download | After verifying the signed APK, publish it at a public HTTPS download URL. Set `VITE_ANDROID_APK_URL` in Vercel and redeploy to show the website footer link. |

Check the Render health endpoint, then test guest filing and tracking from both clients. The free testing configuration stores uploads in PostgreSQL with a 100 MiB total limit and 15-minute signed links. Email delivery is disabled by default on Render. Configure durable storage, email, backups and access controls before handling real reports. Keep secrets out of Git and all client-side environment variables.

## Verification

Run these checks from the repository root with the Python environment active.

~~~powershell
python backend/manage.py test apps --settings=config.settings.test
npm --prefix frontend/web run lint
npm --prefix frontend/web run typecheck
npm --prefix frontend/web run build
npm --prefix frontend/mobile run typecheck
npm --prefix frontend/mobile test
~~~

For the optional services, see the [Compose setup](services/README.md) and [gateway and PostgreSQL smoke tests](tools/README.md). The [architecture notes](docs/architecture.md) and [API reference](docs/api.md) describe the application in more detail.

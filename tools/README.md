# Tools

Helpers that are not part of the backend or either frontend.

| Path | What it does | How to run (from the repository root) |
| :--- | :--- | :--- |
| `showcase/` | Page that shows the website and the mobile app side by side, both on the same backend | Start the backend (port 8000) and `npm run web` in `frontend/mobile` (port 8081), then `python -m http.server 8090 --bind 127.0.0.1 --directory tools/showcase` and open http://127.0.0.1:8090/ |
| `reports/` | Generators for the PDF reports in `docs/reports/` | `pip install -r tools/reports/requirements.txt`, then `cd docs/reports` and `python ../../tools/reports/generate_progress_report.py` |
| `toggle_review_mode.py` | Legacy academic-review switch (edits `REVIEW_PHASE` in `backend/.env` and `frontend/web/src/config/reviewConfig.ts`) | `python tools/toggle_review_mode.py status` |


## Isolated HTTP smoke test

From the repository root, use a Python environment with the backend and service requirements plus requests. Install Nginx with its mime.types file. On Windows the Nginx executable can stay in its extracted distribution folder.

```powershell
npm.cmd --prefix frontend/web ci
npm.cmd --prefix frontend/web run build
python tools/local_smoke.py C:/path/to/nginx.exe
```

The runner binds only to loopback, creates temporary databases and synthetic data, imports the sample twice, and starts the five services, three outbox workers and Nginx. It adapts the gateway template to local ports and the built website, compares the served assets with the build, then runs the HTTP workflow in smoke_test_services.py. On exit it stops its processes and removes its temporary files. It does not require Docker, a running application or a production database.

## PostgreSQL and RSA verification

To run the same checks on a disposable local PostgreSQL cluster, first build the website as above. Supply paths to the Nginx executable and the PostgreSQL bin directory. The Windows offline kit includes Nginx and the website build.

```powershell
python tools/postgres_smoke.py offline/nginx/nginx.exe "C:/Program Files/PostgreSQL/18/bin"
```

This requires PostgreSQL client and server binaries, psycopg2 and cryptography. It initializes a fresh password-protected cluster on a loopback port, runs all six Django test suites, imports a synthetic SQLite sample into the five service databases twice and exercises the gateway with temporary RSA keys. It stops the cluster and discards the temporary data on exit. No credentials for an existing server are required.

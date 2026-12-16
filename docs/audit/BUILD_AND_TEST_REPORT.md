# Build and test evidence

Local Windows QA, 16 December 2026. Baseline main 6c81637d5f95084a021eb4768a9eab0c69fd6ca2 was clean. Source recovery archive SHA-256 9003E164C486BCF1F6C33B8F82370A36C086AB06C5338D3E513438EC42047F16. Source only, no database or deployable release backup.

| Suite | SQLite | Disposable PostgreSQL 18 |
|---|---:|---:|
| backend | 238 | 238 |
| identity | 66 | 66 |
| department | 57 | 57 |
| grievance | 88 | 88 |
| notification | 15 | 15 |
| audit | 14 | 14 |
| Total | 478 | 478 |

- [x] Baseline 230 backend tests on the existing Python 3.14.3 runtime (Django 6.0.5, different from original 6.0.10 pin), 13 mobile tests, both type checks, web lint and build passed. Clean npm ci succeeded for root, web and mobile in an extracted archive. Node 24.14.1, npm 11.11.0.
- [x] Final pinned backend packages installed separately, Django 6.0.11. Auxiliary service dependencies used available local packages. SQLite and PostgreSQL tests above plus 13 mobile Vitest and 2 Node CSV tests give 971 final executions, 493 distinct suite cases counting each backend case once, zero failures and zero reported skips. Excludes intermediate retries, browser scripts and HTTP smoke checks. Added 11 Python cases and 2 CSV cases. Strengthened both timeline tests.
- [x] makemigrations --check --dry-run, check --deploy, WSGI import, collectstatic, strict spectacular validation and 64-path OpenAPI file verified. Two notification response shapes and reset 503 documented. Initial strict schema check failed. The 16 issues were corrected. The two recovery expiry tests were included in the final reruns. The final generated schema matched the repository copy after refreshing changed descriptions.
- [x] Web lint, TypeScript, Vite build, Node CSV tests, Expo typecheck and Vitest passed. Candidate index.html SHA-256 F7031EF88B6DD59C0ACF79A574E6C577A12926C2C687A896C561CC0A287345A5 used a synthetic canonical URL. Do not deploy it. Expo Android export produced a 2.7 MB Hermes bundle.
- [x] Vite dev and preview returned the SPA for /track. Preview build emitted noindex and omitted sitemap. Basic bundle pattern check found no PostgreSQL URI, private-key marker or email password assignment. This is not a complete secret scan.
- [x] A Windows permission error while rebuilding dist interrupted an Edge test. A sequential rebuild followed by fresh gateway, Chrome and Edge runs passed. Earlier intermediate syntax errors were corrected before the final matrix.
- [ ] BLOCKED. Docker unavailable on PATH. Compose parsed with 10 services. GitHub Actions parsed with two jobs but was not run remotely. No dedicated formatter command was identified. No remote deployment, release signing or field measurement.

## Reproduction

Use a fresh checkout and throwaway credentials. Install dependencies as in ../../README.md. For services install services/common and service-specific requirements. CI commands are in ../../.github/workflows/verify.yml. Use an isolated test profile for every command.

~~~sh
python backend/manage.py test apps --settings=config.settings.test
python backend/manage.py spectacular --settings=config.settings.test --validate --fail-on-warn --file schema-check.yml
npm --prefix frontend/web run lint
npm --prefix frontend/web run typecheck
npm --prefix frontend/web run build
node --test frontend/web/csv.test.mjs
npm --prefix frontend/mobile run typecheck
npm --prefix frontend/mobile test
~~~

For tools/web_smoke.py use Python Playwright, local Chrome or Edge and axe-core. Build the local frontend without live origins or owner document overrides. Pass the local axe.min.js path, then chrome or msedge. The browser script blocks external traffic. Run gateway and restore as described in [backup](BACKUP_AND_RESTORE.md).

Expo offline iOS export also produced a 2.7 MB Hermes bundle and Expo web export produced a 1.7 MB entry. All three exports returned zero. These are JavaScript bundles, not signed native packages.

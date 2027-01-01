# P336 (2026-12-31) — the COMPLETE variable reference for the z-dev-sandbox family

This section is the current, complete reference: every environment
variable that `docker/docker-compose-z-dev-sandbox.yml`, the backend
(`config/settings/base.py` + `development.py` + `testing.py`), the web
app (`apps/web`) and the gate runner (`docker/run_z_sandbox_tests.sh`)
read — **name · purpose · dev value · where it is consumed**. The
transcript-style notes further down (the P192-era account/cookie walk,
the P193 knob addendum, the per-refresh execution records) are the DATED
HISTORICAL RECORD and are retained verbatim; where they disagree with
this section, this section is the truth at the P336 tree.

The z-dev-sandbox is INTENTIONALLY a testing/development/demo
environment — DEBUG on, the Django dev server, the Next dev server, the
demo credentials — and `https://ledgersg.jesspete.shop` /
`https://ledgersg-api.jesspete.shop` are that same dev stack behind a
Cloudflare Tunnel. The "dev value" column is therefore the value the
mirror RUNS with; the "public tunnel" notes say only which variables a
tunnel host sets so the browser leg reaches the services, nothing more.

## A. Host-side interpolation variables (the `${VAR}` the compose file reads)

Compose evaluates these from the HOST environment — or a `.env` file
beside the compose file (`docker/.env`) — BEFORE any container exists.
`:?` means compose refuses every subcommand (even `ps`/`down`) until the
variable is set (README pitfall #1); `:-` carries a default.

| Variable | Purpose | Dev value | Consumed by |
|---|---|---|---|
| `Z_SANDBOX_SECRET_KEY` **(:?)** | the JWT signing key of the dev API | any ≥50-char dev string; the runner's fallback is `ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef` | → api `SECRET_KEY`. `config/settings/base.py` (`SECRET_KEY = config("SECRET_KEY")`) captures it into `SIMPLE_JWT["SIGNING_KEY"]`, so it signs every access/refresh token. `development.py` then rebinds Django's own `SECRET_KEY` setting to its labelled dev literal — Django signing (CSRF, reset tokens) uses that literal, NOT this value. The production profile refuses this published literal (the P310 key-custody denylist). |
| `Z_SANDBOX_DB_PASSWORD` **(:?)** | the PostgreSQL superuser bootstrap password | `ledgersg_secret_to_change` (DEPLOYMENT.md §3 parity) | → db `POSTGRES_PASSWORD` (the `ledgersg` superuser, set by the official image on its empty-volume first boot ONLY); the initdb chain's psql connections; the runner's pytest `-e DB_PASSWORD` (the suite connects as the `ledgersg` superuser). Changing it on an existing volume does nothing until `down -v`. |
| `Z_SANDBOX_APP_PASSWORD` **(:?)** | the least-privilege serving role's password | `CHANGE_ME_IN_PRODUCTION` — **must stay exactly this** | → db `POSTGRES_APP_PASSWORD` (`docker-initdb/03-app-role.sh`: `ALTER ROLE ledgersg_app … PASSWORD`, first boot only) AND api `DB_PASSWORD` (the dev server connects as `ledgersg_app`, FORCE RLS applies). The app-role pytest lane (`tests/security/test_app_role_lane_p276.py`) and the RLS tests connect directly as `ledgersg_app` with this hardcoded password — any other value fails them with `password authentication failed` while the stack looks healthy. |
| `Z_SANDBOX_REDIS_PASSWORD` **(:?)** | the Redis `requirepass` value | `ledgersg_redis_dev_password` (the runner's fallback) | → redis `Z_SANDBOX_REDIS_PASSWORD` (the server's `--requirepass`, read through the `$$`-escaped shell form; the healthcheck's `redis-cli -a`), api `REDIS_URL` (embedded as `redis://:<pw>@redis:6379/0`), and the loopback forwarder's one-shot AUTH injection (the runner passes it to `docker exec -e`). |
| `BREACH_EMAIL_CORPUS_FILE` | HIBP-style breach-corpus passthrough for the e2e forced-reset legs | empty = screening OFF (the availability doctrine) | → api `BREACH_EMAIL_CORPUS_FILE` (`base.py`: `config("BREACH_EMAIL_CORPUS_FILE", default="")`). The runner mints a one-line sha256 corpus at `docker/.e2e-breach-corpus.txt` and recreates api with `/repo/docker/.e2e-breach-corpus.txt`; the health body reports `breach_corpus.email.loaded`. |
| `Z_SANDBOX_TRUSTED_PROXIES` | proxy IPs whose forwarded chain the rate limiter trusts | empty — key on `REMOTE_ADDR` | → api `TRUSTED_PROXIES` (`base.py`, comma-separated). On the tunnel host the refresh runs set `127.0.0.1` (cloudflared's loopback peer). |
| `Z_SANDBOX_CORS_ORIGINS` | the exact web origins allowed cross-origin with credentials | empty — the development profile then allows ANY origin (the loopback DX posture) | → api `CORS_ALLOWED_ORIGINS` (`base.py` Csv list; `development.py`: `CORS_ALLOW_ALL_ORIGINS = not config("CORS_ALLOWED_ORIGINS")` — the P200 fix, so SET means allow-all OFF and this list binds). On the tunnel host: `https://ledgersg.jesspete.shop`. |
| `Z_SANDBOX_WEBAUTHN_RP_ID` | the passkey relying-party id | `localhost` | → api `WEBAUTHN_RP_ID` (`base.py`). Passkeys are DEAD on a public hostname with the default; the tunnel host sets `ledgersg.jesspete.shop`. |
| `Z_SANDBOX_WEBAUTHN_ORIGIN` | the passkey ceremony's expected origin | `http://localhost:3000` | → api `WEBAUTHN_ORIGIN` (`base.py`). The tunnel host sets `https://ledgersg.jesspete.shop`. |
| `Z_SANDBOX_HEALTH_DETAIL_TOKEN` | the health-detail gate | empty — `/api/v1/health/` returns the full body | → api `HEALTH_DETAIL_TOKEN` (`base.py`; the health view renders the `audit_emit`/`breach_corpus` blocks only to requests carrying `X-Health-Token`). The api healthcheck sends the token when set, so the in-network probe always sees the full body. |
| `Z_SANDBOX_BUILD_SHA` | build provenance: the commit the images were built from | empty — the health body carries no `build_sha` key | → api `LEDGERSG_BUILD_SHA` (`base.py`); `/api/v1/health/` self-reports it as `build_sha`. The mirror COPIES code at build, so the runtime env is the honest provenance channel; the refresh runs export `$(git rev-parse HEAD)`. |
| `Z_SANDBOX_SESSION_HINT_DOMAIN` | the `Domain` of the JS-readable `session_hint` cookie | empty — host-only on the API hostname | → api `SESSION_HINT_COOKIE_DOMAIN` (`base.py`; `apps/core/views/_refresh_cookie.py`). On the split-host tunnel a full reload bounces to `/login` while unset; the tunnel host sets `.jesspete.shop` (the P202 closure — only the hint moves, the HttpOnly refresh cookie stays host-only). |
| `NEXT_PUBLIC_API_URL` | the browser-facing API origin the web app bundles | `http://api:8000` (service-to-service inside the compose network) | → web `NEXT_PUBLIC_API_URL`, read at dev-server start by `next.config.ts` (the development `/api/*` rewrite), `src/proxy.ts` + `src/lib/csp.ts` (the CSP `connect-src`) and `src/lib/api-client.ts` (`API_BASE_URL`). The runner pins `http://localhost:8000` for the browser leg; the tunnel host sets `https://ledgersg-api.jesspete.shop`. |
| `Z_SANDBOX_DB_BIND` | the host interface the PostgreSQL port binds | `127.0.0.1` | compose `ports:` of `db` (`<bind>:5432:5432`). A CI host sets `0.0.0.0` deliberately. |
| `Z_SANDBOX_REDIS_BIND` | the host interface the Redis port binds | `127.0.0.1` | compose `ports:` of `redis` (`<bind>:6379:6379`). |
| `Z_SANDBOX_API_BIND` | the host interface the API port binds | `127.0.0.1` | compose `ports:` of `api` (`<bind>:8000:8000`). |
| `Z_SANDBOX_WEB_BIND` | the host interface the web port binds | `127.0.0.1` | compose `ports:` of `web` (`<bind>:3000:3000`). |
| `PGDATA` | the data directory the db healthcheck probes for the init-completion marker | `/var/lib/postgresql/data` (the image's own; compose's `:-` default) | compose `healthcheck` of `db` (`test -f ${PGDATA:-…}/.ledgersg-init-complete`). Do NOT export `PGDATA` on the host — compose would substitute it into the probe. |

The compose file's `$$Z_SANDBOX_REDIS_PASSWORD` spellings (redis
`command:` and healthcheck) are the CONTAINER-side form: `$$` escapes
interpolation, so the container's shell expands the variable the redis
service's `environment:` block sets.

## B. Container environment the compose sets (the api `x-dev-env` anchor, db, redis, web)

The api image carries NO `apps/backend/.env` (`.dockerignore` excludes
it), so this block is the ONLY env layer the development settings read;
every variable in section C takes its code default inside the mirror.

| Container variable | Value in the mirror | Consumed by |
|---|---|---|
| `DJANGO_SETTINGS_MODULE` | `config.settings.development` | `manage.py` (runserver, check) — selects the dev profile: DEBUG on, console email, the raised e2e rate budgets, the 1h/30d JWT lifetimes. |
| `DEBUG` | `"true"` | `base.py` reads it (`cast=bool`), then `development.py` pins `DEBUG = True` — the env value is inert under the dev profile; the line states the dev posture explicitly. |
| `SECRET_KEY` | from `Z_SANDBOX_SECRET_KEY` | `base.py` → `SIMPLE_JWT["SIGNING_KEY"]` (JWT signing). Django's `SECRET_KEY` setting is `development.py`'s labelled dev literal. |
| `DB_NAME` | `ledgersg_dev` | `development.py` (`config("DB_NAME")`) — the database the dev server serves. The runner's pytest leg overrides it to `test_ledgersg_dev` (the P62 doctrine: the suite must never target the dev DB). |
| `DB_USER` | `ledgersg_app` | `development.py` — the least-privilege serving role (FORCE RLS applies; the superuser never serves). The pytest leg overrides to `ledgersg`. |
| `DB_PASSWORD` | from `Z_SANDBOX_APP_PASSWORD` | `development.py`. The pytest leg overrides to the superuser password. |
| `DB_HOST` | `db` | `development.py`/`base.py` — the compose service name. |
| `DB_PORT` | `5432` | `base.py`. |
| `REDIS_URL` | `redis://:<pw>@redis:6379/0` | `base.py` — ONE URL feeds THREE consumers: `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` and the default cache `LOCATION`. (Unset, the code defaults are `…/0` for Celery and `…/1` for the cache; in the mirror both land on db 0. The testing profile replaces the cache with its own `TEST_REDIS_URL` default, `redis://localhost:6379/1` — the reason the runner starts a loopback relay.) |
| `TRUSTED_PROXIES` · `CORS_ALLOWED_ORIGINS` · `WEBAUTHN_RP_ID` · `WEBAUTHN_ORIGIN` · `HEALTH_DETAIL_TOKEN` · `LEDGERSG_BUILD_SHA` · `SESSION_HINT_COOKIE_DOMAIN` · `BREACH_EMAIL_CORPUS_FILE` | from the `Z_SANDBOX_*` / `BREACH_*` variables of section A | `base.py` (+ `development.py` for the CORS toggle) — see section A. |
| db: `POSTGRES_DB` | `ledgersg_dev` | the official postgres entrypoint — the database created on first boot, into which `01-schema.sql` (the mounted `apps/backend/database_schema.sql`) loads. |
| db: `POSTGRES_USER` | `ledgersg` | the entrypoint — the superuser it creates; `POSTGRES_PASSWORD` is its password. The initdb scripts connect as this user. |
| db: `POSTGRES_PASSWORD` | from `Z_SANDBOX_DB_PASSWORD` | the entrypoint (first boot only). |
| db: `POSTGRES_APP_PASSWORD` | from `Z_SANDBOX_APP_PASSWORD` | `docker-initdb/03-app-role.sh` (`ALTER ROLE ledgersg_app`). |
| db: `POSTGRES_TEST_DB` | `test_ledgersg_dev` | `docker-initdb/02-test-db.sh` (creates the database and loads the same schema) and `docker/z-sandbox-initdb/04-demo-substrate.sh` (the dev/test object-count parity assertion). Stated explicitly in the compose; the scripts' own default is the same name. |
| redis: `Z_SANDBOX_REDIS_PASSWORD` | from the host variable | the redis `command:` (`--requirepass "$Z_SANDBOX_REDIS_PASSWORD"`) and healthcheck, through the `$$` form. |
| web: `NEXT_PUBLIC_API_URL` | from the host variable | see section A. |
| web: `NODE_ENV` | `development` | Next.js (the dev server) and `next.config.ts` (the `/api/*` rewrite is registered only under `development`). |

## C. Variables the backend reads that the compose does NOT set (code defaults apply inside the mirror)

Listed so the picture is complete: `apps/backend/.env.example` documents
these for a native sandbox; in the mirror they are absent from the
environment, so each takes the value shown. Development-profile defaults
unless noted; "production-only" rows are not read by the development
profile at all.

| Variable | Default inside the mirror | Consumed by |
|---|---|---|
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | `base.py` (Csv); `development.py` re-reads the env (the P215/CR-1 seam — NOT hardcoded; the compose simply does not plumb it). Effect: `Host: api:8000` is a `DisallowedHost` 400 — the "localhost rule". A tunnel host therefore needs its cloudflared origin request to present a Host this list accepts (the recorded live verification passed, so that host's tunnel configuration already does; the tunnel config itself is operator-side). |
| `CORS_ALLOW_ALL_ORIGINS` | derived — `True` while `CORS_ALLOWED_ORIGINS` is unset | `development.py`. |
| `DEBUG_TOOLBAR` | `True` (the toolbar mounts; `INTERNAL_IPS = ["127.0.0.1"]`) | `development.py`. |
| `CELERY_ALWAYS_EAGER` | `True` — tasks run inline, synchronously | `development.py` (the mirror has no celery/beat services by design). |
| `ENABLE_ADMIN` | `True` — `/admin/` mounts | `development.py` → `config/urls.py`. |
| `RATELIMIT_ENABLE` | `True` (the dev profile raises the e2e budgets: login 60/min per IP, etc.) | `base.py`. |
| `WEBAUTHN_RATELIMIT_IP` · `WEBAUTHN_RATELIMIT_USER` | `60/minute` each | `development.py`. |
| `DEFAULT_FROM_EMAIL` | `noreply@ledgersg.sg` | `base.py`. |
| `INVITATION_WEB_URL` | `http://localhost:3000` | `base.py` → `apps/core/services/email_invitation_service.py` (invitation claim links). |
| `EMAIL_BACKEND` | the console backend — `development.py` hardcodes it; the env var is inert under the dev profile (verification tokens therefore appear in `docker logs z_sandbox_api`) | `development.py`. |
| `AP_ENCRYPTION_KEY` · `MFA_ENCRYPTION_KEY` | `development.py`'s labelled dev literals (the env values are inert under the dev profile) | `development.py` (rebinding `base.py`). |
| `AP_ENCRYPTION_KEY_PREVIOUS` · `MFA_ENCRYPTION_KEY_PREVIOUS` | empty — no rotation window | `base.py`. |
| `MFA_RECOVERY_PEPPER` | empty — recovery codes hash without a server pepper | `base.py`. |
| `AP_URL_ALLOWLIST` | `api.storecove.com,api-sandbox.storecove.com` | `base.py` (Csv). |
| `REQUIRE_FILING_MFA` | `False` (the dev default; production flips it to `True`) | `base.py` (`_config_bool`). |
| `UEN_CLAIM_WINDOW_DAYS` · `FILING_BREAK_GLASS_WINDOW_DAYS` | `14` · `7` | `base.py`. |
| `BREACH_PASSWORD_CORPUS_FILE` | empty — password screening OFF | `base.py` → `apps/core/validators.py`. |
| `BREACH_CORPUS_MAX_BYTES` | `268435456` | `base.py`. |
| `RATELIMIT_IP_META_KEY` | unset — key on `REMOTE_ADDR` | `base.py`. |
| `AUDIT_CHANGED_FIELDS_FROM` | unset — full coverage | `base.py`. |
| `SENTRY_DSN` | unset — no Sentry | `base.py`. |
| `ADMIN_EMAIL` · `LOG_DIR` · `EMAIL_HOST` · `EMAIL_PORT` · `EMAIL_USE_SSL` · `EMAIL_HOST_USER` · `EMAIL_HOST_PASSWORD` | production-only — read by `config/settings/production.py`, never by the development profile | — |

## D. Test-run variables (the runner's `docker exec -e` overrides — never part of the serving environment)

| Variable | Value the runner passes | Consumed by |
|---|---|---|
| `DB_NAME` | `test_ledgersg_dev` | `config/settings/testing.py` — read from the ENVIRONMENT ONLY (never decouple/.env): both the connection and pytest's `TEST.NAME`. The schema-loaded test database; the dev database is never touched. |
| `DB_USER` · `DB_PASSWORD` | `ledgersg` · the superuser password | `testing.py` — the suite's owner connection (decouple read; env wins). |
| `DJANGO_SETTINGS_MODULE` | `config.settings.testing` | pytest's Django setup — the testing profile (DEBUG off, MD5 hashing, throttles off, synchronous Celery, the tolerant urlconf). |
| `RUFF_CACHE_DIR` | `/tmp/ruff-cache-nobody` (a nobody-owned dir) | ruff, invoked by the tree's lint-gate tests. `/repo` is read-only; the image bakes `/tmp/ruff-cache`, the unprivileged leg needs its own writable dir. |
| `TEST_PG_HOST` | `127.0.0.1` | the direct-psycopg tests (`test_app_role_lane_p276.py`, the RLS suites) — the P215/CR-3 host seam; reaches `db` through the loopback forwarder. (`TEST_PG_PORT` defaults to 5432.) |
| `SECRET_KEY` | a pytest-only literal | inert under the testing profile (which pins its own literal) — passed for parity with the P110 orchestrator's invocation. |
| `HOME` | `/tmp` | the unprivileged (`-u 65534`) pytest leg's home. |
| `PGPASSWORD` · `PG_BIN` | the superuser password · `/usr/lib/postgresql/17/bin/psql` | the rung-history gates that shell out to psql (the P244 family). |
| `GIT_CONFIG_COUNT` · `GIT_CONFIG_KEY_0` · `GIT_CONFIG_VALUE_0` | `1` · `safe.directory` · `/repo` | git, invoked by the root-census gate (`git ls-files` over the read-only mount owned by another uid). |
| web: `E2E_API_URL` | `http://localhost:8000` (the browser leg) | `apps/web/playwright.config.ts` (a set value = the LIVE suite: serial, one worker) and the backend-gated specs (`mobile-nav.spec.ts` skips without it). |
| web: `E2E_DEMO_EMAIL` · `E2E_DEMO_PASSWORD` | the demo substrate pair (`demo@ledgersg.sg` / `demo1234pass`) — for the mobile-nav gate | `apps/web/e2e/creds.ts` (`runEmail()`/`runPassword()` — a missing pair is a visible error, the P99/L-04 contract). |
| web: `E2E_BACKEND_LOG` | `/tmp/backend.log` inside the web container | the e2e runner (`scripts/e2e-full-runner.mjs`) and the forced-reset spec — the api log the runner streams into the container. |
| web: `E2E_FORCED_RESET_EMAIL` · `E2E_FORCED_RESET_PASSWORD` | the per-run minted corpus pair | `e2e/creds.ts` (`forcedResetEmail()`) + the forced-reset spec. |
| forwarder: `LOOPBACK_HTTP` | `1` in the web container | `docker/z-sandbox-loopback-forwarder.py` — adds the `127.0.0.1:8000 → api:8000` relay (the browser leg's API origin). `LOOPBACK_DB_HOST`/`LOOPBACK_DB_PORT`/`LOOPBACK_REDIS_HOST`/`LOOPBACK_REDIS_PORT` default to `db`/`5432`/`redis`/`6379`; `Z_SANDBOX_REDIS_PASSWORD` is the AUTH it injects. |

## E. Image-baked environment and build arguments (the two Dockerfiles)

| Variable | Where | Purpose |
|---|---|---|
| `PYTHONDONTWRITEBYTECODE=1` · `PYTHONUNBUFFERED=1` · `PIP_NO_CACHE_DIR=1` · `PIP_DISABLE_PIP_VERSION_CHECK=1` · `DEBIAN_FRONTEND=noninteractive` · `PATH=/opt/venv/bin:…` | `docker/z-sandbox-backend.Dockerfile` (`ENV`) | the venv leg's Python/pip posture; `PATH` puts the venv's `python`/`pytest`/`ruff` first. |
| `RUFF_CACHE_DIR=/tmp/ruff-cache` | the backend Dockerfile (`ENV`) | ruff's cache outside the read-only `/repo` (the class-K fix). |
| `NODE_ENV=development` · `NEXT_TELEMETRY_DISABLED=1` | `docker/z-sandbox-web.Dockerfile` (`ENV`) | the dev-server posture; no telemetry. |
| `WITH_PLAYWRIGHT` | the web Dockerfile (`ARG`, default `0`) | `docker compose build --build-arg WITH_PLAYWRIGHT=1 web` bakes chromium into the image (the documented alternative to the runner's runtime install). |
| `PLAYWRIGHT_BROWSERS_PATH` | read by Playwright at runtime (unset → `~/.cache/ms-playwright`) | the runner's tools check looks for `chromium*` there before installing. |

## F. The web app's own variables (for completeness — `apps/web/.env.example`)

| Variable | Dev value | Consumed by |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` natively; see section A in the mirror | `next.config.ts`, `src/proxy.ts`, `src/lib/csp.ts`, `src/lib/api-client.ts`. |
| `NEXT_OUTPUT_MODE` | `standalone` (the default when unset) | `next.config.ts` (`output`/`distDir`). The dev server ignores the distinction until `next build`. |
| `PLAYWRIGHT_BASE_URL` | `http://localhost:3000` (unset) | `playwright.config.ts` — `baseURL` and the `webServer` readiness probe. |
| `PLAYWRIGHT_PROJECTS` | unset = chromium + mobile-nav; `all` = the five-browser matrix | `playwright.config.ts`. |
| `CI` | unset (the runner never sets it) | `playwright.config.ts` — `forbidOnly`, retries, `workers`, and `reuseExistingServer` (unset = REUSE the compose web service's dev server; a set value would launch a doomed second `next dev` on the read-only mount). |
| `E2E_API_URL` · `E2E_DEMO_EMAIL` · `E2E_DEMO_PASSWORD` · `E2E_DEMO_UEN` · `E2E_BACKEND_LOG` · `E2E_FORCED_RESET_EMAIL` · `E2E_FORCED_RESET_PASSWORD` | Playwright/e2e tooling only — never read by the app | see section D and `apps/web/.env.example`'s E2E section. |

---

# DATED RECORD (retained verbatim) — the P192-era walk, the P193 knob addendum and the per-refresh execution notes

Checking the live account landscape, the token/cookie lifetimes in code, and how each of those env vars is wired through the compose file:
+4 commands, 3 thoughts, 1 read
Code evidence is complete (access 15 min, refresh 7 days sliding, no idle-logout timer anywhere in the frontend). Now the live empirical check — decoding the actually-issued external tokens (lifetimes only, never the values) and proving refresh rotation extends the session:
+4 commands, 2 thoughts
All three parts verified live against the current external stack (post-P192 rebuild). Details below.
1. Credentials for the external login
Admin tier — the only configured account:
         
Email   demo@ledgersg.sg
Password        demo1234pass  (fresh-volume bootstrap default — see the P298 provenance note below)
Role    Owner of Ledger Demo Pte Ltd — the top membership role
Verified just now: external login returns HTTP 200, and in a real browser it lands on /dashboard/ and SPA navigation (e.g. Invoices) works. Two precisions:
- There is no Django admin account: is_staff/is_superuser are false for every user in the DB (0 staff rows). "Admin" here is purely the org-membership role (Owner).
**P298/Wave F provenance note (the two demo credentials — report `2026-12-23_6`'s R3-L02):** the mirror stack has TWO demo credentials, and which one answers depends on HOW the volume was bootstrapped:
- **A fresh z_sandbox volume** (bootstrapped by `docker/run_z_sandbox_tests.sh` → `scripts/bootstrap_demo_substrate_session40.sh`): `demo@ledgersg.sg` / `demo1234pass` — the bootstrap script's own `E2E_DEMO_PASSWORD` default.
- **The standing mirror volume** (bootstrapped via `docs/z_sandbox_sanity_check.py` during the owner's mirror setup): `demo@ledgersg.sg` / `DemoPass123456!` — the sanity script's `DEMO_PASSWORD` constant. Login probes against the live mirror must use THIS one; a probe using the fresh-volume default answers 401 on that volume.
Both are documented dev-demo credentials by design (the dev-mirror posture family — ignored per the standing instruction); rotate or Cloudflare-Access-gate before any real data stands behind the hostnames.

- This pair is seeded by scripts/bootstrap_demo_substrate_session40.sh (its E2E_DEMO_EMAIL/E2E_DEMO_PASSWORD defaults), so a volume wipe + re-seed recreates it identically. Security note from before stands: it's printed in the repo docs and now internet-reachable with an Owner account — rotate it or gate the tunnel before anything real goes behind it.
Non-admin — none exists. No Viewer/Accountant/Bookkeeper demo user is seeded. The other rows in the DB are ephemeral test-minted accounts (e2e-*, p88-*, p89-*, p101-*) with randomly generated passwords; most aren't even org members. The system roles available to assign are Admin, Accountant, Bookkeeper, Viewer (plus Owner). To get a non-admin login, either register your own account via "Create account" (you become Owner of your own new org), or — logged in as demo — invite an email in Settings → Members with e.g. the Viewer role; that person registers and claims the invite. I can create a seeded Viewer demo account for you in the mirror DB if you want one — say the word (it would alter the canonical demo substrate, so I didn't do it unasked).
2. Does the login stay ≥10 minutes? — Yes, with one reload caveat
Measured from tokens actually issued by the external API just now (lifetimes decoded from the JWT claims; values never printed):
- Access token lifetime: 60 minutes (exp − iat = 3600s). The mirror runs config.settings.development, which overrides the base 15 min → 1 hour (development.py:132). So the token alone outlasts 10 minutes by 6×.
- Refresh token: 30 days, sliding (development.py:124; cookie Max-Age=2592000, HttpOnly, Path /api/v1/auth/, SameSite=Lax). POST /auth/refresh/ with the cookie returned 200 with a rotated pair — proving renewal works — and rotation blacklists the old refresh token.
- No idle/inactivity logout exists anywhere in the frontend (searched). The only expiry pressures are token lifetimes, logout, password change, and refresh expiry.
- Mechanics in an open tab (apps/web/src/lib/api-client.ts:162): when the access token expires and a call 401s, hasSessionEvidence() is true via the in-memory token, so the client silently refreshes (cookie sent via credentials: "include"; the two hostnames share a registrable domain, so Lax permits it) and retries. Each refresh resets the 30-day window — an open tab effectively never gets logged out. Under production settings the same design gives 15 min / 7 days (base.py:319-320) — still >10 min.
Caveat (re-verified in browser today): a full page reload on this split-host topology bounces to /login immediately — even at minute 1. The JS-readable session_hint cookie is host-only on the API hostname, invisible to JS on the web hostname, so after reload the client never attempts the pre-flight refresh (the refresh cookie itself is still valid for 30 days). SPA navigation within the open tab is unaffected. Fix options remain single-hostname tunnel routing (preferred) or an env-driven cookie Domain.
3. The command, parameter by parameter
sudo env Z_SANDBOX_SECRET_KEY=… Z_SANDBOX_DB_PASSWORD=…
         Z_SANDBOX_APP_PASSWORD=CHANGE_ME_IN_PRODUCTION Z_SANDBOX_REDIS_PASSWORD=…
  docker compose -f docker/docker-compose-z-dev-sandbox.yml down -v
Command anatomy: sudo reaches the Docker daemon socket; env re-injects the four vars after sudo (sudo's env-reset would otherwise strip exported vars — hence sudo env …, rather than sudo -E); -f selects the z-mirror project (ledgersg-z-dev-sandbox) instead of compose discovery or the P110 stack; down stops/removes that project's containers and network; -v also deletes the named volumes (z_sandbox_pgdata, z_sandbox_redisdata) — i.e. all DB/Redis data. Images and host files are untouched; the next up re-runs initdb from scratch. Your trailing 2>… redirects stderr — fine, but beware it can hide real compose errors.
In this specific down -v invocation, all four secrets are functionally inert — down never authenticates to Postgres or Redis. They are required because the compose file guards every interpolation with ${VAR:?...}, which compose evaluates for every subcommand (ps, down, …); omit one and you get required variable Z_SANDBOX_* is missing (pitfall #1 in docker/README.md). Their real consumers on up:
Variable        Where set in compose    Consumed by     Purpose / what breaks if changed
Z_SANDBOX_SECRET_KEY    x-dev-env → api SECRET_KEY (line 30)    Django SECRET_KEY (config/settings/base.py:28); SimpleJWT SIGNING_KEY = SECRET_KEY (base.py:325)        Signs HS256 access/refresh tokens + Django signing (CSRF, password-reset). Changing it invalidates all outstanding tokens — everyone is logged out. Dev-only; the value given satisfies the ≥50-char guard.
Z_SANDBOX_DB_PASSWORD   db POSTGRES_PASSWORD (line 61)  Postgres entrypoint, empty-volume first boot only       Password of the ledgersg superuser. Used by host psql, the initdb chain, and the test runner's superuser test-DB connections. Changing it on an existing volume does nothing (initdb skipped) — the DB keeps the old password; that's the mismatch trap -v avoids by wiping.
Z_SANDBOX_APP_PASSWORD  db POSTGRES_APP_PASSWORD (line 62) + api DB_PASSWORD (line 33)  docker-initdb/03-app-role.sh runs ALTER ROLE ledgersg_app … PASSWORD; Django DATABASES password (base.py:175)   Password of the least-privilege serving role ledgersg_app (FORCE RLS applies — the superuser never serves). Must stay CHANGE_ME_IN_PRODUCTION in dev: 13 RLS/security tests connect directly as ledgersg_app with exactly that hardcoded password; any other value fails them all with password-auth errors while the stack looks healthy. Also first-boot only — hence the wipe interplay.
Z_SANDBOX_REDIS_PASSWORD        redis env (line 91) + embedded in api REDIS_URL (line 36)       redis-server --requirepass (line 89), healthcheck redis-cli -a (line 97); Django cache LOCATION (base.py:506) and Celery broker/result (base.py:338-339)        Redis auth. A wrong value breaks the API's cache/broker connections (AUTH errors) and the healthcheck. The backend test runner also passes it to the loopback forwarder for AUTH injection.
So the pattern is: the four values are the mirror's dev-parity secrets — deliberately the sandbox's own .env values — and the down -v + next up cycle is exactly how a changed DB/APP password would take effect (fresh volumes, fresh initdb at the current schema).

---

# P193 knob addendum (2026-12-12) — the five new z-mirror variables

The 2026-12-12 audit pair's deployment rows asked for four hardening knobs the settings already read but the compose never plumbed, plus the health-detail gate P193 adds. `docker/docker-compose-z-dev-sandbox.yml` now interpolates all five from the host environment (dev-safe defaults — every one is inert on a loopback-only mirror):

| Variable | Compose target | Settings consumer | Default (loopback-safe) | What a PUBLIC deployment sets |
|---|---|---|---|---|
| `Z_SANDBOX_TRUSTED_PROXIES` | api `TRUSTED_PROXIES` (x-dev-env) | `common/ratelimit.py` + the P130 fail-closed production boot gate (`base.py:485-487`) | empty — REMOTE_ADDR is the real client on loopback | the Cloudflare tunnel egress ranges so per-client rate limiting keys on `CF-Connecting-IP` (audit 2's proxy-fail-closed note) |
| `Z_SANDBOX_CORS_ORIGINS` | api `CORS_ALLOWED_ORIGINS` (x-dev-env) | `development.py:52-56` / production's exact-origin list | empty — the dev settings reflect any origin (fine loopback-only, WRONG publicly — audit 2's M-01) | the exact web origin list, e.g. `https://ledgersg.jesspete.shop` |
| `Z_SANDBOX_WEBAUTHN_RP_ID` | api `WEBAUTHN_RP_ID` (x-dev-env) | `base.py:418` + the E099 production boot gate | `localhost` — the dev passkey contract | the real web hostname, e.g. `ledgersg.jesspete.shop` (localhost RP-ID leaves passkeys DEAD on the tunnel — audit 2's M-02) |
| `Z_SANDBOX_WEBAUTHN_ORIGIN` | api `WEBAUTHN_ORIGIN` (x-dev-env) | `base.py:419` (the ceremony's clientData origin) | `http://localhost:3000` | the real origin, e.g. `https://ledgersg.jesspete.shop` |
| `Z_SANDBOX_HEALTH_DETAIL_TOKEN` | api `HEALTH_DETAIL_TOKEN` (x-dev-env) | `config/urls.py`'s health gate (P193, report 1's L-2) | empty — the full detail body (the in-network Docker probe + the readiness gates read it) | a random per-deployment value: the PUBLIC `/api/v1/health/` shrinks to status/connectivity/version; the in-network probes (the compose healthcheck, `check_docker_health.py`) send `X-Health-Token` through the same value |
| `Z_SANDBOX_BUILD_SHA` | api `LEDGERSG_BUILD_SHA` (x-dev-env) | `config/urls.py`'s `_build_provenance` (P201, audits _5 R5-I4 / _6 LSG-L-01) | empty — the health body carries NO `build_sha` key (the additive contract) | the commit the api+web images were built from, e.g. `Z_SANDBOX_BUILD_SHA=$(git rev-parse HEAD)` at the compose invocation: `/api/v1/health/` self-reports it as `build_sha` (the mirror's runtime provenance channel — the mirror COPIES code at build, so the runtime env is the honest source) |
| `Z_SANDBOX_SESSION_HINT_DOMAIN` | api `SESSION_HINT_COOKIE_DOMAIN` (x-dev-env) | `apps/core/views/_refresh_cookie.py`'s `_hint_domain` (P202, docker/README row 20's closure option 2) | empty — the `session_hint` morsel stays HOST-ONLY (today's posture; a full reload on the split-hostname tunnel still bounces to /login — row 20) | the shared registrable domain, e.g. `jesspete.shop`: the JS-readable hint cookie carries `Domain=` so the WEB hostname's JS sees the marker and the pre-flight refresh survives a reload (the reload-bounce closure; only the HINT moves — the HttpOnly refresh token stays host-only on the API host) |

The backend stack's twin: `LEDGERSG_DOCKER_HEALTH_DETAIL_TOKEN` feeds the same knob on `apps/backend/docker-compose.yml`'s shared `x-backend-env` anchor (every backend service inherits it; the compose healthcheck sends the token when set). The P201 build-provenance twins differ BY DESIGN between the two stacks: the backend stack bakes the SHA at BUILD time (`LEDGERSG_DOCKER_BUILD_SHA` → the Dockerfile's `ARG`/`ENV` — the image IS the claim), while this mirror passes it at RUN time (`Z_SANDBOX_BUILD_SHA` → the api env — the baked `/app` copy is served, but the provenance is declared by the operator's invocation, refreshed with `git rev-parse HEAD` every `up`).

Demo-credential doctrine (report 1's H-3): the seeded pair is a dev-substrate default (`E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD` override it at bootstrap time) — never the committed default on a public host; gate the tunnel with Cloudflare Access before anything real goes behind it (the tunnel README's P193 addendum carries the exact steps).

---

# Execution record — 2026-12-12 P199 mirror redeploy (this refresh)

The transcript above is the P192-era capture; its lifetime claims were re-verified live this refresh (external login: access `exp−iat = 3600s` under the development settings; refresh cookie 30-day Max-Age per `development.py:132-133`). The P193 knobs were applied to the tunnel-facing api container and observed:

| Variable | Value set | Observed live |
|---|---|---|
| `Z_SANDBOX_WEBAUTHN_RP_ID` | `ledgersg.jesspete.shop` | passwordless begin answers `public_key.rpId = ledgersg.jesspete.shop` (audit R2-M-02 closed for the begin shape; a full ceremony needs a real authenticator) |
| `Z_SANDBOX_WEBAUTHN_ORIGIN` | `https://ledgersg.jesspete.shop` | in container env (with the RP pair above) |
| `Z_SANDBOX_CORS_ORIGINS` | `https://ledgersg.jesspete.shop` | **inert under development settings** — `CORS_ALLOW_ALL_ORIGINS = True` (`development.py:52`) still reflects an attacker origin with credentials (verified live). The knob bites only under production settings; do not read this row as "CORS tightened" on the mirror |
| `Z_SANDBOX_TRUSTED_PROXIES` | `127.0.0.1` | set (the cloudflared loopback peer is the immediate proxy on this host; rate-limit keying then follows the forwarded chain per `common/ratelimit.py`). Not independently probe-verified this refresh beyond env presence in the container |
| `Z_SANDBOX_HEALTH_DETAIL_TOKEN` | random per recreate (runtime-only, not committed; read it back with `docker exec z_sandbox_api printenv HEALTH_DETAIL_TOKEN`) | public `/api/v1/health/` shrunk to `{"status","database","version"}`; with `X-Health-Token` the full body (`audit_emit`, `breach_corpus`) returns; compose healthcheck sends it and reports healthy (audit R1-L-2 closed live) |

Still operator-side, unchanged by this redeploy: Cloudflare Access gating, demo-credential rotation, edge HTTPS/HSTS, and the single-hostname topology (the split-host reload bounce was re-verified live in both CLI browsers). Token rotation: mint a new value and recreate `api` with it — sessions are unaffected (JWT signing key unchanged).

---

# Execution addendum — 2026-12-12 P200 mirror refresh (supersedes the CORS row above)

P200 Leg A (`51fc0dfa`) fixed the residual the P199 record caught: `config/settings/development.py` read `CORS_ALLOW_ALL_ORIGINS = True` unconditionally, so the operator's `CORS_ALLOWED_ORIGINS` knob never bound under development settings. The fix: `CORS_ALLOW_ALL_ORIGINS = not _cors_config("CORS_ALLOWED_ORIGINS", default="")` — knob set (env var or the documented `.env` line) → allow-all OFF and the explicit list binds; unset → the DX allow-all default stands byte-identical.

The api+web images were rebuilt from HEAD on the HELD v1.2.57 volumes (no schema rung in P200 — census holds 42/141, no wipe) and the tunnel-facing api recreated with the same P193 values (fresh random `Z_SANDBOX_HEALTH_DETAIL_TOKEN`). Observed live after the rebuild:

| Probe origin | Result |
|---|---|
| `https://ledgersg.jesspete.shop` (the knob's value) | reflected exactly, with credentials |
| `https://attacker.invalid` | **no Access-Control headers at all — refused** (pre-rebuild containers reflected it: the baked `/app` copy predated the fix) |
| `http://localhost:3000` | refused while the knob is set (loopback suite legs recreate api plain, knob unset, DX default) |

In-mirror rows: backend `test_cors_knob_binding_p200.py` 2/2 + the count-parity gate 6/6 (from `/repo`); web register-claim module 6/6 from the baked `/app` tree (the P200 flip-guard row). The P199 table row for `Z_SANDBOX_CORS_ORIGINS` above is retained as the dated record of that redeploy; this addendum is the current truth.

---

# Execution addendum — 2026-12-13 P205 mirror refresh (the two new compose knobs)

The mirror was refreshed from HEAD (`2e3c1a2d`): volumes wiped (four schema rungs behind at v1.2.57 → fresh initdb at v1.2.61), images rebuilt, FULL canonical run green in-mirror (3594/1312/86 — backend 506s, e2e 9.0m). The compose gained two knobs since P200 (`x-dev-env`): both were applied to the tunnel-facing containers this refresh and observed live:

| Variable (host) → container | Value set | Observed live |
|---|---|---|
| `Z_SANDBOX_BUILD_SHA` → `LEDGERSG_BUILD_SHA` (P201) | `git rev-parse HEAD` at the compose invocation (the compose's own documented refresh-run contract) | public `/api/v1/health/` carries the additive `build_sha` beside the status/connectivity/version trio (no detail-block leak); the token'd body carries it too. Unset = key absent (the additive contract) |
| `Z_SANDBOX_SESSION_HINT_DOMAIN` → `SESSION_HINT_COOKIE_DOMAIN` (P202) | `jesspete.shop` (the shared registrable domain) | login answers `set-cookie: session_hint=1; Domain=jesspete.shop; …` — the web host's JS now sees the marker, the pre-flight silent refresh fires after a full reload, and **the split-host reload bounce is closed live** (both CLI browsers: login → reload stays on `/dashboard/`). The HttpOnly refresh token stays host-only on the API host. Unset = the host-only DX posture, byte-identical |

The P193 five were re-applied unchanged (CORS still binds — attacker origin refused, allowed origin exact; health token rotated fresh, runtime-only). The runner's `compose()` now forwards both new knobs like the P193 five. Dated records above are retained as history; this addendum is the current truth.

**P206 note (2026-12-14):** the canonical counts moved 3594 → 3615
backend (+21 the file-seam-integrity wave's rows — no schema rung, the
census holds at 42/141, the pins stay v1.2.61; a mirror refresh needs
only the image rebuild). The expect-lines in
`docker/run_z_sandbox_tests.sh` now read 3615/1312/86.

**P208 note (2026-12-14):** the canonical counts moved 3647 → **3676**
backend (+29 the filing-seam-four-eyes rows: the four-eyes filing
toggle `require_four_eyes_filing` [the org policy registry's new key
— an org-level maker-checker control, no env knob], the
manual-journal control-account guard, the frequency-transition
control, the Box-13 variance gate + the BCRS deposit guard). NO
schema rung (v1.2.62 pins hold — no function application on refresh);
web 1312 / e2e 86 unchanged (no web-code change); badge **5074**.

**P207 note (2026-12-14):** the canonical counts moved 3615 → **3647**
backend (+32 the MFA-policy-resolver wave: the resolver rung v1.2.62 —
audit 4's R8-H3 closed by the SECURITY DEFINER resolver
`core.resolve_enforced_mfa_bindings`; the IGDS onboarding write surface
F-02; the registration-date bound F-07; the API-guide route sweep's
doc-test R9-L5). **Schema rung v1.2.62 — FUNCTION ONLY**: the census
holds at 42/141, but an existing v1.2.61 mirror volume needs the one
idempotent function application (the `CREATE OR REPLACE` from the
schema file on both DBs — a fresh initdb carries it by construction).
The expect-lines in `docker/run_z_sandbox_tests.sh` now read
3647/1312/86; the badge 5045.

---

# Execution addendum — 2026-12-14 P215 mirror refresh

Volumes wiped (v1.2.61 → v1.2.66, four more rungs), images rebuilt from HEAD `5ed53f1c` (Django 6.0.11), FULL canonical run green in-mirror (3777/1314/86). The seven knobs re-applied unchanged in shape: public health carries `build_sha` beside the trio (now `5ed53f1c…`), the hint cookie still carries `Domain=jesspete.shop` (browser reload-survives re-verified), CORS attacker-refused held, health token rotated fresh.

One environment execution note worth more than the knobs: the refresh's early attempts failed intermittently on write paths only (register 500, confirm `internal_error`, empty confirm bodies) while reads stayed green. Root cause was the HOST disk at 100% (`/Home1` — Docker builder cache 13.4GB; the DB checkpointer eventually PANIC'd on a temp write and crash-recovered cleanly, substrate intact). `sudo docker builder prune -f` reclaimed 11.13GB (disk 100% → 91%) and every transient vanished — isolated register→confirm loops ran 3/3 green. New standing rule: check `df -h` on the Docker root before debugging any write-path 500 (README pitfall #23). The runner also gained, in-step: census move-aside for named root FILES, FR mint retries, and a register/confirm warm-up smoke.

---

# Execution addendum — 2026-12-14 P216 (the truth-corpus + payment-evidence-bounds wave)

No new env knob this wave. The contract changes an operator can see: a
future-dated `payment_date` on the pay endpoint answers the typed 400
`future_dated_payment`; the IGDS filing-amounts presentation (Boxes
18/19/20) renders whole dollars; three operator validation messages
dropped their Python-repr text. The count surfaces moved: the
manifest/README/AGENTS/PAD/CLAUDE rows read 3868/1314/86 (badge 5268);
`docker/run_z_sandbox_tests.sh`'s expect-lines follow. A mirror
refresh at this rung needs NO schema work and NO venv work — the
rebuild bakes the new tree.

---

# Execution addendum — 2026-12-15 P216 mirror refresh

Volumes wiped by instruction (fresh initdb at the same v1.2.66 rung — P216 added no schema change; census 42/141 both DBs), builder cache pruned pre-emptively (793.8MB), images rebuilt from HEAD `508d838c`, FULL canonical run green in-mirror on the first pass (3791/1314/86; backend 531s, e2e 7.7m). The seven knobs re-applied unchanged in shape: public health self-reports `build_sha` = `508d838c…`, the hint cookie still carries `Domain=jesspete.shop` (browser reload-survives re-verified), CORS attacker-refused held, health token rotated fresh. No suite incidents this refresh — the pitfall #23 pre-emptive prune plus the P215 runner hardening (census move-aside incl. root files, FR retries, warm-up smoke) carried the run clean first pass. One post-run trap defect found and fixed: the cleanup's plain `-e` test never restores moved-aside RELATIVE symlinks (broken while in the backup dir — their targets resolve against the wrong root), so the two owner root files were left in the backup dir; restored manually intact, and the trap now tests `-e || -L` like the move-aside guard (same defect as the P215 incident, now root-caused).

---

# Execution addendum — 2026-12-15 P221 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.67** (P220 FUNCTION-only v1.2.66 + P221 ADD-COLUMN×3+CHECK v1.2.67; census 42/141 both DBs), builder cache pruned (793.8MB), images rebuilt from HEAD `3622aa4d`, FULL run green after two at-source fixes (below): backend **3842** (511s) / web **1314** / e2e **86** (7.4m) — the first post-fix run carried one p186 timing flake (re-proven 3/3 in isolation; clean on the leg re-run).

**Two genuine at-HEAD defects found by execution, fixed at source:** (1) `database_schema.sql` line 8683 — a missing comma in the final `chk_event_log_action` re-derive made Postgres concatenate `'IGDS_APPROVAL_WITHDRAWN'` and `'MFA_DEVICE_LOCKED'` into one bogus word; both real words vanished from the CHECK, so every such audit emit failed, was swallowed fail-open (silent audit-row loss in production), and poisoned its transaction in tests (36 failures on fresh load). Fixed with the comma; live constraint word list verified post-load. (2) The p207 API-guide sweep-note pin's 5000-byte window outgrown again (P214 at byte 5544) — widened to 6000 per the P219 convention. Neither fix changes any count (manifest 3842/1314/86 holds). The seven knobs re-applied unchanged: `build_sha` = `3622aa4d…`, hint-domain closure intact, CORS held, health token fresh.

---

# Execution addendum — 2026-12-15 P222 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.67** (no rung change — P222 was file-internal; census 42/141 both DBs), builder pruned (793.9MB), images rebuilt from HEAD `bb420eb8`, FULL canonical run green **first pass** (3853/1314/86; backend 511s, e2e 7.8m). The bug #4 regression shape verified on the fresh load: `chk_event_log_action` word census = 39 words on both DBs, zero merged, `IGDS_APPROVAL_DECLARED`/`IGDS_APPROVAL_WITHDRAWN`/`MFA_DEVICE_LOCKED` separate entries. Upstream context (session_450): the mirror's bug #4 became the P222 wave — the standing gate `test_audit_vocab_live_census_p222.py` found six MORE latent comma sites in intermediate vocabulary blocks (only the final block governed fresh loads, hence the mirror's one-comma fix sufficed there); all closed file-internally. Seven knobs re-applied: `build_sha` = `bb420eb8…`, closure intact, CORS held, token fresh. No incidents.


## P223 (2026-12-15) — no new environment knobs; two new health-probe arms

The P223 wave (the report-5/report-6 code rows) adds NO environment
variable — the two new health-probe arms (the merged-audit-vocabulary
census + the append_event organisation existence check) read the
databases through the existing container exec seam, no knob. The
`Z_SANDBOX_*` family is unchanged; the dev/demo posture stays IGNORED
per the owner's standing instruction.

---

# Execution addendum — 2026-12-16 P225 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.68** (the P224 journal INSERT-seal rung; census 42/141 both DBs), builder pruned (793.9MB), images rebuilt from HEAD `aca87402`, FULL run green after two in-step fixes: backend **3879** (532s) / web **1314** / e2e **86** (7.6m). Run 1 read 3876/3-failed: (1) the p213 poster gate — poster's sprint tile + plan links still named P224 (register head P225); re-aimed at source in `docs/ledgersg_poster.html`. (2) The p224 T11 seal row + one unnamed sibling — loopback-forwarder timing (the runner's flat `sleep 2` raced the relay bind; the p224 gate's raw psycopg connects to `host=localhost` need the relay). Runner hardened: `start_forwarder` polls until the relay answers (≤15s). Isolated p224 file 8/8, backend-leg re-run clean. Post-load: P224 composite FKs ×3 + seal trigger present both DBs; `chk_event_log_action` census intact. Seven knobs re-applied: `build_sha` = `aca87402…`, closure intact, CORS held, token fresh.

---

# Execution addendum — 2026-12-16 P230 upstream brief

The seam-completion wave adds NO environment variable (the class
unification + the refresh gate are code changes; no knob moves) —
but it LANDS the compose scripts-mount fix the P229 addendum below
claimed and the tree never carried: the mounts read
`../../scripts:/repo-scripts:ro` as of P230 (verify with
`grep 'scripts:/repo-scripts' apps/backend/docker-compose.yml`).
The orchestrator's `shell` now forwards args (`shell -c 'pwd'`
works), `stack_test` honours `POSTGRES_TEST_DB`, and the health
check + 02-test-db.sh carry the exhaustive ten-privilege grant
census. The mirror target moves to **4017 / 1314 / 86** at schema
v1.2.72 (NO rung — no wipe requirement beyond the standing P226
note).

# Execution addendum — 2026-12-17 P236 upstream brief

The mirror target moves to **4142 / 1316 / 86** at schema **v1.2.77** (the journal-invariant backstop rung — validate_balance's per-line base-vs-transaction arm + the per-currency transaction arm; the NEW enforce_period_date_window period backstop; the NEW force_posting_txid INSERT force; the census gate 42/141 unchanged): a mirror refresh runs `python3 scripts/apply_p236_rung.py` (both live DBs) or a plain rebuild (the schema file carries the P236 rung section + the `\set ON_ERROR_STOP on` header; the END banner re-pinned at v1.2.77). The financial reports aggregate the base-currency columns; the tax-code PATCH's statutory family answers the typed `statutory_field_immutable`; the login form renders `mfa_locked` on the cold form; the health body's ungated `build_sha` shortens to the 8-char form. The runner expect-lines read 4142/1316/86.

# Execution addendum — 2026-12-17 P235 upstream brief

The mirror target moves to **4117 / 1314 / 86** at schema **v1.2.76** (the tombstone-backstop rung — the immutability trigger's EXPIRED terminality; the census gate 42/141 unchanged): a mirror refresh runs `python3 scripts/apply_p235_rung.py` (both live DBs) or a plain rebuild (the schema file carries the P235 rung section). The pay seam's EXPIRED refusal is the new typed `return_expired_unpayable`; the declare seam's is `return_expired_undeclarable`. The tests-tree mypy pin re-pins 3441 → 3432 (the annotation slice); the runner expect-lines read 4117/1314/86.

# Execution addendum — 2026-12-16 P234 upstream brief

The mirror target moves to **4100 / 1314 / 86** at schema **v1.2.75** — **NO schema rung this wave** (v1.2.75 holds; a fresh build and an existing mirror both run unchanged): the remedy-truth wave (the EXPIRED tombstone's refusals name the honest remedy at both seams — the typed codes `return_expired_immutable` / `return_expired_unfileable`; the create-f8 race catch narrows to the DDL's own unique violation, every other integrity failure surfacing the typed `f8_create_refused` refusal) + the env-parity wave (the `WEBAUTHN_RATELIMIT_IP`/`_USER` pair becomes a live env knob — default-parity, env unset = the byte-identical budgets; the compose passes neither so the container defaults hold). The runner expect-lines read 4100/1314/86; the census gate (42/141) is unchanged.

# Execution addendum — 2026-12-16 P233 upstream brief

The mirror target moves to **4081 / 1314 / 86** at schema **v1.2.75** (the terminality-and-truth rung: the immutability trigger's evidence-append clause hardens from the LIKE prefix test to the LITERAL prefix test — `left() IS NOT DISTINCT FROM`; the service level: the EXPIRED tombstone refuses force-recompute, the F8 degenerate segment refuses typed, the create race answers with the winner). A fresh build picks the rung up from the schema file; an existing mirror applies it idempotently via `python3 scripts/apply_p233_rung.py` (the apply_p232 precedent). The runner expect-lines and the census gate (42/141) are unchanged in form.

# Execution addendum — 2026-12-16 P232 upstream brief

The mirror target moves to **4061 / 1314 / 86** at schema **v1.2.74** (the F8-creation-route rung: the trigger's append-only AMENDED-row evidence clause + the 'EXPIRED' status widening + the fresh-install FK dedup on gst.return). A fresh build picks the rung up from the schema file (the fresh-load shape at the CREATE TABLE + the trigger body); an existing mirror applies it idempotently via `python3 scripts/apply_p232_rung.py` (the apply_p231 precedent). The runner expect-lines and the census gate (42/141) are unchanged in form.

# Execution addendum — 2026-12-16 P231 upstream brief

The mirror target moves to **4036 / 1314 / 86** at schema **v1.2.73** (the F7-supersession rung: the lineage triple + the unique-constraint split on gst.return). A fresh build picks the rung up from the schema file (the fresh-load shape at the CREATE TABLE); an existing mirror applies it idempotently via `python3 scripts/apply_p231_rung.py` (the apply_p229 precedent). The runner expect-lines and the census gate (42/141) are unchanged in form.

# Execution addendum — 2026-12-16 P229 upstream brief

The register-retirement wave adds NO environment variable — the resource-layer revocation (`core.app_user.access_revoked_before`) and the §15 reference-grant rung are schema/service changes; no knob moves. The `Z_SANDBOX_*` family is unchanged; the dev/demo posture stays IGNORED per the owner's standing instruction. In-step backend-Docker repairs the next rebuild picks up: the compose scripts mount `../scripts` → `../../scripts` (the stack was dead as written — the repo root scripts), the orchestrator's seed/reset paths + the `shell` no-arg repair + `restart --wait`, `POSTGRES_TEST_DB` wired into the compose db env, and the health check's P229 rung probes (the cutoff column + the read-only reference grants on both DBs) + the orchestrator `version` markers. The mirror target moves to **3998 / 1314 / 86** at schema v1.2.72 (the standing wipe requirement from the P226 brief carries).

---

# Execution addendum — 2026-12-17 P235 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.76** (nine rungs above the mirror's prior v1.2.68 load; census 42/141 both DBs), preceded by a system prune (3.433GB reclaimed — stopped containers, dangling images, networks, build cache; other projects' volumes untouched; disk 94% → 91%). Images rebuilt from HEAD `a19e9a7e`; FULL run green after two in-step fixes: backend **4117** (606s) / web **1314** / e2e **86** (7.9m). Fixes: (1) upstream lint findings in `scripts/verify-screenshots-session475.py` (F541/E501/I001) fixed at source — the p161/p178 scripts gates; (2) the runner's PIPESTATUS capture bug (the tee-logging arc: two sequential expansions die under `set -u`; snapshot the array in one expansion, three sites). Post-load: census 42/141, P235 tombstone trigger arms present, vocab census intact. Seven knobs re-applied: `build_sha` = `a19e9a7e…`, closure intact, CORS held, token fresh. The `Z_SANDBOX_*` family is unchanged by the P226–P235 waves (the P229 revocation cutoff + P235 tombstone arms are schema/service-level; the mirror's initdb chain inherits the first-boot writer probes).

# Execution addendum — 2026-12-18 P242 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.82** (five rungs above the mirror's prior v1.2.76 load — v1.2.77 journal-invariant backstop, v1.2.78 settlement ledger, v1.2.79 UEN claim, v1.2.80 filing break-glass, v1.2.82 index rider; the census MOVES **42/141 → 46/151** across the three register rungs, both DBs), preceded by a system prune (1.983GB reclaimed — stopped containers, dangling images, unused networks, build cache; other projects' volumes untouched; disk 93% → 91%). Images rebuilt from HEAD `b6a59f9e`; FULL run green **first pass**: backend **4292** (663s) / web **1316** (161 files) / e2e **86** (7.8m). In-step: the runner's census gate re-pinned from the stale 42/141 pair to **46/151** (the initdb chain's 02-test-db.sh already expected 46/151 fail-closed — the runner gate would have failed the run); harness note — the first launch died to the shell tool's 600s timeout SIGTERM mid-web-export, relaunched detached (setsid) on the warm build cache, trap restored cleanly. Post-load: census 46/151 both DBs, the P242 `uq_filing_break_glass_one_active` index present both DBs, vocab census intact, demo login OK. Seven knobs re-applied: public health = trio + short `build_sha` `b6a59f9e` (token'd body full), closure intact (browser login → full reload stays `/dashboard/`), CORS attacker-refused / allowed exact, `rpId` = ledgersg.jesspete.shop, token fresh. The `Z_SANDBOX_*` family is unchanged by the P236–P242 waves (the census moves are schema-level — settlement/uen_claim/filing_break_glass tables + policies; no new env knob).

# Knob note — 2026-12-18 P254 (upstream; the mirror refresh stays REGISTERED)

Upstream P254 lands **one new backend knob**: `MFA_RECOVERY_PEPPER` (the
recovery-digest server pepper — report _4's LSG18-L06b hardening half):
with it set, the recovery-code mint writes HMAC-SHA-256 digests under the
pepper and the consume probes BOTH forms (the dual-read migration window
— pre-pepper rows keep consuming); the production boot gate is
`ledgersg.E100` (recovery rows with no pepper refuse the production
boot). The dev mirror keeps the EMPTY default (the z_sandbox dev
doctrine — IGNORED per the owner's standing instruction): no mirror knob
change, no census change, no schema rung (the pepper is
service/settings-level). The mirror refresh itself stays REGISTERED
(Docker unavailable in the authoring sandbox this session); the next
refresh applies the knob documentation only — `apps/backend/.env.example`
carries the annotated block.

# Execution addendum — 2026-12-19 P254 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.87** (six rungs above the mirror's prior v1.2.81 load — the v1.2.82 rider probes, the intervening rungs, v1.2.86 session_revoke, v1.2.87 TOTP skipped_window_start; the census MOVES **45/150 → 48/157**, both DBs), preceded by a system prune (39.57MB this cycle — the P242 post-prune had cleared the reclaimable set; disk holds 91%). Images rebuilt from HEAD `18d84a70`; run 1 read backend 4426/5-failed (web + e2e green), closed in-step: (1) six mypy errors over the tests-ratchet pin (3432) fixed at source — P251's two `token_backend.decode` sites (the file's own `cast("Token", …)` pattern), P253's unannotated `_revoke_legacy_recovery_siblings(exclude_pk: uuid.UUID)`, P254's E100 `_rows` assert-narrowing, coverage_service ×2 (`str(value)` + the `is_configured()` property-call runtime bug — a bool called whenever a settings row existed); (2) the p244 rung-history gates' hardcoded author-sandbox psql path — the runner shims the container psql onto it in the backend-leg prep; (3) a3's apply-path ledger stamp — the runner stamps the current header version's fresh-boot row in place on both DBs (version + sha256 derived from the mounted schema file). Final FULL run ALL GREEN: backend **4431** (685s) / web **1343** (165 files) / e2e **86** (7.6m). Post-load: census 48/157 both DBs, stamp `1.2.87|manual|<live hash>`, vocab intact, demo login OK. Seven knobs re-applied: public health = trio + short `build_sha` `18d84a70` (token'd body full), closure intact (browser login → full reload stays `/dashboard/`), CORS attacker-refused / allowed exact, `rpId` correct, token fresh. The `Z_SANDBOX_*` family is unchanged by the P243–P254 waves (the `MFA_RECOVERY_PEPPER` knob rides its empty dev default in the mirror — no compose change; the census moves are schema-level). Launched detached (setsid) from the start this cycle.

# Execution addendum — 2026-12-19 P262 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.87** (the version + census HOLD from the mirror's prior load — 48/157 both DBs; the schema FILE's bytes moved across the P255–P262 waves — the P258 composite-FK constraint swap + the P259/P260 extraction-fence block relocations — so the runner's ledger stamp re-armed to the new live sha256 `3fb33ee8…`), preceded by a system prune (39.57MB — the P254 post-prune had cleared the reclaimable set; disk holds 91%). Images rebuilt from HEAD `82f5c378`; FULL run green **first pass — no in-step defects**: backend **4489** (670s) / web **1343** (165 files) / e2e **86** (8.4m). The P254 runner arming carried clean (p244 psql shim + ledger stamp both DBs). Post-load: census 48/157 both DBs, stamp `1.2.87|manual|3fb33ee8…`, vocab intact, demo login OK. Seven knobs re-applied: public health = trio + short `build_sha` `82f5c378` (token'd body full), closure intact (browser login → full reload stays `/dashboard/`), CORS attacker-refused / allowed exact, `rpId` correct, token fresh. The `Z_SANDBOX_*` family is unchanged by the P255–P262 waves. Launched detached (setsid).

# Execution addendum — 2026-12-20 P273 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.89** (two rungs above the prior mirror load v1.2.87 — P264 v1.2.88 + P265 v1.2.89 standing-register closure; the census HOLDS **48/157** both DBs; the schema file's bytes moved +245/−9 lines so the ledger stamp re-armed to the new live sha256 `be64d755…`), preceded by a system prune (39.57MB — the prior post-prune had cleared the reclaimable set; disk holds 91%). Images rebuilt from HEAD `2e803f7e`; run 1 read backend 4636/1-failed — the P266 boot-object-set gate shells out to `rg`, and the api image lacked ripgrep: `docker/z-sandbox-backend.Dockerfile` now installs `ripgrep` (mirror-only fix; rebuilt image verified `/usr/bin/rg` ripgrep 14.1.1). Run 2 read backend 4637 + web 1 flake + e2e 86: `auth-provider-completion.test.tsx` asserted `can_file_gst` after waiting only for `"authed"` — `/auth/me/` renders before `/organisations/` populates `currentRole`; the wait now targets `"authed|Org A"` (test-only fix). Final full run ALL GREEN: backend **4637** (743s) / web **1361** (165 files) / e2e **86** (8.0m). Post-load: census 48/157 both DBs, stamp `1.2.89|manual|<live hash>`, vocab intact, demo login OK. Seven knobs re-applied: public health = trio + short `build_sha` `2e803f7e` (token'd body full), closure intact (browser login → full reload stays `/dashboard/`), CORS attacker-refused / allowed exact, `rpId` correct, token fresh. The `Z_SANDBOX_*` family is unchanged by the P264–P273 waves; the `ripgrep` apt package is a Dockerfile build-time addition only (no env knob).

# Execution addendum — 2026-12-21 P284 mirror refresh

Volumes wiped by instruction → fresh initdb at schema **v1.2.96** (seven rungs above the prior mirror load v1.2.89 — P274 v1.2.90, P275 v1.2.91, P278 v1.2.92, P279 v1.2.93, P280 v1.2.94, P281 v1.2.95, P282 v1.2.96; P283/P284 no rung; the census HOLDS **48/157** both DBs; the schema file's bytes moved +618/−33 lines so the ledger stamp re-armed to the new live sha256 `b7519e66…`), preceded by a system prune (0B — the prior post-prune had cleared the reclaimable set; disk holds 91%/14G free). Images rebuilt from HEAD `68cd9402`; run 1 read backend 4805/2-failed (web + e2e green) — both failures the p235 mypy slice over one error: P274's precision check at `coverage_service.py:1051` negated `Decimal.as_tuple().exponent` (typed `Literal['n','N','F'] | int`; ratchet 3429 > pin 3428); narrowed with `isinstance(exponent, int)` (behavior-identical — the finite-value guard above refuses the str-exponent shapes); targeted slice re-ran 2/2 green; the owner committed it mid-run as `d3312859` "z-sandbox fix patch". Final full run ALL GREEN: backend **4807** (720s) / web **1381** (168 files) / e2e **86** (8.4m). Post-load: census 48/157 both DBs, stamp `1.2.96|manual|<live hash>`, vocab intact, demo login OK. Seven knobs re-applied: public health = trio + short `build_sha` `d3312859` (token'd body full), closure intact (browser login → full reload stays `/dashboard/`), CORS attacker-refused / allowed exact, `rpId` correct, token fresh. The `Z_SANDBOX_*` family is unchanged by the P274–P284 waves.

# Knob note — 2026-12-28 P319 (the env-level test/docker knob set, documented)

The P319 env-drift sweep surfaced three variables read by the code but
carried by no template — all three are environment-level knobs by design
(the P110 contract: docker/test-stack knobs live in the runtime
environment or the compose environment blocks, never in
`apps/backend/.env`):

| Variable | Read by | Default | Purpose |
|---|---|---|---|
| `DOCKER_HEALTH_API_URL` | `tests/check_docker_health.py` | `http://127.0.0.1:8000/api/v1/health/` | the health probe's target URL — set it when the api serves a non-default bind (the compose service map, the sandbox loopback forwarder) |
| `DOCKER_HEALTH_TOKEN` | `tests/check_docker_health.py` | empty (falls back to `HEALTH_DETAIL_TOKEN`) | the `X-Health-Token` value for the detail-gated probe — the P193 gate's docker-side twin |
| `TEST_REDIS_URL` | `config/settings/testing.py` | `redis://localhost:6379/1` | the test cache/broker location — set it when the test Redis serves a non-default port (the sandbox's 6383 forwarder) |

The `Z_SANDBOX_*` family is unchanged by the P285–P333 waves (the
recorded mirror refreshes end at P284; the standing-register rungs
since are schema/service-level — P326's container-lane mirror touched
only the backend-Docker family's probes, no env knob). The mirror rebuild itself stays with
the owner per the standing instruction (z-mirror handled
independently; this note documents the knob surface only).

# Mirror note — 2026-12-30: the PG 17 mirror at the v1.2.108 rung

The mirror's `db` image is `postgres:17-trixie` (digest-pinned, the
same multi-platform manifest the P110 backend stack carries since
P179) — the lead's sandbox runs Debian PostgreSQL 17.12; no PG 16 image
remains in the mirror. Both databases boot from the schema file's
CURRENT banner on an empty volume through the initdb chain
(`01-schema.sql` → `02-test-db.sh`, which verifies both databases
fail-closed at the 48/158 census and the rung probes → `03-app-role.sh`
→ `04-demo-substrate.sh`). The schema file's populated-database GUARD
(P332) refuses a load over a populated database unless
`-v ledgersg_force_reload=1` is passed; initdb loads fresh databases
only, so the guard never fires there. A stale volume is flagged by the
runner's census gate or the health probes: apply the current rung
host-side (`python3 scripts/apply_p332_rung.py`, both databases) or
wipe the volumes. Expected suite totals are never typed into these
notes — read `scripts/status_manifest.json` at run time. No new env
knob ships with this note; the `Z_SANDBOX_*` family is unchanged and
the dev-mirror posture (DEBUG on, demo credentials) is deliberate.

## P341 note (2027-01-01)

No env knob ships with this wave. The `Z_SANDBOX_*` family is unchanged and the dev-mirror posture (DEBUG
on, demo credentials, published runner key) remains deliberate. The e2e credential knobs the harnesses
share with the suite — `E2E_DEMO_EMAIL`, `E2E_DEMO_PASSWORD`, `LEDGERSG_API_BASE` — now also drive
`apps/web/audit_live_api.py` and `apps/web/audit_zero_filing.py` unchanged in name.

## P342 note (2027-01-01)

No env knob ships with this wave. The `Z_SANDBOX_*` family is unchanged and the dev-mirror posture (DEBUG on, demo
credentials, published runner key) remains deliberate. A reminder that survived the wave: the e2e suite and both
audit harnesses need `E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD` on every direct invocation — the hardcoded fallback was
retired in P99/L-04.

## P343 note (2027-01-01)

No env knob ships with this wave. The `Z_SANDBOX_*` family is unchanged and the dev-mirror posture (DEBUG on,
demo credentials, published runner key) remains deliberate.

## P344 note (2027-01-01)

No env knob ships with this wave. The `Z_SANDBOX_*` family is unchanged and the dev-mirror posture (DEBUG on,
demo credentials, published runner key) remains deliberate. The browser probe's knobs (`LEDGERSG_WEB_BASE`,
`LEDGERSG_API_HOST`) treat the loopback names as the same stack.

## P345 note (2027-01-01)

No env knob ships with this wave. The `Z_SANDBOX_*` family is unchanged and the dev-mirror posture (DEBUG on,
demo credentials, published runner key) remains deliberate.

# REMEDIATION PLAN — P214 — 2026-12-14 (session 428)

## The app-tier doc-truth wave — the backend README + the TESTING guide + the web STARTUP_GUIDE/README scaffold family (the drift class P213 closed on the poster + the Hostinger skill, found this session on the app-level operator docs) + the standing gate that pins them

The head: the standing audit sweep for stale live-figure surfaces (the
class P213's gate shut on the poster + Hostinger families; NEW
unpinned surfaces still need the manual sweep — this session's
sweep) re-run across every operator-facing doc OUTSIDE the corpus
gate's pinned set found **the app-tier doc family carrying stale
live claims** — `apps/backend/README.md`, `apps/backend/TESTING.md`,
`apps/web/STARTUP_GUIDE.md`, and `apps/web/README.md` — while every
corpus-pinned surface reads current (the p84 gate green inside the
3751 baseline; the p213 gate green):

- **F-A — `apps/backend/README.md` (the backend's operator front
  door, six stale rows):** the prerequisites row reads "**Python
  3.13+**" (the pyproject pins `requires-python = ">=3.12"`; the
  corpus-pinned README.md + DEPLOYMENT.md both read 3.12+; the live
  venv runs 3.12.16); the Project Structure tree's schema row reads
  "**schema v1.2.4**" (the schema header: **v1.2.65** — sixty-plus
  rungs stale); the Design Principles row reads "**130 columns**"
  NUMERIC(19,4) (the live DB census: **61**); the Testing block's
  example reads "**pytest apps/core/tests/test_auth.py**" (the path
  does not exist — the real layout is `tests/`); the Development
  Commands block lists "**make migrate**" as a runnable command (the
  target is the deliberate exit-1 SQL-First guard — a fresh host
  following the README hits an error by design); and the API
  Endpoints table's row reads "**GET /api/v1/{org_id}/invoices/**"
  (the route does not exist — the real list route is
  `/api/v1/{org_id}/invoicing/documents/`).
- **F-B — `apps/backend/TESTING.md` (the testing guide, three stale
  rows):** the Fixture Failures block reads "Test database exists
  (`ledgersg_test`)" (the settings' canonical default is
  **`test_ledgersg_dev`** — `config/settings/testing.py` reads the
  environment only, default `test_ledgersg_dev`); the same block
  reads "**Migrations are applied**" as a fixture prerequisite (the
  suite runs `--reuse-db --no-migrations` — migrations are
  permanently disabled in this architecture; `make migrate` exits 1
  by design); and the tail status block reads "**Test Count: 51** /
  Last Updated 2026-02-25" (the manifest: **3751**; the guide was
  truth-up'd in P115 but the tail block kept the February-era
  figures).
- **F-C — `apps/web/STARTUP_GUIDE.md` + `apps/web/README.md` (the
  web operator pair, four stale rows):** the STARTUP_GUIDE's runbook
  paths are foreign absolute paths — "**cd /home/project/Ledger-SG/
  apps/backend**" + "**source /opt/venv/bin/activate**" (no clone of
  this repo carries either path; the repo convention is
  `apps/backend/.venv`); the guide's Static Export Mode instructs
  "**npm run build**" + "**npm run serve**" (neither script exists
  in `apps/web/package.json` — the only production path is
  `build:server` per the P10/M-12 note); the guide's "Required
  Environment Variables" block presents the three
  `NEXT_PUBLIC_ENABLE_{PEPPOL,GST_F5,BCRS}` feature flags as
  required-and-read (the `.env.example` marks them "RESERVED — NOT
  read by the code"; only `NEXT_PUBLIC_API_URL` +
  `NEXT_OUTPUT_MODE` are live); and `apps/web/README.md` is the
  untouched create-next-app scaffold boilerplate (the P73
  dead-surface class's last scaffold artifact — it names no
  project truth, no command, no doc pointer).

The exposure read: these are the FIRST docs a backend or frontend
operator opens inside each app directory — a 3.13+ prerequisite
mis-states the floor; the v1.2.4 schema row mis-states the authority
by sixty rungs; the dead `pytest` path and the dead `build`/`serve`
scripts fail on a fresh host verbatim; the `invoices` endpoint row
names a route the URL config never resolves; the `ledgersg_test`
name and the "migrations applied" instruction contradict the
testing doctrine the pytest.ini itself enforces. The same wave as
P212's F-A and P213's F-A/F-B: the fix is BOTH the surface
corrections AND the standing gate that pins the class shut.

## 0a. Source-validation ledger (every row measured at THIS tree, `8f0189f1`)

- **The environment battery (the P213 matrix's own shape, re-proven
  before any change):** PG 17 rootless :5432 (both databases live,
  the schema header v1.2.65, the policy census 141), Redis :6379
  (PONG), the backend :8000 healthy
  (`{"status":"healthy","database":"connected"}`), the web :3000
  (307), the venv (Python 3.12.16 / Django 6.0.11), the
  vitest/playwright configs intact, the mobile-nav contract specs
  intact. All four services SURVIVED the recycle with their
  processes alive (the P186 shape — zero rebuild).
- **The baseline re-proven BEFORE any change: pytest 3751/3751**
  (8:12, zero failures — the P213 matrix reproduced exactly, zero
  flakes). **vitest 1314/1314 (160 files)** re-proven in-step.
- **The posture pair (the per-session cadence row): pip-audit 0
  known vulnerabilities** (only the editable-skip table) · **npm
  audit 0** (prod + full) — the P212 closure holds at this tree.
- **The four 2026-12-13 audit reports re-validated at THIS tree**
  (the standing ritual): every code-level row closed by the
  P206–P211 waves (the closure gates green inside the 3751); the
  dev-posture family IGNORED per the owner's standing instruction;
  R9-L6 parked per the P16 doctrine; the phone/fax-masking
  residuals unactionable without live canonical data. No new
  actionable rows.
- **The recent-changes audit (the owner's own ask, fresh eyes):**
  the P213 gate module re-read end-to-end (the nine rows + the
  manifest-direct idiom); the P211 notification seam's call sites
  verified (mfa_service ×3 + webauthn_service ×1); the P212 floor
  module re-read (three rows green); the mobile-nav shell re-read
  at source (the P23/FE-M1 translate-in-transition-list fix + the
  P13/H-2 visibility contract + the focus trap — all intact; the
  e2e family re-proves it live in the matrix below).
- **F-A measured:** the README rows read 3.13+ / v1.2.4 / 130 /
  `apps/core/tests/test_auth.py` (verified nonexistent) / the bare
  `make migrate` row / the `{org_id}/invoices/` endpoint row —
  against the pyproject pin (`>=3.12`, line 5), the schema header
  (v1.2.65), the live DB census (**61** NUMERIC(19,4) columns —
  `information_schema.columns WHERE numeric_precision=19 AND
  numeric_scale=4`, the canonical schema load), the real file
  (`tests/integration/test_auth_api.py`), the Makefile (the
  `migrate:` target at line 106 — `@echo "ERROR: this architecture
  is SQL-First…"` + `@exit 1`), and the URL config
  (`config/urls.py` mounts the org-scoped block under
  `api/v1/<uuid:org_id>/`; `apps/invoicing/urls.py` registers
  `documents/`, never `invoices/`).
- **F-B measured:** the TESTING.md rows read `ledgersg_test`
  (line 405) / "Migrations are applied" (the Fixture Failures
  block) / "Test Count: 51 · Last Updated 2026-02-25" (the tail) —
  against the settings' env-only default (`test_ledgersg_dev`,
  `config/settings/testing.py` line 71), the pytest.ini's own
  `--reuse-db --no-migrations` addopts, and the manifest's backend
  3751.
- **F-C measured:** the STARTUP_GUIDE reads the foreign paths
  (`/home/project/Ledger-SG` ×3, `/opt/venv/bin/activate`) / the
  dead scripts (`npm run build`, `npm run serve` — verified absent
  from `apps/web/package.json`'s scripts: the set is build:server,
  clean, clean:all, dev, dev:clean, lint, lint:fix, start,
  start:port, start:prod, test, test:all, test:coverage, test:e2e*,
  test:watch, typecheck) / the required-flags block naming the three
  ENABLE_* vars (verified absent from the codebase — the
  `.env.example`'s RESERVED section) — and the web README carries
  the create-next-app boilerplate ("This is a Next.js project
  bootstrapped with create-next-app", last touched 2026-02-24).

## 1. The legs (TDD — every RED measured against the current tree before its fix)

- **Leg A — the standing app-tier doc-truth gate (RED-first):** the
  new module `tests/security/test_apptier_doc_truth_p214.py`
  (13 rows in three classes) pins the app-tier doc family to the
  LIVE truth sources (the pyproject pins, the schema header, the
  test-DB census, the URL resolver, the Makefile, the settings'
  canonical DB name, the package.json scripts, the manifest):
  1. **the backend README's Python row** — the prerequisites floor
     == the pyproject's `requires-python` floor (RED: 3.13+ vs
     3.12+);
  2. **the backend README's schema-version row** — the Project
     Structure tree's schema mention == the schema file's VERSION
     header (RED: v1.2.4 vs v1.2.65);
  3. **the backend README's NUMERIC(19,4) column claim** — the
     Design Principles row's "(N columns across the schema)" == the
     live test-DB census (the p198 idiom; RED: 130 vs 61);
  4. **the backend README's pytest example paths** — every
     `pytest <path>.py` mention resolves to an existing file under
     `apps/backend/` (RED: the dead `apps/core/tests/test_auth.py`);
  5. **the backend README's make-command rows** — every `make X`
     mention in the Development Commands block names a real
     `apps/backend/Makefile` target, and the exit-1 guard pair
     (migrate/migrations) is not presented as a runnable command
     (RED: the bare `make migrate` row);
  6. **the backend README's endpoint rows** — every endpoint in
     the API Endpoints table resolves in the live URL config
     (`django.urls.resolve`, `{org_id}` substituted with a zero
     UUID) (RED: the `{org_id}/invoices/` row never resolves);
  7. **the TESTING guide's DB-name row** — the guide's test-DB name
     == the settings' canonical default `test_ledgersg_dev` (RED:
     `ledgersg_test`);
  8. **the TESTING guide's migration doctrine** — the guide must
     not instruct "migrations are applied"; it must carry the
     `--no-migrations` doctrine (RED: the fixture-prerequisites
     block);
  9. **the TESTING guide's tail count** — the tail "Test Count: N"
     == the manifest's backend figure (RED: 51 vs 3751);
  10. **the STARTUP_GUIDE's paths** — no foreign absolute paths
      (`/home/project`, `/opt/`); the venv row is the repo layout
      (`apps/backend/.venv`) (RED: the three foreign paths);
  11. **the STARTUP_GUIDE's npm scripts** — every `npm run X`
      mention exists in `apps/web/package.json`'s scripts (RED:
      `build` + `serve`);
  12. **the STARTUP_GUIDE's env block** — the required-variables
      block names only the `.env.example`'s LIVE pair
      (`NEXT_PUBLIC_API_URL`, `NEXT_OUTPUT_MODE`); the ENABLE_*
      trio is marked reserved-not-read or absent (RED: the trio
      presented as required flags);
  13. **the web README's project truth** — `apps/web/README.md`
      carries the live-docs pointer (DEPLOYMENT.md) and not the
      create-next-app boilerplate claim (RED: the boilerplate).
  GREEN: the surface corrections (Leg B) — all rows green together.
- **Leg B — the surface corrections:**
  - `apps/backend/README.md` — Python 3.13+ → **3.12+**; the
    schema row v1.2.4 → **v1.2.65** (the header's own figure); the
    Design Principles row 130 → **61** (DB-derived, the census the
    gate pins); the Testing block's example path →
    `pytest tests/integration/test_auth_api.py` (the real layout) +
    the canonical invocation note (`--reuse-db --no-migrations`
    rides the pytest.ini addopts); the Development Commands block's
    migrate row → the guard note (migrations permanently disabled —
    SQL-First; `make migrate` exits 1 by design); the Endpoints
    table's invoice row →
    `GET /api/v1/{org_id}/invoicing/documents/` + the
    API_CLI_Usage_Guide.md pointer for the full surface;
  - `apps/backend/TESTING.md` — the DB-name row →
    `test_ledgersg_dev` (the settings' canonical default; DB_NAME
    via the environment only); the fixture-prerequisites row → the
    doctrine row (the SQL-First schema loaded from
    `database_schema.sql`; the suite runs `--reuse-db
    --no-migrations`; migrations permanently disabled); the tail →
    Test Count **3751** (manifest-pinned) + the 2026-12-14 re-date;
  - `apps/web/STARTUP_GUIDE.md` — the foreign paths → the
    repo-relative layout (`cd apps/backend` + `source
    .venv/bin/activate`); the Static Export Mode section → the
    truth (the only production path is `build:server` per P10/M-12;
    the experimental `NEXT_OUTPUT_MODE=export` carries no build or
    serve script); the required-env block → the LIVE pair with the
    ENABLE_* trio marked reserved-not-read (the `.env.example`
    doctrine);
  - `apps/web/README.md` — the create-next-app boilerplate → a
    minimal project-true README (what the app is, the live-docs
    pointers, the canonical commands: dev / typecheck / test /
    test:e2e:full).
- **Leg C — the docs batch:** CHANGELOG **3.99.47**; the API guide
  **3.99.21** (the P214 register row — NO API surface change; the
  p207 guide-route gate's version pin re-aimed in-step); the corpus
  bump `scripts/bump_status_corpus_p214.py` (the ten surfaces + the
  TESTING.md tail count + the manifest: backend 3751 → 3751+N [N =
  the gate's own rows], badge 5151 → 5151+N); the docker-family
  P214 addenda on `docker/README.md` +
  `docker/z-sandbox-tests-execution_SKILL.md` (the F-A closure
  convention); the start_log_6 forward note's P214 line (a mirror
  refresh needs NO schema work and NO venv work — v1.2.65 + Django
  6.0.11 both hold; the rebuild simply bakes the new tree); the
  sandbox SKILL's lessons section (8a-unvicies — the session's
  live lessons); this session log `docs/session_428.md`; the
  worklog entry.
- **Leg D — the full matrix + the live proofs + the artifacts:**
  the whole battery (below) + the live proofs on :8000 (the health
  + the login 200 + the P210 read-posture surfaces) + the
  screenshots **2373–2380** (the login, the dashboard, the
  settings + settings#security, the invoices, the banking, the
  375px mobile-nav drawer CLOSED + OPEN pair — the pair verified
  differing).

## 2. The fallout forecast (the honest count, pre-registered)

- The new module adds its own rows to the backend suite (the
  corpus math: 3751 → 3751 + N; N = 13); ZERO existing tests are
  expected to move (a docs + gate wave — no production code, no
  schema rung, no web-code change).
- The mypy tests pin: the module is written fully-typed (the P213
  lesson applied at authoring time — the manifest read as JSON
  directly, no cross-tree import; every helper annotated) — the
  pin is expected to HOLD at 3441.
- The corpus bump moves the ten pinned surfaces + the manifest +
  the TESTING.md tail in one step (the p84 gate stays green through
  the bump); the p213 gate re-aims the Hostinger figure rows
  in-step (its own wave's mid-flight catch — the standing
  in-step convention).
- The P214 plan file itself is F-C row 13's expected register
  sibling: the plan, the corrections, and the gate land in the SAME
  commit (the same-commit doctrine).

## 3. The verification matrix (the canonical invocations, all to run this session)

pytest 3751 + N (the full battery, single-process `pytest -q
--reuse-db --no-migrations`) · vitest **1314/1314** (160 files) ·
tsc 0 · eslint 0E/0W · ruff ×2 0 (product + scripts) + the BARE
gate clean · mypy ratchet 0/0 (product) + the tests pin
**3441/3441** · rls_smoke **17/17** (the :8001 app-role daemon) ·
the docker backend-stack gates (static — inside the suite) ·
e2e:full **86/86** (the canonical runner, the mobile-nav family
inside: the P12/A-1+A-2, P13/H-2 + M-1, P23/FE-M1
translate-contract specs — the standing TailwindCSS v4 verdict
re-proven: **no v4 bug at this tree**) · the corpus-drift gate 4/4
(badge 5151 → 5151+N) · the env sweep zero-drift · pip-audit 0 /
npm audit 0 (re-proven above) · the live proofs (the health + the
login 200 + the read-posture surfaces on :8000) · the screenshots
2373–2380 (the drawer pair verified differing).

## 4. What this wave deliberately does NOT do

- No schema rung — v1.2.65 holds, the census HOLDS at 42/141.
- No production code, no API-surface change, no web-code change —
  a docs + gate wave (the corpus math is the only suite delta).
- The dev-posture family + the demo-credential literals stay
  IGNORED per the owner's standing instruction; R9-L6 stays parked
  per the P16 doctrine; the phone/fax-masking residuals stay
  unactionable without live canonical data.
- The era-stamped docs (ACCOMPLISHMENTS.md, AGENT_BRIEF.md,
  BACKEND_STATUS.md, the hostinger_vps_codebase status doc, the
  February-era research notes) stay era-stamped by design (the
  P64 mark-never-rewrite doctrine) — only the LIVE operator docs
  (the app-tier four) carry the corrections.

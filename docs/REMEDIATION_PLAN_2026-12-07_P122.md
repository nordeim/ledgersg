# Remediation Plan — P122: the known database-role password (audit 1's M-05)

> **Date:** 2026-12-07 · **Sprint:** P122 · **Session:** 264
> **Source register:** audit 1
> (`docs/Independent_Code_Review_Audit_Report_2026-12-07_1.md`),
> finding M-05 re-validated against the **P121-remediated** codebase
> (HEAD `0815fe6d`, schema v1.2.22) BEFORE this plan was written.
>
> **Baseline reproduced before any change:** backend **2019** (run 1,
> 59.69s; the ×2 confirmation rides the post-change gate) · tsc 0 ·
> mobile-nav **17/17 — the 70th consecutive verdict: NO TailwindCSS v4
> bug** · the stack survived with its processes (the eleventh
> consecutive session: PG 17 :5432, backend :8000 health 200, web :3000,
> /tmp/backend.log 8 MB — under the §7a OOM threshold).

## 0. The validation ledger

**M-05 (audit 1, Medium) — CONFIRMED, still live at v1.2.22.** The
finding: the known database-role password ships in the schema and the
compose defaults. Verified live in four places:

1. **`database_schema.sql` §15 (lines 3774/3777):** both login roles
   are created `WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION'` — a
   deployment that loads the schema without rotating leaves the roles
   reachable by anyone who can reach port 5432.
2. **`docker-compose.yml:47`:** `POSTGRES_APP_PASSWORD:
   ${LEDGERSG_DOCKER_APP_PASSWORD:-CHANGE_ME_IN_PRODUCTION}` — the API
   side (`DB_PASSWORD`, line 21) is `:?`-required, but the DB side
   falls back to the published one (the audit's exact drift).
3. **`backend_api_service_docker.sh:126-130`:** the orchestrator MINTS
   the placeholder into `.docker.env` ("the app role keeps the parity
   default") instead of a random like SECRET_KEY / DB_PASSWORD /
   REDIS_PASSWORD.
4. **No known-password boot guard:** the only production DB-role guard
   (`ledgersg.E095`, `config/settings/production.py`) rejects a
   *superuser/BYPASSRLS* role — nothing rejects a *known password*.

**The sandbox honesty note (verified live):** this dev environment's
own `ledgersg_app` role runs on the placeholder — the seven RLS/audit
test files connect with it (`password="CHANGE_ME_IN_PRODUCTION"`), and
the P80 runbook-truth gate pins the runbook↔test convention line. That
is the documented **dev parity**, intentional and gated; the audit item
is about a *production* deployment loading the schema unrotated, so
the dev parity password STAYS (the P80 chain is untouched), while the
schema/compose/orchestrator stop being its source and the production
boot refuses it.

**The register's other items** stay as registered (the P121 forward
ledger): the F5-panel UI note, the fallback-row exclusion/gating legs,
H-03 MFA (long-term), M-01 the catalogue parity, M-03/M-04, the
stamp-before-status reorder, the M-06/L-06 doc archival, H-05, F-13,
the live proofs.

## 1. The design (schema v1.2.23 + the boot guard)

The audit's fix, verbatim: "Create the roles `NOLOGIN` in the schema
and set passwords in the bootstrap script from required env vars
(`:?`, no default). Add a deploy check that fails if `rolpassword`
matches the placeholder."

- **The schema §15:** both roles created `NOLOGIN` — the placeholder
  string disappears from `database_schema.sql` entirely. The bootstrap
  seam is psql meta-variables: `\if :{?owner_password}` /
  `\if :{?app_password}` → `ALTER ROLE … WITH LOGIN PASSWORD :'…'` —
  the deployer passes the passwords at load time
  (`psql --set=app_password=… --set=owner_password=…`). No variables →
  the roles stay `NOLOGIN`: the deployment is UNREACHABLE (fail-closed),
  never open with a known password. Existing deployments are untouched
  (`IF NOT EXISTS` skips; no rotation is forced by the re-run — the
  E096 boot guard is what catches an unrotated production).
- **The compose:** line 47 becomes `:?`-required (both sides read the
  same `LEDGERSG_DOCKER_APP_PASSWORD`).
- **The orchestrator:** mints a RANDOM app password into `.docker.env`
  (the same `head -c 24 /dev/urandom | base64` recipe as the other
  secrets); the parity-default comment and the line-514 wording are
  corrected (the schema no longer carries any password).
- **The boot guard — `ledgersg.E096`** (the E095 precedent, the same
  `@checks.register("database")` shape): probe a connection to the
  configured DB host/port as the serving role with the placeholder
  password; if it AUTHENTICATES, `manage.py check` fails the boot. A
  login probe is the operational test of "rolpassword matches the
  placeholder" — PostgreSQL cannot verify a SCRAM verifier in SQL
  (`pg_authid` is superuser-only), so attempting the known password IS
  the check. Probe failure (auth or unreachable) → no finding (only a
  positive placeholder-auth fails the boot — conservative).
- **`docker-initdb/03-app-role.sh`** already ALTERs `WITH LOGIN
  PASSWORD` from the required `POSTGRES_APP_PASSWORD` — with the
  compose/orchestrator fixes the Docker path becomes fully
  random-password. `02-test-db.sh` needs no change (its scope is the
  test DB + the schema load + the counts probe; the roles are
  cluster-wide, created by 01-schema's run, passworded by 03).
- **No table, no policy, no enum change: 35 domain objects / 117
  policies UNCHANGED.** Schema v1.2.22 → **v1.2.23**, the changelog
  row, the §13 ladder rung, the version pins in-step (now EIGHT pin
  sites: p103/p107/p108/p109/p110/p111/p120-suite/p121-suite).

## 2. The work items (TDD, RED-first)

- **A1 —** `tests/security/test_known_role_password_p122.py` (NEW,
  ~12 tests). RED pins: the placeholder count in the schema file is 0;
  the `NOLOGIN` creation + the psql bootstrap seam present; the
  v1.2.23 header + changelog; the compose's `:?`-required form (no
  `:-CHANGE_ME_IN_PRODUCTION` fallback); the orchestrator mints a
  random (no placeholder write); the E096 check exists, is
  registered, returns the Error when the probe authenticates
  (monkeypatched probe), returns [] when the probe fails; 35/117
  unchanged; the dev-parity convention (the RLS tests' connect + the
  runbook line) stays intact.
- **A2 —** the schema v1.2.23 edits (§15 + header + changelog), the
  compose line, the orchestrator's mint, the E096 check in
  `config/settings/production.py`, the eight pin in-steps, the §13
  rung.
- **A3 —** the docs: DEPLOYMENT (the v1.2.23 rung + the fresh-clone
  ALTER/`--set` step + the P122 preamble), CHANGELOG, the manifest +
  the six surfaces, README (v0.8.7), AGENTS/CLAUDE heads, the API
  guide (3.56.0 — boot-time only, no endpoint change), both posters,
  the sandbox skill, `.env.example` (the P122 entry), the worklog, the
  session_264 log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (2019 + ~12) · vitest 920 (no web-source change) ·
tsc 0 · eslint 0 errors · ruff 0 tree-wide · mypy ratchet ≤823 ·
**e2e:full 81/81 ×2** (truncate /tmp/backend.log first — the §7a
lesson; never concurrent with pytest) · rls_smoke 13/13 · the corpus
gate (manifest bumped FIRST) · the Docker static gates · the env sweep
· the mobile-nav probe (the 71st verdict) · the screenshots (the
session-264 set) · the schema gates (v1.2.23 header + changelog + the
§13 rung; 35/117 unchanged).

## 4. Registered forward (deliberately not executed)

The F5-panel UI note for the fallback count · the fallback-row
exclusion/gating legs (data remediation) · H-03 MFA/TOTP + step-up ·
M-01 the tax-code catalogue parity · M-03 the audit-coverage extension
· M-04 the superadmin central helper · the stamp-before-status reorder
(the §11e full-freeze enabler) · the M-06/L-06 doc archival · H-05 the
changed_fields window disclosure · audit-2 M-04/M-05/M-07 · F-13 ·
the live Docker build proof · the live InvoiceNow AP round-trip ·
IRAS API filing.

# Session 671 — P333 (2026-12-30)

**The wave**: the P330–P332 diffs under fresh eyes (two independent
reviews — the backend half and the web/ops half) plus the report-4 rows
P330–P332 never dispositioned, validated at source and taken wave by
wave with TDD; the owner-requested documentation and Docker follow-through.

## The environment (rebuilt from the repo's own scripts)

The sandbox was recycled before this session. PostgreSQL 17.12 rootless
(`docs/setup_pg_z.sh`), Redis 7.2.5 from source
(`docs/setup_leg_redis.sh`), the backend venv (Django 6.0.11,
`docs/setup_leg_venv.sh`), the web dependencies (`docs/setup_leg_web.sh`),
both databases loaded from the schema (48 objects / 158 policies, rung
v1.2.108), the framework migrate, the demo substrate and both dev
servers. The steps the scripts do not perform are recorded in the
dev-sandbox skill §3a (five lessons: the app-role dev-parity password;
`LOG_DIR` through the daemon's environment — never the repository `.env`,
which the production-boot test reads; `PG_BIN` for the drill rows; the
gates run one at a time over the persistent test database; the web app
opened as `localhost:3000` once the cross-site guard landed).

## The register (§0 of `docs/REMEDIATION_PLAN_2026-12-30_P333.md`)

Two independent fresh-eyes reviews of `0c2fe255..432659a3` (the
P330–P332 diff) plus report 4's un-dispositioned rows, every row
re-validated at source before the fix. No new independent audit reports
landed. The schema file needed no change: **v1.2.108 holds, no rung**
(the most critical component is untouched this wave).

## A — GST ledger integrity (MEDIUM)

- **A1** `create_return_periods` is ONE atomic block: a refusal at slot
  N (an overlap, a bad period) rolled back every slot it had created
  (RED measured `before=1, after=3` behind the 409), and the typed
  wrapper in `common/views.py` now carries the exception's `details`.
- **A2** `_allocate` drops zero-cent legs: a purchase account with a
  tiny share produced a `0.00` journal line that the journal service
  refused, so the WHOLE apportionment adjustment was skipped and GL
  account 1600 diverged from the filed Box 7 (the H-02 class).
- **A3** the direct pool counts only the three posting purchase types
  (purchase orders no longer weight it).

## B / C — the web amend lane and auth (MEDIUM / LOW)

- **B** `useAmendGSTReturn` skips only the two MFA codes (the pay-hook
  pattern); every other typed refusal reaches the toast once, and the
  retry's catch-all double-toast is gone (7 vitest rows).
- **C1** the login page shows the backend's `mfa_state_changed` message
  instead of "Invalid email or password" (3 rows).
- **C2** `login`, `refresh` and `logout` refuse a browser request whose
  `Sec-Fetch-Site` is `cross-site` with the typed 403
  `cross_site_request_refused` (52 rows); header-less API clients and
  same-site split-host topologies (the mirror) are unaffected.

## D — production key custody (MEDIUM)

E097 / E098 / E100 and the SECRET_KEY gate compare DECODED key bytes
after `strip()` — a whitespace-padded published Fernet literal no longer
boots; the testing-profile literals join the denylists (79 rows).

## E / F — the API contract (LOW)

- **E1** generating an F5 for a FILED / AMENDED return answers the
  documented typed 409 `return_filed_immutable` (six existing pins
  re-aimed to `ImmutabilityError`).
- **E2** a date-expired F7 refuses compute and review with
  `f7_request_expired`, matching the filing refusal.
- **F1** the InvoiceNow coverage read orders by a unique key
  (`deadline, document_ref, direction, document_type, id`).

## G — ops robustness (LOW)

The recovery script tolerates a missing live database, converts
timeouts and any other exception into FAIL + `Abort`, and names the api
restart; the runbook carries the on-abort restart; the drill's
`resolve_chain` exits 2 when either regex misses (fail-closed instead
of a silent pass); the P331 probes anchor on the quoted whitelist member.

## H — documentation and Docker (owner-requested; statically verified)

`docs/DEPLOYMENT.md` as a step-by-step fresh-host guide from `git clone`;
the API guide's P333 addendum (3.119.0); the poster cells; the
dev-sandbox skill §3a; the backend contained-stack files
(`docker-compose.yml`, `backend_api_service_docker.sh` 2.52.0 with
`onboard` / `seed` / `test` / `health`, `02-test-db.sh`,
`tests/check_docker_health.py`, README, TESTING); the z-sandbox family
under `docker/` (compose changes are comments only — the dev/demo
settings are untouched). `.env.example` already matched the codebase
(47 code-read variables, 48 template keys, zero drift) — no change.

## The mobile navigation

The live audit passes 17/17 at 375 / 800 / 1280 including the Tailwind
v4 trap sweep; `e2e/mobile-nav-ci.spec.ts` 4/4 from the new `mobile-nav`
Playwright project (Pixel 5). The compiled CSS carries
`transition-property: transform, translate, visibility` and the
`@property --tw-translate-y` initial value — **no Tailwind v4 defect**.
The default Playwright run stays at 86 tests (75 chromium + 11
mobile-nav). Seven screenshots under `docs/screenshots/p333_*.png`.

## Gates

pytest **5627/0/0 (the zero-skip suite — with `PGPASSWORD` exported the two real-PG drill rows run; without it the same suite measures 5625 passed + those 2 skipped)**, vitest **1485/1485 (183 files)**, tsc **0**,
eslint **0**, ruff ×3 **0**, the mypy ratchets **0/0 (product) +
3428/3428 (tests)**, the atomic-error lint clean, e2e **86** through the
canonical runner (`npm run test:e2e:full`), the mobile-nav live audit
**17/17**, the env sweep zero drift.

The attempt-measure, honestly recorded: the first full pytest run
measured 5617 + 8 — five the outbox dispatch tests reading four stray
`core.email_outbox` rows left in the persistent test database while
pytest and the e2e runner overlapped (environment residue, removed; the
gates now run one at a time), one the P313 drill row exiting 2 because
`psql` was not on `PATH`, two documentation pins (the audit index
re-pin line and the z-sandbox summary's session pointer), plus the
audit-index test's own per-wave pin.
  The re-runs that followed: 5626 + 1 (that per-wave pin, re-aimed), 5625 + the 2 drill rows skipped (no `PGPASSWORD`), 5626 + 1 after the zero-skip re-pin (the dev-sandbox skill header still reading the earlier figure), then **5627 / 0 / 0** on the finished tree.

## The corpus re-pin

The manifest P333/session_671 — 5627 (+170) / 1485 (+10; 183 files) /
86 / 7198; schema v1.2.108 HOLDS; CHANGELOG 3.154.0; AGENTS/PAD
3.154.0; ledgersg_SKILL 2.107.0; CLAUDE 2.217.0; the API guide 3.119.0
(P333 addendum); the audit index (92 reports, P333); README; DEPLOYMENT;
TESTING; the Hostinger arithmetic row; the docker family; the poster;
the dev-sandbox skill §3a.

# LedgerSG Remediation Report P95: The Least-Privilege Stack (the App-Role Serving Switch, Loopback-Only Ports, Authenticated Redis, Env-Driven Secrets, Digest-Pinned Images + the Beat Container's Missing Tables) + the Statutory-Currency Truth (the F5 Base-Currency Query + the RC Boxes) + the RLS Fail-Closed Repair + the PINT-SG Identity

**Date:** 2026-12-05 (session 209/210)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-05_P95.md` (validated against the codebase before execution — every finding re-verified in code, TDD RED-first)
**Prior:** the P94 report (`docs/REMEDIATION_2026-12-04_P94_REPORT.md`, executed at `c512c92f`, pushed)

## 0. The environment (the FULL-WIPE rebuild)

The sandbox came back bare; the runbook's full-rebuild path was walked
end-to-end (PG 17 via `docs/setup_pg_z.sh`, Redis 7.2.5 from source,
the venv + node_modules + chromium-1208, both databases re-loaded at
**31 tables / 103 policies**, both dev servers, the canonical demo
substrate). The P94 baseline reproduced BEFORE any change: pytest
**1423P/0F/0S ×2** · vitest **845/845 (101 files)** · tsc 0 · eslint
0/0 · ruff 0 tree-wide · mypy 596/823 · mobile-nav **17/17** + translate
PASS · the env sweep zero-drift.

## 1. The audit validation (the two independent reports, in code)

**CONFIRMED and fixed this sprint:** A01 (the F5 document-currency
query — the base columns exist, are stamped at approval, and were never
read), A02's F5 half (the RC purchase fed Boxes 5/7/14 only), A03 (the
ProfileID + the generic tax categories + `RS → K`), A04 (the three
NULL-context read-all policies, verified live by the auditor), A05 (the
superuser serving + the open ports + the unauthenticated Redis + the
insecure compose literals + the missing production guard), A06 (the
FX PDF mislabeled total), A07 (the 4-dp journal rate), A08 (the partial
immutability trigger — reference/posted_at/fiscal_period_id and the
reversal pair were mutable), A12 (the dead `gst_dereg_date` guard),
A19 (the float + the assert), L-01 (the floating image references).
**REFUTED and documented:** H-03's bounds claim (the 5 MB cap and the
10,000-row ceiling already exist — P16/BE-L4 + P19/X-M2; the dedupe
contract stays registered). **The NEW finding (this session's own
audit):** §15c deliberately omitted the `django_celery_beat` tables
("no beat in the documented runtime") while the P94 compose added the
beat service with the pinned DatabaseScheduler — the beat container
crash-loops on a fresh volume (`relation … does not exist`).

## 2. The remediation (TDD RED-first — 43 RED, then GREEN)

1. **Schema v1.2.6** (fresh-load proof: exit 0, 31 tables, 103
   policies, 6 beat tables, `gst_dereg_date`): the `django_celery_beat`
   DDL rendered from the pinned package's own migration chain
   (`sqlmigrate` + `pg_dump` on a scratch database — the SQL-First
   framework-table precedent), granted to `ledgersg_app`; the three
   tenant-root NULL-context SELECT policies → membership/org-context
   based (A04); `journal.prevent_mutation` pins the FULL header and the
   `is_reversed`/`reversed_by_id` pair may only transition through the
   entry's OWN reversal (A08 — the `reversal_of` linkage, never written
   by `create_reversal` before, now is); `gst_dereg_date` (A12).
2. **The middleware** sets `app.current_user_id` EARLY — before the
   membership verification, on every authenticated request (the
   ordering the membership-based policies require; the C-03 transaction
   doctrine preserved).
3. **A01/A02:** `get_f5_box_amounts` aggregates
   `COALESCE(NULLIF(base, 0), line)` (the SGD reporting basis, with the
   legacy/SGD fallback) and the RC branch adds the value to Boxes
   1/13/14 and the GST to Box 6 (IRAS).
4. **A03/A19:** `ProfileID = urn:peppol:bis:billing`; the Singapore
   category map (SR/ZR/ESN33/OS/TX→SR/TX-E→SR/BL→SR/ZP→ZR/RS→SRRC,
   each documented inline against the official code list); unknown
   codes FAIL CLOSED; `Decimal` rates.
5. **A05 (code):** `check_runtime_db_role` — a registered Django system
   check refusing a superuser/BYPASSRLS runtime role (the compose's own
   `manage.py check` gate fails the boot).
6. **A07/A06:** the `rate()` 6-dp quantiser + the journal-line switch;
   the FX PDF shows the document-currency TOTAL, the SGD GST and the
   exchange rate (the SGD document's rendering is unchanged).
7. **A19:** the `assert` → the typed `ValidationError`.
8. **T1 (the Docker least-privilege stack, the user brief):** the
   compose serves as `ledgersg_app` (loopback-only 5432/6379;
   authenticated Redis; `DEBUG` defaults off; `SECRET_KEY`/
   `DB_PASSWORD`/`REDIS_PASSWORD` env-required); the orchestrator
   **v2.2.0** mints a git-ignored `.docker.env` and passes
   `--env-file`; `docker-initdb/03-app-role.sh` sets the serving
   password (the §15 parity default preserved); the images are
   digest-pinned (postgres/redis/python, resolved live from the
   registries); the P95 gate (6 tests) + the P93/P94 living contracts
   moved (DB_USER → `ledgersg_app`); `.docker.env` git-ignored.

## 3. The gate (POST-change)

| Gate | Result |
| --- | --- |
| pytest | **1467P/0F/0S** (1423 + 44 new across 8 files; reproduced ×2) |
| vitest | **845/845 (101 files)** (unchanged — no frontend bytes moved) |
| tsc / eslint | **0 / 0·0** |
| ruff | **0 tree-wide** |
| mypy | **596/823** (the ratchet holds) |
| mobile-nav | **17/17** + translate re-proven POST-change — the THIRTY-SECOND consecutive sprint, **no TailwindCSS v4 bug** |
| P95/P94/P93 stack gates | **6/5 + 5/5 + 5/5** (the living contracts moved) |
| corpus-truth | **4/4** — backend 1467 · web 845 · e2e 63 · badge 2375 |
| schema-doc-truth | **4/4** — v1.2.6 (the §13 ladder documents the rung) |
| health check | `--self-test` PASS (five-service); daemonless `health` exit 2 |
| env sweep | zero drift (`.env.example` matches the code reads) |
| Docker behavior (daemonless) | the stack gates + `bash -n` + the self-test; the live build-and-boot proof stays registered (no daemon in this sandbox — the P93/P94 ceiling) |

## 4. The honest notes

- **No new vitest/Playwright tests were manufactured** — the sprint's
  findings live in the backend/container tree (the P94 doctrine); both
  suites stay configured (`apps/web/vitest.config.ts`,
  `apps/web/playwright.config.ts`) and green.
- **A02's GL half (the self-assessed RC postings), A10/H-01 (the
  `(code, date) → rate` resolver), A15/H-02, A13, A14, A17, A18, A20,
  A11, A16, A09, the CSV-dedupe remainder, M-01…M-08, L-02/L-04/L-05**
  are registered forward (P96) — validated, deliberately not executed
  this sprint, per the plan's scoping decisions.
- **The schema + the middleware ship together** (the A04 pair) — a
  v1.2.6 schema on pre-P95 code keeps working through the NULL-branch's
  removal only because the early user context lands in the same commit.

## 5. The P96 register

The RC GL postings · the historical `resolve_rate(code, date)` seam
(A10/H-01) · F5 Boxes 9–12/15/16–21 (A11) · AP-secret encryption + the
SSRF allow-list (A15/H-02) · the audit-trail breadth (A13) · account
security (A14) · the exact balance + the FX rounding line (A17) ·
number allocation (A18) · CSP enforcement (A20) · the CSV-dedupe
remainder (H-03's half) · M-01…M-08 · L-02/L-04/L-05 · the SECURITY
DEFINER read functions (the tenth sweep — still honestly unmotivated) ·
the F-13 third rail · **the live Docker build-and-boot proof on a
daemon-equipped host** (`./backend_api_service_docker.sh up && health
&& smoke` against the five-service, app-role-serving stack).

# Session 261 — P119: the statutory-record DB-immutability layer + the Peppol-identity reconciliation + the small-fixes + the Docker cloud-ergonomics batch

**The task:** the standing template — refresh (cloned `3c7a2ea4`: P118
complete), review the core docs + the session logs + the P118 plan + the
worklog, rebuild the FULL-WIPE sandbox (PG 17 + Redis 7.2.5 from source +
the venv + node_modules + chromium, the four legs in parallel), reproduce
the baselines, validate BOTH 2026-12-07 audit reports against the
codebase + the live DB, write + execute the P119 remediation plan (TDD
RED-first), the screenshots, the docs batch, the commit + the push.

**The baselines (reproduced before any change):** backend 1961 ×2
(87.75s / 47.30s) · vitest 920/920 (113 files) · tsc 0 · mobile-nav
**17/17 — the SIXTY-FOURTH consecutive verdict: NO TailwindCSS v4
bug** · the translate probe PASS · the stack live (both DBs at 35
objects / 117 policies, backend health 200 + demo login 200, web 307).

**The audit validation (leg by leg):** every finding from BOTH reports
confirmed against the live tree/DB; audit-2's M-06 resolved as mostly a
false positive (production.py hardcodes `DEBUG = False`; the `E095`
boot guard refuses a superuser serving role); the PINT-SG direction
settled by the primary sources fetched live (the OpenPeppol PINT-SG
rulebook + IMDA's TX2 annex: ProfileID `urn:peppol:bis:billing`,
CustomizationID `urn:peppol:pint:billing-1@sg-1` — the code pin was
right, the p34 fixture was the drift).

**The sprint (TDD RED-first, +36 backend tests → 1997):**

1. **The statutory-record DB-immutability layer (audit 1's H-02, the
   roadmap's #1 item, schema v1.2.20)** — §11e: a FILED/AMENDED
   gst.return row is DB-immutable except the amendment transition
   (FILED→AMENDED + notes, byte-identical otherwise — the
   `to_jsonb` row-minus-keys comparison) and refuses direct DELETEs
   while org-level FK cascades pass (the `pg_trigger_depth()` seam,
   verified live on PG 17: direct depth 1, cascade depth ≥ 2);
   journal.entry headers refuse direct deletes; posted document lines
   are frozen (the P82 FX base-stamp trio exempted — the honest
   scoping; the stamp-before-status reorder registered forward); the
   legal number is frozen after approval (the DRAFT/SENT→APPROVED
   allocation transition passes); `REVOKE DELETE ON gst.return,
   journal.entry FROM ledgersg_app`; the gst.return audit trigger
   gains DELETE coverage. **The RED→GREEN cycle caught real drift
   live**: the `base_total_amount` stamp column, the
   DRAFT→SENT→APPROVED number-allocation path, five forced-downgrade
   test-debt sites (now native DRAFT fixtures), the p111 cleanup's
   entry deletes, the redundant FILED-row edit in the f7_f8 setup, and
   six schema-version pins (the derived-version doctrine, in-step).
2. **The PINT-SG identity reconciliation (audit 2's H-01)** — the p34
   fixture aligned to the primary-source pair + the three-surface
   equality gate + the citations.
3. **The Singapore date-line fixes (audit 1's L-01)** —
   `timezone.localdate()` at the overdue sweep + the PDPA retention
   floor, frozen-clock pinned at the 00:00–08:00 SGT window.
4. **The members-view defensive 403 (audit 1's L-03)** — the explicit
   envelope over the two production asserts.
5. **The lazy WeasyPrint import (audit 1's M-06)** — a Pango-less host
   imports the service tree clean (the 32-module collection class).
6. **The Docker cloud-ergonomics batch** — **the orchestrator's
   `API_CONTAINER`/`DB_CONTAINER` were referenced but NEVER DEFINED
   (the shell/version entries died with "unbound variable" under
   `set -u` on every daemon-equipped host — `bash -n` cannot see the
   class)** — fixed, v2.7.0, with the undefined-reference census gate;
   the `LEDGERSG_DOCKER_DB_BIND`/`REDIS_BIND` knobs join the P106 API
   pair (loopback-only by default); the health check's `--json`
   machine-readable output.

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **1997 ×2** (49.07s / 48.92s) |
| Web vitest | **920/920** (113 files; zero web-source changes) |
| e2e:full (the runner) | **81/81 ×2 — both first-run clean** (the §7a log lesson applied) |
| Mobile-nav probe | **17/17 — the 65th consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** — the REVOKE didn't break serving |
| Corpus gate / Docker static gates | 4/4 (manifest 1997 / badge **2998**) · 51+9 |
| tsc / eslint / ruff / mypy | 0 / 0 errors (1 pre-existing warning) / **0 tree-wide** / 690≤823 |
| DB schema | **v1.2.20** (35/117 unchanged — triggers + privileges only) |
| Screenshots | **1192-1199 pixel-verified** |

**The docs batch:** the P119 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P119.md`); CHANGELOG.md; the
manifest + the six surfaces; the README row (v0.8.4) + the badge + the
AGENTS/CLAUDE heads (CLAUDE 2.116.0); DEPLOYMENT (the P119 revision
preamble + the §13 v1.2.20 rung + the Docker-route cloud section);
the API guide 3.53.0 (a backstop-layer sprint — ZERO consumer-visible
API change); both posters; the sandbox skill's §8 numbers + the new
§8b (the full-wipe rebuild note); the worklog entry + this log.

**The forward register (P120 candidates):** H-01 (audit 1) the RS
reverse-charge attribution (changes filed statutory numbers — its own
sprint with the IRAS semantics cross-checked end-to-end) · H-02
(audit 2) the FX-fallback-loud surface · H-04 the period-lock DB
trigger (the P15 item) · M-01 the tax-code catalogue parity · M-03
the audit-coverage extension · M-04 the superadmin central helper ·
M-05 the role-password hardening · the M-06/L-06 doc archival ·
MFA/TOTP (long-term) · F-13 · the live Docker build proof
(daemon-equipped host) · the live InvoiceNow AP round-trip.

# Session 264 — P122: the known database-role password (audit 1's M-05)

**The task:** the standing template — refresh (pulled `0815fe6d`: the
session_264 log + the P121 summary), review the core docs + the session
logs + the P121 plan + the worklog, confirm the stack (the workspace
SURVIVED with its processes — the eleventh consecutive session),
reproduce the baselines, re-validate the audits against the v1.2.22
tree, write + execute the P122 plan (TDD RED-first), the screenshots,
the docs batch, the commit + the push.

**The baselines (reproduced before any change):** backend 2019 (run 1,
59.69s) · tsc 0 · mobile-nav **17/17 — the SEVENTIETH consecutive
verdict: NO TailwindCSS v4 bug**.

**The sprint (TDD RED-first, +12 backend tests → 2031):** audit 1's
M-05 — "Known database-role password shipped in the schema and compose
defaults … A deployment that loads the schema without rotating leaves
the roles reachable by anyone who can reach port 5432." All four legs:
(1) schema **v1.2.23** §15 creates both roles **NOLOGIN** — the
placeholder string is GONE from the schema file — with the psql
bootstrap seam (`--set=app_password=…` / `--set=owner_password=…`):
absent variables leave the roles NOLOGIN (fail-closed — the deployment
is unreachable, never open with a known password); (2)
`docker-compose.yml`'s POSTGRES_APP_PASSWORD is `:?`-required (the DB
side no longer falls back to the published one while the API side
requires the real one — the audit's exact drift); (3) the orchestrator
mints a RANDOM app password into `.docker.env` (the same /dev/urandom
recipe as the other secrets); (4) the **`ledgersg.E096` production
boot guard** (the E095 precedent): a login probe with the placeholder
as the configured serving role — PostgreSQL cannot verify a SCRAM
verifier in SQL (`pg_authid` is superuser-only), so ATTEMPTING the
known password IS the check; a successful probe fails the boot. The
DEV-PARITY sandbox convention (the seven RLS/audit test files'
connects + the P80 runbook line) is intentional and gated — unchanged;
the schema/compose/orchestrator simply stop being its source.

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **2031 ×2** (50.69s / 57.40s) |
| Web vitest | **920/920** (one flaky first run; two clean re-runs; zero web-source change) |
| e2e:full (the runner) | **81/81 ×2 — both first-run clean** |
| Mobile-nav probe | **17/17 — the 71st consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** |
| Corpus gate / Docker static gates | 4/4 (manifest 2031 / badge **3032**) / 14/14 |
| tsc / eslint / ruff / mypy | 0 / 0 errors / **0 tree-wide** / 695≤823 (zero findings on the sprint's lines) |
| DB schema | **v1.2.23** (35/117 unchanged — role DDL only) |
| Screenshots | **1216-1223 pixel-verified** |

**The docs batch:** the P122 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P122.md`); CHANGELOG.md; the
manifest + the six surfaces; the README row (v0.8.7) + the badge + the
AGENTS/CLAUDE heads (CLAUDE 2.119.0); DEPLOYMENT (the P122 revision
preamble + the §13 v1.2.23 rung with the fresh-host bootstrap step);
the API guide 3.56.0 (boot-time only — no endpoint change); both
posters; the sandbox skill's §8 numbers; the .env.example P122
re-verification entry; the worklog entry + this log.

**The forward register (P123 candidates):** the F5-panel UI note for
the fallback count · the fallback-row exclusion/gating legs (data
remediation) · H-03 MFA/TOTP + step-up · M-01 the tax-code catalogue
parity · M-03 the audit-coverage extension · M-04 the superadmin
central helper · the stamp-before-status reorder (the §11e full-freeze
enabler) · the M-06/L-06 doc archival · H-05 the changed_fields window
disclosure · audit-2 M-04/M-05/M-07 · F-13 · the live Docker build
proof · the live InvoiceNow AP round-trip · IRAS API filing.

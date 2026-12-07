# Session 252 — P114: the PDPA erasure fail-closed gate

**The task:** the standing template — refresh (pulled `87274f2d`:
P113 complete + the session-251 log), review the core docs + the
session logs + the P113 plan + the worklog, confirm the stack (the
workspace survived with its processes — the fourth consecutive
session), reproduce the baselines, audit with the repo skills, the
mobile-nav check, validate the audits' open register, create +
validate + execute the remediation plan (TDD), the screenshots, the
docs batch, the worklog, the commit + the push.

**The register (R2-M-04, re-validated):** the erasure machinery
anonymises in place (sound) but nothing evidences the IRAS floor —
no blocking rule, no retention-until. Docker absent (the live build
proof stays forward); the PINT-SG official artefacts need verified
sources (stays forward).

**The sprint (P114, TDD RED-first, 13 tests):** the two-mode erase
endpoint — `mode=anonymise` (the default, the P102 behavior
byte-identical, now also reporting retention_until) +
`mode=delete` (the fail-closed hard erase: 409 + retention_until +
blocked_by in-window; the allocation RESTRICT hazard mapped; the
past-floor hard delete with the DELETE audit row as the surviving
evidence).

**The honest recount:** (1) the plan's transmission-log premise was
wrong at the DB level (ON DELETE CASCADE — validated against
pg_constraint, pinned honestly); (2) the DATA_DELETE action name is
not in the event_log CHECK (the emission uses the constraint's own
DELETE); (3) the audit emission rides the still-live contact (the
P96 live-row doctrine); (4) my direct-Django probes polluted the
shared test DB (the empty-UEN collision, 66 failures) — purged,
re-ran green; (5) **the recurring test-DB wipe root-caused: the
e2e:full globalSetup recreates the test DB — pytest and e2e:full
must never run concurrently** (602 failures when raced; also the
cross-session wipe explanation); (6) `RetentionFloorBlocked` →
`RetentionFloorBlockedError` (ruff N818).

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **1927 ×2** (45.45s / 45.91s) |
| Web vitest | **920/920** (113 files; zero web-source changes) |
| e2e:full | **81/81** (7.9m, zero flakes) |
| Mobile-nav probe | **17/17 — the 55th consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change; the 54th at baseline) |
| rls_smoke (`ledgersg_app`) | 13/13 |
| Corpus / Docker static / schema drift | 4/4 · 57/57 · green |
| DB schema | v1.2.19 unchanged (NO schema change this sprint) |
| tsc / eslint / ruff / mypy / env sweep | 0 / 0 / 0 / 690≤823 / zero drift |
| Screenshots | **1120-1127 pixel-verified** |

**The docs batch:** the P114 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P114.md`, with the
execution-time corrections); the matrix's row-4 enforcement note;
the manifest + the six surfaces (1927 / badge 2928); the
README/AGENTS/CLAUDE heads + the README row (v0.7.9); the
DEPLOYMENT revision preamble; the API guide 3.48.0 + the P114
addendum (the mode parameter with curl examples); both posters; the
sandbox skill's §8 numbers; the .env.example P114 re-verification
entry; the worklog entry above.

**The forward register (P115 candidates):** the live Docker
build-and-boot proof (daemon-equipped host) · the PINT-SG official
artefact vendoring + the live AP round-trip (R1-M-06) · the MFA/
TOTP surface (R2-M-03's code leg) · L-06 hermetic posture · the
PAD/doc-corpus archival refactor · the P109 apportionment residuals
· the F7 annual-consolidation mode · the F8 straddling-supplies
computation.

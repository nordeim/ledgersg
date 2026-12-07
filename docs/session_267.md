# Session 267 — P125: the fallback-filing REVIEWED gate + the SGD history backfill (audit 2's H-02 final legs)

**The task:** the standing template — refresh (pulled `06000fb3`: the
session_267 log + the P124 summary), review the core docs + the
session logs + the P124 plan + the worklog, confirm the stack (the
workspace SURVIVED with its processes — the fourteenth consecutive
session), reproduce the baselines, re-validate the audits against the
v1.2.24 tree, write + execute the P125 plan (TDD RED-first), the
screenshots, the docs batch, the commit + the push.

**The baselines (reproduced before any change):** backend 2059 (run 1,
59.35s) · tsc 0 · mobile-nav **17/17 — the SEVENTY-SIXTH consecutive
verdict: NO TailwindCSS v4 bug**.

**The sprint (TDD RED-first, +10 backend tests → 2069; schema v1.2.25,
35/117 unchanged — data DML only; the web tree untouched):** audit 2's
H-02 final legs — P120 landed the count, P124 the surface, but the
filing path was unchanged. **The gate:** `file_return` refuses a plain
filing when the stored `legacy_fallback_rows > 0` and the status is
not REVIEWED (the P108 house pattern; satisfiable by review or
re-stamp + recompute; the count-0 normal path review-free). **The
backfill:** the v1.2.25 §13-ladder rung stamps the unstamped SGD
lines' provably-correct base amounts (the 1.0 rate; idempotent); FX
rows deliberately left for the count + the gate. The RED: 2 gate
failures + 3 design pins, 5 backfill failures → GREEN 10/10; the blast
radius was exactly the expected 11 version/doc in-steps (the 10
schema-header gates + the §13 doc-drift gate).

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **2069 ×2** (2059 + 10 new) |
| Web vitest / tsc / eslint | **922/922** / 0 / clean (untouched) |
| e2e:full (the runner) | **81/81 ×2 — both first-run clean** |
| Mobile-nav probe | **17/17 — the 77th consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** |
| Corpus gate / Docker static gates / doc-truth gates | 4/4 (badge **3072**) / 14/14 / 27/27 |
| ruff / mypy | **0 tree-wide** / 684≤823 (unchanged) |
| DB schema | **v1.2.25** (35/117 unchanged — data DML only) |
| Screenshots | **1240-1247 pixel-verified** |

**The docs batch:** the P125 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P125.md`); CHANGELOG.md; the
manifest + the surfaces; the README Backend row (v0.8.9 / 2069 + the
P125 note) + the badge + the test-suites table; the AGENTS/CLAUDE
heads (CLAUDE 2.122.0); DEPLOYMENT (the P125 revision preamble + the
§13 ladder's v1.2.25 step); the API guide 3.59.0 (the file endpoint's
400 contract); both posters; the sandbox skill's §8 numbers; the
.env.example P125 re-verification entry; the worklog entry + this log.

**The forward register (P126 candidates):** H-03 MFA/TOTP + step-up ·
M-02 the BDR disclosure decision · M-03 the audit-coverage extension
(audit 1's next roadmap Medium) · M-04 the superadmin central helper ·
the stamp-before-status reorder · the M-06/L-06 doc archival · H-05
the changed_fields window disclosure · audit-2 M-04/M-05/M-07 · F-13 ·
the IRAS primary-source re-verification · the live Docker build proof
· the live InvoiceNow AP round-trip · IRAS API filing.

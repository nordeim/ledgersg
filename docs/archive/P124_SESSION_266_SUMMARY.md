# Session 266 — P124: the F5-panel FX-fallback note (the P120 disclosure's surface half)

**The task:** the standing template — refresh (pulled `2d1826cd`: the
session_266 log + the P123 summary), review the core docs + the session
logs + the P123 plan + the worklog, confirm the stack (the workspace
SURVIVED with its processes — the thirteenth consecutive session),
reproduce the baselines, re-validate the audits against the v1.2.24
tree, write + execute the P124 plan (TDD RED-first), the screenshots,
the docs batch, the commit + the push.

**The baselines (reproduced before any change):** backend 2059 (run 1,
58.08s) · tsc 0 · mobile-nav **17/17 — the SEVENTY-FOURTH consecutive
verdict: NO TailwindCSS v4 bug**.

**The sprint (TDD RED-first, +2 vitest tests → 922):** audit 2's H-02
"make the fallback loud (count + surface)" — the count landed
backend-side in P120; this sprint lands the surface half (the first
web-source sprint since P120): the web `GSTReturnDetail` gains the
required `legacy_fallback_rows` field, and the F5 boxes panel renders a
warning-class note with the row count + the misstatement consequence +
the re-stamp/recompute action when the count > 0 — quiet at 0. RED 1
failed / 20 passed → GREEN 21/21. No e2e change (the trigger data
cannot be produced legally through the API); the backend/schema
UNTOUCHED (pytest 2059 holds, schema v1.2.24 holds, 35/117 unchanged).

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **2059 ×2** (untouched) |
| Web vitest | **922/922** (clean first run) |
| e2e:full (the runner) | **81/81 ×2 — both first-run clean** |
| Mobile-nav probe | **17/17 — the 75th consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** |
| Corpus gate / Docker static gates / doc-truth gates | 4/4 (badge **3062**) / 14/14 / 27/27 |
| tsc / eslint / ruff / mypy | 0 / clean / **0 tree-wide** / 684≤823 (unchanged) |
| DB schema | **v1.2.24 unchanged** (35/117 unchanged — no rung) |
| Screenshots | **1232-1239 pixel-verified** |

**The docs batch:** the P124 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P124.md`); CHANGELOG.md; the
manifest + the six surfaces; the README Frontend row (v0.4.1 / 922 +
the P124 note) + the badge; the AGENTS/CLAUDE heads (CLAUDE 2.121.0);
DEPLOYMENT (the P124 revision preamble); the API guide 3.58.0 (the
API surface unchanged — the field already documented); both posters;
the sandbox skill's §8 numbers; the .env.example P124 re-verification
entry; the worklog entry + this log.

**The forward register (P125 candidates):** the fallback-row
exclusion/gating legs · H-03 MFA/TOTP + step-up · M-02 the BDR
disclosure decision · M-03 the audit-coverage extension (audit 1's
next roadmap Medium) · M-04 the superadmin central helper · the
stamp-before-status reorder · the M-06/L-06 doc archival · H-05 the
changed_fields window disclosure · audit-2 M-04/M-05/M-07 · F-13 ·
the IRAS primary-source re-verification · the live Docker build proof
· the live InvoiceNow AP round-trip · IRAS API filing.

# Session 250 — P113: the repo-wide query budget

**The task:** the standing template — refresh (pulled `74a80864`:
P112 complete + the session-249 log), review the core docs + the
session logs + the P112 plan + the worklog, confirm the stack (the
workspace survived with its processes — the third consecutive
session), reproduce the baselines, audit with the repo skills, the
mobile-nav check, validate the audits' open register, create +
validate + execute the remediation plan (TDD), the screenshots, the
docs batch, the worklog, the commit + the push.

**The register (R2-L-02, re-validated):** the audit's own remedy —
"Top-10 endpoint query-count smoke in CI with ratcheting budgets."
The P28/P29/P30/P89 per-path gates stand; zero global policy
existed; the top-10 surface mapped from the e2e suite's own hit
counts (documents 62 · contacts 46 · returns 32 · accounts 24 ·
tax-codes 18 · members 16 · breach-log 14 · roles · bank-accounts ·
fiscal-years).

**The sprint (P113, TDD RED-first, 10 tests):** the ratchet suite —
a FIXED substrate per endpoint (the P28 convention), the absolute
SELECT count per request, and the SHRINK-ONLY BUDGETS dict (+1
headroom over the measured count, provenance per budget, the failure
message naming the doctrine).

**The maiden-measurement find:** the ratchet's FIRST run caught a
live N+1 — accounts/ issued a per-account child-existence SELECT
through the serializer's has_children method field (18 SELECTs at 15
accounts, scaling with N). Fixed by the correlated-EXISTS annotation
in AccountService.list_accounts (the service seam — the view-level
first attempt 500'd on the materialized list); the serializer reads
the annotation first with its per-row fallback kept for the detail
path. 18 → 5 fixed; byte-identical (all 99 COA tests + the full
tree).

**The honest recount:** (1) the test DB was found WIPED again
mid-session (the recurring §-table signature); recovered per the
documented remedy, suites re-ran green. (2) The budgets were pinned
from the LIVE measurement after the fix (not the plan's guesses —
the plan's 2-3 SELECT estimates missed the auth/middleware frame's
baseline; every endpoint measures 5-7 fixed). (3) The DEBUG_PRINT
instrumentation used for the N+1 diagnosis was stripped before
commit; ruff's F401 catch (the unused Decimal import) fixed.

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **1914 ×2** (44.57s / 84.42s) |
| Web vitest | **920/920** (113 files; zero web-source changes) |
| e2e:full | **81/81** (4.8m, zero flakes) |
| Mobile-nav probe | **17/17 — the 53rd consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change) |
| rls_smoke (`ledgersg_app`) | 13/13 |
| Corpus / Docker static / schema drift | 4/4 · 57/57 · green |
| DB schema | v1.2.19 unchanged (NO schema change this sprint); 35 objects / 117 policies |
| tsc / eslint / ruff / mypy / env sweep | 0 / 0 errors (1 pre-existing warning) / 0 / 682≤ratchet / zero drift |
| Screenshots | **1104-1111 pixel-verified** |

**The docs batch:** the P113 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P113.md`); the manifest + the six
surfaces (1914 / badge 2915); the README/AGENTS/CLAUDE heads + the
README row (v0.7.8); the DEPLOYMENT revision preamble; the API guide
3.47.0 + the P113 addendum; both posters; the sandbox skill's §8
numbers; the .env.example P113 re-verification entry; the worklog
entry above.

**The forward register (P114 candidates):** the live Docker
build-and-boot proof · the PINT-SG official artefact vendoring + the
live AP round-trip (R1-M-06) · MFA (R2-M-03) · L-06 hermetic posture
· the PAD/doc-corpus archival refactor · the P109 apportionment
residuals · the F7 annual-consolidation mode · the F8
straddling-supplies computation.

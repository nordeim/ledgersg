# P113 — Session 250 Final Report (pushed to main @ bc4cda14)

## What was delivered

**P113: The Repo-Wide Query Budget** (R2-L-02 — the audit's own remedy: "top-10 endpoint query-count smoke in CI with ratcheting budgets"), executed TDD RED-first (10 backend tests), pushed as 2 commits (`a0f01128` feat + `bc4cda14` docs) via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` (remote verified @ bc4cda14 == HEAD, working tree clean, operator key shredded).

### The headline: the ratchet's maiden measurement caught a live N+1
On its very first run, the new suite found `GET /api/v1/{org}/accounts/` issuing a **per-account child-existence SELECT** through the list serializer's `has_children` method field (`Account.objects.filter(parent=obj).exists()` per row — 18 SELECTs at 15 accounts, scaling with N) — exactly the audit's "the next feature reintroduces the class" scenario.

**Fixed**: the correlated-EXISTS annotation in `AccountService.list_accounts` (`Exists` + `OuterRef` folded into the one list query; the annotation lives in the service, before the `list()` materialization). The serializer reads the annotated attribute first and keeps its per-row fallback for non-annotated callers (the detail path). **18 → 5 fixed; the response is byte-identical** (all 99 COA tests + the full tree unchanged).

### The standing ratchet
`tests/performance/test_top_endpoint_query_budgets_p113.py` (new `tests/performance/` package): the top-10 org-scoped list endpoints (mapped from the e2e suite's own hit counts) each pinned to an absolute SELECT budget on a FIXED substrate — **SHRINK-ONLY**, +1 headroom over the measured count, provenance per budget. A regression fails CI naming the endpoint, both numbers, and the doctrine (a new cost needs a plan note, not a budget bump; a count scaling with N means downgrade to a count-independence gate).

### Mid-session incident (recovered live)
The test DB was found wiped again (the recurring sandbox signature, documented in the dev-sandbox skill); recovered per the documented remedy (DROP CASCADE + schema reload, 35 objects/117 policies, 0 errors), dev DB untouched, suites re-ran green.

### Verification matrix (all green)
backend **1914 ×2** (44.57s/84.42s) · vitest **920/920** · tsc 0 · eslint 0 errors (1 pre-existing warning) · ruff 0 · mypy 682≤ratchet · **e2e:full 81/81** (4.8m) · rls_smoke 13/13 · corpus 4/4 (badge 2905→**2915**) · Docker static gates 57/57 · env sweep zero drift · **mobile-nav 17/17 — the 53rd consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change) · screenshots **1104-1111 pixel-verified**.

### Docs batch
P113 plan; README/AGENTS/CLAUDE heads (CLAUDE 2.110.0) + README row (v0.7.8, 1914); DEPLOYMENT revision preamble; API guide 3.47.0 + P113 addendum (accounts/ is faster — the one consumer-visible delta; no API change); both posters; sandbox skill §8; .env.example P113 entry (zero drift); worklog + session_250 log.

### Forward register (P114 candidates)
Live Docker build-and-boot proof · PINT-SG official artefacts + live AP round-trip (R1-M-06) · MFA (R2-M-03) · L-06 hermetic posture · PAD/doc-corpus archival · P109 apportionment residuals · F7 annual consolidation · F8 straddling supplies.

Key artifacts: docs/REMEDIATION_PLAN_2026-12-07_P113.md · docs/session_250.md · worklog.md · docs/screenshots/1104-1111_session250.png · apps/backend/tests/performance/test_top_endpoint_query_budgets_p113.py

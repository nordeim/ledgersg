# Session 262 — P120: the F5 statutory-correctness completion — the reverse-charge attribution + the FX-fallback disclosure

**The task:** the standing template — refresh (pulled `4b54d6cb`:
the session_262 log + the P119 summary), review the core docs + the
session logs + the P119 plan + the worklog, confirm the stack (the
workspace SURVIVED with its processes — the ninth consecutive
session), reproduce the baselines, re-validate both audit reports
against the v1.2.20 tree, write + execute the P120 plan (TDD
RED-first), the screenshots, the docs batch, the commit + the push.

**The baselines (reproduced before any change):** backend 1997 (run 1,
56.70s) · tsc 0 · mobile-nav **17/17 — the SIXTY-SIXTH consecutive
verdict: NO TailwindCSS v4 bug**.

**The sprint (TDD RED-first, +12 backend tests → 2009):**

1. **The RS reverse-charge attribution (audit 1's H-01, the roadmap's
   top remaining item, schema v1.2.21)** — the audit's own fix:
   "Default RC input tax to not claimable until attributed, and feed
   the residual part into the existing standard-method apportionment."
   The seed flips `is_claimable FALSE` (fail-closed) and the
   idempotent P120 UPDATE re-seeds the system row AND every org-scoped
   RS copy (`is_residual_input_tax TRUE`); the RC input tax rides the
   P109 residual pool and the standard method apportions the claim.
   **The audit's own example, pinned:** SR 5,500 + ES 4,500 + an RS
   service 5,000 → rate 70 % → **Box 7 = 315, never the raw 450** — a
   partially-exempt filer no longer under-declares Box 8. The
   self-charge Boxes 14/1/6 are unchanged; the p106/GOLDEN suites
   hand-set their own RS flags and were verified unaffected.
2. **The FX-fallback disclosure (audit 2's H-02 / audit 1's L-02)** —
   `gst.return.legacy_fallback_rows` (one additive column): the count
   of unstamped rows read via the transaction-currency COALESCE
   fallback, computed by the engine (a FILTER clause), stored at
   compute, WARNed on the operator channel, surfaced in the detail
   serializer's apportionment block — the silent FX-history
   misstatement risk is now a visible figure (disclosure only; the
   arithmetic unchanged).

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **2009 ×2** (50.17s / 56.97s) |
| Web vitest | **920/920** (113 files; zero web-source changes) |
| e2e:full (the runner) | **81/81 ×2 — both first-run clean** (the §7a log lesson applied) |
| Mobile-nav probe | **17/17 — the 67th consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** |
| Corpus gate / Docker static gates | 4/4 (manifest 2009 / badge **3010**) |
| tsc / eslint / ruff / mypy | 0 / 0 errors / **0 tree-wide** / 695≤823 |
| DB schema | **v1.2.21** (35/117 unchanged — one data-level UPDATE + one additive column) |
| Screenshots | **1200-1207 pixel-verified** |

**The docs batch:** the P120 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P120.md`); CHANGELOG.md; the
manifest + the six surfaces; the README row (v0.8.5) + the badge + the
AGENTS/CLAUDE heads (CLAUDE 2.117.0); DEPLOYMENT (the P120 revision
preamble + the §13 v1.2.21 rung); the API guide 3.54.0; both posters;
the sandbox skill's §8 numbers; the .env.example P120 re-verification
entry; the worklog entry + this log.

**The forward register (P121 candidates):** the F5-panel UI note for
the fallback count · the fallback-row exclusion/gating legs (data
remediation) · H-04 (audit 2) the period-lock DB trigger (the P15
item) · H-03 MFA/TOTP + step-up · M-01 the tax-code catalogue parity ·
M-03 the audit-coverage extension · M-04 the superadmin central helper
· M-05 the role-password hardening · the stamp-before-status reorder
(the §11e full-freeze enabler) · the M-06/L-06 doc archival · H-05
the changed_fields window disclosure · audit-2 M-04/M-05/M-07 · F-13 ·
the live Docker build proof (daemon-equipped host) · the live
InvoiceNow AP round-trip · IRAS API filing.

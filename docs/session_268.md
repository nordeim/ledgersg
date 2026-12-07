# Session 268 — P126: the audit-coverage extension (audit 1's M-03)

**The task:** the standing template — refresh (pulled `64e1606c`: the
session_268 log + the P125 summary), review the core docs + the
session logs + the P125 plan + the worklog, confirm the stack (the
workspace SURVIVED with its processes — the fifteenth consecutive
session), reproduce the baselines, re-validate the audits against the
v1.2.25 tree, write + execute the P126 plan (TDD RED-first), the
screenshots, the docs batch, the commit + the push.

**The baselines (reproduced before any change):** backend 2069 (run 1,
61.24s) · tsc 0 · mobile-nav **17/17 — the SEVENTY-EIGHTH consecutive
verdict: NO TailwindCSS v4 bug**.

**The sprint (TDD RED-first, +16 backend tests → 2085; schema v1.2.26,
35/117 unchanged — triggers only; the web tree untouched):** audit 1's
M-03, both halves. **The trigger leg:** the six audit triggers the
audit named (coa.account, gst.tax_code, core.fiscal_year,
core.fiscal_period, core.user_organisation, core.role) ride the same
generic SECURITY DEFINER `audit.log_change()` — the DB audit coverage
goes 8 → 14 tables (each re-added via DROP+CREATE, the P119 §13
idempotence pattern). **The fail-closed leg:** `AuditEventLog.emit`
gains `critical=True` — a security-relevant emission that cannot land
is logged at ERROR and re-raised, so the privileged mutation and its
audit row are ATOMIC (the membership audit helper passes it for every
privileged mutation; the fail-open default is unchanged for
observability rows). The RED (14 failures + 2 pins) was reached after
fixing my own test-side errors (wrong fixtures, field names, the
event_log action vocabulary, the org-source whitelist's
membership-id requirement) — honest RED before any production edit.

**The live lesson (the honest incident):** re-running `psql -f
database_schema.sql` against `ledgersg_dev` wiped the dev DB (the
file's §1 fresh-load path DROPs all seven schemas CASCADE — lines
78-84; the §13 rungs are the file's idempotent INCREMENTAL path, not a
whole-file re-run). Caught by the mobile-nav probe's login 401;
root-caused via the backend DEBUG log + the DB row timeline; restored
via `scripts/bootstrap_demo_substrate_session40.sh` and re-verified
(mobile-nav 17/17 + the screenshot truths). The prevention: the ⚠
warnings now head DEPLOYMENT §13 + the sandbox skill (the full-file
load is only for the disposable test DB; live hosts upgrade via the
rungs; the test-DB reload — the same command — was correct and
carried the v1.2.26 triggers the new tests needed).

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **2085 ×2** (2069 + 16 new) |
| Web vitest / tsc / eslint | **922/922** / 0 / clean (untouched) |
| e2e:full (the runner) | **81/81 ×2 — both first-run clean** |
| Mobile-nav probe | **17/17 — the 79th consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** |
| Corpus gate / Docker static gates / doc-truth gates | 4/4 (badge **3088**) / 14/14 / 27/27 |
| ruff / mypy | **0 tree-wide** / 684≤823 (unchanged) |
| DB schema | **v1.2.26** (35/117 unchanged — triggers only) |
| Screenshots | **1248-1255 pixel-verified** |

**The docs batch:** the P126 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P126.md`); CHANGELOG.md; the
manifest + the surfaces; the README Backend row (v0.9.0 / 2085 + the
P126 note) + the badge + the test-suites table; the AGENTS/CLAUDE
heads (CLAUDE 2.123.0); DEPLOYMENT (the P126 revision preamble + the
§13 ladder's v1.2.26 step + the destructive-load warning); the API
guide 3.60.0; both posters; the sandbox skill's §8 numbers + the
reload warning; the `.env.example` P126 re-verification entry; the
worklog entry + this log.

**The forward register (P127 candidates):** H-03 MFA/TOTP + step-up ·
M-02 the BDR disclosure decision · M-04 the superadmin central helper
· the stamp-before-status reorder · the M-06/L-06 doc archival · H-05
the changed_fields window disclosure · audit-2 M-04/M-05/M-07 · F-13 ·
the IRAS primary-source re-verification · the live Docker build proof
· the live InvoiceNow AP round-trip · IRAS API filing.

# Session 235 — the P107 sprint (the breach-clock + audit-export + hygiene batch)

The re-entry: the P106 stack SURVIVED the session restart (the
workspace, PG, Redis, the venv and node_modules were all still live —
only the tool session had been recycled mid-check). The `git pull`
brought the session-234 log (HEAD `44ebe4e0`); both databases were
probed at v1.2.14 (35 objects / 117 policies, the changed_fields
column contract DEFAULT '{}' NOT NULL verified live). The baselines
reproduced BEFORE any change: pytest **1748 ×2** · vitest **905/905**
— the exact P106-documented counts.

The register re-validated finding-by-finding against the
P106-remediated code (the P106 fixes spot-verified in code first):
- R2-H-04 part 2 (the posted-header freeze): **CLOSED AS ALREADY-FIXED**
  — the P95/A08 trigger `journal.prevent_mutation` pins the FULL
  header (database_schema.sql L2503-2516) +
  `tests/invariants/test_journal_header_immutable_p95.py` (5 pins) +
  NO PATCH endpoint exists on the journal surface (the detail view is
  GET-only). The audit's "registered forward" item was already
  structurally closed pre-P106.
- R2-M-02 (the number-allocation backstop): **CLOSED AS ALREADY-FIXED**
  — `uq_doc_org_type_number UNIQUE(org_id, document_type,
  document_number)` + `core.get_next_document_number` (FOR UPDATE) +
  `approve_document` (atomic + select_for_update) + the P96 stress
  test (8 threads × 25 allocations, unique+contiguous) + the P100
  approval pins. The audit's "Reasoned, Open" missed the P96 stress
  test; this session closed it with evidence.
- R1-M-07 (the breach clock): **CONFIRMED OPEN** — the sprint's
  flagship (no timedelta/deadline/overdue anywhere in the breach
  service/model).
- R2-M-01 (the hygiene residue): **CONFIRMED** (44 unannotated broad
  excepts — sampled as deliberate patterns — + 2 production prints).
- The P106-fixed findings all verified in code (the RC split, the
  SGUEN derivation, the CSP cap, the compose bind, the serializer
  EXACT contract) + the baseline green.

The plan: `docs/REMEDIATION_PLAN_2026-12-06_P107.md` (the standing
naming convention; validated against the codebase before execution).

The statutory basis re-verified THIS session (the audit itself had
flagged its own legal parameters as "not re-fetched"): Singapore
Statutes Online (PDPA s26D(1)) + the PDPC "Guide on Managing and
Notifying Data Breaches" — notify the PDPC no later than **3 calendar
days after the day the organisation makes the assessment that the
breach is notifiable**.

The RED batch: two new test files, **29 RED captured**
(tests/security/test_breach_clock_p107.py — the schema pair, the
service stamp, the clock derivation matrix, the sweep, the seed-beat
row, the no-print hygiene gate; tests/security/
test_audit_log_export_p107.py — the export surface).

The GREEN sequence: the schema v1.2.15 pair (the two ALTERs applied
idempotently to both live DBs — the substrate preserved); the model
fields + `clock_status()`; the `assess_breach` stamp
(first-notifiable-wins); the serializer pair + derivation; the
`sweep_breach_clocks` task + the sixth seed-beat row; the export view
+ the URL; the two prints → logger. The web batch: the
BreachLogRow type's clock fields + the breach card's clock chip (the
overdue/alert, running/warning, notified/success classes) + 5 vitest;
the e2e spec (3 journeys). The in-step pin updates: the P103
version-pin (v1.2.14 → v1.2.15), the P81/P103 seed-set pins (five →
six rows).

The sprint's own honest finding (the first e2e run's live catch): the
`DUE_IN_N_DAYS` derivation was the CEIL of the remaining HOURS — an
assessment at 21:11 SGT with a Thursday-23:59:59 deadline read
DUE_IN_4_DAYS (3d2h48m remaining). The fix: the CALENDAR-day distance
(the due date minus today, SGT — the deadline's own semantics), pinned
by two regression tests. The npm audit minimatch low advisory
(dev-chain) closed in-range per the P70 precedent, proven inert
(tsc 0).

The closing gate: backend **1779 ×2** (47.93s + 47.64s) · vitest
**910/910 (113 files)** · tsc 0 · eslint 0 errors (1 warning,
pre-existing) · ruff 0 tree-wide · lint-mechanical 0 · format-check 0
· mypy ratchet **678/823** (unchanged) · pip-audit 0 + npm audit 0 ·
**e2e:full 77/77** (74 + the 3 breach-clock journeys) · mobile-nav +
translate + the live browser walk — the FORTY-FIFTH consecutive
TailwindCSS-v4 verdict (PROBE PASS: the standalone `translate`
property interpolates mid-flight at 375px, the transition-property
contract holds, Escape closes) · rls_smoke 13/13 as ledgersg_app ·
the corpus gate 4/4 (**1779 · 910 · 77 · badge 2766**) · the env
sweep zero drift · the Docker gates 35/35 (static) · the schema gates
(v1.2.15 — 35/117 UNCHANGED) · the screenshots 976-982 pixel-verified
(the money shot: the breach card's three clock chips — the OVERDUE
red alert, the running window, the NOTIFIED green — + the standing
trial-balance/GST-F5/invoices/dashboard/banking/mobile-nav set).

The docs batch: the plan + this log + the worklog entry; the README
P107 milestone + the Current-Status rows + the badge (2766); the
AGENTS/CLAUDE heads (CLAUDE 2.104.0); the corpus manifest + the six
status surfaces; the DEPLOYMENT §13 ladder row + the §7 expected
output + the revision preamble's P107 re-verification; the API guide
3.41.0 + the P107 addendum; both posters; the sandbox skill's §8
readiness numbers; the root `.env.example` P107 re-verification.

The register forward: M-02 apportionment (R1), M-03 TX-E semantics
(R1), M-04 time-of-supply + the manual-box cross-validation
(R1+R2-H-01), M-08 prescribed periods/F7/F8/IGDS (R1), the official
PINT-SG artefact vendoring + the live AP sandbox round-trip
(R1-M-06/R2-H-02), the broad-except narrowing batch (R2-M-01's 44
sites), the date-line sweep (R2-M-05), L-06 hermetic-suite posture
(R1), the PAD/doc-corpus archival refactor (R1-L-05/R2-M-06), the
repo-wide query budget (R2-L-02), MFA (long-term), the live Docker
build proof (no daemon in this sandbox), F-13.

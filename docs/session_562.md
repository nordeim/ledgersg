# Session 562 — P278: the statutory evidence chain's retention hardening + the coverage-rebuild measurement (2026-12-21)

## The inputs and the scoping pass

The owner's brief centred on session_560/561 (the P277 full-family wave, pushed at `0ee7feff` + the owner's session_561 re-upload of the P277 narrative). The environment survived intact (PG v1.2.91, Redis, venv). The re-audit of the eight reports found no new findings beyond the register; the two rows whose remediation needs no product ruling were taken: report 2's LSG26-M05 (the five-year retention vs the cascade-delete design) and report 1's OPS-01 measurement arm (the coverage-rebuild benchmark at SCALE). UI-02 (the dashboard's missing UNAVAILABLE member) re-verified REMEDIATED at source. The plan: `docs/REMEDIATION_PLAN_2026-12-20_P278.md`.

## The waves (TDD, RED-first; 8 + 1 backend rows)

- **Wave A — the statutory evidence chain's retention hardening (LSG26-M05):** schema rung **v1.2.91 → v1.2.92** — TEN FKs flip CASCADE → RESTRICT (gst."return" org_id; invoicing.document org_id; peppol_transmission_log org_id + document_id; retained_asset org_id + return_id; settlement_allocation org_id + return_id; invoicenow_coverage_document org_id + gst_return_id): an org with live statutory records REFUSES deletion; the archived-org path (is_active=False) is the honest cessation handling, its records readable through the RLS window (the lane's a8 two-connection proof). The ledger families stay CASCADE (their retention is the register's separate design row). The lane: 8 rows — the per-family REFUSALS (return, coverage, transmission, retained asset), the statutory-clean org deletes clean, the document/return parents refuse with live children, the archived org's read side.
- **Wave B — the coverage-rebuild measurement at SCALE (OPS-01's "reasoned, not benchmarked"):** the 1,000-document period's full build_coverage_ledger walk — **MEASURED at 0.31s (3,232 docs/s)**, pinned under the 60s pathological-class ceiling. The register's measurement-first answer: the bounded-batch/set-based reconciliation stays REGISTERED — no proven need at this scale.

## The finds along the way

- The ORM's bulk UNNEST path cannot cast the doc_type enum — the benchmark seeds via raw SQL with explicit casts.
- The tax-code rate is a FRACTION (0–1, chk_rate_range), not a percentage.
- The transmission log's document_id is a raw UUID column, not an ORM FK.
- A killed mid-flush baseline leaves test-DB orphans that REFUSE the FK rebuild — the rung's pre-flight caught the orphan; the test-DB cleanup precedes the re-application.
- The pytest baseline run hung once (a connection stuck on RELEASE SAVEPOINT ~15m) — killed; the final clean run is the truth (the standing lesson).
- The savepoint discipline: a raw DELETE probe that raises must ride transaction.atomic() so the caller's follow-up asserts stay runnable.

## The gates

pytest **4732** (4723 + 9; 0 failed 0 skipped) · vitest **holds 1377** (167 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds the 3428 pin · schema **v1.2.92** (the rung) · census HOLDS 48/157 (a constraint DROP/ADD moves no table, no policy) · **e2e:full 86/86 (the 43rd consecutive mobile-nav no-Tailwind-v4-bug proof)** · badge **6195**.

## The corpus re-pin

The manifest (backend 4732 · badge 6195 · the P278 note · session_562) · CHANGELOG 3.101.1 · AGENTS 3.101.1 + the count rows + Total Passing 6,195 · CLAUDE 2.185.0 · README badge + standing-gate + the count rows · TESTING.md · the backend README + BACKEND_STATUS · the PAD · the poster (12 surfaces) · both sandbox SKILLs · the hostinger SKILL · the docker runner's expect-lines (4732/1377/86) + the z-summary's P278 upstream row + session pointer · DEPLOYMENT's counts · the API guide's P278 Addendum.

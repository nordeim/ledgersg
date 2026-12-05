# Session 212 — P96: The Historical-Rate Truth + the Exact Balance + the Privilege Seam

**Date:** 2026-12-05 · **Plan:** `docs/REMEDIATION_PLAN_2026-12-05_P96.md` · **Report:** `docs/REMEDIATION_2026-12-05_P96_REPORT.md` · **Prior:** P95 (`e5856038`, pushed)

## The environment (the surviving-environment restart)

The sandbox recycled (processes only — files survive); the runbook restart
walked: `git pull --ff-only` (the remote's only intervening change:
`0859655d` = the user's `docs/session_211.md` log), PG 17 (idempotent
`docs/setup_pg_z.sh`), Redis 7.2.5 (daemonized), both dev servers via
`scripts/daemonize.py`, the 8001 smoke server on demand. **Baseline, all
green BEFORE any change:** pytest **1467P/0F/0S** · vitest **845/845** ·
tsc 0 · eslint 0 · ruff-mechanical + lint-scripts 0 · mypy ratchet
**597/823** · env sweep zero drift · mobile-nav **17/17** + translate ·
rls_smoke **13/13** · e2e:full **63/63**. (The format-check 213-file
failure was measured as PRE-EXISTING — line-length 100 confirmed in
pyproject; registered, not swept.)

## The audit validation (the P95 register, in code)

**CONFIRMED and fixed:** A10/H-01 (the gst calculate/document endpoint
silently defaults 9% — no dated resolution; the credit-note cap
estimator reads undated rate rows; three hand-rolled lookups, no seam —
the create-line path was already effectivity-guarded, a prior sprint's
B-3/H-04), A17 (the 0.0001 tolerance + per-line 4 dp base rounding; the
CoA conveniently seeds **6990 Rounding Difference**), A09 (the
membership service received NO actor — the views gate only on
CanManageUsers), A13 (membership mutations were logger.info-only; the
`audit.append_event` emission whitelist covered only the 4 banking
tables — the "audit-log INSERT policy" deferred register item,
understood), A16 (the PDF Tax cell shows the code, never the rate),
M-01/L-02/L-05 (the SECRET_KEY insecure default; testing CORS allow-all;
the dev ALLOWED_HOSTS wildcard). **Refuted as a defect:** M-05 —
`core.get_next_document_number` IS atomic (SELECT … FOR UPDATE + the
increment in one plpgsql call); registered as a PROOF instead.

## The remediation (TDD RED-first — 23 RED, then GREEN)

1. **The `resolve_rate(code, date)` seam (A10/H-01):**
   `TaxCodeService.resolve_rate(org_id, tax_code_id, on_date)` mirrors
   `gst.calculate`'s SQL semantics and fails closed; the gst
   calculate/document endpoint gains additive `issue_date` + per-line
   `tax_code_id` (server-side resolution; a disagreeing client rate →
   400 `rate_mismatch`; an out-of-force code → 400
   `tax_code_not_effective`); the credit-note cap estimator routes
   through the same seam (dated, fail-closed).
2. **The exact balance (A17, schema v1.2.7):** `validate_balance`
   drops the tolerance (`v_diff <> 0` raises); `create_entry`'s typed
   pre-check goes exact; the FX conversion residue posts as ONE
   explicit line on **6990 Rounding Difference** (base currency, rate
   1). The audit's probe-P7 entry (100.0001/100.0000) now raises; the
   0.0002-residue entry the old trigger REJECTED at commit now commits.
3. **The actor hierarchy (A09):** invite/revoke/role-change (+ the
   email-invitation grant) receive the acting member; only an Owner
   touches the Owner role, nobody assigns above their rank, nobody
   changes a member who outranks them (400 `role_hierarchy`); the
   last-Owner guard untouched.
4. **The membership audit trail (A13):** invite/accept/revoke/
   role-change (+ email grant/claim) emit `AuditEventLog.emit` rows;
   schema v1.2.7 whitelists `core.user_organisation` +
   `core.email_invitation` (the audited rows carry org_id; the revoke
   emission precedes the delete inside the atomic block).
5. **The PDF per-line rate (A16):** the Tax cell renders
   `SR (9%)` / `ZR (0%)` (`InvoiceLine.tax_rate_pct`) + a per-line GST
   amount column (Reg 11).
6. **The settings hygiene trio (M-01/L-02/L-05):** base carries NO
   SECRET_KEY default (CI already passes it via env); dev/testing set
   explicit labelled throwaway keys; testing CORS is an explicit
   localhost list; the dev ALLOWED_HOSTS wildcard is gone.
7. **The sequence concurrency proof (M-05):** 8 threads × 25
   allocations → 200 unique contiguous numbers (TransactionTestCase,
   self-cleaning + unique UEN — the unmanaged-table teardown lesson).

## The gate (POST-change, all green)

pytest **1496P/0F/0S ×2** · vitest **845/845** · tsc/eslint 0 ·
ruff-mechanical + lint-scripts 0 · `ruff check .` **0 tree-wide** ·
mypy ratchet **597/823 FLAT** (the +4 my additions introduced were
fixed — dict type params, request.user narrowing) · env sweep zero
drift · mobile-nav **17/17** + translate (34th consecutive sprint, no
TailwindCSS v4 bug) · rls_smoke **13/13 as ledgersg_app** ·
e2e:full **63/63** · the schema gates (fresh-load proof: exit 0, 31
tables + 1 view, 103 policies, the exact trigger live) · the drift
gates (§13 ladder v1.2.7 rung added; §4's derived count unchanged) ·
the corpus manifest **1467 → 1496, badge 2375 → 2404** (the six
surfaces moved in the same batch) · screenshots **792-799**
pixel-verified on the reset canonical substrate · the Docker stack
review (the P95 least-privilege stack unchanged + self-test PASS; the
schema v1.2.7 flows through the initdb automatically — the live
build-and-boot proof stays registered for a daemon-equipped host).

## The honest notes

- The gst calculate endpoint's documentation gap (the frontend never
  calls it — only `api-client.ts:518` defines it) meant the serializer
  extension is UI-invisible; documented in the API guide (3.30.0).
- The credit-note estimator alignment is not behaviorally
  distinguishable in isolation (add_line's own effectivity guard
  masks it) — implemented for truth-alignment, honestly not
  RED-tested in isolation; the estimator test was deliberately NOT
  written as theater.
- 29 new tests across 7 files; all P96 fixes ship in one commit with
  the schema v1.2.7 (schema + code together, the standing doctrine).
- Registered forward: the P95 register unchanged (A02-GL, A11, A14,
  A15/H-02, A18, A20, H-03-dedupe, M-02/03/04/06/07/08, L-04, the
  SECURITY DEFINER read functions, F-13, the live Docker proof) PLUS
  the `ruff format` sweep (213 files, pre-existing, one mechanical
  batch, never mixed with semantic work).

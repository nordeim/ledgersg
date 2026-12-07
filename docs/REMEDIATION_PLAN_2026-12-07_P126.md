# Remediation Plan — P126: the audit-coverage extension (audit 1's M-03)

> **Date:** 2026-12-07 · **Sprint:** P126 · **Session:** 268
> **Source register:** audit 1's M-03 — "**Audit-trail coverage is partial
> and app-level emission is fail-open** … Fix by extending
> `audit.log_change` to `coa.account`, `gst.tax_code`,
> `core.fiscal_year/period`, `core.user_organisation`, `core.role`. For
> security-relevant emissions (role changes, filing), fail closed or
> enqueue and retry with an alert." Audit 1's own roadmap order (M-05 →
> P122, M-01 → P123) puts M-03 next; H-03 (MFA) stays the long-term
> register and H-05 is a disclosure-only P1 held for a doc-led sprint.
> Re-validated against the **P125-remediated** codebase (HEAD
> `64e1606c`, schema v1.2.25) BEFORE this plan was written.
>
> **Baseline reproduced before any change:** backend **2069** (run 1,
> 61.24s) · tsc 0 · mobile-nav **17/17 — the SEVENTY-EIGHTH consecutive
> verdict: NO TailwindCSS v4 bug** · the stack survived with its
> processes (the FIFTEENTH consecutive session).

## 0. The validation ledger

**The seam (verified live, every leg):**

1. **The finding's two halves.** (a) The DB audit triggers cover only
   8 of 36 tables (`schema.sql:2606-2641`: organisation, document,
   document_line, journal.entry/line, gst.return, payment, contact) —
   chart-of-accounts edits, tax-code edits, fiscal year/period state,
   memberships and roles have NO audit row. (b) `AuditEventLog.emit`
   (`audit_event_log.py:84-150`) swallows every failure into a
   `logger.warning` — "never raises into the caller's flow" — so a
   lost security-relevant audit event is invisible.
2. **The machinery is generic.** `audit.log_change()` (SECURITY
   DEFINER, `:2502`) resolves action/snapshots/org from the row
   itself (the `undefined_column` fallback covers org-less tables)
   and reads the actor from `core.current_user_id()` + the
   `app.client_ip`/`app.user_agent` GUCs the request middleware sets
   — the six new tables need NO function change, only triggers.
3. **The security-relevant app emissions.** The membership audit
   helper (`membership_service.py:157-178`) wraps `emit` for every
   privileged membership mutation (invite :239, the accept path :278,
   `change_member_role` :323, the removal :377) — the audit's "role
   changes". The filing path has NO app-level emit — it is
   trigger-covered on `gst.return` (already in the 8).
4. **The idempotence precedent.** The P119 re-add pattern
   (`DROP TRIGGER IF EXISTS … ; CREATE TRIGGER …`) is the §13-ladder
   re-run contract for triggers; the version-gate family is the same
   10 files as P123/P125 + the §13 doc-drift gate.

## 1. The design (the two legs, TDD RED-first)

- **A. The trigger extension — schema v1.2.26.** Six new audit
  triggers, each `DROP TRIGGER IF EXISTS` + `CREATE TRIGGER …
  AFTER INSERT OR UPDATE OR DELETE … FOR EACH ROW EXECUTE FUNCTION
  audit.log_change()`, placed after `trg_audit_contact`:
  `trg_audit_account` (coa.account), `trg_audit_tax_code`
  (gst.tax_code — NULL-org system rows audit with org_id NULL, the
  function's own resolution), `trg_audit_fiscal_year`
  (core.fiscal_year), `trg_audit_fiscal_period` (core.fiscal_period
  — period closes become reconstructable), `trg_audit_
  user_organisation` (core.user_organisation — membership grants,
  role changes, removals) and `trg_audit_role` (core.role). The
  header (line 6) + the VERSION CHANGELOG entry + the §13 ladder
  rung + the DEPLOYMENT §13 upgrade-ladder step + the 10
  version-gate in-steps. **No table, no view, no policy change:
  35/117 unchanged (triggers only).** The seed volume is accepted:
  an org-create's 18 tax-code seeds + role seeds land as audit rows
  (append-only evidence, the same property trg_audit_organisation
  already has).
- **B. The fail-closed emission — `critical=True`.** `emit` gains
  `critical: bool = False`: the default keeps the loud-swallow
  contract (observability rows never break an operation); when
  `critical=True` the failure is logged at ERROR **and re-raised** —
  the caller's transaction rolls back, so the privileged mutation
  and its audit row are ATOMIC (a role change that cannot be
  audited does not happen — the audit's own "fail closed" remedy).
  The membership helper passes `critical=True` for all four
  privileged call sites (invite / accept / role change / removal —
  every one is an accountability mutation) and its docstring
  contract updates from "never raises" to "fails closed". The
  auth/PDPA/breach/Peppol emissions stay fail-open (observability,
  not mutation accountability — the audit's named set is "role
  changes, filing", and filing is trigger-covered).
- **C. The tests.** NEW `tests/audit/test_trigger_coverage_p126.py`:
  for each of the six tables — an ORM write lands an
  `audit.event_log` row (entity_table, action, org resolution; the
  tax-code system row's NULL org; the fiscal-period close's UPDATE
  row) + the trigger census pin (the six triggers exist in the
  schema file — the drift pin). NEW
  `tests/audit/test_emit_fail_closed_p126.py`: the default swallow
  unchanged (a forced writer failure → returns None, no raise);
  `critical=True` re-raises; `change_member_role` with the writer
  forced to fail → the membership's role is UNCHANGED (the atomic
  rollback — the RED seam).
- **D. The web tree:** untouched (no UI surface in M-03) — vitest
  922 holds; the e2e corpus's audit assertions ride the existing
  8-trigger rows (no e2e change).

## 2. The work items (TDD, RED-first)

- **A1 —** the RED trigger-coverage tests (the six tables + the
  census pin).
- **A2 —** the v1.2.26 rung (the six DROP+CREATE trigger pairs + the
  header + the changelog) + the 10 version-gate in-steps + the
  DEPLOYMENT §13 ladder step + the doc-drift in-step.
- **B1 —** the RED fail-closed tests (the emit contract + the
  membership atomic rollback).
- **B2 —** the `critical` parameter + the helper's four call sites +
  the docstring contract.
- **C —** the docs: DEPLOYMENT (the P126 preamble + the §13 rung),
  CHANGELOG, the manifest + surfaces (backend 2079, badge 3082),
  README (Backend v0.9.0 + the gate row), the AGENTS/CLAUDE heads
  (CLAUDE 2.123.0), the API guide (3.60.0 — the audit endpoints'
  new coverage), both posters, the sandbox skill §8, the
  `.env.example` P126 entry, the worklog, the session_268 log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2079+ = 2069 + the 10 new**) · vitest **922**
(unchanged, re-run) · tsc 0 · eslint 0 · ruff 0 tree-wide · mypy
ratchet ≤684 · **e2e:full 81/81 ×2** · rls_smoke 13/13 · the corpus
gate (manifest bumped FIRST) · the Docker static gates · the env
sweep · the mobile-nav probe (the SEVENTY-NINTH verdict) · the
screenshots (the session-268 set) · the schema gates (v1.2.26 header
+ §13 + changelog + the 10 version pins).

## 4. Registered forward (deliberately not executed)

H-03 MFA/TOTP + step-up (the long-term register) · M-02 the
BDR/Tourist-Refund disclosure decision · M-04 the superadmin central
helper · the stamp-before-status reorder (the §11e full-freeze
enabler) · the M-06/L-06 doc archival · H-05 the changed_fields
window disclosure (audit 2's remaining P1 — the doc/UI-banner
sprint) · audit-2 M-04/M-05/M-07 · F-13 · the IRAS primary-source
re-verification of the catalogue (when the sandbox can reach IRAS) ·
the live Docker build proof · the live InvoiceNow AP round-trip ·
IRAS API filing.

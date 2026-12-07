# Remediation Plan — P127: the changed_fields window disclosure (audit 2's H-05)

> **Date:** 2026-12-07 · **Sprint:** P127 · **Session:** 269
> **Source register:** audit 2's H-05 — "**246 historical audit rows
> permanently lack field-level deltas.** Location:
> database_schema.sql:4503 (unrecoverable NULLs), :4716-4723 (backfill
> + NOT NULL). Forward posture correct; UI crash fixed defensively
> (Reasoned). Fix by **disclosing the window in docs + UI banner and
> gating new rows.** Compliance: PDPA access/correction, IRAS 5-year
> records." H-05 is the register's LAST single-sprint P1 (H-03 MFA is
> the long-term register; audit 2's H-01/H-02 closed at P124/P125) —
> severity-first over audit 1's M-04. Re-validated against the
> **P126-remediated** codebase (HEAD `a9565f8a`, schema v1.2.26)
> BEFORE this plan was written.
>
> **Baseline reproduced before any change:** backend **2085** (run 1,
> 61.56s) · tsc 0 · mobile-nav **17/17 — the EIGHTIETH consecutive
> verdict: NO TailwindCSS v4 bug** · the stack survived with its
> processes (the SIXTEENTH consecutive session).

## 0. The validation ledger

**The seam (verified live, every leg):**

1. **The finding's shape.** The `changed_fields` column shipped at
   P105; the pre-P105 rows (the audit counted 246 on the live
   substrate) had NULL deltas, backfilled to `'{}'` + `SET NOT NULL`
   at P106 — correct forward posture, but a reader of the historical
   window cannot distinguish "no fields changed" from "the column did
   not exist". The audit's remedy is DISCLOSURE (docs + UI banner),
   not data surgery — the NULLs are unrecoverable.
2. **The read surface.** `AuditLogListView`
   (`apps/core/views/audit_log.py:41-66`) is the FIRST (and only) web
   reader of `audit.event_log` — can_manage_org-gated, `?action=` +
   `?entity_table=` filters, two envelope shapes: the P24 back-compat
   no-limit `{results, count}` and the paginated
   `{results, count, next, previous}` — and `page_envelope` already
   accepts `extra` (P26/BE-M4: additive envelope keys, every existing
   caller byte-identical) — the disclosure key can ride BOTH shapes
   without touching any other endpoint.
3. **The web surface.** `settings/components/audit-log-card.tsx` (the
   P105/B governance console card) + `hooks/use-audit-log.ts`
   (`AuditLogResponse` = results/count/next/previous) — the banner's
   home; the card already renders `changed_fields` per row
   (defensively null-tolerant — the audit's "UI crash fixed
   defensively").
4. **The settings idiom.** python-decouple `config("X", default=None)
   or None` (base.py:384-391, the RATELIMIT precedent: the blank
   `.env` value normalizes to unset) — the host-level cutoff rides
   the same idiom.
5. **The gating leg.** P106's `SET NOT NULL DEFAULT '{}'` already
   gates new rows; the writers (the log_change trigger + append_event)
   compute the diff — a pinning test seals it ("gating new rows").

## 1. The design (the legs, TDD RED-first)

- **A. The host-level cutoff (backend).** A new setting
  `AUDIT_CHANGED_FIELDS_FROM` (an ISO-8601 datetime string, blank =
  unset — full coverage, no disclosure) read via the decouple idiom.
  Semantics: "events with created_at before this instant may carry an
  EMPTY changed_fields because the column did not exist then (the
  P105/P106 deployment boundary)". Each host sets its own value; a
  host with no pre-P105 data leaves it blank.
- **B. The envelope key (backend).** `AuditLogListView` surfaces
  `field_level_deltas_from` (the setting's value or null) in BOTH
  envelope shapes: the no-limit `{results, count}` AND the paginated
  one via `page_envelope(..., extra={"field_level_deltas_from": ...})`
  — additive; no other endpoint changes. The CSV export stays
  byte-identical (a leading comment line would break strict CSV
  consumers; the disclosure lives in the list envelope, the UI, and
  the docs).
- **C. The UI banner (web).** The `AuditLogResponse` type gains
  `field_level_deltas_from: string | null`; the audit-log card renders
  a disclosure banner ABOVE the table whenever the key is non-null:
  "Events before <formatted date> do not include field-level change
  details — the change-tracking column shipped later and the earlier
  rows were backfilled as empty." (The org-level disclosure: the
  audit's own "disclosing the window in docs + UI banner".)
- **D. The gating pin (backend).** A test pinning that every NEW
  event row carries a NON-NULL changed_fields (the CREATE rows' `{}`
  and the UPDATE rows' diff — never NULL), and that the column's NOT
  NULL constraint holds (the P106 posture, sealed).
- **E. The docs.** API guide (the audit-log endpoint's new envelope
  key + the setting + the disclosure paragraph); DEPLOYMENT (the
  setting's per-host guidance: hosts carrying pre-P105 data MUST set
  their cutover; the dev sandbox pins the 2026-12-06 boundary);
  `.env.example` (the new entry, the blank-is-unset form); README /
  AGENTS / CLAUDE heads; CHANGELOG; the posters' test counts; the
  sandbox skill; the worklog + the session log.

## 2. The work items (TDD, RED-first)

- **A1 —** the RED backend suite
  (`tests/audit/test_changed_fields_disclosure_p127.py`): the
  envelope key (null when unset / the value when set), the gating pin,
  the export's byte-stability.
- **A2 —** the GREEN: the base.py setting + the view's two envelope
  shapes.
- **B1 —** the RED web test (the banner present with the cutoff,
  absent with null) in the card's existing test file.
- **B2 —** the GREEN: the type + the hook passthrough + the card's
  banner.
- **C —** the dev-backend `.env` pins the disclosure value (the
  2026-12-06 P105/P106 boundary — the honest dev value; the re-seeded
  dev substrate has full coverage, the disclosure documents the
  boundary).
- **D —** the docs batch (§1.E) + the corpus surfaces (backend
  2085→2085+N, web 922→922+M, the badge) + the verification matrix.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2090+ = 2085 + the new backend tests**) · vitest
(**922+M** — the new banner tests) · tsc 0 · eslint 0 · ruff 0
tree-wide · mypy ratchet ≤684 · **e2e:full 81/81 ×2** (the banner is
additive on the settings page — the corpus must stay green) ·
rls_smoke 13/13 · the corpus gate (manifest bumped FIRST) · the Docker
static gates · the env sweep (the new variable must be in the
template — the sweep's own contract) · the mobile-nav probe (the
EIGHTY-FIRST verdict) · the screenshots (the session-269 set,
including the banner's surface) · NO schema rung (app-level only —
the schema stays v1.2.26; the doc-drift gate stays green unchanged).

## 4. Registered forward (deliberately not executed)

H-03 MFA/TOTP + step-up (the long-term register) · M-02 the
BDR/Tourist-Refund disclosure decision · M-04 the superadmin central
helper (audit 1's M-04) · the stamp-before-status reorder (the §11e
full-freeze enabler) · the M-06/L-06 doc archival · audit-2 M-01 (the
43 broad excepts) / M-04/M-05/M-07 · F-13 · the IRAS primary-source
re-verification of the catalogue (when the sandbox can reach IRAS) ·
the live Docker build proof · the live InvoiceNow AP round-trip ·
IRAS API filing.

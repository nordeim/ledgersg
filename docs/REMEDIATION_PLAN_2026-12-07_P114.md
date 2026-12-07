# Remediation Plan — P114: the PDPA erasure fail-closed gate

> **Date:** 2026-12-07 · **Sprint:** P114 · **Session:** 252
> **Source register:** audit 2
> (`docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md`),
> finding **M-04**, re-validated against the **P113-remediated**
> codebase BEFORE this plan was written (HEAD `87274f2d`).
>
> **Baseline reproduced before any change:** backend **1914 ×2**
> (97.58s / 119.91s) · vitest **920/920** · tsc 0 · mobile-nav
> **17/17 — the 54th consecutive verdict: NO TailwindCSS v4 bug** ·
> the stack live (PG 17 :5432, Redis :6379 PONG, backend :8000 login
> 200, web :3000 307). No Docker daemon in this sandbox — the live
> build proof stays registered forward (needs a daemon-equipped
> host; the static gates already prove the configs).

## 0. The validation ledger

### The finding (R2 M-04, verbatim from the audit)

> **M-04 — Medium — PDPA erasure vs IRAS 5-year floor: blocking
> rule not evidenced**
> · Location: `apps/core/services/pdpa_service.py:320-360` ·
> `docs/PDPA_RETENTION_MATRIX.md`
> · Description: *Consent/access/breach machinery strong
> (hash-anchored export + verifier, s26A/s26B log + DPO console).
> No fail-closed test found proving `erase_contact` refuses
> contacts with APPROVED+ documents in the retention window.*
> · Impact: *DPO erases a paid-invoice customer → IRAS breach +
> broken trail.*
> · Recommendation: **409 + retention-until date on blocked erase;
> anonymise-in-place alternative; RED-first tests.** ·
> Confidence: Reasoned · Status: Open

### Re-validation against the P113 code (this session)

- `ErasureService.erase_contact` (`pdpa_service.py:323-360`)
  **always anonymises** — redacts `ERASE_PII_FIELDS`, renames to
  `Anonymised {uuid8}`, withdraws consents, keeps business
  identifiers + every anchored financial row. **No mode argument,
  no blocking branch, no retention-until derivation exists.**
- The P102 tests pin the anonymise path as THE behavior
  (`test_erase_redacts_pii_and_keeps_the_floor`: a SENT invoice
  then erase → 200, identifiers + financial rows survive) — the
  audit's reading is correct: the current design cannot express
  "refuse", so nothing evidences the floor is *enforced* rather
  than merely *described*.
- The retention matrix (docs/PDPA_RETENTION_MATRIX.md rows 4/10/11)
  documents the floor precisely: **"the IRAS floor: 5 years after
  the year of transaction"** for `invoicing.contact` business
  identifiers + every anchored financial row.
- The FK graph (the hard-delete hazard the gate must respect):
  `payment_allocation.document` → RESTRICT (deleting a document
  with allocations raises); `invoice_line.document` → CASCADE;
  `document.journal_entry` / `payment.journal_entry` → SET_NULL;
  `peppol_transmission_log.document_id` is a raw UUID (no FK) —
  the delivery evidence. `invoicing.document` HAS an RLS DELETE
  policy (`rls_delete_document`), so a deliberate, gated hard
  delete is DB-permissible — but nothing calls it.
- The tax-point basis exists: `document.tax_point_date`
  (P108, COALESCE→issue_date) — the floor's per-document anchor.

## 1. The design (the audit's remedy, made concrete)

**Two modes on the erase endpoint, the default unchanged:**

1. **`mode=anonymise` (the default — the P102 behavior, pinned):**
  redact PII, keep the identifiers + financial rows. Backward
  compatible; every existing test stays green untouched.

2. **`mode=delete` (NEW — the hard-erase request):** the DPO asks
  for true deletion. The service **fail-closes** while ANY anchored
  document is inside the IRAS floor:
   - **The floor rule (from the matrix's own words):** a document
     is in-window until **5 years after the year of its
     transaction** — `retention_until = make_date(
     year(coalesce(tax_point_date, issue_date)) + 5, 12, 31)`;
     the contact's `retention_until` = the MAX across its
     documents.
   - **In-window → 409** with the audit's exact payload shape:
     `{"error": {...}, "retention_until": "<date>", "blocked_by":
     [{"document_number", "document_date", "retention_until"}...],
     "alternative": "anonymise"}` — the DPO sees WHICH documents
     block and WHEN full deletion becomes lawful.
   - **Past-floor (every anchored document's retention_until <
     today) → the hard delete executes**: documents (CASCADE
     drops lines; allocations must be absent — a past-floor
     document with allocations still raises, caught and mapped to
     the same 409 with the allocation count), the contact row,
     and the audit row recording the deletion (the trail itself
     is the s26-style record; `audit.event_log` is append-only
     and survives).
   - **The transmission evidence rule — CORRECTED AT EXECUTION
     TIME (the plan's premise was wrong at the DB level):** the
     raw SQL schema's transmission-log document FK is
     `ON DELETE CASCADE` (the Django model's plain UUIDField
     hides it — validated live against pg_constraint this
     sprint). The hard delete therefore takes the
     delivery-evidence rows with the document — the DB's own
     semantics, pinned honestly by the test. The surviving
     evidence is the append-only DELETE audit row (its old_data
     carries the deleted document numbers — the trail outlives
     the rows it records).

**Execution-time corrections (the honest ledger):** (1) the
transmission-log premise above; (2) the DATA_DELETE audit action
was renamed to the constraint's own vocabulary `DELETE` (the
event_log CHECK allows CREATE/UPDATE/DELETE/.../DATA_ERASE —
`DATA_DELETE` is not in it; the unallocate precedent's own
choice); (3) the audit emission rides the still-live contact row
(the P96 live-row org-derivation doctrine — emitting after the
delete would abort the transaction).

**The retention-until surface (transparency, not just refusal):**
`erase_contact` in EITHER mode derives and returns
`retention_until` (null when no anchored documents) so the DPO
console can show the clock even when the request is granted.

## 2. The work items (TDD, RED-first)

- **A1 —** `tests/security/test_pdpa_erasure_gate_p114.py` (NEW,
  ~10 tests): the RED pins —
  1. `mode=delete` with an in-window SENT invoice → **409**,
     retention_until present, blocked_by lists the document;
  2. `mode=delete` with every anchored document past-floor →
     **200**, the contact row GONE, the documents GONE, the
     journal entry SURVIVES (SET_NULL semantics), the
     transmission log row SURVIVES;
  3. the default `mode` (absent) → the P102 anonymise behavior
     byte-identical (the backward-compat pin);
  4. `mode=delete` past-floor but a document still has payment
     allocations → 409 with the allocation count (the RESTRICT
     hazard mapped);
  5. the retention-until derivation matrix (issue_date 2020-06 →
     2025-12-31; tax_point_date 2019-11 overrides → 2024-12-31;
     no documents → null);
  6. the audit row for a hard delete (`DATA_DELETE` action, the
     field list never the values);
  7. idempotence: a second `mode=delete` on a deleted contact →
     404 (the row is gone — the honest answer, unlike the
     anonymise path's calm no-op);
  8. permission: non-Owner `mode=delete` → 403 (can_manage_org
     gate covers both modes).
- **A2 —** the service: `erase_contact(..., mode="anonymise"|"delete")`
  + `_retention_until(contact)` (the MAX rule) + the blocked path
  + the hard-delete ordering (allocations check → documents →
  contact; all inside one transaction; the audit row AFTER the
  delete so the trail outlives the rows).
- **A3 —** the view: parse `mode`, pass it through, map the new
  `RetentionFloorBlocked` service exception to **409** with the
  structured payload.
- **A4 —** `docs/PDPA_RETENTION_MATRIX.md`: the row-4 note gains
  the P114 gate (the fail-closed rule + the retention-until
  derivation, now evidenced by tests, not just described).

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (1914+N) · vitest 920 (no web change — re-run to
prove) · tsc 0 · eslint 0 errors · ruff 0 · mypy ratchet ≤682/823 ·
**e2e:full 81/81** · the mobile-nav probe (the 55th verdict) ·
rls_smoke 13/13 · the corpus gate 4/4 (manifest bumped FIRST) · the
Docker static gates 57/57 · the env sweep zero drift · the
screenshots (the canonical session-252 set) pixel-verified.

## 4. Registered forward (deliberately not executed)

The live Docker build-and-boot proof (daemon-equipped host — not
installable in this sandbox) · the PINT-SG official artefact
vendoring + the live AP round-trip (R1-M-06 — needs the official
artefacts fetched + hash-pinned from verified sources, not
locally-authored approximations) · the MFA/TOTP surface (R2-M-03's
code leg) · L-06 hermetic posture · the PAD/doc-corpus archival
refactor · the P109 apportionment residuals · the F7
annual-consolidation mode · the F8 straddling-supplies computation
· IRAS API filing integration · F-13.

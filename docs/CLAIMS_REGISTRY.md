# LEDGERSG Claims Registry — the Complete-markers→proof map

> **What this is:** the machine-checked map from every
> load-bearing "✅ Complete" claim in the README's feature
> tables to the proof surface that re-executes it. Born in
> **P118** (2026-12-07) as audit 2's M-06 remedy — the audit's
> exact words: *"Behavioural claims (InvoiceNow ✅, WCAG AA,
> badge scope) rely on prose"*; the recommendation: *"extend
> drift gate to Complete-markers→proof links."*
>
> **The gate:** `apps/backend/tests/security/test_claims_registry_p118.py`
> re-executes this file's contract on every suite run — every
> README ✅ Complete row must be registered here, every proof
> path below must exist in the tree, and every named gate must
> exist. A deleted test file or an unregistered new claim FAILS
> the suite loudly.
>
> **Authoritative-sources precedence** (audit 2's M-06 first
> leg: "promote this report as authoritative"): for the state
> of the codebase, the **authoritative** records are, in order:
> (1) the live test suites (`apps/backend/tests/`,
> `apps/web/src/__tests__/`, `apps/web/e2e/`) — the executable
> truth; (2) `scripts/status_manifest.json` — the pinned
> counts; (3) this registry — the claim→proof map; (4) the two
> Independent Code Review Audit Reports of 2026-12-06 — the
> findings register (report **2** carries the open-items
> authority: its M-06/M-07/L-01 lines are the live register);
> (5) the latest `docs/REMEDIATION_PLAN_*.md` — the sprint
> record; older REMEDIATION/session docs are historical
> narrative, not status. When any prose surface disagrees with
> (1) or (2), the prose is wrong.

## The Compliance Features table (10 rows)

| Claim | The proof link(s) | The gate that re-executes it |
|---|---|---|
| Standard-rated (SR 9%) invoicing | `apps/backend/tests/integration/test_invoice_operations.py` · `apps/backend/tests/invariants/test_f5_tieout.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| Zero-rated (ZR) export invoicing | `apps/backend/tests/invariants/test_f5_boxes_16_21_p99.py` · `apps/backend/tests/integration/test_invoice_operations.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| Tax Invoice label (IRAS Reg 11) | `apps/backend/tests/integration/test_invoice_operations.py` (the emailed-PDF TAX INVOICE labelling pin) | `apps/backend/tests/security/test_claims_registry_p118.py` |
| GST Registration Number on invoices | `apps/backend/tests/integration/test_invoice_operations.py` · `apps/backend/apps/peppol/tests/test_xml_generator_service.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| Input tax claim tracking | `apps/backend/tests/invariants/test_f5_apportionment_p109.py` (the TX-RE residual/attributed split) · `apps/backend/tests/invariants/test_f5_tieout.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| GST F5 return auto-generation | `apps/backend/tests/invariants/test_f5_tieout.py` · `apps/backend/tests/invariants/test_f5_tax_point_p108.py` · `apps/backend/tests/gst/test_f7_f8_p111.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| GST threshold monitoring ($1M) | `apps/backend/apps/reporting/tests/test_dashboard_service_tdd.py` (the dashboard's threshold surface) | `apps/backend/tests/security/test_claims_registry_p118.py` |
| InvoiceNow/Peppol transmission | `apps/backend/tests/peppol/test_phase1_schema.py` (the 11-file tree) · `apps/backend/apps/peppol/tests/test_xml_generator_service.py` · `apps/web/e2e/invoices.spec.ts` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| BCRS deposit handling | `apps/web/e2e/bcrs-deposit-toggle.spec.ts` · `apps/backend/tests/invariants/test_f5_tieout.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| 5-year document retention | `apps/backend/tests/security/test_pdpa_erasure_gate_p114.py` (the retention-until floor) · `docs/PDPA_RETENTION_MATRIX.md` | `apps/backend/tests/security/test_claims_registry_p118.py` |

## The Technical Features bullets (the load-bearing subset)

| Claim | The proof link(s) | The gate that re-executes it |
|---|---|---|
| Double-Entry Integrity | `apps/backend/tests/invariants/test_exact_balance_p96.py` · `apps/backend/tests/invariants/test_atomic_rollback.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| NUMERIC(19,4) Monetary Precision | `apps/backend/tests/invariants/test_numeric_capacity.py` · `apps/backend/tests/invariants/test_schema_conformance.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| Real-Time GST Calculation | `apps/backend/tests/integration/test_invoice_operations.py` · `apps/web/src/__tests__/p46-credit-note-line-copy.test.tsx` (the live sidebar total) | `apps/backend/tests/security/test_claims_registry_p118.py` |
| Immutable Audit Trail | `apps/backend/tests/security/test_audit_log_read_p105.py` · `apps/backend/tests/security/test_audit_changed_fields_p106.py` · `apps/backend/tests/security/test_audit_log_export_p107.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| PDF Document Generation | `apps/backend/tests/invariants/test_pdf_line_rate_p96.py` · `apps/backend/tests/integration/test_credit_note_pdf_p37.py` · `apps/backend/tests/integration/test_quote_pdf_p8.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| Email Delivery Service | `apps/backend/tests/integration/test_credit_note_email_gate_p39.py` · `apps/backend/tests/core/test_email_invitations_p89.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| WCAG AA Accessibility | `apps/web/src/__tests__/contrast-pairings.test.ts` (the ≥4.5:1 token gates) · `apps/web/e2e/auth.spec.ts` (the axe-scanned login flow) · `apps/web/e2e/mobile-nav-ci.spec.ts` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| Multi-Tenant Isolation (RLS) | `apps/backend/tests/test_rls_conformance.py` · `scripts/rls_smoke.py` (the 13-step live probe) | `apps/backend/tests/security/test_claims_registry_p118.py` |

## The IRAS F5 Preparation table (§📜, 7 rows)

> **The neutral-wording doctrine (P191 / audit 1's AUD-13):** the rows
> below are PREPARATION truths — the platform prepares, labels, retains
> and reconciles what the regulations describe; it never asserts the
> regulator's blessing. The F5 figures are prepared here; the submission
> is made on myTax (the ADR-P154 deferral names the integration's reopen
> conditions). A new claim row carries either the regulation's own
> citation (Reg 11, the 5-year floor, the statutory basis) or the
> support-truth ("F5-Ready", "prepares") — never "IRAS Compliant".

| Claim | The proof link(s) | The gate that re-executes it |
|---|---|---|
| GST F5 Return (21 boxes — the current IRAS form) | `apps/backend/tests/invariants/test_f5_boxes_16_21_p99.py` · `apps/backend/tests/invariants/test_f5_tieout.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| Tax Invoice Labeling | `apps/backend/tests/integration/test_invoice_operations.py` (the TAX INVOICE labelling pin) | `apps/backend/tests/security/test_claims_registry_p118.py` |
| 5-Year Record Retention | `apps/backend/tests/security/test_audit_log_read_p105.py` (the append-only contract) · `apps/backend/tests/security/test_pdpa_erasure_gate_p114.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| BCRS Deposit Handling | `apps/web/e2e/bcrs-deposit-toggle.spec.ts` · `apps/backend/tests/invariants/test_f5_tieout.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| GST Registration Threshold | `apps/backend/apps/reporting/tests/test_dashboard_service_tdd.py` · the `gst.threshold_snapshot` seed (`apps/backend/database_schema.sql`) | `apps/backend/tests/security/test_claims_registry_p118.py` |
| Document Numbering | `apps/backend/tests/invariants/test_document_sequence_concurrency_p96.py` (the FOR UPDATE row-lock proof) | `apps/backend/tests/security/test_claims_registry_p118.py` |
| Double-Entry Integrity | `apps/backend/tests/invariants/test_exact_balance_p96.py` · `apps/backend/tests/invariants/test_atomic_rollback.py` (the `journal.validate_balance()` trigger's proof) | `apps/backend/tests/security/test_claims_registry_p118.py` |

*(The InvoiceNow/Peppol row of this table is deliberately NOT a
✅ Complete row — the P106 honest re-scope: "XML generation +
subset validation; AP-side validation required". The official
OpenPeppol artefact vendoring + the live AP round-trip stay
registered forward — audit 1's R1-M-06.)*

## The status-headline claims

| Claim | The proof link(s) | The gate that re-executes it |
|---|---|---|
| JWT/HttpOnly session security (the honest blast radius) | `apps/backend/tests/integration/test_auth_api.py` · `docs/TOKEN_THEFT_RUNBOOK.md` (P117) | `apps/backend/tests/security/test_token_theft_runbook_p117.py` |
| The badge scope (backend · web-unit · e2e) | `scripts/status_manifest.json` | `apps/backend/tests/security/test_no_status_corpus_drift_p84.py` |
| Hermetic suite posture | `apps/backend/tests/security/test_hermetic_posture_p115.py` | `apps/backend/tests/security/test_claims_registry_p118.py` |
| No absolute security claims in the product surfaces (P264/F3: the absolute-security wording in the GitHub description is banned from the tracked surfaces — the repo's own registered limits contradict it; the scoped threat-model wording replaces it) | `docs/REMEDIATION_PLAN_2026-12-19_P264.md` §0 (the FIX-14 row) · `SECURITY.md` (the registered limits) | `apps/backend/tests/security/test_absolute_claims_gate_p264.py` |

*Sprint notes live in `CHANGELOG.md` (the P118 seed) — the
README/AGENTS/CLAUDE heads carry the pointer; the per-sprint
narrative stays in `docs/REMEDIATION_PLAN_*.md` + the session
logs (historical narrative, per the precedence above).*

*P264/F3's scope note: the gate covers the TRACKED claim surfaces
(README, SECURITY, AGENTS, CLAUDE, this registry, the poster). The
GitHub repository description itself is NOT a tracked file — the
owner's action item (the P264 plan's register §3.8); the historical
audit/PR artifacts that QUOTE the finding are evidence and are
deliberately out of scope.*

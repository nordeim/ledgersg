# LedgerSG — PDPA Personal-Data Inventory & Retention Matrix

> **P102/M-03 deliverable** — the accountability artefact the 2026-12-05
> audit's M-03 named ("no PII retention schedule — while contacts hold
> names, emails, addresses, UENs"). The inventory lists every table that
> holds Singapore-PDPA personal data, the purpose it is collected for, and
> the retention/erasure rule that governs it. The standing gate
> `tests/security/test_pdpa_doc_truth_p102.py` pins this matrix to
> `database_schema.sql` (every table and column named here must exist
> there) — a schema change that touches a PII table without moving this
> matrix fails the suite.
>
> **Legal anchors:** PDPA 2012 (as amended 2020) — the retention
> limitation obligation (s. 25) vs. the IRAS record-retention duty (5
> years after the year of transaction, s. 48 IRAS GST Act read with the
> e-Tax guide on record-keeping). Where the two conflict, the statutory
> floor WINS: the financial content is retained, the marketing-relevant
> PII is redacted (see the erasure row).

## 1. The inventory (what the database holds about individuals)

| Table | The personal data | The purpose | Sensitivity |
| --- | --- | --- | --- |
| `core.app_user` | full_name, email (the login identity), password hash, email_verified_at, failed_login_attempts, locked_until | account operation (authentication) | the operator's own user |
| `core.email_invitation` | the invited email + the sha256 token hash | org membership by invitation (the P89 claim flow) | the invitee's identifier |
| `core.password_reset_token` / `core.email_verification_token` | the user id + the sha256 token hash (hashed — never raw) | account security (the P101 capabilities) | hashed capability |
| `invoicing.contact` | name, company_name, legal_name, uen, gst_reg_number, email, phone, fax, website, the four address lines + city/state/postal, peppol_id, notes | the accounting relationship (statutory transactional purpose) + the marketing channel (consent-gated) | the customer/supplier's record |
| `core.consent_record` | the consent lifecycle rows (purpose/channel/timestamps) tied to a contact | PDPA consent obligation evidence | the consent history itself |
| `core.pdpa_breach_log` | the s26 breach records: the discovery clock, the s26A class, the affected count, the assessment outcome + the two duty stamps | PDPA breach-notification compliance evidence (the record is KEPT either way — s26's own record-keeping duty) | the DPO-operator's own record |
| `banking.bank_account` | paynow_type + paynow_id (NRIC-class identifiers) | payment rail (masked on read — the H-04b seam) | PDPA protected identifier |
| `banking.payment` / `banking.payment_allocation` | amounts, dates, methods tied to a contact | accounting record (statutory) | transaction metadata |
| `invoicing.document` (+ lines, attachments) | the issued documents' content + the contact reference | accounting record (statutory) | transaction content |
| `gst.peppol_transmission_log` | transmission evidence tied to documents | InvoiceNow delivery proof (statutory) | delivery metadata |
| `audit.event_log` | user ids, ip_address, user_agent, request_path; the LOGIN/LOGOUT/consent/security events | the immutable audit trail (statutory) | activity metadata |
| `core.user_organisation` | the membership rows (who belongs to which org, which role) | access control | membership metadata |

**Not in scope:** `core.organisation` (a corporate entity's own record —
UEN, addresses — business data, not an individual's personal data except
for sole-proprietor edge cases the operator handles), the `coa`/`gst`/
`journal` financial content (transaction data whose PII linkage is the
contact reference, covered above), and the `public.django_*` framework
tables (session machinery, transient).

## 2. The retention/erasure matrix

| # | Data class | Retention rule | Enforcement | Erasure-request treatment |
| --- | --- | --- | --- | --- |
| 1 | `core.password_reset_token` + `core.email_verification_token` rows | **purpose-expiry: 30 days past expiry** — the capability is dead; the row has no further purpose | `core.purge_expired_pdpa_tokens()` — the SECURITY DEFINER purge (the beat task `pdpa-token-purge`, daily) | n/a (no personal data beyond a hash; purged by rule) |
| 2 | `core.email_invitation` | claim-or-expiry: 7-day TTL, then the row is inert; purged with the same purpose-expiry class | the P89 claim lifecycle (withdraw/supersede) | the invitation email itself: withdrawable by the inviter; expired rows are dead-but-retained (the token is a hash — inert) |
| 3 | `invoicing.contact` communication PII (email, phone, fax, website, address lines, city/state/postal, notes, company_name, legal_name) | **purpose-expiry on request; marketing consent withdrawn with it** | the erasure endpoint (can_manage_org-gated) — `POST contacts/{id}/erase/` | **REDACTED** (nulled; name → `Anonymised <id8>`; is_active → false) |
| 4 | `invoicing.contact` business identifiers (uen, gst_reg_number, peppol_id) + every anchored financial row (documents, payments, journal entries, Peppol evidence) | **the IRAS floor: 5 years after the year of transaction** | the schema's own comments + this matrix; no product-level purge exists for this class | **RETAINED** (the erasure keeps them — the statutory floor overrides erasure for the accounting content) | **P114/M-04 (evidenced since 2026-12-07):** the floor is now ENFORCED, not described — `POST contacts/{id}/erase/` with `mode=delete` fail-closes (409 + `retention_until` + the blocking documents) while any anchored document is inside the floor; only a fully past-floor contact is hard-deleted (the DELETE audit row survives as the evidence trail); `mode=anonymise` (the default) keeps the P102 behavior and now also reports `retention_until`.
| 5 | `core.consent_record` rows | the consent history is itself compliance evidence — retained with the contact; withdrawn rows are records, never deletes | the one-live-consent doctrine + the withdrawal stamp | withdrawn en bloc at erasure (the history row stays, the live state closes) |
| 6 | `audit.event_log` | **append-only, 5-year retention** (the schema's own doctrine: no UPDATE/DELETE grants) | the §17 RLS + the scoped-INSERT policy | never erased (the immutable trail); the DATA_ERASE row itself carries the redacted field LIST, never the values |
| 7 | `core.app_user` (the operator's own account) | account lifetime + the P101 account-security records (password_changed_at, lockout state) | the H-05 session revocation at password reset | account deletion is an operator-side runbook act (the org Owner removes the membership; the user row is the login identity) |
| 7b | `core.pdpa_breach_log` (the s26 records) | **retained at least 5 years** — the assessment record is itself compliance evidence and must survive a not-notifiable conclusion (the PDPA record-keeping duty) | the OPEN/ASSESSED/CLOSED lifecycle (no DELETE policy beyond the org scope); the PDPA_BREACH_LOGGED/UPDATED audit rows | n/a (the record IS the evidence — erasing it would defeat s26's own purpose) |

## 2b. The statutory financial retention schedule (P103/M-07a — the
platform-wide rows)

The classes below hold no individual's personal data (their PII
linkage is the contact reference, row 3/4 above) — but the audit's
M-07 asked for the **platform-wide** per-table schedule, so an
operator reading ONE matrix sees every retention rule the platform
enforces or documents. The statutory anchor is the same IRAS floor.

| # | Data class | Retention rule | Enforcement | Erasure-request treatment |
| --- | --- | --- | --- | --- |
| 8 | `journal.entry` / `journal.line` (the general ledger) | **the IRAS floor: 5 years after the year of transaction** — the books are immutable once posted (no UPDATE/DELETE path exists) | the double-entry integrity triggers + the immutable-trail doctrine | retained (statutory accounting content) |
| 9 | `gst.return` + `gst.threshold_snapshot` (the GST filings) | **the IRAS floor: 5 years after the year of transaction** (s. 48 GST Act) | the FILED state machine (no un-file path) | retained |
| 10 | `banking.bank_account` / `banking.payment` / `banking.payment_allocation` / `banking.bank_transaction` | **the IRAS floor: 5 years after the year of transaction** (the payment trail) | the immutable-allocation doctrine + the reconciliation surface | retained |
| 11 | `invoicing.document` / `document_line` / `document_attachment` + `gst.peppol_transmission_log` (the issued documents + the InvoiceNow delivery evidence) | **the IRAS floor: 5 years after the year of transaction** — the DELIVERED/REJECTED transmission rows ARE the delivery proof (the P81 cleanup task prunes only stale in-flight rows, never evidence) | the document status machine + the transmission-log's own retention-safe cleanup | retained |
| 12 | `coa.account` / `core.fiscal_year` / `core.fiscal_period` (the books' skeleton) | **organisation lifetime** (the structure the 5-year floor hangs on) | the org-scoped lifecycle | closed-with-records; never erased while the floor runs |
| 13 | `public.django_*` framework tables (sessions, admin log, beat) | **transient machinery** — session rows expire by the framework's own sweeper; the rest is operational state, not personal data | the framework's own expiry | n/a (not an individual's data) |

**The operator's reconciliation duty (row 11):** an un-acked
DELIVERED submission older than the **3-day ack SLA** surfaces in
`GET /orgs/{org_id}/peppol/exception-queue/` as `ACK_OVERDUE` (the
`peppol-ack-sla-sweep` beat task counts it daily) — the IRAS
acknowledgment ingest `POST /orgs/{org_id}/peppol/acks/` reconciles
it (the P103/M-08 surface; the MLR/IRAS reference stamps the log's
`mlr_status` / `mlr_received_at` / `iras_submission_id`).

**The export's tamper evidence (P103/M-07b):** the subject-access
export carries an `integrity` block — the SHA-256 **digest** of the
canonical JSON of the `subjects` list — and the same digest is
anchored in the append-only `DATA_EXPORT` audit row (the 5-year
immutable trail). The receiver re-derives the digest from the payload;
`SubjectAccessService.verify_subject_access_export()` is the
later-dispute check.

## 3. The operator's duties (documented, not built as product)

- **The DNC Registry check**: before any telemarketing call/SMS to a
  Singapore number, the sender must consult the SSO DNC Registry (and the
  company's own DNC list — `invoicing.contact.do_not_contact` is that
  org-side list; the `marketing-clearance` endpoint is the seam that
  reports it together with the consent state). The registry consultation
  itself is the operator's statutory duty — no live API integration
  exists in this product, and the egress allowlist (A15) would fail-closed
  on one anyway.
- **The DPO + the policies**: appointing a Data Protection Officer,
  publishing the data-protection policies, and the breach-notification
  runbook (PDPC notification within the statutory windows) are
  organisational obligations — this product provides the evidence
  surface (the audit trail + this inventory), not the organisation.
- **Transfer limitation**: no personal data leaves the deployment except
  the Peppol transmissions the operator's own egress allowlist permits
  (the document content the operator sends — A15's AP_URL_ALLOWLIST).
- **Data breach log**: keep the `audit.event_log` rows for any suspected
  breach investigation (the immutable trail is the evidence). **P104/B
  lands the s26 record surface itself**: `core.pdpa_breach_log` + the
  `POST /orgs/{org_id}/pdpa/breach-log/` DPO-operator console — a
  suspected breach is logged OPEN at discovery (the s26A classes + the
  significant-scale `affected_count`, the >= 500 PDPC test), assessed
  (NOT_NOTIFIABLE / NOTIFIABLE_PDPC / NOTIFIABLE_PDPC_INDIVIDUALS — the
  s26B decision, PATCH-able with the two duty stamps), and the record
  is KEPT either way. The platform records the operator's assessment
  — it does not detect breaches (the honest scope).

## 4. The standing gates that pin this matrix

- `tests/security/test_pdpa_doc_truth_p102.py` — every table/column this
  matrix names exists in `database_schema.sql`; the purge task's grace
  constant matches the matrix's row 1; the erasure field list matches
  the service's contract.
- `tests/security/test_pdpa_breach_log_p104.py` — the s26 record
  surface's contract (the table shape + CHECKs, the log/assess
  services, the views' gating, the vocabulary + whitelist) + the
  `pdpa_breach_log` row this matrix carries.
- `tests/security/test_pdpa_p102.py` — the consent, clearance, export,
  erasure, masking, and purge contracts (the RED-first batch).
- `tests/security/test_no_schema_doc_drift_p91.py` — the schema-count
  surfaces (35 objects / 117 policies at v1.2.13).

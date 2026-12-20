# REMEDIATION PLAN — P275 (2026-12-20, session 556): the two-way reconciliation model's BUILD side (the registered model's landing wave) + the manual-evidence lifecycle + the F7 display honesty

> **The register's landing wave.** P275 takes the REGISTERED items that
> became actionable code work: the two-way coverage model's BUILD-side
> decisions (the register's own language — "the checksum column, the
> version stamps, the batch upsert, the deletion policy"), the manual-row
> evidence UPGRADE seam, and the F7 request-lifetime display residual
> (R8 §5.1's own named residual). The owner's mandate: "focus more on
> the functionality and code quality and correctness/robustness aspects
> via rigorous code audit of recent code changes … to establish baseline
> for the registered items in the next remediation wave" — this wave
> IS that next wave, with the P274 tree as the audited baseline.

## §0 The inputs and the validation pass (this wave's own ledger)

| Input | Class | The validated disposition |
| --- | --- | --- |
| The standing register of P274 (`docs/REMEDIATION_PLAN_2026-12-20_P274.md` §0 + §2, re-read in full) | Register | Every row re-validated THIS cycle. The **z-mirror image rebuild** — the owner's independent handling, no feedback received → stays REGISTERED. The **Django 6.1 upgrade** — the owner's instruction: skip → stays REGISTERED. The **two-way model's BUILD-side decisions** — the read side (P268–P271) and the write seam (P272/P273) are landed halves; THIS wave takes the BUILD side (Waves A–C) with the open product decisions resolved per the mandate (each documented in §3). The **manual-row evidence UPGRADE seam** — Wave D. The **F7 display residual** — Wave E. The **per-org applicability/cohort model + the InvoiceNow transaction-date basis** — still a statutory/product ruling (a tax-owner decision with cross-period membership consequences) → stays REGISTERED. The **five-state evidence model + lateness dimension**, **reconciliation adjustment-posting workflow**, **retention/cascade**, **IRAS-exception policy beyond F7**, **rolling-quarter turnover basis**, **coverage-rebuild batching at SCALE** (Wave B takes the query-shape slice; the pagination refactor stays REGISTERED), **the app-role pytest lane**, **GitHub metadata** → stay REGISTERED. |
| The 8 independent audit reports (`2026-12-20_1..8`) | Re-audit | Re-validated against the P274-remediated tree: every finding the reports named as OPEN or PARTIAL at their tree is either remediated by P274 (verified at source + pinned by the 46 new rows: the OS/OP 500 `AUD-H01`, the SGT deadline `AUD-H03`, the refund-sign/`FIN-01`, the measured journal `AUD-H06`/E29b, the MFA fail-open `AUD-M03`, the dashboard base-currency/schema `AUD-M05`/`MED-05`, the AP fields H04, the attribution freeze DB-01/M01 family) or REGISTERED (the cohort/basis family `AUD-H02`, the mirror's dev posture `AUD-C02` — IGNORED per the standing instruction). No NEW findings beyond the register. |
| The P274 tree's own gates | Baseline | pytest 4683 / vitest 1366 / e2e 86/86 (the 39th consecutive mobile-nav no-Tailwind-v4-bug proof) / tsc 0 / eslint 0/0 / ruff 0 / mypy holds 3428 — re-measured as this wave's baseline before any change (§4). |

## §1 The remediation waves (executed in this order)

### Wave A — the coverage row's persisted identity (schema rung v1.2.91 + the build's stamps)

- **A1 (RED first):** `apps/backend/tests/peppol/test_coverage_build_side_p275.py` — rows: (a) a fresh build stamps every source-linked row with a NON-NULL `content_checksum` (a stable 16-hex digest of the row's own materialised content fields — the P270 comparison basis: the identity triple + document_date, counterparty_name, counterparty_uen, supply_type, net_amount, gst_amount, deadline); (b) the checksum is STABLE across rebuilds with unchanged sources (the same row, the same digest — never a content-hash churn); (c) a content edit (a net_amount change) changes the digest at the NEXT build; (d) every source-linked row carries a `build_version` stamp (the schema version at materialisation — v1.2.91); (e) a MANUAL declaration's row carries the stamps too (it is materialised by `declare_document`, the other writer — the same checksum contract).
- **A2 (GREEN, the rung):** `database_schema.sql` v1.2.91 — `gst.invoicenow_coverage_document` gains `content_checksum CHAR(16)` (nullable — the pre-rung population + the checksum-free manual legacy rows stay NULL until their next build/declaration) + `build_version VARCHAR(12)` (nullable, same rule); the header, the VERSION CHANGELOG row (`-- v1.2.91 (2026-12-20)`), the END banner, and the fresh-boot seed. The census HOLDS 48/157 (columns only).
- **A3 (GREEN, the writers):** the shared digest helper `_coverage_content_checksum(...)` (the canonical field order + the decimal normalisation — `Decimal` quantised to 4 places, `None` → the empty string) called by BOTH writers: `build_coverage_ledger`'s `update_or_create` defaults and `declare_document`'s create. The `build_version` stamp reads the schema's own header version (one constant — `SCHEMA_BUILD_VERSION = "1.2.91"` in the module, re-aimed with each rung).
- **A4 (GREEN, the read's first-pass basis):** `count_stale_source_documents` gains the persisted-checksum fast path — when the stored `content_checksum` matches the recomputed digest, the row is NOT stale (no field-by-field comparison needed); when it differs OR is NULL, the full P270 field comparison remains the authority. The observable semantics are UNCHANGED (the P270 rows stay green byte-for-byte) — the checksum is a cached basis, never a new rule.

### Wave B — the batch-upsert build (the query-shape slice of the batching register)

- **B1 (RED first):** rows in `test_coverage_build_side_p275.py` — (a) a 12-document period rebuild issues at most a CONSTANT number of queries (the `CaptureQueriesContext` ceiling: ≤ 8 write statements for any document count — the pre-fix shape issued 2 per document: one SELECT + one UPDATE/INSERT via `update_or_create`); (b) the materialised rows are byte-identical to the loop's (the full field set, the preserved-evidence doctrine, the manual-row skip — the P264/P256 rows all stay green).
- **B2 (GREEN):** `build_coverage_ledger` collects the rows to create + the rows to update in memory (the per-document decisions unchanged: the manual-row skip, the preserved evidence, the automatic exclusion basis), then applies `bulk_create` (one statement) + `bulk_update` (one statement, the changed fields only). The unchanged rows issue NOTHING (the checksum from Wave A is the skip test — a row whose recomputed digest matches the stored one and whose non-content fields are unchanged needs no write at all).
- **B3 (the doctrine):** the pagination/batching-at-SCALE register row stays REGISTERED (the audits' own reasoning: measurement-first on real volumes; the 12-row ceiling test pins the QUERY SHAPE, not the volume).

### Wave C — the stale-row deletion policy (the register's own decision, resolved)

- **C1 (the decision, per §3):** a SOURCE-LINKED row whose source left the period basis (the document was voided, its tax point moved out, or it was deleted — `source_document_id` NULL via ON DELETE SET NULL) is the BUILD'S OWN materialisation gone stale: the build DELETES it at the next rebuild (the ledger mirrors the return it reconciles against). MANUAL rows are never touched (the append-only trigger's own doctrine). The P268 read keeps its between-builds disclosure role (the drift window between a source change and the next rebuild is exactly when `extra_source_rows` speaks).
- **C2 (RED first):** rows — (a) a voided document's row is gone after the next build (a fresh ledger, no lingering extra); (b) the between-builds window still discloses `extra_source_rows=1` (the P268 read, unchanged); (c) a deleted source (the FK SET NULL arm) — its row is gone after the next build; (d) a MANUAL row with the same identity is untouched by the deletion arm.
- **C3 (GREEN):** the build's tail — after the materialisation loop, `InvoiceNowCoverageDocument.objects.filter(org, gst_return, is_manual=False).exclude(source_document_id__in=expected_ids).delete()` (one statement; the NULL-source arm included via the exclusion).

### Wave D — the manual-row evidence UPGRADE seam (the lifecycle completion)

- **D1 (RED first):** `apps/backend/tests/peppol/test_manual_evidence_upgrade_p275.py` — rows: (a) a DECLARED manual row (no evidence) gains its evidence via the new service `submit_manual_evidence` — the row then reads SUBMITTED at the position read (the lifecycle completes); (b) the upgrade REFUSES a row that already carries evidence (the one-shot doctrine); (c) the upgrade REFUSES an immutable-family return (FILED/AMENDED/EXPIRED — the same refusal as the declaration itself); (d) the upgrade REFUSES a non-manual row (the build owns those); (e) a direct UPDATE of any OTHER field on a manual row still refuses at the trigger (the append-only doctrine intact); (f) the evidence fill works through the HTTP seam (the new endpoint) with the typed refusals rendered as the house 400 envelope.
- **D2 (GREEN, the trigger carve-out):** the rung v1.2.91 rewrites `gst.coverage_guard_manual_evidence`'s UPDATE arm: a manual row's UPDATE is permitted EXACTLY when every column except `evidence_ref`/`submitted_at`/`content_checksum`/`build_version` is `IS NOT DISTINCT FROM` the OLD row AND `OLD.evidence_ref IS NULL` (the one-shot fill) — everything else refuses with the same message. The DELETE arm is unchanged.
- **D3 (GREEN, the service + the endpoint):** `submit_manual_evidence(org, gst_return, ref-identity, evidence_ref, submitted_at)` — the typed refusals (the duplicate evidence, the filed period, the non-manual row, the bounded lengths, the ISO datetime parse) mirroring `declare_document`'s own family; the endpoint `POST /api/v1/{org_id}/peppol/invoice-now-coverage/evidence/` (the P272 declaration endpoint's own shape); the permission + the audit emission follow the declaration endpoint's own pattern.

### Wave E — the F7 request-lifetime display honesty (R8 §5.1's named residual)

- **E1 (RED first):** rows in `apps/backend/tests/gst/test_f7_display_honesty_p275.py` — (a) a requested F7 whose correction window closes during the 14-day request lifetime answers the DEADLINES read with the honest past-the-horizon disclosure (a `f7_window_closed` flag or the capped display — the API guide's own contract), never a `filing_due_date` that reads as still-fileable; (b) the file seam still refuses (the P267 enforcement, unchanged).
- **E2 (GREEN):** the deadlines serializer derives the honest display from `_f7_correction_window_close(period_end)` (the same helper the file/amend/request seams enforce) — the response carries the disclosure beside the raw date.

## §2 The P274 REGISTERED items — the re-validation ledger

| P274 REGISTERED item | This wave's disposition |
| --- | --- |
| z-mirror image rebuild | Still REGISTERED (the owner's; no feedback received). |
| Django 6.1 upgrade | Still REGISTERED (the owner's instruction: skip). |
| Two-way model BUILD-side decisions | **TAKEN (Waves A–C)** — checksum (A), version stamp (A), batch upsert (B), deletion policy (C). |
| Manual-row evidence UPGRADE seam | **TAKEN (Wave D)**. |
| Per-org applicability/cohort model + InvoiceNow transaction-date basis | Still REGISTERED (a tax-owner ruling; six reports' re-flag acknowledged). |
| Five-state evidence model + the lateness dimension | Still REGISTERED (new vocabulary needs a rung + a product decision). |
| Reconciliation adjustment-posting workflow | Still REGISTERED. |
| Retention/cascade design | Still REGISTERED. |
| IRAS-exception policy beyond the F7 horizon | Still REGISTERED. |
| Statutory turnover monitor's rolling-quarter basis | Still REGISTERED. |
| Coverage-rebuild batching at scale / the app-role pytest lane | Still REGISTERED (Wave B takes the query-shape slice only). |
| GitHub branch-protection + description rows | Still REGISTERED (hosting metadata). |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **The checksum is a 16-hex truncated SHA-256** over the canonical field tuple (not a full 64-hex digest): the row's own display surfaces stay readable and the collision odds at ledger scale (≤ 10⁴ rows/org/period) are irrelevant for a staleness CACHE whose authority remains the field comparison (A4). The digest is normalisation-stable: Decimals quantised to 4 places, dates/datetime ISO strings, `None` → `""`, text stripped.
2. **`build_version` stamps the SCHEMA version** (v1.2.91), not a separate build format version: one constant, one re-aim discipline (every rung moves it), and the staleness story ("materialised at v1.2.90, the schema is v1.2.91") is exactly the version-drift disclosure the register asked for. The checksum carries the content truth; the version carries the format truth.
3. **The deletion policy is DELETE, not a retirement flag** (C1): a stale source-linked row is the build's own materialisation — not evidence — and the P268 read's between-builds role is the disclosure of exactly the state the next build removes. A retirement flag would add a third row state to every reader for no statutory gain (the manual rows are the evidence; the source rows are the mirror). The F5-compute's own rebuild is the natural clean point.
4. **The upgrade seam is ONE-SHOT and evidence-only** (D2): `evidence_ref`/`submitted_at` may fill from NULL exactly once; every other column stays frozen; a re-upgrade refuses typed. The carve-out lives in the trigger (the DB-level guard) AND the service (the typed refusals) — defense in depth, the allocation-trigger's own pattern.
5. **The evidence endpoint is POST-only** (never PATCH): the append-only doctrine's own shape — a new submission event, never an edit of a prior one.

## §4 The gates after (the wave's own acceptance)

pytest **4683 → ~4715** (the build-side module's ~14 rows + the upgrade module's ~10 rows + the F7 display module's ~4 rows + the rung module's rows; the ZERO-SKIP suite holds) · vitest holds 1366 (no web change this wave — the evidence endpoint's web affordance is REGISTERED for the next wave; the API guide documents the seam) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds 3428 (the new modules type clean) · schema **v1.2.90 → v1.2.91** · census HOLDS 48/157 · the corpus re-pin rides the measured counts.

# REMEDIATION PLAN — P280 (2026-12-21, session 566): the classification honesty + the correction seam's step-up

> **The register's strongest remaining product row.** Report 2's
> **LSG26-M03** ("Supply classification still invents certainty for
> mixed or missing evidence" — *Reasoned* from source): the
> document-level `_supply_type` collapses mixed documents into one
> confident label ("positive aggregate GST immediately yields one
> document-level `STANDARD_RATED`; otherwise the strongest component
> wins SR > ZR > ES > OS") and turns missing metadata into "a
> confident zero-rated assertion rather than an explicit unknown" —
> "mixed documents lose their component composition... This may
> distort coverage totals and hide documents requiring review."
>
> The recommended fix: **mark the document `MIXED_REVIEW_REQUIRED`;
> use `UNKNOWN_REVIEW_REQUIRED` for absent evidence and exclude
> unknowns from compliant/overdue denominators until resolved.**
>
> The second row — P279's own REGISTERED rider: the coverage
> supersede route (the manual declaration's correction) joins the
> filing seam's step-up family (the deliberate statutory acts carry
> `require_step_up`; a correction that rewrites the coverage position
> is exactly that class).

## §0 The inputs and the validation pass

| Input | Class | The validated disposition |
| --- | --- | --- |
| The P279 register (`docs/P279_session564_completion_report.md`, re-read in full) | Register | z-mirror (the owner's, no feedback) and Django 6.1 (skipped per instruction) stay REGISTERED. The statutory turnover monitor, the cohort/transaction-date ruling, the IRAS-exception policy beyond F7, the ledger families' retention, the GitHub metadata rows, the bounded-batch row (0.31s at 1k) stay REGISTERED. **The stored mixed-supply classification (R2's LSG26-M03) — TAKEN (the headline). The filing-MFA seam extension to coverage corrections — TAKEN (the rider).** |
| The 8 independent audit reports | Re-audit | Re-validated against the P279 tree: no new findings beyond the register. R2's LSG26-M03 → this wave. |
| The P279 tree's own gates | Baseline | pytest 4743 / vitest 1377 / e2e 86 (the 44th mobile-nav proof) / tsc 0 / eslint 0/0 / ruff 0 / mypy 3428 / schema v1.2.93 / census 48/157 / badge 6206 — the baseline run re-measured before any change. |

## §1 The remediation waves (executed in this order)

### Wave A — the review markers (schema rung v1.2.94, RED-first)

- **A1 (the RED lane):** `apps/backend/tests/peppol/test_supply_classification_review_p280.py` — (a1) a document with SR lines AND ZR lines (positive aggregate GST) reads `MIXED_REVIEW_REQUIRED` (the composition loss ends); (a2) a mixed zero-tax document (ZR + ES lines) reads `MIXED_REVIEW_REQUIRED` (the strongest-component certainty ends); (a3) absent evidence — zero tax, no lines at all, or lines with no tax codes — reads `UNKNOWN_REVIEW_REQUIRED` (the invented ZERO_RATED ends); (a4) the PURE families hold (a pure SR document, a pure ZR export (the P263 exhibit shape), a pure ES, a pure OS document keep their labels — the identity-driven dispatch never changes); (a5) the OVR quartet (IMPORTED_SERVICE / IMPORTED_LVG / REMOTE_SERVICE / LVG) keeps ZERO_RATED (the identity family, not inference); (a6) the DB CHECK admits the two markers (the rung).
- **A2 (the rung v1.2.94):** `gst.invoicenow_coverage_document.supply_type`'s CHECK widens to the six-value vocabulary (`STANDARD_RATED, ZERO_RATED, EXEMPT, OUT_OF_SCOPE, MIXED_REVIEW_REQUIRED, UNKNOWN_REVIEW_REQUIRED`). `_supply_type` restructures: the line scan ALWAYS runs (the positive-GST shortcut no longer pre-empts the composition count); the SR component counts as (`net_gst > 0` OR a taxed line); **2+ distinct families → MIXED_REVIEW_REQUIRED**; **zero families from usable evidence → UNKNOWN_REVIEW_REQUIRED**; the OVR identity quartet keeps its label (identity, not evidence). Applied to both DBs + the schema file + the stamp.
- **The doctrine note:** the P263 tests pin the strongest-component behavior ("a mixed zero-tax document carries its strongest reporting obligation, never an invented label") — the audit's finding is that this certainty IS the defect. The fallout pass re-aims those pins to the review-marker doctrine (the honest re-aim, documented in the CHANGELOG).

### Wave B — the position reads (the denominators)

- **B1 (the lane + the fix):** the coverage position's computed statuses: a row whose `supply_type` is `MIXED_REVIEW_REQUIRED` or `UNKNOWN_REVIEW_REQUIRED` reads the `REVIEW_REQUIRED` status (visible in the rows list, carried in a dedicated `review_required` counter) and is **excluded from the compliant/overdue denominators** until resolved — the report's "exclude unknowns from compliant/overdue denominators until resolved". Resolution = the source document's line evidence corrected, then the rebuild re-classifies (the P270 content comparison re-materialises the row — no new seam).
- **The manual-declaration vocabulary holds:** `declare_document` keeps its four-value vocabulary (the operator asserts a real class; the review markers are the BUILD's verdict, never declared).

### Wave C — the correction seam's step-up rider

- **C1 (the lane + the fix):** `supersede_declaration` (the P279 correction transaction) joins the deliberate-act family: `mfa_service.require_step_up(actor, scope="coverage_correction", sid=...)` before the transaction — the typed `MfaStepUpRequired` 403 on a stale/absent window (the refusal carries the TTL + the scope + the factor, the seam's own disclosure), the correction lands on a fresh window. The scope's own word (the filing/amend/registration/payment scopes each own theirs).

## §2 The P279 REGISTERED items — the re-validation ledger

| P279 REGISTERED item | This wave's disposition |
| --- | --- |
| The stored mixed-supply classification (R2's LSG26-M03) | **TAKEN — the headline** (the review-marker rung; the component-level amounts preservation stays REGISTERED as the deeper rung if the owner wants it). |
| The filing-MFA seam extension to coverage corrections | **TAKEN — the rider.** |
| The statutory turnover monitor; the cohort/transaction-date ruling; the IRAS-exception policy beyond F7; the ledger families' retention; the GitHub metadata rows; the bounded-batch row | Still REGISTERED (the product/ruling rows). |
| z-mirror; Django 6.1 | The owner's / skipped. |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **The review markers (not the component-level preservation)**: the report offers two fix shapes ("preserve component-level amounts/classifications for mixed documents, OR mark the document MIXED_REVIEW_REQUIRED"). The marker is the honest first rung: it ends the invented certainty, surfaces the ambiguity to the operator, and holds the position honest — without a new storage model (the component amounts stay on the invoice lines, the source of truth; the deeper rung stays REGISTERED).
2. **The mixed rule counts the positive-GST document too**: the report's own first defect is "positive aggregate GST immediately yields one document-level STANDARD_RATED" — so the SR component (`net_gst > 0` OR a taxed line) counts as ONE family; a ZR/ES/OS line beside it makes TWO → MIXED_REVIEW_REQUIRED.
3. **UNKNOWN for both absent-evidence shapes** (no lines at all / lines with no usable codes): the report's "absent evidence" covers both; the OVR quartet is identity-driven (never UNKNOWN).
4. **The scope word `coverage_correction`** (not reusing `gst_amend`): the step-up window is per-operation-class; the correction of a coverage declaration is its own class — the client can render its own prompt copy.

## §4 The gates after (the wave's own acceptance)

pytest **4743 → ~4755** (the classification lane's ~8 rows + the position lane's ~2 + the step-up lane's ~2, minus the re-aimed P263 pins) · vitest **holds 1377** (no web change) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **v1.2.93 → v1.2.94** (the CHECK widens — census-neutral) · e2e holds **86** · the corpus re-pin rides the measured counts.

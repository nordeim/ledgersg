# REMEDIATION PLAN — P276 (2026-12-20, session 558): the evidence lifecycle's web affordance + the timeliness dimensions (the five-state evidence model's read-side completion) + the app-role pytest lane

> **The register's next three actionable rows.** P275 landed the
> manual-evidence UPGRADE seam's backend half (`submit_manual_evidence`
> + the endpoint + the v1.2.91 trigger carve-out) and REGISTERED "the
> evidence endpoint's WEB affordance" for this wave. The re-audit of
> the eight reports found no new findings beyond the register — and
> three register rows became actionable: the web affordance (the
> P275 register's #3), the SUBMITTED-lateness dimension (report 7's
> LSG27-M04 — "Late evidence is indistinguishable from timely
> submission"), and the app-role pytest lane (report 8's role-disparity
> finding — "the pre-auth RLS defects historically escaped pytest").

## §0 The inputs and the validation pass (this wave's own ledger)

| Input | Class | The validated disposition |
| --- | --- | --- |
| The standing register of P275 (`docs/P275_session556_completion_report.md` §"The register after P275", re-read in full) | Register | Every row re-validated THIS cycle: the **z-mirror rebuild** — the owner's (no feedback received; a fresh initdb lands v1.2.91 directly) → stays REGISTERED. The **Django 6.1 upgrade** — the owner's instruction: skip → stays REGISTERED. The **evidence endpoint's WEB affordance** — **TAKEN (Wave A)**. The **cohort/transaction-date ruling** — a tax-owner decision → stays REGISTERED. The **five-state evidence model + the lateness dimension** — the read-side slice is **TAKEN (Wave B)**: the status is COMPUTED at read (never stored — the P273 doctrine), so the two new vocabulary members (`LATE_SUBMITTED`/`TIMING_UNKNOWN`) need NO schema rung; the STORED mixed-supply classification (the supply_type CHECK) stays REGISTERED (a tax-owner ruling on the F5 netting). The **adjustment-posting workflow, retention/cascade, the IRAS-exception policy beyond F7, the rolling-quarter turnover basis, the coverage-rebuild batching at SCALE, the GitHub metadata rows** → stay REGISTERED. The **app-role pytest lane** — **TAKEN (Wave C)**. |
| The 8 independent audit reports (`2026-12-20_1..8`) | Re-audit | Re-validated against the P275 tree: every report-named OPEN/PARTIAL finding is remediated at source (P274's convergence wave) or landed by P275 (the BUILD-side family). The re-audit of the P275 changes themselves (the batched build, the deletion policy, the upgrade seam) found the doctrines pinned by the 19 P275 rows; the LSG27-M04 timeliness ask and the R8 role-disparity finding are this wave's Waves B/C. No new findings beyond the register. |
| The P275 tree's own gates | Baseline | pytest 4702 / vitest 1366 / e2e 86 (the 40th consecutive mobile-nav proof) / tsc 0 / eslint 0/0 / ruff 0 / mypy holds 3428 / schema v1.2.91 / census 48/157 — re-measured as this wave's baseline before any change. |

## §1 The remediation waves (executed in this order)

### Wave A — the evidence lifecycle's web affordance (frontend, `coverage-dialog.tsx` + `api-client.ts`)

- **A1 (RED first):** `apps/web/src/lib/api-client.test.ts` — the `endpoints.peppol(orgId).invoiceNowCoverageEvidence()` member resolves to `/api/v1/{orgId}/peppol/invoice-now-coverage/evidence/` (the P275 endpoint's own path).
- **A2 (RED first):** `apps/web/src/app/(dashboard)/reports/__tests__/coverage-dialog-evidence.test.tsx` — rows: (a) a DECLARED manual row renders the "Add evidence" affordance; (b) the affordance is ABSENT on SUBMITTED rows (the one-shot doctrine's own UI arm — an evidenced row never re-points) and on EXCLUDED rows; (c) the submit posts the typed payload (`direction`, `document_type`, `document_ref`, `evidence_ref`, optional `submitted_at`) and refetches the position on success; (d) the typed refusal (the one-shot `coverage_evidence_already_submitted`) renders the error surface, never a silent close; (e) an empty `evidence_ref` never posts (the button disabled + the hint).
- **A3 (GREEN):** the dialog's row action: a DECLARED row's action cell gains the affordance (an inline disclosure — the evidence input + the optional submitted-at input + the submit); the api-client gains the endpoint member; the mutation posts via `apiClient.post` and invalidates the coverage query on success (the P272 declaration's own refetch idiom).

### Wave B — the timeliness dimensions (backend `_row_status` + the web vocabulary, LSG27-M04)

- **B1 (RED first):** `apps/backend/tests/peppol/test_coverage_timeliness_p276.py` — rows: (a) a row with evidence + `submitted_at` AFTER the deadline reads **`LATE_SUBMITTED`** (report 7's own exhibit: "a focused late-receipt case returned SUBMITTED, not a late state"); (b) a row with evidence + `submitted_at` ON/before the deadline reads `SUBMITTED` (unchanged); (c) a row with evidence + NO `submitted_at` reads **`TIMING_UNKNOWN`** (the honest vocabulary member — the timeliness cannot be judged; the manual upgrade without a timestamp); (d) the manual upgrade seam (`submit_manual_evidence` with a late `submitted_at`) produces the `LATE_SUBMITTED` read end-to-end; (e) the PENDING → OVERDUE_NEVER_SUBMITTED arms are unchanged; (f) the position payload's row member carries the new states.
- **B2 (GREEN):** `_row_status` derives the timeliness split when `evidence_ref` is set: `submitted_at` NULL → `TIMING_UNKNOWN`; `submitted_at.date() > deadline` → `LATE_SUBMITTED`; else `SUBMITTED`. The effective-deadline projection (P274's Wave A) rides unchanged (the comparison basis is the projected deadline).
- **B3 (GREEN, the web vocabulary):** the web's coverage schema/dialog chip map gains the two members (`LATE_SUBMITTED` — the amber chip, `TIMING_UNKNOWN` — the slate chip) + the filter tab for `LATE_SUBMITTED`; the vitest rows pin the chip rendering and the schema acceptance.
- **B4 (the doctrine note):** the `DECLARED` state's own semantics ride unchanged (submitted_at set, evidence absent — the declaration without evidence); only the evidence-bearing states gain the timeliness split. No schema rung (the status is read-computed).

### Wave C — the app-role pytest lane (R8's role-disparity finding, the pre-auth RLS surface)

- **C1 (RED first):** `apps/backend/tests/security/test_app_role_lane_p276.py` — the two-connection convention (the P160/P174 idiom: the OWNER connection seeds, the APP connection — `ledgersg_app`, the RLS-subject role — probes): rows: (a) the lane's OWN fixture proves the APP connection is truly RLS-subject (a superuser-only probe reads the seeded row; the APP connection reads nothing outside the tenant window); (b) the cross-tenant sweep: a second org's rows in the RLS-critical families (invoice documents, GST returns, coverage rows, settlement allocations, bank transactions, journal entries, contacts, users) are INVISIBLE to the APP connection outside the tenant GUC window; (c) the §15 grant boundaries: the APP role's INSERT on `core.app_user` (no grant) refuses, DELETE on the no-DELETE tables refuses, DDL refuses (the least-privilege posture the compose deployment serves under); (d) the RLS-subject rows INSIDE the tenant window read (the lane proves the fence, never a false wall).
- **C2 (GREEN):** the lane module (the curated sweep — the systematic pre-auth RLS surface the 13 scattered tests each cover a slice of; the lane's own rows are the fence matrix).
- **C3 (the lane's registration):** the `run_z_sandbox_tests.sh` comment + the sandbox SKILL note the lane (the superuser lane + the app-role lane together — the role disparity closes at the test-tree level; the full-suite superuser run stays the default).

## §2 The P275 REGISTERED items — the re-validation ledger

| P275 REGISTERED item | This wave's disposition |
| --- | --- |
| z-mirror image rebuild | Still REGISTERED (the owner's; no feedback received). |
| Django 6.1 upgrade | Still REGISTERED (the owner's instruction: skip). |
| The evidence endpoint's WEB affordance | **TAKEN (Wave A)**. |
| The five-state evidence model + the lateness dimension | The read-side slice **TAKEN (Wave B)**; the STORED mixed-supply classification stays REGISTERED (a tax-owner ruling). |
| The per-org applicability/cohort model + the InvoiceNow transaction-date basis | Still REGISTERED. |
| The reconciliation adjustment-posting workflow; the retention/cascade design; the IRAS-exception policy beyond F7; the rolling-quarter turnover basis; the coverage-rebuild batching at SCALE; the GitHub metadata rows | Still REGISTERED. |
| The app-role pytest lane | **TAKEN (Wave C)**. |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **The upgrade's submitted_at is OPTIONAL in the UI but the timeliness needs it**: the dialog's affordance marks the submitted-at input optional (the operator may not know the exact timestamp); an omitted timestamp reads `TIMING_UNKNOWN` (honest — never a fabricated "now"). The backend keeps its own optional semantics (the P275 seam already accepts `submitted_at=None`).
2. **LATE_SUBMITTED never blocks the filing flow**: it is a disclosure vocabulary member, not a gate — the F5 filing gate reads the evidence's PRESENCE (the P273 doctrine), never its timeliness. IRAS assesses the penalties; the ledger discloses the facts.
3. **The lane is a pytest module, not a separate runner**: the role disparity closes inside the ONE suite (the ZERO-SKIP doctrine holds — the lane's rows run in the default suite, connecting as `ledgersg_app` inside themselves). A separate CI lane would fork the gate's own arithmetic.
4. **The chip family's colours**: `LATE_SUBMITTED` rides the amber family (the warning tier, beside the OVERDUE amber); `TIMING_UNKNOWN` rides the slate family (the information tier — an honest unknown, never a red alarm).

## §4 The gates after (the wave's own acceptance)

pytest **4702 → ~4722** (the timeliness module's ~8 rows + the app-role lane's ~12 rows; the ZERO-SKIP suite holds) · vitest **1366 → ~1380** (the api-client member row + the dialog evidence module's ~10 rows + the chip rows) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds 3428 (the new modules type clean) · schema HOLDS **v1.2.91** (no rung this wave — the read-computed vocabulary) · census HOLDS 48/157 · the corpus re-pin rides the measured counts.

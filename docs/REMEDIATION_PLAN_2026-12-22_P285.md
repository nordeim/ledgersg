# REMEDIATION PLAN — P285 (2026-12-22, session 576): the evidence's own honesty — the six-report convergence wave

> **The inputs.** Six new independent audit reports landed
> (`docs/Independent_Code_Review_Audit_Report_2026-12-21_{1..6}.md`),
> written against HEAD `edbccc11`/`b0483df3`/`4d5c0f78` (all
> documentation-only deltas over the P284 tree). Every finding was
> re-validated against the codebase at the current head before this
> plan was written; the validation ledger is §0. Per the owner's
> standing instructions: the dev-mirror posture family (published
> sandbox signing key, DEBUG, public admin, non-Secure cookies,
> shared demo credentials, `TRUSTED_PROXIES`, branch protection) is
> **ignored by design** — the `jesspete.shop` hostnames are an
> intentional synthetic demo; the z-mirror rebuild stays the owner's;
> the Django 6.1 upgrade stays skipped; the tax-owner ruling family
> (InvoiceNow period basis, cohort/applicability model, exclusion
> taxonomy, ME mapping, turnover monitor, IRAS-exception policy)
> stays REGISTERED.

## §0 The validation pass (every row re-checked at head before planning)

| Audit finding (reports) | The codebase truth at head | Disposition |
| --- | --- | --- |
| **R1-LSG31-C01 / R6-C02** — the P283/P284 archive is not a complete export (`_serialize_return` omits Boxes 9–17, 19, 21, `filing_declaration`, `retained_asset_declaration`, the amendment lineage, the review/file/pay stamps; the coverage child map omits evidence/supersession/component fields; the allocation map omits reversal/cash-linkage) | **VERIFIED** — `retention_service.py:111-134` serializes only Boxes 1–8, 18, 20 + `retention_until`/`legal_hold`/`notes`; the coverage map (lines 166-190) carries 13 keys, no `submitted_at`/`evidence_ref`/`declaration_status`/`supersedes`/`components`; the P284 tests assert FK-family inclusion, never field completeness | **Wave D** (the archive's field census — the critical) |
| **R4-F-C02 / R5-H02 / R6-H04** — the web test tree breaks `tsc --noEmit` and `next build` (`coverage-dialog-review.test.tsx:146-150` passes `organisationId`, omits required `onClose`) | **VERIFIED EXECUTED** — `npx tsc --noEmit` fails TS2322 at `coverage-dialog-review.test.tsx(148,9)`; the component's true props are `orgId: string` + `onClose: () => void` | **Wave A1** (the release gate) |
| **R4-F-H05 / R6-M01** — `CoverageDialog` renders the green all-clear over unresolved `review_required` rows (the gap condition checks missing/extra/stale then never_submitted+declared, never review_required) | **VERIFIED** — `coverage-dialog.tsx:344-388`: the `else` branch renders "Every covered document carries its submission evidence…" whenever the first two conditions are false, including `review_required > 0` | **Wave A2** |
| **R4-F-M05 / R6-M01** — the table renders `row.deadline`, never `effective_deadline` (the early-filing projection is invisible); the `CoveragePosition` row type omits the field | **VERIFIED** — `coverage-dialog.tsx:438` renders `{row.deadline}`; `use-organisation.ts` row type has `deadline` only | **Wave A3** |
| **R4-F-H03 / R5-M03 / R6-H07** — `PeppolSettingsView.get` never returns `access_point_url`/`access_point_legal_entity_id`, but the settings card prefills from GET and PATCHes both unconditionally — any unrelated save wipes the stored AP credentials | **VERIFIED** — `peppol/views.py:147-168` returns 8 keys (no AP URL/LEI); `invoicenow-settings-card.tsx:82-83,107-121` prefills `""` and sends both fields on every save | **Wave B1** |
| **R4-F-H04 / R6-H08** — `coverage_position` counts only `status == "SUBMITTED"`; `LATE_SUBMITTED`/`TIMING_UNKNOWN` rows fall into NO bucket (all-zero totals over evidenced rows) | **VERIFIED** — `coverage_service.py:1551-1575`: the `elif` chain has no LATE/TIMING arm | **Wave B2** |
| **R4-F-H06 / R6-M02** — BCRS deposit lines (`is_bcrs_deposit=True`, OS) are not skipped in `_component_amounts`, so an ordinary SR invoice with a BCRS deposit classifies `MIXED_REVIEW_REQUIRED` | **VERIFIED** — the scan at `coverage_service.py:205-266` has no `is_bcrs_deposit` predicate (the F5 engine's own exclusion at `calculation_service.py` skips them) | **Wave B3** |
| **R4-F-M03 / R6-M03** — `supersede_declaration` reads the original OUTSIDE `transaction.atomic()` with no `select_for_update` (concurrent double-POST → the guard trigger's RAISE surfaces as a 500), and its audit row is not `critical=True` | **VERIFIED** — the read at `coverage_service.py:1287` precedes the `with transaction.atomic():` at 1319; the `AuditEventLog.emit` carries no `critical` | **Wave B4** |
| **R4-F-M04 / R6-M04** — `submit_manual_evidence` selects its row with an unordered `.first()` across the SUPERSEDED chain; `count_unmaterialised_source_documents` counts declarations of every status | **VERIFIED** — `coverage_service.py:1450-1457` (no `declaration_status="ACTIVE"`, no order), `:685-696` (the existing-identities query has no status filter) | **Wave B5** |
| **R5-M-05** — a replayed (already-blacklisted) refresh token is refused, but its family survives: the newest rotated token still works — replay detection never revokes the lineage | **VERIFIED** — `auth_service.py:575-585` raises `ValidationError` on the blacklist hit and never touches the `sid` lineage's outstanding tokens | **Wave C1** |
| **R5-M-04** — a deactivated organisation stays fully reachable (list-only filter; org-scoped mutations + the default-org claim keep working) | **VERIFIED** — `organisations.py:109-110` filters only the list; no middleware/service refusal on `is_active=False` | **Wave C2** |
| **R4-F-M01 / R6-M05** — every organisation creation mints another `is_default=True` membership (no sibling demotion; the P274 Wave H claim never landed at these seams) | **VERIFIED** — `organisation_service.py:361-393` `_assign_owner_role` creates with `is_default=True` unconditionally | **Wave C3** |
| **R5-H-04** — `gst.invoicenow_coverage_document` has FORCE RLS + a DELETE grant (the §3 blanket grant) but NO DELETE policy — the rebuild's stale-row deletes silently delete 0 rows (ghost rows forever); tests run as superuser and are blind to it | **VERIFIED** — the schema at 12743-12745 drops/creates only SELECT/INSERT/UPDATE policies; `coverage_service.py:611-620` deletes via the ORM | **Wave E** (the v1.2.97 rung) |
| **R5-M-01 / R5-M-02** — the purge path is unusable under the serving role (`ledgersg_app` has no DELETE on `gst.return` — correct) but nothing provisions the authorised path; the `app.retention_purge` GUC is settable by ANY session and the child guards are unconditional; the floor check uses `now()::date` (DB timezone, not SGT) | **VERIFIED** — grants/policies read at the schema; the guard bodies accept the GUC with no role gate | **Wave E** |
| **R4-F-H07 / R5-M-09 / R6-H03** — no `apply_p274_rung.py` (v1.2.90) / `apply_p275_rung.py` (v1.2.91) exists (a held-volume v1.2.89→v1.2.96 upgrade crashes on the missing `content_checksum`/`build_version` columns; the `audit.append_event` ORDER BY alignment never rides a rung — **R6-H01**); `apply_p279_rung.py` re-installs its historical `_TRIGGER_DDL` unconditionally, stripping the v1.2.96 purge carve-out on re-run | **VERIFIED** — `ls scripts/apply_p*.py` shows no p274/p275; `apply_p279_rung.py:90-143` embeds the pre-v1.2.96 body and executes it unconditionally | **Wave F** |
| **R6-H02 / R4-F-M06** — `_ordered_history_gate` treats EVERY history-read failure as permission-to-continue (fail-open), and the P278–P282 callers match the phrase "ordered-history gate" anywhere in combined stdout — a real per-DB stamp failure is masked into "done" + exit 0 | **VERIFIED** — `_stamp_schema_rung.py:72-75` returns True on `returncode != 0` | **Wave F** |
| **R6-M09 / R2-OPS-02 / R2-DOC-01** — provenance: the standalone upgrade blocks stamp FRESH-BOOT rows; the runner rewrites the current fresh-boot row to `manual`; `DEPLOYMENT.md` mislabels P275/P278 around v1.2.91/.92 | **VERIFIED** at the doc + runner | **Wave F4/G** |
| R2-GST-03 / R4 totals family (the UI aggregate buckets) | rides B2 + A2 (the same root: the totals vocabulary) | — |
| R2-FIN-01 / R6-M07 — the settlement cash helper admits same-direction legs of internal transfers (gross, not net) | Reasoned in both reports; narrower than the P274 fix; needs an integration fixture | **REGISTERED** (this wave's §3 decision 5) |
| R2/R6 OPS family (coverage reads scale with the full period; pagination) | Reasoned; no measured ceiling failure (P283's 10k probe: 3.67s vs the 60s ceiling) | **REGISTERED** (measurement-backed, the P278 graduation rule) |
| R4-F-M02 (vitest unhandled rejection) | **NOT REPRODUCED** by R5/R6 (both exit 0) — re-verify locally; the Radix `DialogTitle` warnings ARE reproduced in all three rounds | **Wave A5** (verify + fix the warnings at the mock seam) |
| R4-F-L01 / R4-F-L02 / R5-L-01 / R5-L-03 | minor UI/serializer/schema-hygiene nits | **Wave A4 + REGISTERED** (L-01 journal RESTRICT rides the next rung family; the gst_payable label rides the next web wave) |

## §1 The remediation waves (executed in this order)

### Wave A — the release gate (frontend; RED-first vitest + tsc)

- **A1 (the build gate):** `coverage-dialog-review.test.tsx` — the render helper passes `orgId="org-1"` + `onClose={vi.fn()}` (the component's real props); `npx tsc --noEmit` exits 0 after. The acceptance is the clean build itself.
- **A2 (the review banner):** `coverage-dialog.tsx` — an explicit `review_required > 0` branch BEFORE the green all-clear (the violet review warning: resolve the flagged documents' classifications and recompute); the green branch renders only when every bucket is honestly zero.
- **A3 (the effective deadline):** the row renders `effective_deadline ?? deadline` (the early-filing projection becomes visible); `CoveragePosition`'s row type gains the field.
- **A4 (the minor pair):** the badge grid holds six members without overflow (`sm:grid-cols-3` at the small tier); the AP settings Save button disables on an invalid URL shape.
- **A5 (the test hygiene):** re-verify the F-M02 vitest rejection locally (fix `checkSession`'s finally-awaited promise if it reproduces); supply `DialogTitle` in the dialog test mocks so the 15 Radix warnings go quiet.

### Wave B — the Peppol coverage engine (backend; RED-first pytest)

- **B1 (the settings round-trip):** `PeppolSettingsView.get` returns `access_point_url` + `access_point_legal_entity_id` (non-secret, `None` when absent) — the reload-then-unrelated-save round-trip can no longer wipe the stored AP credentials. The RED lane: a GET-after-PATCH test asserting both fields survive.
- **B2 (the totals vocabulary):** `coverage_position` counts `LATE_SUBMITTED`/`TIMING_UNKNOWN` inside `totals["submitted"]` (an evidenced submission is a submission) and adds the additive `late_submitted`/`timing_unknown` disclosure counters; the invariant row asserts `sum(primary buckets) == len(rows)` over mixed collections.
- **B3 (the BCRS deposit skip):** `_component_amounts` skips `is_bcrs_deposit` lines (the F5 engine's own exclusion mirrored at the coverage seam) — an SR invoice with a BCRS deposit classifies `STANDARD_RATED`, never `MIXED_REVIEW_REQUIRED`; a deposit-only document keeps its honest composition.
- **B4 (the correction race):** `supersede_declaration` reads the original INSIDE `transaction.atomic()` under `select_for_update()` (the concurrent double-POST becomes the typed one-shot refusal, never the trigger's 500) and the correction's audit row lands `critical=True`.
- **B5 (the ACTIVE filter):** `submit_manual_evidence` selects `declaration_status="ACTIVE"` rows only (ordered, the chain's live head); `count_unmaterialised_source_documents` counts ACTIVE declarations only — a SUPERSEDED declaration no longer satisfies or shadows a source document.

### Wave C — the session integrity (backend; RED-first pytest)

- **C1 (the replay family revocation):** a blacklisted-token presentation at the refresh seam is REPLAY (the rotated predecessor came back) — the seam now revokes every outstanding token of the `sid` lineage + the CRITICAL audit row, then refuses. The RED lane: rotate, replay the predecessor (401), then present the newest token (401 — the family died).
- **C2 (the deactivated organisation):** org-scoped mutations on an `is_active=False` organisation refuse with the typed `organisation_inactive` (the middleware seam — list-only filtering was never enough); the default-org claim never embeds an inactive org.
- **C3 (the default demotion):** `_assign_owner_role` demotes the user's prior `is_default` memberships inside the same transaction (one default, always); the RED lane: two organisations, exactly one default membership.

### Wave D — the archive's field census (backend; RED-first pytest — the C02 critical)

- **D1 (the return's own evidence):** `_serialize_return` gains EVERY statutory field the model carries: Boxes 9–17, 19, 21 (the imports, the import permits, thebox13 revenue, the bad-debt relief boxes), `filing_declaration` (the filed 21-box snapshot + its SHA-256 + the override/amendment evidence), `retained_asset_declaration`, the amendment lineage, the review/file/pay stamps, the IRAS confirmation fields.
- **D2 (the coverage children's evidence):** the coverage map gains `submitted_at`, `evidence_ref`, `submission_status`, `declaration_status`, `supersedes_declaration_id`, `superseded_by`, `exclusion_reason`, `counterparty_uen`, `components` — the operator can reconstruct WHICH documents carried WHICH evidence.
- **D3 (the allocation children's evidence):** the allocation map gains the reversal state, the evidence links, the attribution stamps.
- **D4 (the field-census gate, structural):** a test that walks the `GSTReturn` model's concrete field list against the serialized document's key set (and the same for the coverage/allocation child maps) — a future field addition FAILS the census until the archive carries it (the P284 FK-census doctrine, extended to the field grain).

### Wave E — the schema rung v1.2.97 (RLS DELETE + the purge GUC's own gate)

- **E1 (the rung):** `scripts/apply_p285_rung.py` — the forward rung from v1.2.96 → v1.2.97, stamp-gated, fail-closed postconditions.
- **E2 (the DELETE policy):** `CREATE POLICY rls_delete_invoicenow_coverage ON gst.invoicenow_coverage_document USING (org_id = core.current_org_id() AND NOT is_manual)` — the rebuild's stale-row deletes become real under the app role, and a manual declaration stays append-only (the P279 doctrine holds). The RED lane: an app-role connection's DELETE of a stale source-linked row deletes 1; the same role's DELETE of a manual row deletes 0.
- **E3 (the purge GUC's own gate):** the retention guards require `pg_has_role(session_user, 'ledgersg_retention', 'member')` alongside the GUC (the one-line tamper switch dies); the floor/hold checks ride every child guard; the date basis is the Singapore civil date (`app.sgt_date()`-shaped), never `now()::date`. The `ledgersg_retention` role is provisioned with narrow DELETE grants on the retention families (the R5-M-01 authorised path).
- **E4 (the census re-pin):** 48/157 → **48/158** across the manifest + the corpus surfaces (the P284 precedent).

### Wave F — the migration machinery (the held-volume upgrade path)

- **F1 (the missing rungs):** `scripts/apply_p274_rung.py` (v1.2.90 — the attribution freeze + the `audit.append_event` ORDER BY forward repair, closing R6-H01's divergence) and `scripts/apply_p275_rung.py` (v1.2.91 — `content_checksum`/`build_version` + the one-shot evidence transition) — a held-volume v1.2.89→v1.2.97 upgrade path exists for every rung again.
- **F2 (the p279 clobber):** `apply_p279_rung.py` preflights and SKIPS its historical `_TRIGGER_DDL` when the installed body already carries the v1.2.96 vocabulary (never reinstall an older body; the SUPERSEDED-wording probe).
- **F3 (the fail-open gate):** `_stamp_schema_rung`'s ordered-history gate returns a typed outcome per database — a history-read failure is a REFUSAL, never permission-to-continue (the SQLSTATE `42P01` fresh-boot case stays the only pass-through); the P278–P282 callers stop phrase-matching combined stdout (each database's stamp outcome is checked individually).
- **F4 (the provenance honesty):** the standalone upgrade blocks stamp `STANDALONE-UPGRADE` provenance (never FRESH-BOOT); the runner stops rewriting the fresh-boot row to `manual`.

## §2 The gates after (the wave's own acceptance)

pytest **4807 → ~4825+** (the new lanes: A/B/C/D/E rows; the exact count is the measured landing) · vitest **holds 1381+** (the A-wave rows) · `tsc --noEmit` **0** (the A1 acceptance — the standing `tsc 0` claim becomes TRUE again) · eslint 0 · ruff 0 · mypy holds **3428** (shrink-only) · schema **v1.2.96 → v1.2.97** (the E rung) · census **48/157 → 48/158** · e2e holds **86** (the 50th mobile-nav proof) · the corpus re-pin rides the measured counts.

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **`submitted` counts LATE and TIMING_UNKNOWN** (B2): an evidenced submission is a submission — the disclosure counters keep the honesty (the banner never reads "on time" over a late row; the row badges already carry the distinction).
2. **The review banner is violet, never red** (A2): review is a classification debt, not a compliance breach — the P280 tier vocabulary's own colour doctrine.
3. **The replay revocation is the whole `sid` lineage** (C1): the family dies on replay — the token_epoch/session seam already carries the machinery (`_revoke_user_refresh_tokens`); the seam reuses it.
4. **The archive's contract is the model's own field census** (D4): versioned `archive_version` bumps to 2 (the envelope self-describes the contract; existing archives stay readable — completeness-unknown, never silently relabelled complete).
5. **FIN-01 (the internal-transfer netting) stays REGISTERED**: the fix needs a signed-net + counter-leg evidence model (a design decision with settlement-owner implications), not a one-line cap — the P274 non-cash fix was the load-bearing half; this wave does not regress it.
6. **The GUC role gate (E3) provisions `ledgersg_retention` but the dev role keeps its grants** — the dev/demo posture is untouched per the owner's instruction; production hardening documentation rides §G.
7. **BCRS semantics (B3) is the mechanical mirror only**: the F5 engine's own skip is the precedent; the deposit's component disclosure (if the tax owner wants it visible) stays REGISTERED.

## §4 The REGISTERED items after P285 (the re-validation ledger)

| Item | Disposition |
| --- | --- |
| The tax-owner ruling family (InvoiceNow period basis; cohort/applicability; exclusion taxonomy; ME mapping; turnover monitor; IRAS-exception policy beyond F7) | Still REGISTERED (the owner's rulings — H01/H02/H05/H06 family). |
| The bounded-batch reconciliation row | Measurement-backed REGISTERED at 10k (the ceiling holds). |
| FIN-01 settlement internal-transfer netting | REGISTERED (§3 decision 5). |
| The normalized child-table composition; the GitHub branch-protection rows; the z-mirror rebuild; Django 6.1 | The owner's / skipped per instruction. |
| OPS-01 coverage pagination | REGISTERED (measurement-backed, the P278 rule). |
| journal.entry org-FK RESTRICT (R5-L-01); the gst_payable label (R5-L-03) | REGISTERED (the next rung/web wave). |

# Remediation Plan — P111: the prescribed-periods + F7/F8 + IGDS-gating batch

> **Date:** 2026-12-07 · **Sprint:** P111 · **Session:** 246
> **Source register:** the two independent audits
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_1.md` (R1) and
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md` (R2) —
> re-validated finding-by-finding against the **P110-remediated**
> codebase BEFORE this plan was written (HEAD `e64953af`; the P110
> seams spot-verified live this session: the to_regclass guard loads
> clean under `ON_ERROR_STOP`, the orchestrator v2.6.0 banner, the
> marker-gated healthcheck — all green through the full matrix below).
>
> **Baseline reproduced before any change:** backend **1860 passed ×2**
> (81.56s / 60.85s) · vitest **920/920 (113 files)** (178.66s) · tsc 0 ·
> eslint 0 errors (1 pre-existing warning) · **e2e:full 81/81** (4.8m) ·
> mobile-nav **17/17 — the 51st consecutive verdict: NO TailwindCSS v4
> bug** · rls_smoke **13/13** as `ledgersg_app` · the corpus gate 4/4 ·
> the Docker static gates 53/53 · ruff 0 tree-wide · the mypy ratchet
> 680/823 · the env sweep zero drift · the stack live (PG 17 :5432
> carrying both databases, Redis :6379 PONG, backend :8000 login 200,
> web :3000 307).

## 0. The validation ledger (every finding re-checked against the P110 code)

### The audits' register, re-validated this session

| Code | Claim | Verdict (against the P110 code) |
|---|---|---|
| R1 H-01/H-02/M-01/M-03/M-04/M-05/M-07 + R2 H-01..H-06, M-03..M-07 | the P106–P109 batches | **FIXED** — re-verified in code + the green baseline |
| R1 M-02/M-03-residue + R2 M-05 | apportionment / TX-RE / date-line | **FIXED (P108/P109)** — the serializer block, the seed, `timezone.localdate()` re-verified |
| R2 M-01 | broad excepts (53 sites; 44 unannotated) + prod assert + print | OPEN — registered forward (the P107 print cut + the no-print gate hold; the typed-handler narrowing stays P112+) |
| **R1 M-08** | **prescribed accounting periods / F7 / F8 / Box 18-21 (IGDS) semantics** | **CONFIRMED OPEN — THIS SPRINT (items A/B/C/D).** Verified in code this session: `create_return_periods` snaps QUARTERLY to calendar quarters (Jan–Mar/… from `start_date`) with NO offset parameter; `return_type` accepts F7/F8 in the model + schema but grep finds NO generation path (`amend_return` only flips FILED→AMENDED and stores the reason in `notes` — an F7 must carry the **revised figures for every box**, which the platform cannot even represent); `generate_f5` derives box18/box20 for EVERY return with no IGDS gating — and IRAS's completing guide says the F5 "has fifteen boxes that you must fill" with 18–21 the **IGDS section** |
| **R2 M-02 (residue)** | number-allocation concurrency "not uniformly proven" — the parallel-APPROVAL path has no stress test (P96 proved the raw allocator; P100 proved the single-threaded contract) | **CONFIRMED OPEN — rides this sprint (item E): the missing proof, RED-expected-green** |
| R1 M-06/L-06/L-05 + R2 L-02/M-06/M-07 + R2 L-01-surface | PINT-SG official artefacts / hermetic / doc archival / query budget | OPEN — registered forward (unchanged) |

### The statutory basis — verified against PRIMARY sources this session

- **F7 (correcting errors)** — IRAS "Correcting Errors Made in GST
  Return (Filing GST F7)" (iras.gov.sg, fetched live): the
  administrative concession (correct in the NEXT F5) requires BOTH
  criteria — "The net GST amount in error is not more than **$3,000**
  for all affected accounting periods" AND "the total amount in error
  for all boxes except Box 6, 7 and 12 is not more than **5%** of your
  total supplies (Box 4)"; failing either → **F7 required**; Box 12
  (pre-registration) errors NEVER qualify; a refund claim needs an F7;
  **"You must correct errors within 5 years from the end of the
  relevant GST accounting period"**; multiple periods may consolidate
  into one annual F7 (last period of the year). (The IRAS filing FAQ
  doc — downloaded + converted live — carries the older S$1,500/5%
  concession shape in A16; the live page's $3,000 governs. The plan
  encodes BOTH thresholds as DISCLOSURE only, never as a filing
  blocker: the operator decides.)
- **F8 (final return on deregistration)** — IRAS "Cancelling GST
  Registration" (fetched live): apply within **30 days** of
  cessation; the F8 covers "GST up till the last day of the
  registration, which is one day before the effective date of
  cancellation", filed "within one month from the end of the
  prescribed accounting period stated on the return"; **output tax is
  due on business assets held on the last day where input tax was
  claimed, if total open market value exceeds $10,000** (9% of
  $1,120,000 = S$100,800 → Box 1 + Box 6 in the guide's own example);
  going-concern transfer to a GST-registered person is exempt.
- **Prescribed accounting periods** — IRAS "GST Filing Due Dates"
  (fetched live): "Your GST return and payment are due **1 month
  after the end of your accounting period**"; **special periods can
  start mid-month** (the page's own example: "If your period runs from
  5 Apr 2026 to 5 Jul 2026, your return is due on 5 Aug 2026");
  changing periods requires a written request to IRAS ("Changing GST
  Accounting Periods").
- **Boxes 18–21 = the IGDS section** — the e-Tax Guide "GST: Import
  GST Deferment Scheme" (PDF downloaded + text-extracted live):
  Appendix D — an IGDS business declares "the value of goods imported
  under IGDS and the deferred import GST payable in the **IGDS
  Section** of your GST returns" (Box 19 "Deferred import GST
  payable", Box 21 "Total value of goods imported under this scheme"
  in the guide's own declarations); the general-filer shape per the
  completing guide: "The form GST F5 Return has fifteen boxes that
  you must fill" — 18–21 belong to the IGDS filer population, and a
  **non-IGDS filer leaves them blank**.

## 1. The work items (TDD, RED-first)

### P111-A — prescribed accounting periods (the offset model, schema v1.2.19)

- **A1 —** `core.organisation` gains `gst_prescribed_offset_months`
  (SMALLINT, NULL, CHECK 0–11): NULL = calendar-aligned periods (the
  existing default behaviour, unchanged); 0–11 = the registrant's
  IRAS-assigned quarter offset (offset 3 → a quarter starting April:
  Apr–Jun, Jul–Sep, …; the IRAS special-period doctrine above). The
  model + the OrganisationSettingsSerializer PATCH surface
  (validated 0–11, only when `gst_registered`) + the idempotent
  ALTER block + the §13 ladder row. NO table/policy count change —
  **35 objects / 117 policies UNCHANGED**; header **v1.2.19** +
  changelog row.
- **A2 —** `create_return_periods` gains the offset: QUARTERLY
  periods anchor on `(month - 1 - offset) mod 3` (a period STARTS
  when `month ≡ offset+1 (mod 3)`), MONTHLY periods are offset-free
  (IRAS assigns monthly filers calendar months; the offset rides the
  quarterly shape only — the honest scope). The due date stays
  "1 month after the period end" (the fetched rule) — which for
  offset periods can land mid-month (the 5 Apr→5 Jul→5 Aug example's
  shape; the period arithmetic mirrors it: due = period_end + 1
  month, same day-of-month).
- **A3 — the honest disclosure:** the list/detail serializer gains
  `prescribed_offset_months` on the return's org read (the filer sees
  which alignment produced the periods).

### P111-B — the F7 generation path (error disclosure, evidence-first)

- **B1 —** `GSTReturnService.request_f7(org_id, return_id, reason)`:
  the FILED (or AMENDED) return's period gains a **DRAFT F7 return
  row** (same period_start/period_end, `return_type='F7'`,
  `filing_due_date` = the statutory 14-day IRAS issue window from the
  request — the guide's "submit your GST F7 within 14 days"), the
  requesting reason recorded in `notes`, the source period's figures
  **NOT copied** (an F7 carries REVISED figures the operator computes
  with the IRAS calculator — the platform refuses to invent them:
  fail-closed, the P109 TX-RE precedent). The UNIQUE(org, type,
  period_start, period_end) constraint is the idempotence guard.
- **B2 —** the F7's read surface: the detail serializer's
  `error_disclosure` block (the concession calculator — net GST error
  vs the **$3,000** threshold, other-box error vs the **5%** of Box 4
  test, the 5-year window expiry date from period_end, and the
  verdict string: `concession_eligible_correct_next_f5` /
  `f7_required`) — **DISCLOSURE ONLY**, mirroring the reg-28
  de-minimis doctrine: the computed verdict never blocks filing.
- **B3 —** the F7's compute path reuses `generate_f5` unchanged (same
  21 boxes — the F7 form is the F5's shape with revised figures);
  `file_return` accepts F7 rows (FILEABLE_STATUSES unchanged); the
  route `POST /gst/returns/{id}/request-f7/` (CanFileGST) + the
  amend-route teaching updated (amend marks the F5 AMENDED; the F7 is
  the disclosure vehicle IRAS wants).

### P111-C — the F8 final-return path (deregistration)

- **C1 —** `GSTReturnService.create_f8_final(org_id, end_date)`:
  the final return covering the last registration segment — period
  from the day after the last F5 period_end (or the registration
  start) to `gst_dereg_date` (the model's existing column, P95/A12),
  `return_type='F8'`, due = period_end + 1 month (the fetched rule).
  The **assets-on-hand disclosure**: the read surface carries the
  $10,000 open-market-value rule text + the going-concern exception
  (the guide's own S$100,800 worked example in the warning copy) —
  disclosure only; the asset supply itself is a document the operator
  issues (Box 1 + Box 6), never an invented figure.
- **C2 —** the deregistration guard honesty: `create_f8_final`
  requires `gst_dereg_date` set (a typed 400 naming the setting); the
  30-day application window is disclosed in the response message
  (the fetched rule — an application deadline is the operator's act,
  not the platform's).

### P111-D — the IGDS gating (Box 18–21 semantics)

- **D1 —** `core.organisation` gains `igds_approved` (BOOLEAN NOT
  NULL DEFAULT FALSE, CHECK (igds_approved = FALSE OR gst_registered
  = TRUE) — an IGDS business is GST-registered by construction).
  Model + serializer PATCH surface + the idempotent ALTER block
  (same schema batch as A1).
- **D2 — the non-IGDS suppression:** `generate_f5` writes box18/box20
  **only for IGDS orgs**; a non-IGDS return leaves 18/19/20/21 at
  their zero defaults and the detail serializer's `boxes` block
  carries `igds_section: "not_applicable"` (the fifteen-box general
  filer shape). The CHECK identities stay satisfied (0 = 0 + 0). The
  existing P99 pin moves in-step: the derived-pair test gains the
  IGDS branch. **The override path unchanged** — a non-IGDS filer
  who insists on filling 19/21 keeps the REVIEWED-gated box override
  (the honest escape hatch, reason required).

### P111-E — the parallel-approval proof (R2-M-02's missing test)

- **E1 —** `tests/invariants/test_parallel_approval_p111.py`
  (TransactionTestCase, the P96 pattern): N=4 threads approve N
  distinct DRAFT fiscal documents of the SAME org concurrently →
  all succeed, all legal numbers UNIQUE, the issued series
  contiguous, the journal entries balanced. Expected GREEN (the
  P100 allocation runs under `select_for_update` + the SQL allocator
  is FOR UPDATE-atomic; P96 proved the raw allocator) — the missing
  PROOF, pinning the composition.

### P111-F — the standing gate + the in-step pin updates

- **F1 —** `tests/invariants/test_prescribed_periods_p111.py` +
  `tests/gst/test_f7_f8_p111.py` (~26 tests, RED-first): the offset
  arithmetic (offset 0 ≡ calendar; offset 3 → Apr-anchored; the
  mid-month due-date shape; MONTHLY ignores the offset), the F7
  request path (typed reason required; the 14-day due date; the
  concession calculator's three verdicts; the 5-year window math;
  idempotence via the UNIQUE), the F8 path (requires gst_dereg_date;
  the segment arithmetic; the assets disclosure), the IGDS gating
  (non-IGDS suppresses 18/20; IGDS org computes them; the CHECK
  interplay), the schema pins (v1.2.19 header + changelog + the two
  columns + the constraint), the read surfaces.
- **F2 —** the in-step pins: p103/p107/P108/P109 header pins →
  v1.2.19; the P99 derived-box tests gain the IGDS branch; the corpus
  manifest + the six status surfaces (backend 1860 → 1860+N; badge
  2847+14 → …).

## 2. The verification gate (POST-change, the full table)

pytest full ×2 (1860+N) · vitest 920 (no web-code change expected
beyond zero — re-run to prove) · tsc 0 · eslint 0/0 · ruff 0 · mypy
ratchet ≤680/823 · **e2e:full 81/81** · the mobile-nav probe (the
52nd consecutive TailwindCSS-v4 verdict) · rls_smoke 13/13 · the
corpus gate 4/4 (the manifest bumped FIRST) · the schema gates
(v1.2.19 header + the changelog row + the §13 ladder row + 35/117
UNCHANGED + the live ON_ERROR_STOP fresh-boot load still green) ·
the Docker static gates 53/53 · the env sweep zero drift · the
screenshots 1064-1071 pixel-verified (the canonical session-246 set).

## 3. Registered forward (deliberately not executed)

The live Docker build-and-boot proof (daemon-equipped host) · the
PINT-SG official artefact vendoring + the live AP round-trip
(R1-M-06) · the broad-except narrowing batch (44 unannotated sites)
· L-06 hermetic posture · the PAD/doc-corpus archival refactor · the
repo-wide query budget (R2-L-02) · the directly-exempt attribution
leg + the annual true-up + the reg-33 numerator rules (the P109
residuals) · MFA (R2-M-03) · the F7's annual-consolidation mode ·
the F8's straddling-supplies computation · IRAS API filing
integration · F-13.

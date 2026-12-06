# Remediation Plan — P109: the partial-exemption apportionment batch

> **Date:** 2026-12-07 · **Sprint:** P109 · **Session:** 242
> **Source register:** the two independent audits
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_1.md` (R1) and
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md` (R2) —
> re-validated finding-by-finding against the **P108-remediated**
> codebase BEFORE this plan was written (the P108 fixes spot-verified
> in code this session: the `tax_point_date` column + the COALESCE
> basis on both F5 implementations, the TX-E seed's NULL purchase box,
> the REVIEWED filing gate, `net_gst_de_minimis` + `warnings` on the
> detail serializer, the live tree at `5007766a` — sessions 237–241
> all verified green on this exact tree).
>
> **Baseline reproduced before any change:** backend **1807 passed ×2**
> (47.01s + 49.13s) · vitest **916/916 (113 files)** (158.75s) · the
> dev stack live (PG 17.12 rootless :5432 with both databases at
> **v1.2.16**, 35 objects / 117 policies probed; Redis :6379 PONG;
> backend :8000 login 200; web :3000 307) · `git clone` fresh at
> `5007766a` (HEAD == origin/main).

## 0. The validation ledger (every finding re-checked against the P108 code)

### R1 (report 1) — the GST/regulatory audit

| Code | Claim | Verdict (this session, against the P108 code) |
|---|---|---|
| H-01/H-02/M-01/M-05/M-07 | the P106/P107 batches | **FIXED** — re-verified in code + the green baseline |
| M-03 | TX-E Box 5 | **FIXED (P108)** — the seed's NULL purchase box re-verified in code this session |
| M-04 | time-of-supply | **FIXED (P108)** — `tax_point_date` + the COALESCE basis on both implementations re-verified |
| **M-02** | **No input-tax apportionment / partial-exemption logic** | **CONFIRMED OPEN — THIS SPRINT'S FLAGSHIP (items A/B/D).** The P108 minimum (the RC/exempt mixing warning) landed; the audit's own **target** — "an attribution table (taxable / exempt / residual %) feeding Box 7 with stored workings" — is still absent (grep: no `apportion` in production code). The statutory basis re-verified THIS session against the primary source (IRAS e-Tax Guide *GST: Partial Exemption and Input Tax Recovery*, 6th ed., fetched + text-extracted live): residual input tax = "input tax that cannot be directly identified as incurred in the making of either taxable or exempt supplies" (para 2.4), apportioned by the standard method **(Value of taxable supplies / Value of total supplies)** with the ratio **"rounded off to the nearest whole number"** (para 7.2; worked examples 95%, 86.48%→86%); the **De Minimis rule (reg 28)**: total value of exempt supplies ≤ **an average of $40,000 a month** AND ≤ **5% of the total value of all taxable and exempt supplies** → all input tax claimable (para 3.2, reg 26/27 disallowed still excluded) |
| M-03's residue | the TX-RE split ("rename/split into TX-RE residual, Box 5, apportioned") | **CONFIRMED OPEN — rides M-02 (item A): the TX-RE residual code seeds THIS sprint** |
| M-06/M-08/L-06/L-05 | PINT-SG vendoring / F7-F8-IGDS / hermetic / doc archival | OPEN — registered forward (external artefacts / operator decisions / test-infra posture) |

### R2 (report 2) — the compliance/security audit

| Code | Claim | Verdict |
|---|---|---|
| H-01 seams a/b/c | FX fallback / period basis / manual-box review | **FIXED (P82 + P108)** — re-verified: the COALESCE basis + the REVIEWED gate |
| **M-05** | SGT/UTC date-line class | **NEAR-CLOSED — the residue lands THIS sprint (item C).** Sweep re-executed live this session: production code carries **zero** bare `date.today()`/`datetime.now()`/`datetime.utcnow()` (87 timezone-aware call sites) — exactly **ONE** residue survives: `apps/gst/views.py:292` (`issue_date = data.get("issue_date") or date_type.today()` — the bare local date feeds the effective-rate resolution seam in the 00:00–08:00 SGT window). The item: the fix + the standing no-bare-today gate (the no-print precedent) |
| H-02/M-06/M-02(no.) | PINT-SG live round-trip / doc corpus / number-allocation | FIXED/forward/refuted per the P106/P107 ledgers — unchanged |

### The P108 forward register (carried)

"M-02 apportionment attribution table + the TX-RE split" lands THIS
sprint (items A + B + D). "M-03's partially-exempt Box 5 residue
(rides M-02)" lands with it (the TX-RE seed carries `f5_purchase_box
= 5`). The date-line sweep residue (R2-M-05) lands (item C). The pure
pre-invoice-deposit GST documents, M-08 prescribed periods / F7 / F8 /
IGDS, the official PINT-SG artefact vendoring + live AP round-trip,
the broad-except narrowing batch (44 sites), L-06 hermetic posture,
the PAD/doc-corpus archival refactor, the repo-wide query budget and
MFA stay forward.

## 1. The work items (TDD, RED-first)

### P109-A — the attribution storage + the TX-RE residual code (schema v1.2.17)

The statutory model (IRAS e-Tax Guide, re-verified this session):
input tax directly attributable to taxable supplies is fully
claimable; directly-attributable-to-exempt is not claimable;
**residual** (mixed-use) input tax is apportioned by the standard
method. The platform's `is_claimable` boolean models the direct
attribution pair (TX claimable / BL+TX-E denied); the residual
dimension needs its own flag and an attribution computation that
lives ON the return (the stored workings the audit demanded).

- **A1 — `gst.tax_code` gains `is_residual_input_tax BOOLEAN NOT NULL
  DEFAULT FALSE`** (inline + the P109 idempotent block `ADD COLUMN IF
  NOT EXISTS` + the column comment). The flag marks mixed-use codes
  whose input tax is apportioned rather than directly claimable or
  denied.
- **A2 — the TX-RE system seed.** `gst.tax_code` gains the system row
  (`org_id NULL`): `('TX-RE', 'Residual Input Tax (Apportioned)',
  0.0900, is_input=TRUE, is_output=FALSE, is_claimable=FALSE,
  is_residual_input_tax=TRUE, f5_purchase_box=5, f5_tax_box=7,
  display_order=57)` — the audit's own split: residual purchases
  belong in Box 5 (unlike TX-E's denied purchases, P108) but never
  claim Box 7 by code; the claim is the ratio's job (fail-closed: no
  attribution → no claim). Seeded as a SYSTEM row (visible to every
  org through the org-or-NULL resolution) — the org-creation seed
  deliberately stays at its 8 core codes; partially-exempt filers
  opt in by using the code (the `_ensure_rc_code` provision-script
  precedent). The idempotent block INSERTs with a `WHERE NOT EXISTS`
  guard (NULL `org_id` rows escape the UNIQUE constraint — NULLs are
  distinct in PostgreSQL).
- **A3 — `gst.return` gains the attribution block** (inline + the
  idempotent block + comments):
  - `residual_input_tax NUMERIC(19,4) NOT NULL DEFAULT 0` — the
    period's residual-code GST total (the two-truths raw figure);
  - `apportionment_rate SMALLINT NULL` — the standard-method recovery
    rate, **the whole percent** (IRAS para 7.2: "rounded off to the
    nearest whole number"), CHECK `0 ≤ rate ≤ 100`; NULL = no basis
    (no supplies in the period — the fail-closed posture);
  - `apportioned_input_tax NUMERIC(19,4) NOT NULL DEFAULT 0` —
    `residual × rate/100`, the claimable portion feeding Box 7;
  - `de_minimis_satisfied BOOLEAN NOT NULL DEFAULT FALSE` — the reg-28
    flag (the $40k-average AND 5% tests, computed from the return's
    own exempt/tot supplies). The flag DISCLOSES; it never auto-claims
    (the longer-period test + reg 26/27 exclusions are operator
    determinations — the box-override path with the REVIEWED gate is
    the filing remedy).
  - **NO table or policy change — 35 domain objects / 117 policies
    UNCHANGED.** The header v1.2.17 + the changelog row + the §13
    ladder row.

### P109-B — the computation (both truths, one basis)

- **B1 — the raw aggregation exposes the residual pool.**
  `GSTCalculationService.get_f5_box_amounts` gains
  `tc.is_residual_input_tax` in the SELECT/GROUP BY and a
  `residual_input_tax` accumulator (the same base-column, tax-point,
  posting-type, sign conventions). Box 7 keeps the claimable-only
  shape (a residual code is `is_claimable = FALSE` — excluded by
  construction; the raw truth stays fail-closed).
- **B2 — the return-level application (return_service.generate_f5).**
  After the box assignment: the standard method — `taxable = box1 +
  box2`, `total = box4`; `rate = round-half-up(taxable/total × 100)`
  when `total > 0` else NULL (the whole-percent pin); `apportioned =
  (residual × rate/100).quantize(0.01)`; `box7 += apportioned`;
  `box8` recomputed after the addition; the de-minimis flag computed
  (`box3 > 0 AND box3 ≤ 40000 × months AND box3 ≤ 0.05 × total`).
  All four attribution columns stored on the row under the existing
  generate_f5 row lock (the P18 TOCTOU discipline).
- **B3 — the SQL twin parity.** `gst.compute_f5_return` gains the
  same seams: the `v_residual` query (`tc.is_residual_input_tax`,
  the same WHERE shape), the rate derivation
  (`ROUND(v_taxable / v_total × 100)` — PostgreSQL numeric ROUND is
  half-away-from-zero, identical to Decimal ROUND_HALF_UP on the
  non-negative domain), `v_box7 += v_apportioned`, the reg-28 flag,
  and the four columns in its INSERT. The two-truths doctrine: one
  basis, both implementations.
- **B4 — the GL↔F5 invariant extension.** The P106 posting split
  capitalises non-claimable input GST into the expense cost — a
  residual code's GST sits in the expense until an operator books
  the input-tax adjustment journal (the IRAS annual-adjustment
  practice: corrections flow through a later period's Box 7). The
  reconciliation invariant gains the residual-aware form:
  `sumGL(1600) + apportioned_input_tax == Box 7` — pinned in the
  P106 test class's sibling (the P106 fixtures carry no residual
  codes; their pins hold unchanged).

### P109-C — the date-line residue (R2-M-05's last production site)

- **C1 —** `apps/gst/views.py:292` moves from `date_type.today()` to
  `timezone.localdate()` (the SGT-aligned local date — the same clock
  `TaxCodeService.get_tax_code_by_code` already uses; the bare date
  resolves the wrong effective-rate boundary inside the eight-hour
  00:00–08:00 SGT window).
- **C2 — the standing gate.** A no-bare-today test (the P107
  no-print precedent): production packages must contain zero
  `date.today()`/`datetime.now()`/`datetime.utcnow()` — the P84
  date-line doctrine made structural.

### P109-D — the read surfaces + the web batch

- **D1 —** `GSTReturnDetailSerializer` gains the `apportionment`
  block (`residual_input_tax`, `taxable_supplies`, `total_supplies`,
  `recovery_rate`, `apportioned_input_tax`, `de_minimis_satisfied` —
  instance arithmetic only, zero extra queries) and the warnings list
  gains the reg-28 note when the flag is set ("De Minimis rule
  satisfied — all input tax may be claimable this period; verify the
  reg 26/27 exclusions and the longer-period test; the computed Box 7
  keeps the apportioned figure — claim the full amount via the box
  override with workings"). The P108 mixing warning's "which the
  platform does not model" clause is rewritten for the new reality
  (the residual codes ARE apportioned now; the directly-exempt
  attribution stays unmodelled) — the P108 pins move in-step
  (RED-first, the documented contract change).
- **D2 — the web F5 panel.** The reports page's F5 panel gains the
  apportionment card (data-testid `f5-apportionment-card`): the
  residual pool, the recovery rate (the whole percent), the
  apportioned claim, the de-minimis note chip when the flag is set.
  `use-reports.ts` gains the typed field.
- **D3 — the pins.** Backend: the schema/seeds/rate-math (86.48→86,
  94.5→95, the 5% boundary at exactly ≤, the $40k-average boundary),
  the box-7 integration (TX + TX-RE + ES fixture), the twin parity,
  the serializer block, the de-minimis warning, the invariant
  extension, the date-line gate ×~26. Web: the card + the chip ×4.
- **D4 — the e2e spec.** The f5-statutory-notes spec gains the
  apportionment walk (a provisioned residual purchase + an exempt
  supply → the card + the rate round-trip; the provision script gains
  `_ensure_residual_code` mirroring the P108 `_ensure_rc_code`
  precedent).

## 2. The verification gate (POST-change, the full table)

pytest full ×2 (1807 → 1807+N: the A/B/C/D pins, the version-pin
update v1.2.16 → v1.2.17, the P108 warning-text pins move in-step) ·
vitest (916 → 916+M — the D2/D3 pins) · tsc 0 · eslint 0/0 · ruff 0
tree-wide · mypy ratchet measured (≥678/823) · **e2e:full 79+K** ·
mobile-nav probe (the 49th consecutive TailwindCSS-v4 verdict) ·
rls_smoke 13/13 as `ledgersg_app` · the corpus gate 4/4 (the manifest
bumped FIRST: backend/web_unit/e2e + badge + the P109 note row) · the
schema gates (v1.2.17 header + the §13 ladder row + the 35/117 counts
UNCHANGED + the twin parity) · the Docker static gates 35/35 · the
env sweep zero drift · both live DBs re-applied at v1.2.17 (the
idempotent patch path — the substrate preserved) · the screenshots
1040-1047 pixel-verified.

## 3. Registered forward (deliberately not executed)

The directly-exempt input-tax attribution (residual is modelled; the
direct-exempt leg stays disclosed) · the annual/longer-period
true-up (IRAS §8 — per-period computation only, disclosed) · the
reg 33 exempt supplies in the numerator (disclosed; the box-override
remedy) · the fixed input recovery rate / special formula orgs (IRAS
Q4 — the override path) · M-04's pure pre-invoice-deposit GST
documents (the disclosure stands) · M-08 prescribed periods / F7 /
F8 / IGDS (R1) · the official PINT-SG artefact vendoring + the live
AP sandbox round-trip (R1-M-06/R2-H-02) · the broad-except narrowing
batch (R2-M-01's 44 sites) · L-06 hermetic-suite posture (R1) · the
PAD/doc-corpus archival refactor (R1-L-05/R2-M-06) · the repo-wide
query budget (R2-L-02) · MFA (long-term) · the live Docker build
proof (no daemon in this sandbox) · F-13.

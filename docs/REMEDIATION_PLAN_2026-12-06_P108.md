# Remediation Plan — P108: the F5 statutory-truth batch

> **Date:** 2026-12-06 · **Sprint:** P108 · **Session:** 237
> **Source register:** the two independent audits
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_1.md` (R1) and
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md` (R2) —
> re-validated finding-by-finding against the **P107-remediated**
> codebase BEFORE this plan was written (the P107 fixes spot-verified
> in code this session: the breach-clock pair + clock_status in the
> model/serializer, the audit-log export view, zero production
> `print()` in the tree).
>
> **Baseline reproduced before any change:** backend **1779 passed ×2**
> (46.74s + 47.00s) · vitest **910/910 (113 files)** (149.82s) ·
> e2e:full **77/77** (4.7m) · the dev stack live (PG 17 rootless
> :5432, Redis :6379, backend :8000 health 200, web :3000) · both
> databases at v1.2.15 (**117 policies** probed live across 7
> schemas; the `assessed_notifiable_at`/`pdpc_due_at` pair probed on
> `core.pdpa_breach_log`) · `git pull` clean (HEAD `3717301e`, the
> session-236 log).

## 0. The validation ledger (every finding re-checked against the P107 code)

### R1 (report 1) — the GST/regulatory audit

| Code | Claim | Verdict (this session, against the P107 code) |
|---|---|---|
| H-01/H-02/M-01/M-05/M-07 | the P106/P107 batch | **FIXED** — spot-verified in code this session (the posting split, the SGUEN derivation, Box 13, the breach-clock pair) |
| **M-03** | **`TX-E` purchases report in Box 5** | **CONFIRMED OPEN** — seed `database_schema.sql:2929-2933` carries `f5_purchase_box = 5` for TX-E ("Input Tax Denied"); IRAS's completing guide: disallowed-expense purchases do NOT belong in Box 5. **THIS SPRINT (item C)** |
| **M-04** | **Time-of-supply: pre-invoice deposits outside F5** | **CONFIRMED OPEN** — the F5 query selects `d.document_date BETWEEN …` (calculation_service L204); no `tax_point` anywhere (grep). Statutory basis re-verified THIS session against IRAS (the e-Tax Guide "GST: Time of Supply Rules" + "When to Report Supplies in GST Returns"): the supply is treated as made at the **earlier of invoice issuance or payment receipt**; deposits received as part payment belong to the receipt period. **THIS SPRINT'S FLAGSHIP (item A)** |
| M-02 | apportionment / partial exemption | OPEN — the attribution table stays forward; **the audit's own "minimum" cut lands THIS sprint (item E): the disclosure + the RC/exempt mixing warning** |
| I-02 | net-GST de-minimis < S$5 | OPEN (informational) — re-verified THIS session against IRAS ("Completing GST Return": net GST payable/refundable under $5 is not collected/refunded and is **not carried forward**). **THIS SPRINT (item D)** — the read-surface note |
| M-06/M-08/L-06 | PINT-SG vendoring / F7-F8-IGDS / hermetic suite | OPEN — registered forward (external artefacts / operator decisions / test-infra posture) |

### R2 (report 2) — the compliance/security audit

| Code | Claim | Verdict |
|---|---|---|
| **H-01 seam (b)** | boxes aggregate on `document_date`, not a statutory basis | **CONFIRMED OPEN** — same evidence as R1-M-04. **THIS SPRINT (item A: the tax-point basis)** |
| **H-01 seam (c)** | manual boxes filed with no cross-validation / review | **CONFIRMED OPEN** — `file_return` accepts `boxes` from **COMPUTED** status with only the reason gate (return_service L331-350); the REVIEWED transition exists (`review_return`, routed at views L495-520) but overrides never require it. The audit's own remedy: "cross-validate manual boxes **or mark DRAFT-until-reviewed**". **THIS SPRINT (item B)** |
| H-01 seam (a) | FX fallback | closed at posting (P82, fails closed) — verified in the P107 ledger |
| M-05/M-01 residue/L-02/L-06 | date-line sweep / broad-except batch / query budget / hermetic | OPEN — registered forward (each its own batch) |

### The P107 forward register (carried)

"M-04 time-of-supply + the manual-box cross-validation (R1+R2-H-01)"
lands THIS sprint (items A + B). M-03 TX-E (R1) lands (item C). The
apportionment attribution table, TX-RE split, M-08, PINT-SG
vendoring, the broad-except batch, the date-line sweep and L-06 stay
forward.

## 1. The work items (TDD, RED-first)

### P108-A — the tax-point basis (R1-M-04 + R2-H-01b, schema v1.2.16)

The general rule (IRAS e-Tax Guide "GST: Time of Supply Rules",
re-verified this session): a supply is treated as made at the
**earlier of** invoice issuance or payment receipt — so a deposit
received before the invoice pulls the supply (and its output tax)
into the receipt period. The platform has no tax-point concept: F5
aggregates on `document_date` only.

- **A1 — the schema (v1.2.16).** `invoicing.document` gains
  `tax_point_date DATE NULL` (inline in the CREATE TABLE + the P108
  idempotent block `ADD COLUMN IF NOT EXISTS`; the header v1.2.16;
  the changelog row; the §13 ladder row). NULL = not yet stamped —
  the read path COALESCEs to `document_date` (legacy rows read the
  issue date; the honest history). NO table/policy change —
  **35 domain objects / 117 policies UNCHANGED**.
- **A2 — the approval stamp.** `approve_document` stamps
  `tax_point_date = issue_date` (the invoice issuance — the default
  tax point). Allocations are only permitted against issued
  documents, so the stamp is the issuance-side half of the rule.
- **A3 — the allocation move (the deposit half).**
  `payment_service.allocate`: for SALES-side documents, when
  `payment.payment_date < COALESCE(document.tax_point_date,
  document.issue_date)`, move the tax point back to the payment date
  (the earlier-of rule; deposits received as part payment). The move
  **never blocks cash settlement** (decision: a statutory timing
  nuance with a known remedy — the amendment flow — must not block
  money); a `logger.warning` records every move that crosses a
  FILED/AMENDED return boundary (the beat-log doctrine). The
  pure pre-invoice deposit (unallocated money, no supply yet, no
  computable GST) stays a documented limitation — disclosed in the
  README.
- **A4 — the F5 basis switch (BOTH implementations).** The Python
  `get_f5_box_amounts` query and the SQL function
  `gst.compute_f5_return` (CREATE OR REPLACE) both aggregate on
  `COALESCE(d.tax_point_date, d.document_date)` — the two-truths
  doctrine: the schema twin ships in the same version.
- **A5 — the read surface.** `InvoiceDocument` (detail + list)
  serializers gain read-only `tax_point_date` (the COALESCE
  fallback); the web invoice detail shows the tax point when it
  differs from the issue date (the deposit case).
- **A6 — the pins.** The schema shape (column present, nullable) ·
  the approval stamp · the allocation matrix (a pre-invoice payment
  moves the point; a normal later payment does not; PURCHASE-side
  documents never move — the earlier-of rule is an output-tax
  concept) · the F5 period attribution (a deposit-funded invoice's
  output tax lands in the receipt period, not the invoice period) ·
  the legacy-NULL fallback · the SQL twin parity pin.

### P108-B — the manual-box review gate (R2-H-01c)

Filing with `boxes` (the filer writing figures the subledger did not
compute) must pass the human review gate first: `file_return` with a
`boxes` payload requires status **REVIEWED** — a typed 400 otherwise
("review the return before filing divergent figures"). The override
reason + the delta trail (P14) stay as-is. No-boxes filings (the
computed figures, unchanged) remain review-free.

- **B1** — the gate in `return_service.file_return` (after the
  reason validation, before the lock).
- **B2** — the in-step pin updates: the P14 tests that file
  overrides from COMPUTED (`test_override_and_masking_p14.py` — the
  old pins encoded the pre-gate contract; each test's intent is
  preserved by transitioning REVIEWED first).
- **B3** — the pins: COMPUTED + boxes + reason → 400 (the gate,
  the message names the review route) · REVIEWED + boxes + reason →
  FILED with the trail · no-boxes from COMPUTED → FILED (unchanged).
- **B4** — the API guide's filing contract (3.42.0 addendum): the
  review step joins the worked example (a BREAKING contract change
  for override filers — called out explicitly).

### P108-C — the TX-E Box 5 exclusion (R1-M-03)

The seed's `TX-E` ("Input Tax Denied") carries `f5_purchase_box = 5`;
IRAS's completing guide: disallowed-expense purchases do NOT belong
in Box 5. The label's semantics win: TX-E leaves Box 5.

- **C1** — the seed edit: `f5_purchase_box` `5 → NULL` (inline in
  the seed VALUES + the P108 idempotent `UPDATE` for live hosts).
- **C2** — the F5 behaviour propagates by construction (both the
  Python aggregation and the SQL function filter on
  `f5_purchase_box = 5` — the NULL drops TX-E out of Box 5
  everywhere at once).
- **C3** — the in-step pin update: `test_f5_tieout.py` Box 5
  `250.00 → 150.00` (TX 100 + ZP 50; the TX-E 100 leaves — the old
  pin encoded the defect, the P106 Box-13 precedent).
- **C4** — the README tax-codes table row (`TX-E | — `) + the
  known-limitations bullet closes (the TX-RE residual split —
  partially-exempt filers DO report these purchases — stays forward
  with the apportionment table).
- **C5** — the pins: the seed shape (TX-E `f5_purchase_box` NULL) ·
  the F5 exclusion (a TX-E purchase never feeds Box 5; Box 7 already
  excluded it) · the P106 GL↔F5 invariants stay green (blocked GST
  capitalises into expense — unchanged).

### P108-D — the de-minimis disclosure (R1-I-02)

IRAS (re-verified this session): net GST payable/refundable under
$5 is not collected/refunded and is not carried forward. The F5 read
surface says so.

- **D1** — `GSTReturnDetailSerializer` gains
  `net_gst_de_minimis` (bool; `abs(box8) < 5.00`).
- **D2** — the web F5 panel renders the note chip when true
  ("Net GST under S$5 — IRAS does not collect or refund it").
- **D3** — the pins: the serializer flag (true at 4.99 / false at
  5.00 — the boundary) · the web chip (vitest).

### P108-E — the RC/exempt mixing warning (R1-M-02's minimum cut)

The apportionment attribution table stays forward; the audit's own
minimum lands: the mixing warning.

- **E1** — `GSTReturnDetailSerializer` gains a `warnings` list:
  when `box3 > 0 AND box14 > 0` (exempt supplies + reverse charge in
  the same period — the partially-exempt population IRAS's RC rules
  target), the warning reads: "Exempt supplies and reverse charge
  are both present — Box 7 requires input-tax apportionment, which
  the platform does not model; use the box override with workings."
  Pure instance arithmetic — zero extra queries (the query-budget
  doctrine).
- **E2** — the web F5 panel renders the warning banner.
- **E3** — the pins: the serializer warning (present/absent) · the
  web banner (vitest).

### P108-F — the e2e + web batch

- **F1** — the F5 chip walk (e2e, +1 spec): the reports page's GST
  F5 tab renders the de-minimis note and/or the apportionment
  warning as the substrate provides (the e2e-full runner's org
  carries exempt supplies; a de-minimis fixture is provisioned).
- **F2** — the invoice detail tax-point line (A5) gets its vitest
  pin.
- **F3** — the F5 panel chips (D2/E2) get their vitest pins.

## 2. The verification gate (POST-change, the full table)

pytest full ×2 (1779 → 1779+N: the A/B/C/D/E pins, the version-pin
update, the seed-set pins) · vitest (910 → 910+M — the F2/F3 pins) ·
tsc 0 · eslint 0/0 · ruff 0 tree-wide · `make lint-mechanical` 0 ·
`make format-check` 0 · mypy ratchet measured (≥678/823) ·
**e2e:full 78/78** · mobile-nav + translate + the live browser walk
— the FORTY-SIXTH consecutive TailwindCSS-v4 verdict (the 375px
drawer probes) · rls_smoke 13/13 as ledgersg_app · the corpus gate
4/4 (the manifest bumped FIRST) · the schema gates (v1.2.16 header +
the §13 ladder row + the 35/117 counts UNCHANGED + the
`compute_f5_return` parity pin) · the Docker gates (35/35 static —
the counts unchanged) · the env sweep zero drift · both live DBs
re-applied at v1.2.16 (the idempotent patch path — the substrate
preserved) · the screenshots pixel-verified.

## 3. Registered forward (deliberately not executed)

M-02 apportionment attribution table + the TX-RE split (R1) · M-03's
partially-exempt Box 5 residue (rides M-02) · M-04's pure
pre-invoice-deposit GST documents (the disclosure stands) · M-08
prescribed periods/F7/F8/IGDS (R1) · the official PINT-SG artefact
vendoring + the live AP sandbox round-trip (R1-M-06/R2-H-02) · the
broad-except narrowing batch (R2-M-01's 44 sites) · the date-line
sweep (R2-M-05) · L-06 hermetic-suite posture (R1) · the PAD/doc
corpus archival refactor (R1-L-05/R2-M-06) · the repo-wide query
budget (R2-L-02) · MFA (long-term) · the live Docker build proof
(no daemon in this sandbox) · F-13.

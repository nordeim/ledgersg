# REMEDIATION PLAN — P156 (2026-12-09, session 322)
## M-09 (audit 1) — the partial-exemption completion: the reg-33/reg-35 basis + the reg 29(3) incidental deduction + the longer-period adjustment proposal (+ the provisional label; one COLUMN-ONLY schema rung v1.2.42 — the census UNCHANGED at 39/129/34)

| Item | Value |
|---|---|
| Input | The P155 plan's §4 forward register + the user's session-321 record + audit reports 1/2/3 + this session's fresh source validation below |
| Base | `7e95e361` (the user's session-321 record; P155 landed at `c8b6662a`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking; the refusal-to-invent doctrine — every statutory rule below was re-verified against the PRIMARY source this session |
| Standing gate at base | pytest **2734** · vitest **1052/1052** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (702/823) · e2e:full **86/86** · rls_smoke 13/13 · the corpus gate 4/4 (the manifest 2734/1052/86, badge **3872**) · mobile-nav **17/17** (verdict #114) · translate PASS · env sweep zero drift |

---

## 0. The validation ledger (this session's source-verified status — the register re-validated at `7e95e361`)

### The statutory basis, fetched and read this session (the refusal-to-invent doctrine)

IRAS e-Tax Guide **"GST: Partial Exemption and Input Tax Recovery" (Ninth Edition, published 30 Jan 2026)** —
downloaded and read in full this session (`iras.gov.sg`, the guide's own text; the audit's citation was the 6th
ed., the rules used below are materially identical in both). The five rules this sprint implements:

1. **The reg-33 numerator (paras 4.1-4.2, 7.1(d)(i)):** input tax incurred in the making of regulation-33
   exempt supplies "is treated as being incurred in the making of taxable supplies". In the standard-method
   formula, when the business is not a regulation-34 business and **satisfies the Regulation 35 Test**, the
   NUMERATOR = "Value of taxable supplies **+ Value of regulation 33 exempt supplies**". The seed already
   splits the codes (`ES33`/`ESN33`, staged at P123) — the compute never consumes the split (validated:
   `compute_apportionment` receives a single `exempt` figure = all of Box 3).
2. **The Regulation 35 Test (paras 6.1-6.2, fn 4):** satisfied when "the value of the **non**-regulation 33
   exempt supplies … does not exceed 5% of the total value of all your taxable and exempt supplies
   (regulation 33 and non-regulation 33 exempt supplies) made in that period" — with the fn-4 basis: CA/RC
   imported-services/LVG and OVR-marketplace supplies are NOT taken into account as taxable supplies for
   the test. When the test FAILS, the numerator is taxable supplies only (para 7.1(d)(ii)).
3. **The reg 29(3) incidental deduction (para 9 + formula notes N2/N3):** exempt supplies the operator
   self-assesses as incidental (para 9.1's conditions — predominantly-taxable business, not a separate
   business, ≤ 4 occurrences, minimal resources; para 9.3: SELF-ASSESSED, no Comptroller approval) are
   **deducted from the DENOMINATOR** of the apportionment formula — in BOTH branches (N2 for the
   reg-35-satisfied shape with its explicit "do not deduct regulation 33 exempt supplies from the
   denominator"; N3 for the failed shape). The deduction is "only for purposes of residual input tax
   recovery" (para 9.4).
4. **The longer-period adjustment (paras 8.1-8.10 + Appendix 3):** every period's claim "is only provisionally
   allowed"; at the end of the longer period (the tax year — para 8.4: calendar Jan-Mar quarters →
   1 Apr–31 Mar) the business recomputes with "the same input tax apportionment method" (para 8.9) over the
   year's actual totals, and "the difference … (whether an over-claim or under-claim) should be adjusted for
   accordingly in **Box 7 of the first GST F5 return after the longer period**" (para 8.10; Appendix 3's own
   worked example: the 2020/21 year's four quarters → the 86.48%→86% annual rate → $38,473.60 recoverable vs
   $39,316.39 claimed → the $842.79 over-claim adjusted in Box 7 of the return ending 30 Jun 2021). The De
   Minimis gets the same second determination at year-end (paras 8.7-8.8 + the four-row table).
5. **The provisional label (para 8.2):** the workings surface must say the quarterly figure is provisional
   until the LPA. (The audit's own remedy list: reg-33 modelling + the reg-35 flag + the LPA workflow + the
   provisional label. The De Minimis stays disclosure-only BY DESIGN — the audit's gap (e) accepted the
   design; the box-override path with the REVIEWED gate is the claim remedy.)

**Out of scope (the audit's own boundary + this session's judgment):** the regulation-34 business class
(banks, insurers, pawnbrokers — para 5.1's list) is NOT modelled as an org setting this sprint; the reg-33
numerator carries the disclosure caveat instead (a reg-34 business overrides Box 7 via the REVIEWED path).
The org-classification setting rides the forward register (§4) — the `core.organisation_setting` key-value
surface makes it a cheap later rung, but inventing an org-classification surface the audit did not ask for
is not this sprint's lane.

### The P155 forward register, re-validated at source this session

| ID | Sev | Status | The evidence (re-read at `7e95e361`) |
|---|---|---|---|
| **M-09** (audit 1) — partial-exemption subset | Med | **OPEN — this sprint (Legs A+B)** | Validated at source: `compute_apportionment` (`calculation_service.py:394`) takes a single `exempt` figure — the ES33/ESN33 seed split (schema:3726) is never consumed; NO reg-35 test exists anywhere; NO incidental deduction; the LPA exists only as comments (`serializers.py`'s de-minimis docstring + `compute_de_minimis`'s "the longer-period test … operator determinations"); no "provisional" label on the workings (`get_apportionment`, `serializers.py:464`). **The statutory basis for the full remedy fetched and read this session (the nine rules above).** |
| **Audit 1's H-tier — the register correction** (a discovery this session: the P154/P155 ledgers did not carry audit 1's H rows; all four are CLOSED at source — recorded here so the register stays honest) | High | **CLOSED — verified at source this session** | **H-01** (RC value in the ratio/De-Minimis basis): CLOSED at P145 — `return_service.py:396-419` (the RC + marketplace exclusion, the executed-probe comment, `taxable = box1 − rc − marketplace + box2`). **H-02** (one-click DRAFT filing): CLOSED — `FILEABLE_STATUSES = {"COMPUTED","REVIEWED"}` (`return_service.py:108`) + the P145 open-period gate (:605) + the P145 staleness gate (:612). **H-03** (= audit 2's H-02): closed P151/P153 + the P154 ADR. **H-04** (counter-0 passkey lock-out): CLOSED — `webauthn_service.py:556-557` carries the audit's exact remedy (`(counter > 0 or row.sign_count > 0) and counter <= row.sign_count`). **No code work owed.** |
| **M-12's remainder** — the per-org `require_mfa_for_roles` knob | Med | **FORWARD (§4)** | The P150 global privileged-role enforcement stands (`mfa_service._gate_privileged_enrolment`, `app_user.mfa_enrolment_deadline`). This session's find: `core.organisation_setting` (schema:560, key-value JSONB, the `OrganisationSettingsView` surface at `organisations.py:263`) means the knob is a SETTING KEY, not a schema rung — cheaper than the P155 ledger assumed. Still its own sprint (the login/refresh + grant-seam enforcement fan-out). |
| **L-04** — quarterly anchor consistency | Low | **FORWARD (§4)** | The generator's anchoring unchanged. |
| **L-07/L-08** — the RC direct-attribution seam; the debit-note sign | Low | **FORWARD (§4)** | Unchanged; L-08 still needs the IRAS-form domain confirmation first. |
| **I-02** (both) — docs index + pre-P100 archive | Info | **FORWARD (§4)** | Unchanged. |
| L-10/I-01 — the ATOMIC_REQUESTS doc rule; the metric reconciliation | Low/Info | **FORWARD (§4)** | Unchanged. |

**The honest conclusion:** M-09 is the register's top open item — the statutory-compute FEATURE completion in
the platform's core lane, the user's session-321 first-named candidate, and the only remaining MEDIUM from
audit 1 with a concrete primary-source remedy now in hand. It is this sprint's two legs.

---

## 1. Leg A — the reg-33/reg-35/incidental basis (audit 1's M-09 (a)(b)(c); schema rung v1.2.42 COLUMN-ONLY — the census UNCHANGED at 39/129/34)

1. **The DDL rung** (appended to `database_schema.sql` before the VERSION CHANGELOG, the v1.2.41 template):
   - `ALTER TABLE gst.tax_code ADD COLUMN IF NOT EXISTS is_reg33_exempt BOOLEAN NOT NULL DEFAULT FALSE;` +
     `COMMENT ON COLUMN` (the P109 `is_residual_input_tax` comment pattern) + the idempotent seed UPDATE
     (`UPDATE gst.tax_code SET is_reg33_exempt = TRUE WHERE code = 'ES33'` — system + org rows, the P123
     VALUES-join precedent; ES/ESN33 stay FALSE) + the ES33 INSERT seed row gains the column for fresh loads.
   - `gst."return"`: `exempt_reg33_supplies NUMERIC(19,4) NOT NULL DEFAULT 0` (the period's reg-33 exempt
     value — the workings basis + the LPA's annual aggregation input) + `exempt_incidental_supplies
     NUMERIC(19,4) NOT NULL DEFAULT 0` (the operator's reg 29(3) self-assessed declaration — the denominator
     deduction) + `reg35_test_satisfied BOOLEAN NOT NULL DEFAULT FALSE` (the audit's reg-35 flag) — each
     with its `COMMENT ON COLUMN`, and the VERSION CHANGELOG `v1.2.42` entry (the census stays 39/129/34:
     COLUMN-ONLY; no RLS policy, no audit-vocabulary rider).
   - The models mirror (`apps/core/models/tax_code.py`, `gst_return.py` — managed=False, the db_column
     convention). The dev DB takes the rung block via psql (idempotent); the TEST DB reloads per the sandbox
     skill §0.6 (verified 39/129/34); the §13 ladder note rides DEPLOYMENT.md.
2. **The box compute** (`get_f5_box_amounts`): the query gains `tc.is_reg33_exempt` (SELECT + GROUP BY); the
   SALES/exempt branch aggregates `exempt_reg33` alongside `box3` (only supply_box 3 rows with
   `is_reg33_exempt = TRUE`); the payload key `exempt_reg33` rides the 2-dp string convention. The credit-note
   sign nets it identically (the `sign` column — a reg-33 credit note reduces the reg-33 figure).
3. **`generate_f5`** (the P145 block extended in place):
   - `exempt_reg33 = boxes["exempt_reg33"]`; `exempt_non_reg33 = box3 − exempt_reg33` (never negative — the
     seed only marks ES33; a computed negative is clamped 0 and the division disclosed... no: the seed IS the
     source; no clamp needed, the aggregate is over marked codes only).
   - **The reg-35 test** (fn-4 basis): `reg35 = exempt_non_reg33 <= 0.05 × (taxable_n1 + box3)` where
     `taxable_n1` is the P145 N1-excluded basis already computed in the block.
   - **The branch** (7.1(d)(i)/(ii) with N2/N3): `reg35` satisfied → `taxable_basis = taxable_n1 +
     exempt_reg33`; else `taxable_basis = taxable_n1`. Both branches: `exempt_basis = box3 −
     exempt_incidental` (the declared deduction; the declaration ≤ box3 is enforced at the write seam). The
     `compute_apportionment(taxable, exempt, residual)` SIGNATURE AND MATH UNCHANGED (the whole-percent
     half-up + the fail-closed `total <= 0 → (None, 0)` contract — the P109 pins survive; the churn is the
     BASIS CONSTRUCTION in this block only).
   - Store the three new columns (`exempt_reg33_supplies`, `reg35_test_satisfied`; `exempt_incidental_supplies`
     is the declaration, read here, written at the declaration endpoint).
4. **The incidental declaration endpoint** (the P152 DNC-record + the override-reason conventions):
   `POST /gst/returns/{id}/incidental-exempt/` (IsOrgMember + CanFileGST; serializer `{value: Decimal ≥ 0,
   reason: ≥ 10 chars}`): writes `exempt_incidental_supplies` + the reason to the return row (the DB audit
   trigger lands the evidence row); refusals — FILED/AMENDED (the statutory record, typed), `value >
   box3_exempt_supplies` (typed `incidental_exceeds_exempt`, the remedy in the message), box3 = 0 (the same
   typed refusal — nothing to deduct); `value = 0` clears the declaration (the idempotent undo). The N2 caveat
   rides the response (never deduct reg-33 supplies — the disclosure). A declared value requires the
   recompute (`generate_f5`'s force path) to affect the ratio — the response says so.
5. **The SQL twin mirror** (`gst.compute_f5_return`, the parity family): the exempt-supplies aggregation
   gains the `is_reg33_exempt` split (`v_exempt_reg33`); the apportionment block mirrors the branch
   (`v_taxable := CASE WHEN v_reg35 THEN (v_box1 − v_rc) + v_box2 + v_exempt_reg33 ELSE (v_box1 − v_rc) +
   v_box2 END`; `v_total := v_taxable + v_box3 − p_incidental`); the new `p_incidental_exempt NUMERIC
   DEFAULT 0` parameter (the twin creates its own row — the declaration must arrive as an input); the
   reg-35 flag + the two exempt columns ride the INSERT. The parity fixture (`docs/parity_fixtures/
   gst_parity_p152.json`) gains an ES33 line + a declared-incidental case; the twin suite re-pins.
6. **The serializer workings** (`get_apportionment`): the block becomes the honest computed basis —
   `numerator_used`/`denominator_used` (the ACTUAL basis per the branch — replacing the never-matched
   `taxable_supplies = box1+box2`/`total_supplies = box4` disclosure), `exempt_reg33_supplies`,
   `exempt_non_reg33_supplies`, `reg35_test_satisfied`, `exempt_incidental_supplies`, `provisional: true`
   (para 8.2) + the reg-34 caveat string (the workings' own disclosure). The serializer contract tests
   re-pin (the P135 warning-envelope family unaffected).
7. **The tests (RED first)** — `tests/gst/test_partial_exemption_completion_p156.py`:
   (1) an ES33 sales line feeds `exempt_reg33` and Box 3 both; (2) an ES33 CREDIT NOTE nets it (the sign);
   (3) an ESN33 line does NOT feed `exempt_reg33` (the split pin); (4) the reg-35 test matrix (pass at
   exactly 5.00%, fail above; the fn-4 RC exclusion — an RC-heavy period does not inflate the test's
   denominator... the fn-4 basis IS the P145 basis: pin that); (5) the branch — reg-35 satisfied: the ratio
   counts the reg-33 value in the NUMERATOR (the guide's own shape: taxable 100k + reg33 10k + non-reg33 3k
   → rate = 110/113 → 97%); (6) reg-35 failed: the numerator is taxable only (110→100/113→88%); (7) the
   incidental deduction — declared 5k on an exempt 20k/ taxable 80k period: denominator 100→95 (both
   branches; N2's "do not deduct reg-33" pinned by the reg-33 line NOT moving the exempt side); (8) the
   declaration endpoint — the happy write + the audit row; (9) the `incidental_exceeds_exempt` refusal;
   (10) the FILED refusal; (11) the clear-with-zero idempotence; (12) the CanFileGST 403 + the org-outsider
   403; (13) the serializer's disclosed basis matches the computed basis (the honest-disclosure pin);
   (14) the recompute honors a late declaration (declare → force recompute → the ratio moves).
   Plus the DDL/model pins (the census UNCHANGED 39/129/34; the column presence) and the twin parity
   re-pins. The P145 RC-ratio suite (4 tests) must stay GREEN UNTOUCHED (its fixtures carry no ES33 lines —
   the additive contract; validated at write time).

## 2. Leg B — the longer-period adjustment proposal (audit 1's M-09 (d)+(e); the P153 F7-proposal template; NO new column)

1. **The service** (`GSTReturnService.propose_lpa(org_id, return_id)` — a PURE READ, the F7 doctrine
   "nothing is written"):
   - **The target**: a quarterly F5 whose `period_start` is the first quarter after a completed tax year
     (calendar quarters → the tax year 1 Apr–31 Mar per para 8.4; derived: the year END = the day before the
     return's `period_start`; the year START = that date − 12 months + 1 day). Refusals (typed): not a
     quarterly F5 (`lpa_not_quarterly`); the year window holds no prior returns (`lpa_no_prior_period`).
   - **The aggregation**: the year's returns (period_end within the window; statuses
     COMPUTED/REVIEWED/FILED/AMENDED — the stored figures are the statutory record). Per quarter:
     `taxable_n1 = box1 − box14 − (box15+box16) + box2` (the same N1 derivation from the stored columns),
     `exempt = box3`, `reg33 = exempt_reg33_supplies` (Leg A's column — the LPA NEEDS Leg A; same sprint),
     `incidental = exempt_incidental_supplies`, `residual = residual_input_tax`, `claimed =
     apportioned_input_tax`.
   - **The annual recompute** (paras 8.9 + 6.3 + 7.1(d)): the annual reg-35 test on the year's totals → the
     branch → the annual numerator/denominator → the WHOLE-percent annual rate (para 7.2) → the annual
     recoverable = the year's total residual × rate/100 → **the adjustment = Σ(claimed) − recoverable**
     (positive = over-claim → deduct; negative = under-claim → add; zero = none). The response carries the
     para-8.10 remedy (adjust in Box 7 of THIS return — the first return after the longer period — via the
     box-override path with the reason ≥ 10 chars, the P108 REVIEWED gate).
   - **The De Minimis second determination** (paras 8.7-8.8): the annual monthly-average + the annual 5%
     ratio vs the quarterly flags — the four-row table's verdict disclosed (the disclosure-only doctrine
     stands; the override path is the remedy).
   - The response: `{longer_period: {start, end}, quarters: […], annual: {taxable, exempt, reg33,
     incidental, numerator, denominator, rate, residual_total, recoverable}, claimed_total, adjustment:
     {direction: over/under/none, amount}, de_minimis_second_determination: {annual_satisfied,
     verdict, remedy}, provisional_note}`.
2. **The endpoint**: `GET /api/v1/{org_id}/gst/returns/{id}/lpa-proposal/` (IsOrgMember — the F7 proposal's
   own permission; a pure read per the P144 doctrine).
3. **The tests (RED first)** — `tests/gst/test_lpa_proposal_p156.py`:
   (1) **The guide's own Appendix-3 worked example as the fixture** (taxable 1,000,000/1,500,000/900,000/
   1,200,000; exempt 100,000/59,000/40,000/520,000; residual 12,374.05/10,112.76/7,894.31/14,355.62 →
   the 86.48→86% annual rate → $38,473.60 recoverable → **$842.79 over-claim** — the exact statutory
   numbers); (2) the reg-33 annual branch (annual reg-35 satisfied → the reg-33 numerator); (3) the
   under-claim direction; (4) the no-prior-period refusal; (5) the non-quarterly refusal; (6) the
   outsider-403 + the endpoint shape; (7) the nil-year honest shape (all-zero quarters → direction "none");
   (8) the De-Minimis second-determination verdicts (the 8.7/8.8 four-row table's two "Yes" rows).

## 3. The web half

The GST F5 tab's apportionment card (`f5-apportionment-card`, `reports-client.tsx:1129`) gains: the basis
rows (the reg-33 chip when `exempt_reg33_supplies > 0`; the reg-35 verdict chip; the declared-incidental
line when > 0) + the **provisional note** (para 8.2) + the LPA hint on the first-after-year-end return (a
quiet line naming the `lpa-proposal` read — the F7-proposal UI precedent). The hook type
(`use-reports.ts`'s `apportionment` block) extends additively. The vitest suite (the P155 banner-suite
pattern): the card renders the reg-33 + provisional surfaces at a reg-35-satisfied fixture; hides them
at the plain-ES fixture; the reg-35-failed chip; the declared-incidental line.

## 4. Forward (registered, not executed)

1. **M-12's remainder** — the per-org `require_mfa_for_roles` setting (a `core.organisation_setting` KEY —
   no schema rung needed, this session's find; the login/refresh + grant-seam enforcement fan-out).
2. The **regulation-34 org classification setting** (the `organisation_setting` surface again) — until then
   the reg-33 disclosure carries the caveat (Leg A §6).
3. **L-04** — the quarterly anchor consistency. **L-07/L-08** — the RC direct-attribution seam; the
   debit-note sign (the IRAS-form check first). **I-02** — the docs index + pre-P100 archive.
   **L-10/I-01** — the ATOMIC_REQUESTS doc rule; the metric reconciliation.
4. The turnover monitor's prospective refinement (the operator-declared projections — a design call).

## 5. The verification matrix (the sprint's standing gate)

pytest green (2734 + ~20 the Leg A suite + ~8 the Leg B suite + the twin/parity re-pins ≈ **~2765**) · vitest green (1052 + ~4 the card suite ≈ **1056**) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (**702, never grown** — the line-shift trap: the normalized-class diff is the truth) · e2e:full 86/86 (re-verify — no e2e churn expected: the accept journey's verify walk stands) · rls_smoke 13/13 (the dev-parity password — NEVER rotate in the sandbox) · the corpus gate 4/4 (the manifest + badge — computed by Python, the bump script per the P155 ordering lessons) · mobile-nav 17/17 (verdict **#115**) · translate PASS · env sweep zero drift (no new env keys this sprint) · the vitest + playwright configs re-verified against the suite layout · the Docker batch: the v1.2.42 COLUMN-ONLY rung rides the canonical schema (the container fresh-boot inherits it; the p110 ON_ERROR_STOP gate + the p141 census-coherence gate re-prove the cluster) · the screenshots (session 322: the canonical 8 + the sprint's own surface — the F5 apportionment card with the reg-33/reg-35/provisional surfaces, DOM-truths verified) · the API guide **3.89.0** (the incidental-exempt declaration + the lpa-proposal pair + the workings-block contract) + the P156 addendum · both posters · the CHANGELOG 3.89.0 · the DEPLOYMENT §16 P156 row + the §13 ladder note (a v1.2.41 host re-runs the rung) · the sandbox skill's §8 counts + the §8a-lessons entry · `docs/session_322.md` + the worklog entry.

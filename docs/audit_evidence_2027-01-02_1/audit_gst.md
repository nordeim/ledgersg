# LedgerSG GST return implementation — functional and IRAS-compliance audit

**Date:** 2027-01-02 · **Mode:** read-only code audit (no repository file modified) · **Schema rung:** v1.2.109
**Repository:** /home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg

## Summary

- **Critical 0 · High 2 · Medium 4 · Low 4 · Informational 2** (12 findings)
- **Headline:** the F5 engine computes the right *concepts*, but the platform's box labels 10–21 follow the GST return that IRAS revised in late 2026 (reverse-charge value is now Box 12, revenue is Box 11, IGDS is 15a–15d). A filer keying LedgerSG's "Box 13/14" figures into the current myTax form by number reports them in the wrong boxes (GST-01).
- **Second:** an organisation the platform itself classifies as a regulation 34 business still gets the regulation-33 numerator treatment in the computed Box 7 (an over-claim); the classification is disclosure-only (GST-02).
- **Verified correct (not findings):** reverse-charge value in Boxes 1 and 5 with output tax in Box 6 and claimable input tax in Box 7; the N1 exclusion of reverse charge from the apportionment formula and the De Minimis test; the standard-method formula, whole-percent rounding and the S$40,000-per-month De Minimis rule; the F5 due date; the InvoiceNow "earlier of filing date and filing due date" deadline; filed-return immutability and the F7 lifecycle.
- **Framing in the audit brief that IRAS sources contradict** (stated so the register is not written against a wrong premise): the De Minimis monthly threshold is an average of S$40,000, not S$20,000 (regulation 28); regulation 34 is the list of financial businesses to which regulation 33 does not apply, not a special method; the current InvoiceNow e-Tax Guide (2nd ed., 9 Mar 2026) has no "30 days from invoice date" arm; the InvoiceNow phases contain no 1 Apr 2027 step; the seeded RS code is non-claimable and rides the residual pool, so "Box 7 += 36 before apportionment" is true only for RS-AT.

## Seeded tax-code master data (apps/backend/database_schema.sql)

| Code | Name | Rate | is_gst_charged | is_input / is_output | is_claimable | is_reverse_charge | is_residual_input_tax | f5_supply_box | f5_purchase_box | f5_tax_box | Lines |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SR | Standard-Rated Supply | 0.09 (8% / 7% history bands) | TRUE | out | TRUE | FALSE | – | 1 | NULL | 6 | 4460 |
| DS | Deemed Supply | 0.09 | TRUE | out | – | FALSE | – | 1 | NULL | 6 | 4472 |
| ZR | Zero-Rated Supply | 0 | – | out | – | FALSE | – | 2 | NULL | NULL | 4480 |
| ES | Exempt Supply | 0 | FALSE | out | TRUE (irrelevant: not an input code) | FALSE | – | 3 | NULL | NULL | 4488 |
| ES33 | Exempt Supply (Regulation 33) | 0 | FALSE | out | TRUE (irrelevant) | FALSE | – | 3 | NULL | NULL | 4496 (is_reg33_exempt TRUE) |
| ESN33 | Exempt Supply (Non-Regulation 33) | 0 | FALSE | out | TRUE (irrelevant) | FALSE | – | 3 | NULL | NULL | 4505 |
| OS | Out-of-Scope Supply | 0 | FALSE | out | – | FALSE | – | NULL | NULL | NULL | 4512 |
| NA | Not Applicable (non-GST-registered) | 0 | FALSE | neither | FALSE | FALSE | – | NULL | NULL | NULL | 4687 |
| TX | Taxable Purchase | 0.09 | TRUE | in | TRUE | FALSE | – | NULL | 5 | 7 | 4529 |
| IM | Import Supply (GST paid at customs) | 0.09 | TRUE | in | TRUE | FALSE | – | NULL | 5 | 7 | 4540 |
| TX-E | Taxable Purchase — Input Tax Denied | 0.09 | TRUE | in | FALSE | FALSE | – | NULL | NULL | NULL | 4553 |
| BL | Blocked Input Tax (reg 26/27) | 0.09 | TRUE | in | FALSE | FALSE | – | NULL | NULL | NULL | 4561 |
| TX-RE | Residual Input Tax (apportioned) | 0.09 | TRUE | in | FALSE | FALSE | TRUE | NULL | 5 | 7 | 4651 |
| RS | Reverse Charge | 0.09 | TRUE | in | FALSE (re-seeded at 4674–4677) | TRUE | TRUE | NULL | 5 | 7 | 4811 + 4674 |
| RS-AT | Reverse Charge — Attributable | 0.09 | TRUE | in | TRUE | TRUE | FALSE | NULL | 5 | 7 | 8175–8200 |
| ZP | Zero-Rated Purchase | 0 | – | in | – | FALSE | – | – | – | – | 4717 (display map; box columns not read in this audit) |
| ME | Major Exporter Scheme Import | – | – | in | FALSE (GST suspended) | – | – | – | – | – | 4718 (display map; box columns not read in this audit) |
| EP | Exempt Purchase | 0 | FALSE | in | – | FALSE | – | – | – | – | 4719 (display map; box columns not read in this audit) |
| OP | Out-of-Scope Purchase | 0 | FALSE | in | – | FALSE | – | – | – | – | 4720 (display map; box columns not read in this audit) |

Assessment: no seeded code looks wrong for IRAS 2026. DS is a deemed supply (Box 1 / Box 6), BL is blocked input tax under regulations 26/27 (not bad debt relief), TX-E is a taxable purchase with denied input tax (correctly kept out of Box 5 per the IRAS Box 5 "Exclude" list), IM is imported goods with GST paid at customs (Box 5 / Box 7, not imported services), RS/RS-AT are imported services under reverse charge. The Box 5 / Box 7 mapping of ZP, ME, EP and OP was not read (Informational, see GST-12).

## What is solid

The compute engine (`apps/backend/apps/gst/services/calculation_service.py`) aggregates posted documents on the SGD base columns at the statutory tax point, nets credit notes and purchase debit notes, excludes quotes, orders, voids and BCRS deposits, and derives Boxes 4, 8 and the IGDS pair server-side under DB CHECK constraints. The reverse-charge treatment matches the live IRAS guidance exactly: value in Boxes 1, 5 and the reverse-charge value box, output tax in Box 6, claimable input tax in Box 7, and the value excluded from the numerator and denominator of the apportionment formula and from the De Minimis taxable base. The standard method reproduces IRAS's own worked example (Appendix 2: 95% → S$665) including the regulation-33 numerator branch, the Regulation 35 Test, the regulation 29(3) incidental deduction and the whole-percent rounding. Filed returns are immutable at the application layer (typed 409) and at the DB trigger; the F7 lifecycle (14-day request window, one active F7 per period under a partial unique index, stale-source refusal, supersession with reversal of the source's apportionment entry) is coherent; the compute-time `computed_boxes_snapshot` is frozen before any review write and is the declaration's hashed baseline. The filing gates (residual acknowledgement, open-period refusal, staleness, period lock with a DB trigger backstop) and the due-date rule (last day of the month following the period end, monthly and quarterly) match IRAS. No float arithmetic on money was found in the GST, journal or coverage modules.

---

### GST-01 — Box labels 10–21 follow the pre-revision GST return; the revised return renumbers them and adds a reviewer section
- **Severity:** High
- **Location:** apps/backend/apps/gst/services/return_service.py:89–111 (F5_DECLARATION_BOX_KEYS), :44–70 (OVERRIDABLE_BOX_FIELDS); apps/backend/database_schema.sql:939–1000 (gst.return columns); apps/backend/apps/gst/serializers.py:957–967 (negative-box copy names Box 13)
- **Evidence:** The model names `box10_tourist_refund`, `box11_bad_debt_relief`, `box12_pre_reg_input_tax`, `box13_total_revenue`, `box14_reverse_charge_supplies`, `box15_electronic_marketplace`, `box16_lvg_marketplace`, `box17_lvg_own_supply`, `box18…box21` (IGDS). The IRAS page "Completing GST returns (F5/F8)" fetched live on 2027-01-02 and the e-Tax Guides updated on 29 Dec 2026 ("How do I prepare my GST return?" 12th ed. §6.9–6.18; "GST: Reverse Charge" 11th ed. §11.1.1, amendment row 10 "revised renumbering of Box 14 of the GST return to Box 12") describe the revised form: Box 9 imports under MES/3PL; Box 10a tourist refunds; 10b bad-debt relief and reverse-charge refund claims; 10c pre-registration claims; **Box 11 total revenue** (the only box where negatives are not allowed); **Box 12 value of imported services and low-value goods under reverse charge** (also in Box 1); 13a / 13b marketplace remote services and low-value goods; 14 own supply of imported low-value goods; 15a–15d IGDS. The same page adds a "Particulars of Reviewer" section (reviewed by an SCTP-accredited tax adviser: yes/no, name, membership number) for accounting periods beginning on or after 1 Jan 2027; the model has no field for it.
- **Impact:** The computed figures for Boxes 1–8 are right, but every manual or disclosed box from 9 upward is presented to the filer under a number that now means something else on the myTax form. Concretely: LedgerSG's "Box 14" (reverse charge) is myTax's "own supply of imported low-value goods"; LedgerSG's "Box 13" (revenue) has no myTax counterpart (13a/13b are marketplace boxes) while myTax Box 11 is revenue; bad-debt relief shown as Box 11 belongs in 10b; pre-registration claims shown as Box 12 belong in 10c. A filer transcribing by box number misreports on the common path (every filer reports revenue), and the "negative amounts are not allowed in Box 13" refusal copy names the wrong box. The filing declaration (the hashed receipt) is keyed by the obsolete names, so the statutory record cannot be mapped to the revised form without a translation layer. The reviewer section cannot be recorded for Jan-2027-onward periods.
- **Regulatory basis:** https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns ; https://www.iras.gov.sg/docs/default-source/e-tax/etaxguide_gst_how-do-i-prepare-my-gst-return.pdf?sfvrsn=535a7393_117 ; https://www.iras.gov.sg/docs/default-source/e-tax/gst-taxing-imported-services-by-way-of-reverse-charge-(2nd-edition).pdf?sfvrsn=64fc1f4a_58
- **Recommended fix:** Introduce a form-version mapping (old column → revised box label: 10→10a, 11→10b, 12→10c, 13→11, 14→12, 15→13a, 16→13b, 17→14, 18–21→15a–15d), render and name boxes by the mapping in the API, UI, declaration and error copy, record the form version on each return, and add the SCTP reviewer-particulars fields ahead of the first affected periods (monthly: 1–31 Jan 2027; quarterly: 1 Jan–31 Mar 2027).
- **Confidence:** Verified (live IRAS page and the 29 Dec 2026 guides); the effective date of the revised myTax form was not stated in the sources read.

### GST-02 — Regulation 34 business classification is disclosure-only; the compute still applies the regulation-33 numerator
- **Severity:** High
- **Location:** apps/backend/apps/gst/services/return_service.py:1564–1577; apps/backend/apps/gst/serializers.py:957–967; apps/backend/apps/core/services/org_policy_service.py:85–94 (CLASSIFICATION_VALUES, "Drives the apportionment disclosure only")
- **Evidence:**
  ```python
  exempt_reg33 = Decimal(boxes.get("exempt_reg33", "0.00"))
  reg35_satisfied = reg35_basis > 0 and exempt_non_reg33 <= Decimal("0.05") * reg35_basis
  if reg35_satisfied:
      numerator_basis = taxable + exempt_reg33
  ```
  The org policy key `gst_org_classification` accepts "regulation_34_business", but `generate_f5` never reads it; the serializer emits `reg34_caveat` telling the filer to "Override Box 7 through the REVIEWED box-override path instead".
- **Impact:** For a bank, insurer, moneylender, pawnbroker, debt factor, unit trust or digital-payment-token trader (IRAS guide para 5.1) that books regulation-33 exempt supplies (ES33), the regulation-33 value is added to the apportionment numerator although regulation 33 does not apply to such businesses (paras 4.3(a), 5.2). The computed `apportioned_input_tax` and Box 7 overstate the recoverable input tax. Because a COMPUTED return with zero Box-13 variance and no fallback rows can be filed without review (return_service.py:2720–2731 "Plain filings of the computed figures (no boxes) remain review-free"), the over-claim can reach the statutory record with only a caveat in the payload. Edge population, wrong figure on that path, penalty exposure for over-claim → High.
- **Regulatory basis:** https://www.iras.gov.sg/docs/default-source/e-tax/etax-guide-on-partial-exemption-and-input-tax-recovery-6th-edition.pdf?sfvrsn=cbbae7c6_24 (paras 4.3, 5.1, 5.2, 7.1(d)(ii))
- **Recommended fix:** Read the org classification in `generate_f5`; when it is `regulation_34_business`, use the 7.1(d)(ii) branch (numerator = taxable only) and keep the ES33 value in the denominator; pin with a test. Retain the override path for businesses not yet classified.
- **Confidence:** Verified.

### GST-03 — De Minimis is never applied to the computed Box 7, and the longer-period adjustment proposal covers only calendar-quarter filers
- **Severity:** Medium
- **Location:** apps/backend/apps/gst/services/calculation_service.py:613–649 (compute_de_minimis "DISCLOSURE ONLY, never an auto-claim"); return_service.py:1632–1659; return_service.py:4183–4419 (propose_lpa); serializers.py:~948 ("provisional": True, static)
- **Evidence:** `de_minimis_satisfied` is computed and stored but Box 7 only grows by `apportioned` (line 1637). IRAS Appendix 3 claims residual input tax in full (S$10,112.76, not the apportioned S$9,708.25) in the quarters where the De Minimis Rule is satisfied, subject to the longer-period adjustment. `propose_lpa` refuses any return whose period does not start on 1 April (`lpa_not_first_period`, 4230–4238) and any non-quarterly span (`lpa_not_quarterly`); it uses each quarter's stored `apportioned_input_tax` as "claimed" (4275) rather than the filed Box 7; and it ignores para 8.6(a) (no longer period when exempt supplies were made only in the last period of the tax year).
- **Impact:** In a De-Minisis-satisfied period the computed Box 7 under-claims (no penalty exposure, recoverable by override or within five years), and the IRAS worked-example figure differs from the platform's computed figure. The under-claim also flows into the GL: the filing posts only the derived figure to 1600. The longer-period adjustment — mandatory under para 8.10 and due in the first F5 after the tax year — has no enforcement at filing; the proposal helper is unavailable to monthly filers and to registrants whose quarters are Feb–Apr or Mar–May (tax years 1 May–30 Apr and 1 Jun–31 May per para 8.4), and misstates "claimed" whenever the filer overrode Box 7. "provisional" is a constant, not a state.
- **Regulatory basis:** IRAS Partial Exemption guide (URL above) paras 2.3(a), 2.5, 3.3, 8.2–8.10, Appendix 3; https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/claiming-gst-(input-tax)/claiming-input-tax-incurred-to-make-exempt-supplies
- **Recommended fix:** When `de_minimis_satisfied` is true, compute Box 7 as directly-attributable input tax plus the full residual pool (and exempt-attributable codes) and flag the return as provisional pending the longer-period adjustment; generalise `propose_lpa` to the three tax-year patterns and monthly periods, derive "claimed" from filed Box 7 less directly-attributable input tax, and apply para 8.6(a)/(b).
- **Confidence:** Verified for the code; Reasoned for the IRAS treatment of exempt-attributable input tax under De Minimis (the platform's tax-code model has no exempt-attributable residual code beyond TX-E/BL).

### GST-04 — Mixed-tax documents become REVIEW_REQUIRED and are excluded from the pending/overdue totals
- **Severity:** Medium
- **Location:** apps/backend/apps/peppol/services/coverage_service.py:336–435 (_supply_type), :1674–1704 (_status_and_effective), :1729–1763 (_count_status)
- **Evidence:**
  ```python
  if len(families) > 1:
      return "MIXED_REVIEW_REQUIRED"
  ...
  if row.supply_type in {"MIXED_REVIEW_REQUIRED", "UNKNOWN_REVIEW_REQUIRED"}:
      return "REVIEW_REQUIRED", effective
  ...
  if status == "REVIEW_REQUIRED":   # not counted toward pending/overdue
  ```
- **Impact:** An ordinary sales invoice carrying a standard-rated line and a zero-rated (or exempt) line is a normal document that must be transmitted in full like any other; the ledger never gives it a deadline-driven status. If it was never transmitted it reads REVIEW_REQUIRED indefinitely and never becomes OVERDUE_NEVER_SUBMITTED, so the overdue count under-reports exactly the "required documents never attempted" signal the ledger exists to give, until an operator reclassifies each such document by hand. Compliance-observability gap → Medium.
- **Regulatory basis:** IRAS "Adopting GST InvoiceNow Requirement" (2nd ed.) para 8.3 — all supply invoice data must be submitted by the earlier of the filing date and the filing due date; no tax-mix exception. https://www.iras.gov.sg/media/docs/default-source/uploadedfiles/gst/etaxguide_gst_invoicenow_requirement.pdf
- **Recommended fix:** Classify by the document's GST outcome (a document with any standard-rated component is STANDARD_RATED for coverage purposes, with the composition preserved as detail), or at minimum count MIXED_REVIEW_REQUIRED rows that pass the deadline in the overdue totals.
- **Confidence:** Verified (classification and totals exclusion read at source); whether the F5 filing gate blocks on REVIEW_REQUIRED rows was not read.

### GST-05 — No per-organisation InvoiceNow mandate start date; rows turn overdue on the F5 deadline regardless of the mandate phase
- **Severity:** Medium
- **Location:** apps/backend/apps/peppol/services/coverage_service.py:147–181 (_coverage_deadline), :485–748 (build_coverage_ledger); no occurrence of "mandate", "required_from" or "phase" in the module
- **Evidence:** `_coverage_deadline` returns `gst_return.filing_due_date` (pre-filing) or `min(filed, filing_due_date)`; nothing consults when the organisation became subject to the requirement.
- **Impact:** IRAS phases the requirement: from 1 Nov 2025 for newly incorporated companies registering voluntarily; from 1 Apr 2026 for all new voluntary registrants; from 1 Apr 2028 for new compulsory registrants and existing businesses with 2025 annual supplies ≤ S$200,000; 1 Apr 2029 ≤ S$1m; 1 Apr 2030 ≤ S$4m; 1 Apr 2031 above. An existing compulsory registrant not yet in scope shows overdue rows for every untransmitted invoice, so the signal cannot be distinguished from a real breach and the filer learns to ignore it. The brief's "1 Apr 2027" phase does not exist in the guide.
- **Regulatory basis:** IRAS InvoiceNow guide paras 2.3, 5.5–5.7 (URL above).
- **Recommended fix:** Store a per-organisation mandate start date (registration basis, incorporation date, application date, 2025 Box-4 band) and only compute deadline-driven statuses for documents dated on or after it; label earlier rows as not-yet-mandated.
- **Confidence:** Verified for the code; the phases are quoted from the 2nd-edition guide.

### GST-06 — GL postings for the apportionment adjustment are swallowed on failure and have no DB-level uniqueness
- **Severity:** Medium
- **Location:** return_service.py:3199–3257 (filing), :3350–3421 (F7 supersession), :3637–3743 (amend); apportionment_service.py:278–308 (derived formula and existence guard); database_schema.sql:4232 (non-unique `idx_journal_entry_source`)
- **Evidence:**
  ```python
  except Exception:  # noqa: BLE001 — never block a statutory filing
      declaration["apportionment_gl"] = {"posted": False, "skip_reason": "posting_error", ...}
  ```
  `directly_attributable = computed_box7 − apportioned_computed; derived_raw = filed_box7 − directly_attributable` (apportionment_service.py:300–301); the double-post guard is `JournalEntry.objects.filter(source_type="GST_APPORTIONMENT", source_id=…).exists()` and the only index on (source_type, source_id) is a plain index.
- **Impact:** The formula is right (a filed Box 7 below the directly-attributable figure yields a negative `derived_raw` and posts Cr 1600 / Dr the direct pool pro-rata; the snapshot keeps computed and reviewed values apart), the posting precedes the FILED save so the return's own window never locks itself, and the reversal on amendment and F7 supersession rides the ticketed `ledgersg.period_lock_override` pair, disarmed at block end. The gaps are in durability: a DB-level failure in the posting leaves the FILED return and GL 1600 inconsistent with no retry or work queue (only a declaration key and a log line), and the same applies to the source's reversal when an F7 files, so 1600 can carry both entries; the once-only posting relies on the application seam and the status gate, not on a constraint.
- **Regulatory basis:** IRAS Partial Exemption guide para 7.1(d) (recoverable input tax) and "How do I prepare my GST return?" Box 7 (input tax claimed must match the books); accounting-integrity expectation rather than a box rule.
- **Recommended fix:** Add a partial unique index on journal.entry(source_type, source_id) for GST_APPORTIONMENT rows; surface unposted / unreversed declarations in a reconciliation list with a retry action; keep the never-block-the-filing doctrine but make the follow-up a first-class task.
- **Confidence:** Verified.

### GST-07 — Boxes other than 6 and 7 are carried to cents; the form requires whole dollars
- **Severity:** Low
- **Location:** calculation_service.py:504–518 (every box quantized to 0.01); return_service.py:1739–1751 (snapshot at 4 dp)
- **Evidence:** `payload[box] = str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))` for all boxes. IRAS: "Enter amounts in Boxes 6 and 7 to two decimal places (including cents). For all other boxes, omit the cents and report whole-dollar amounts."
- **Impact:** The filer must round Boxes 1–5, 8 and the disclosure boxes by hand at the myTax keyboard, so the filed figures can differ from the stored declaration with no record of the rounding.
- **Regulatory basis:** https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns ("Report amounts to the correct decimal places")
- **Recommended fix:** Present a whole-dollar rendering of the non-GST boxes (ROUND_HALF_UP) alongside the exact figures and store the rendered values in the declaration.
- **Confidence:** Verified.

### GST-08 — Coverage GET without `?return_id=` targets the latest open return, which may not be the document's period
- **Severity:** Low
- **Location:** apps/backend/apps/peppol/views.py, `_get_return` (fallback `qs.exclude(status__in=["FILED","AMENDED","EXPIRED"]).order_by("-period_end").first()`)
- **Evidence:** The fallback orders by period end only; it does not consider the document or period the caller has in view.
- **Impact:** When several returns are open (the current, not-yet-ended period plus an unfiled earlier one), a declaration submitted without `return_id` lands on the newest period; the evidence is attached to the wrong return and the earlier period's ledger keeps its overdue status. The immutable-family exclusion (FILED / AMENDED / EXPIRED) is correct.
- **Regulatory basis:** IRAS InvoiceNow guide para 8.3 ("the relevant GST return" is the return covering the period of the transaction).
- **Recommended fix:** Require `return_id` for write actions, or resolve the target from the document's transaction date.
- **Confidence:** Verified.

### GST-09 — `is_reverse_charge` (and `is_residual_input_tax`) are not exposed by the tax-code API serializers
- **Severity:** Low
- **Location:** apps/backend/apps/gst/serializers.py:33–60 (TaxCodeListSerializer), :99–128 (TaxCodeDetailSerializer); no occurrence of `is_reverse_charge` anywhere in serializers.py
- **Evidence:** The field lists carry `is_gst_charged`, `is_active`, `is_system`, `is_current`, `rate_display`; the reverse-charge and residual flags are absent.
- **Impact:** API and UI consumers cannot tell RS / RS-AT from an ordinary taxed purchase code, so a filer selecting a code gets no signal that the line self-accounts output tax or feeds the residual pool.
- **Regulatory basis:** IRAS "GST: Reverse Charge" §11.1.1 (the boxes the code drives).
- **Recommended fix:** Add `is_reverse_charge`, `is_residual_input_tax`, `is_reg33_exempt`, `f5_supply_box`, `f5_purchase_box`, `f5_tax_box` to both serializers.
- **Confidence:** Verified.

### GST-10 — Error-handling inventory: broad excepts, lock check outside the atomic block, no float arithmetic
- **Severity:** Low
- **Location:** return_service.py:1803, 3238, 3407, 3441, 3484, 3734; serializers.py:1164; apps/backend/apps/journal/services/journal_service.py:324–328; apps/backend/apps/gst/services/period_lock.py:64–95
- **Evidence:** `except Exception` at 1803 and 3441 log and re-raise (coverage ledger — correct); at 3238, 3407 and 3734 the failure is swallowed into a declaration key (see GST-06); at 3484 only the dashboard cache is skipped (harmless). `assert_not_gst_locked` runs before `transaction.atomic()` in `create_entry`. `grep` for `float(`, `FloatField`, `/ 100.0`, `* 100.0` across apps/gst, the coverage service and the journal service returns nothing.
- **Impact:** The lock check is a read followed by a write in a separate block, so a concurrent filing between the two is caught only by the DB trigger `core.enforce_gst_period_lock` (which exists) — defence-in-depth, not a defect. No Decimal/float defects found. The de minimis helper returns False when there are no exempt supplies (harmless: no apportionment is needed).
- **Regulatory basis:** n/a
- **Recommended fix:** Move the lock check inside the atomic block; narrow the three swallows to the typed refusals and let unexpected errors roll the filing back or enqueue the retry.
- **Confidence:** Verified.

### GST-11 — Verified correct against IRAS (no action)
- **Severity:** Informational
- **Location:** calculation_service.py:440–473, 581–649; return_service.py:1533–1580, 2649–2718, 3932–3967; coverage_service.py:147–181, 438–483; database_schema.sql:2924–2930, 1042, 3809
- **Evidence and verdicts:**
  - Reverse charge: a 400.00 RS line at 9% gives Box 14 (the RC value box) += 400, Box 1 += 400, Box 5 += 400, Box 6 += 36; Box 7 += 36 only for RS-AT (claimable) — the seeded RS is `is_claimable = FALSE, is_residual_input_tax = TRUE` (schema 4674–4677), so its 36 joins the residual pool and enters Box 7 only through the apportionment rate. IRAS: value in Box 1, Box 5 and the RC box; output tax Box 6; claimable input tax Box 7 — matches. The RC value is excluded from the apportionment numerator and denominator (`taxable = box1 − rc − marketplace + box2`) and from the De Minimis taxable base — matches note N1 / footnote 3.
  - Standard method: numerator and denominator as paras 7.1(d)(i)/(ii) with notes N1–N3; ratio rounded to the nearest whole percent; the Regulation 35 Test uses the N1-excluded taxable base. Worked check with IRAS Appendix 2: taxable 1,000,000 (RC 3,000 excluded), reg-33 exempt 15,000, other exempt 50,000 → Reg 35 passed (4.69%), rate 95%, residual 700 → S$665 claimable, as in the guide.
  - De Minimis: average ≤ S$40,000 per month and ≤ 5% of taxable (N1-excluded) plus exempt — matches regulation 28 as stated by IRAS. The brief's S$20,000 figure is not the rule.
  - F5 due date: last day of the month following the period end for MONTHLY and QUARTERLY — matches IRAS examples (1–31 Jul 2023 → 31 Aug 2023; 1 Jul–30 Sep 2023 → 31 Oct 2023).
  - InvoiceNow deadline: `_coverage_deadline` = filing due date pre-filing, `min(filed_at, filing_due_date)` post-filing — this is exactly para 8.3 of the 2nd-edition guide (earlier of the filing date and the filing due date); the guide has no 30-day arm, so dropping one does not understate overdue rows.
  - Automatic exclusions: OS / OP / NA documents and pure reverse-charge documents are excluded with a stated basis; a reverse-charge line beside another family stays review-required rather than being auto-excluded.
  - Immutability and F7: FILED/AMENDED refuse recompute (ImmutabilityError `return_filed_immutable`) with the DB trigger `trg_gst_return_statutory_immutable` as backstop; F7 requires a reason, step-up, is due 14 days after the request, one ACTIVE F7 per period (`uq_gst_return_f7_active`), stale sources refused, the source is stamped AMENDED and its apportionment entry reversed in the same transaction, `no_entry_to_reverse` is a typed skip; the filing declaration (with supersession and reversal evidence) is set before the single FILED save, so a fresh read returns it.
- **Regulatory basis:** URLs in GST-01, GST-03 and the IRAS InvoiceNow guide.
- **Confidence:** Verified.

### GST-12 — Tax-code master data (table above); ZP / ME / EP / OP box mapping not read
- **Severity:** Informational
- **Location:** database_schema.sql:4452–4702, 4674–4677, 8175–8200
- **Evidence:** See the table. TX-E and BL carry `f5_purchase_box = NULL` (schema 4548–4552: disallowed-expense purchases are excluded from Box 5 per the IRAS Box 5 "Exclude" list — correct).
- **Impact:** No mis-seeded code found. The Box 5 / Box 7 columns of ZP, ME, EP and OP were only seen in the display-order map and were not checked against the seed rows; ME (Major Exporter Scheme import, GST suspended) must not feed Box 7 and IRAS requires its value in Box 5 and Box 9.
- **Regulatory basis:** https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns (Box 5, Box 9)
- **Recommended fix:** Confirm the four codes' box columns with one query; add a seed test pinning every code's (supply_box, purchase_box, tax_box, is_claimable) tuple.
- **Confidence:** Verified for the codes listed with line numbers; Assumed for ZP / ME / EP / OP.

## Sources consulted (IRAS, fetched 2027-01-02)
- Completing GST returns (F5/F8) — https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns
- How do I prepare my GST return? (12th ed., 29 Dec 2026) — https://www.iras.gov.sg/docs/default-source/e-tax/etaxguide_gst_how-do-i-prepare-my-gst-return.pdf?sfvrsn=535a7393_117
- GST: Reverse Charge (11th ed., 29 Dec 2026) — https://www.iras.gov.sg/docs/default-source/e-tax/gst-taxing-imported-services-by-way-of-reverse-charge-(2nd-edition).pdf?sfvrsn=64fc1f4a_58
- GST: Partial Exemption and Input Tax Recovery (10th ed., 29 Dec 2026) — https://www.iras.gov.sg/docs/default-source/e-tax/etax-guide-on-partial-exemption-and-input-tax-recovery-6th-edition.pdf?sfvrsn=cbbae7c6_24
- Claiming input tax incurred to make exempt supplies (updated 7 Aug 2026) — https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/claiming-gst-(input-tax)/claiming-input-tax-incurred-to-make-exempt-supplies
- Adopting GST InvoiceNow Requirement for GST-registered Businesses (2nd ed., 9 Mar 2026) — https://www.iras.gov.sg/media/docs/default-source/uploadedfiles/gst/etaxguide_gst_invoicenow_requirement.pdf
- Not reachable: sso.agc.gov.sg (GST (General) Regulations text); regulation numbers are taken from the IRAS guides' own citations.

# GSTA-03 — the De Minimis Box-7 treatment and the LPA coverage: the ruling baseline

> **Status:** BASELINE LANDED (P353, session 711) — **the ruling stays the tax owner's.**
> The register row: 2027-01-02_1 GSTA-03 (Medium) — "De Minimis is never applied to the computed Box 7, and the longer-period adjustment proposal covers only calendar-quarter filers."
> The freeze pins: `tests/security/test_gsta03_ruling_freeze_p353.py` (the current state pinned so the ruling is a deliberate change, never drift).

## 1. The verified mechanics at HEAD

| Piece | Site | The current behavior |
|---|---|---|
| The De Minimis test | `calculation_service.py:620` (`compute_de_minimis`) | **DISCLOSURE ONLY, never an auto-claim** — the flag is computed (the monthly-average ≤ S$40,000 exempt AND the ≤ 5% ratio arms) and stored, but the computed Box 7 never grows by it |
| The Box-7 application | `return_service.py:1637` | `box7_input_tax_claimable += apportioned` — the APPORTIONED residual only; the De Minimis flag stores (`:1654`), discloses (`"de_minimis_satisfied"` in the serializer's apportionment block), and drives nothing |
| The LPA surface | `return_service.py:4183` (`propose_lpa`) | rides ONLY the Apr-Jun quarter (`lpa_not_first_period`); any non-quarterly span is typed-refused (`lpa_not_quarterly`) |
| The LPA claimed sum | `return_service.py:4263` | `a_claimed += q.apportioned_input_tax or zero` — the STORED apportionment per quarter, **override-blind** (a filer who overrode Box 7 up or down is misstated) |
| The para-8.6 arm | absent | no 8.6(a) check (the no-longer-period case: exempt supplies made only in the last period of the tax year) |
| The provisional flag | `serializers.py:~955` | `"provisional": True` — a CONSTANT, not a state (it never reads `de_minimis_satisfied`) |

## 2. The concrete figures (the delegated audit's Appendix-3 pair, from the IRAS guide's own worked example)

In a De-Minimis-satisfied quarter the guide's Appendix 3 claims the residual
input tax in FULL — **S$10,112.76** — where the platform's computed Box 7
grows by the apportioned figure only — **S$9,708.25**. The shape is an
**UNDER-claim of S$404.51 in the satisfied quarter**:

- No penalty exposure (an under-claim never draws a penalty; the filer
  recovers by override or within the five-year amendment window).
- The under-claim flows into the GL: the filing posts only the derived figure
  to account 1600.
- The mandatory longer-period adjustment (para 8.10, due in the first F5
  after the tax year) is the guide's own corrective — the full-claim quarter
  and the LPA true-up are one statutory design, not two.

## 3. The coverage gaps (who has no LPA surface today)

The IRAS guide's para 8.4 tax-year table names three cycles:

| Cycle | The tax year | The first F5 after it | The platform today |
|---|---|---|---|
| Calendar quarters (row 1) | 1 Apr – 31 Mar | Apr–Jun quarter | **served** (`propose_lpa`) |
| 1 May – 30 Apr filers (row 2) | quarters Feb–Apr etc. | May–Jul quarter | **refused** (`lpa_not_first_period`) |
| 1 Jun – 31 May filers (row 3) | quarters Mar–May etc. | Jun–Aug quarter | **refused** (`lpa_not_first_period`) |
| Monthly filers | per para 8.4's monthly row | the month after the tax year | **refused** (`lpa_not_quarterly`) |

Plus: the claimed sum ignores Box-7 overrides; the 8.6(a) no-adjustment case
(exempt supplies only in the last period) is unhandled; `"provisional"` is a
constant that never reflects the flag it names.

## 4. The blast radius (verified — what a ruling change must move)

1. **The Box-7 application** (`return_service.py:1637`): a full-claim ruling
   adds the De-Minimis branch (residual in full when satisfied), the
   box8/18/20 derivations recompute after it (the existing chain), and the GL
   posting follows the derived figure automatically.
2. **The `compute_de_minimis` docstring + the p156-family pins**: the
   disclosure-only contract text; the LPA test family's pinned verdicts
   (`test_lpa_proposal_p156.py` — the exact-numbers, verdict, and
   refusal rows).
3. **The LPA guards** (`:4224-4241`): the three-cycle + monthly
   generalisation replaces the Apr-only guard; the claimed derivation reads
   the FILED Box 7 less the directly-attributable slice; the 8.6(a) arm adds.
4. **The `"provisional"` constant** → a state reading `de_minimis_satisfied`.
5. **Unaffected** (verified): the live harness (its 87% standard-method row
   has no De-Minimis satisfaction — `de_minimis_satisfied: false` in the
   live payload); the e2e journeys; GSTA-02's numerator split (an orthogonal
   axis — both rulings compose).

## 5. The options

- **(a) Apply the guide's Appendix-3 treatment** (the delegated audit's recommendation): in a satisfied quarter the computed Box 7 claims the residual in full, flagged provisional pending the LPA. Cost: the Box-7 branch + the provisional flag + the p156 re-pins; benefit: the computed figure matches the guide's own worked example; the LPA true-up then nets the year (the guide's design).
- **(b) Keep disclosure-only** (the current doctrine): the operator overrides Box 7 in a satisfied quarter through the REVIEWED path. Zero code change; the residual risk is the un-guided filer under-claiming (recoverable, no penalty).
- **(c) The coverage-only fix**: leave the De Minimis doctrine; generalise the LPA surface (the three cycles + monthly, the filed-Box-7 claimed derivation, the 8.6(a) arm, the provisional state) so the guide's mandatory true-up is served for every filer. The narrowest correctness gap closed; the computed-figure divergence stays.

## 6. The recommendation

**(a) + (c) together** — they are the two halves of one statutory design (the
full-claim quarter and the LPA true-up); landing (a) alone widens the
divergence the LPA then corrects, and landing (c) alone leaves the computed
figure mismatched to the guide. The ruling wave's shape, if chosen: the
Box-7 branch + the LPA generalisation in one changeset, the p156 family
re-aimed, the freeze gate flipped to the new contracts, RED observed on
exactly the new rows before the fixes.

**The ruling stays the tax owner's.**

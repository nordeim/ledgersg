# GSTA-02 — the regulation-34 numerator: the ruling baseline

> **Status:** BASELINE LANDED (P352, session 709) — **the ruling stays the tax owner's.**
> The register row: 2027-01-02_1 GSTA-02 (High) — "Regulation 34 business classification is disclosure-only; the compute still applies the regulation-33 numerator and overstates Box 7 for those businesses."
> The freeze pins: `tests/security/test_gsta02_ruling_freeze_p352.py` (the current state pinned so the ruling is a deliberate change, never drift).

## 1. The verified mechanics at HEAD

| Piece | Site | The current behavior |
|---|---|---|
| The policy key | `org_policy_service.py` (`gst_org_classification`: `"standard"` \| `"regulation_34_business"`; the standard default when unset/corrupt) | an org-managed fact |
| The compute | `return_service.py:1564-1577` (`generate_f5`) | **never reads the classification** — the reg35-satisfied branch adds ES33 to the numerator for EVERY org: `numerator_basis = taxable + exempt_reg33` |
| The annual mirror | `return_service.py:4295-4310` (`propose_lpa`) | the same reg33 split at the annual basis: `annual_numerator = a_taxable + a_reg33` |
| The disclosure | `serializers.py:955-975` | `org_classification` + `reg34_caveat` (the live notice for a classified org instructs the REVIEWED box-override path) |
| The doctrine pin | `test_org_classification_disclosure_p157.py:150` | `"DISCLOSURE-ONLY: the classification never moves the compute"` — the recovery rate and both bases are asserted IDENTICAL under the two classifications |

The delegated GST audit's regulatory basis (the 6th-edition IRAS e-Tax Guide
"GST: Partial Exemption and Input Tax Recovery", paras 4.3, 5.1, 5.2, 7.1(d)(ii)):
regulation 33 does not apply to banks, insurers, moneylenders, pawnbrokers, debt
factors, unit trusts and digital-payment-token traders — for those businesses
the 7.1(d)(ii) branch applies (numerator = taxable supplies alone; the ES33
value stays in the denominator).

## 2. The concrete delta (the P156/P157 fixture, verified at HEAD)

The substrate: taxable 100,000 (SR) + ES33 10,000 + non-reg33 exempt 3,000 +
residual input tax pool 450. The reg35 test passes (3,000 ≤ 5% × 113,000).

| Figure | The current compute (any org) | option (b) — 7.1(d)(ii), a reg-34 org |
|---|---|---|
| numerator | 110,000 (taxable + ES33) | **100,000** (taxable only) |
| exempt basis (denominator side) | 3,000 (exempt − ES33) | **13,000** (all exempt stays) |
| denominator | 113,000 | 113,000 (unchanged) |
| recovery rate | **97%** (110/113, whole-percent half-up) | **88%** (100/113) |
| apportioned input tax | **436.50** (450 × 97%) | **396.00** (450 × 88%) |

**The materiality: a 9-point recovery-rate reduction on the same figures** —
the current compute over-claims the residual pool for a regulation-34 business
by 40.50 in this fixture (a proportional overstatement at any pool size).
The over-claim can reach the statutory record review-free: a computed return
with no box overrides files without review (the delegated audit's High
rationale).

## 3. The blast radius (verified — what an option-(b) change must move)

1. **The compute branch** — `return_service.py:1569` (`numerator_basis = taxable + exempt_reg33` under `if reg35_satisfied:`): gains the classification guard; for a reg-34 org the branch is bypassed (numerator = taxable, all exempt in the denominator — the reg35 FLAG may stay as a factual disclosure, but it no longer drives the numerator for a reg-34 org).
2. **The LPA annual mirror** — `return_service.py:4300`: the same split, moved IN-STEP (a compute-only change leaves `propose_lpa` computing the annual recovery under the wrong numerator for a reg-34 business).
3. **The doctrine pin** — `test_org_classification_disclosure_p157.py::test_the_classification_is_disclosure_only`: flips from the identity assertions to the two-branch expectations.
4. **The freeze gate** — `test_gsta02_ruling_freeze_p352.py` row 1 flips to the branch contract (its failure message already names this document).
5. **The caveat copy** — `serializers.py`'s live notice softens from "Override Box 7 through the REVIEWED box-override path instead" (the remedy) to the belt-and-braces note (the override path remains for the edge cases).
6. **Unaffected** (verified): the live harness's 87% standard-method row (a standard org with no ES33); the e2e journeys (no reg-34 org); the p156 ES33 split tests (they pin the standard-org behavior, unchanged).

## 4. The options

- **(a) Keep the P156 doctrine (disclosure-only).** Zero code change; the reg-34 operator overrides Box 7 at every filing (the caveat instructs them to). The residual risk is the un-guided filer: the computed figure is the default, and a plain filing needs no review.
- **(b) The 7.1(d)(ii) branch (the delegated audit's recommendation).** The compute honors the org-managed classification automatically — the same trust class as `gst_registered`, which already drives the compute. Cost: the two sites + the doctrine-pin flip + the caveat copy; and the classification becomes a compute input (a mis-set policy key now moves money — the P156 caution was exactly this, and the write surface stays the operator-gated `set_policy` seam it already is).
- **(c) Compute-both + disclose-both.** The payload carries both figures and an "which applies" marker; the filer/reviewer picks at review time. The most honest boundary treatment; the most surface area (the serializer, the UI, the review gate all grow a lane).

## 5. The recommendation

**(b)** — it is what the guide prescribes for businesses so classified, the
classification is already an operator-managed policy fact (not filer-supplied
input), and the change is one guarded branch with the LPA mirror. The ruling
wave's shape, if (b) is chosen: the guarded branch + the LPA mirror in one
changeset, the doctrine pin re-aimed, the freeze gate flipped to the branch
contract, the caveat copy updated, RED observed on exactly the new branch rows
before the fix.

**The ruling stays the tax owner's.**

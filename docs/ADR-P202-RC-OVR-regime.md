# ADR-P202 — The reverse-charge (RC) and overseas-vendor-registration (OVR) regimes: the design contract

- **Status:** Accepted (2026-12-13, the P202 cycle — the standing register's named deliverable: "the RC/OVR regime implementation — needs its own ADR"). **IMPLEMENTED at P203** (2026-12-13 — schema rung v1.2.60 ADD COLUMN ONLY ×2, the regime monitors, the regime-aware turnover-status dispatch, the banner's class copy, the API guide 3.99.10; the execution contract's step 1 — the box-mapping gate — verified against the IRAS e-Tax Guide *GST: Reverse Charge* (10th ed.) §11.1.1/§11.2 at implementation time, cited in `docs/REMEDIATION_PLAN_2026-12-13_P203.md` §0a and the P203 Addendum)
- **Deciders:** The owner + the P202 sprint (the P201 forward register's own row; the P182 ADR's out-of-scope note made user-visible at P199 as copy-only disclosure)
- **Context:** `docs/REMEDIATION_PLAN_2026-12-13_P202.md` §1 Leg E · `docs/ADR-P182-registration-monitor-statutory-basis.md` (the monitor's DOMESTIC basis — the adjacent regimes this ADR scopes) · the P199 disclosure copy (the turnover banner's honest boundary)
- **Supersedes:** Nothing — the P182 ADR explicitly registered these regimes as out of its scope; the P199 user-visible copy named them as assessing separately. This ADR is the design contract the P203+ implementation executes against.

## The decision (design only — NO code moves in P202)

LedgerSG will model the RC and OVR regimes as **separate registration classes on the organisation**, never as flavours of the domestic S$1M registration the P182 monitor already assesses. The two regimes and the domestic class are three DIFFERENT statutory questions with different thresholds, different assessable bases, and different return treatments; conflating them was the exact defect the P182 ADR's out-of-scope note named.

### 1. The statutory basis (citable, re-verified 2026-12-13)

**Reverse charge (RC)** — the imported-services self-accounting regime. A person NOT liable for ordinary GST registration who procures services from overseas suppliers must register under RC when the imported-services value **exceeds S$1 million in a 12-month period** (IRAS's own threshold language, re-verified against the IRAS GST e-Tax guides this cycle), and must then **self-account output tax on the imported services as if registered**, claiming the corresponding input tax in the same return. The assessor is the IMPORTED-SERVICES value — not total turnover, not taxable supplies; the P182 monitor's calendar-year S$1M test is a different question on a different basis.

**Overseas vendor registration (OVR)** — the remote-supplies B2C regime. An overseas supplier of remote services and/or imported low-value goods (LVG) to Singapore consumers must register under OVR when its **global turnover exceeds S$1M** AND its **B2C supplies of remote services/LVG to Singapore exceed S$100K** in a 12-month period, and then charges GST on those B2C supplies as if domestically registered. The assessor is the B2C remote-supplies slice — never the whole-organisation turnover the domestic monitor reads.

**The box-mapping verification gate (the implementation-time prerequisite).** The RC self-accounted output tax and its input-tax claim land in specific F5 boxes (third-party guides name the Box-1/Box-7/Box-12 family; IRAS's own e-Tax Guide "GST: Reverse Charge" is the authority). The P203 implementation MUST verify the exact box mapping against the current IRAS e-Tax Guide before any compute row lands — **the mapping is cited-then-coded, never invented** (the refusal-to-invent doctrine the P182 ADR established for the forecast basis; the same rule for statutory constants).

### 2. The model (the P203 schema shape — sketch, not rung)

- `core.organisation` gains a **registration-regime vocabulary** (the DDL's CHECK style, the P182 precedent): `NONE` (the default — today's posture), `DOMESTIC` (the existing S$1M liability the P182 monitor watches), `RC`, `OVR`. An organisation holds AT MOST ONE regime class in this first cut — a business both RC-liable and OVR-liable is the multi-regime tail, registered forward, not designed by guesswork here.
- The RC assessable: an **imported-services document class** (a purchase-typed document whose counterparty carries no SG GST registration, flagged imported-services) feeding a rolling-12-month value read — the SAME window mechanics the P182 monitor already owns (the calendar-year + rolling pair), on a different basis table.
- The OVR assessable: the B2C remote-services/LVG slice of SALES documents (the customer's SG-consumer class + the remote/LVG flags on the document/line), with the global-turnover S$1M read disclosed but operator-declared (the P182 evidenced-forecast doctrine verbatim: LedgerSG never invents the global figure it cannot see).
- The **F5 compute consumes the regime**, never the reverse: an RC org's self-accounted rows render in the verified boxes at compute time; an OVR org's B2C supplies render as standard-rated domestic supplies (that IS the OVR mechanism). The F5/F8 arithmetic itself (the boxes' derivation) is untouched — the regime only changes WHAT feeds the boxes.
- The **turnover banner's copy closes its own loop**: the P199 disclosure named the two regimes as "assess separately"; once the regime classes exist, the banner names the org's OWN regime class and the monitor for THAT class (the honest boundary collapses into a real surface).

### 3. Alternatives considered

- **Fold RC/OVR into the domestic monitor** — rejected: different thresholds (S$1M calendar-year domestic vs S$1M imported-services rolling vs S$100K SG B2C), different bases, different remedies; the P182 ADR's own out-of-scope note is the precedent.
- **Copy-only forever** (the P199 posture) — rejected by the standing register: the disclosure is honest but the platform cannot help an RC-liable operator assess the liability it warns about.
- **Full multi-regime matrix now** — rejected: the first cut is one regime per organisation; the both-regimes tail is measured demand away (the YAGNI doctrine the P182 forecast row applied).

## Out of scope (registered, not decided here)

- The multi-regime organisation (RC + OVR simultaneously) — the tail, registered forward.
- The OVR payee-side B2B imports (the payers' VAT) — the buyer-side remote-service records are the counterparty's books, not LedgerSG's.
- IRAS submission of the RC/OVR return forms themselves — the platform computes and files the F5; the myTax Portal integration is the P154 ADR's own family.
- The box-mapping constants — cited from the IRAS e-Tax Guide at implementation time (the verification gate above), never written here.

## The P203 execution contract

1. Verify the box mapping against the current IRAS e-Tax Guide (the gate; cite the guide).
2. The schema rung: the regime vocabulary + the assessable tables (ADDITIVE-ONLY, the census count moves once and only then).
3. The RC compute rows + the OVR slice reads (TDD, RED-first, the house shape).
4. The banner's regime-aware copy + the API guide's regime sections (3.99.10+).

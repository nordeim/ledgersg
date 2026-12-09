# ADR — the IRAS myTax submission integration (audit 2's H-02, the medium-term evaluation)

**ADR number:** P154-ADR-01
**Date:** 2026-12-09 (session 318 / the P154 sprint)
**Status:** DEFERRED — the decision, its evidence, and the reopen conditions
**Status date:** 2026-12-09
**Supersedes:** the P151 plan's H-02 short-term disposition (the structured filing declaration + the checklist — landed, unchanged)

---

## 1. Context

Audit report 2 (`docs/Independent_Code_Review_Audit_Report_2026-12-09_2.md`, H-02, High) found
that LedgerSG's "FILED" record is a self-attested transcription state: the platform prepares
figures and records the operator's myTax confirmation, but nothing submits to IRAS and the
recommended medium-term evaluation was *"evaluate IRAS myTax API/data-exchange options and record
the decision in an ADR."*

The short-term legs have landed (verified):

- **P151** — the structured `filing_declaration` JSONB (the 21 boxes as filed, the computed
  snapshot + its SHA-256, the overrides trail, the amendments array) replacing the free-text
  evidence, plus the myTax transcription checklist in the filing dialog;
- **P153** — the F7 assistance view (the live subledger proposal against the FILED source) and
  the `f7_proposal` confirm trail.

The boundary is disclosed everywhere the filing state is surfaced (the dialog copy "LedgerSG
does not submit to IRAS", the API guide's filing rows, the README's known-limitations posture).

## 2. The evaluated options

### Option A — integrate the IRAS Corppass-gateway submission APIs (the "submit-from-LedgerSG" path)

**Verified against the IRAS API Developer Portal this session** (the product page
`https://apiservices.iras.gov.sg/iras/devportal/product/12693`, fetched 2026-12-09):

| Endpoint | Mode | Purpose |
|---|---|---|
| `POST /submitF5F8ReturnCorpPass` (File GST Return — GST F5 and F8) | online | final + ordinary GST returns |
| `POST /submitF5ReturnCorpPass` (Submission of GST Return — GST F5) | offline | the queued F5 submission shape |
| `POST /submitF7ReturnCorpPass` (Edit Past GST Return — GST F7) | online | the error-correction vehicle |
| `POST /submitTransactionListingCorpPass` | offline | the GST transaction listing |

Portal facts: the "GST Submission Plan" is rate-limited at 3,500 calls/hour; subscription is
required (the plans are locked — a developer sign-in and an IRAS-side approval is part of the
onboarding); the caller identity rides the Corppass gateway (the filing entity authorises the
acting party in Corppass — the same authorisation model IRAS documents for tax agents filing on
a business's behalf on the "Overview of GST e-Filing Process" page).

**Pros:** closes the transcription gap end-to-end; the submission receipt becomes a first-class
`filing_declaration` key (cryptographic evidence of what IRAS accepted, not a screenshot).

**Cons / blockers:**
1. the subscription onboarding is an organisational process (the developer portal account, the
   plan approval) that this codebase cannot self-serve;
2. the Corppass entity-authorisation UX: each filing organisation must authorise LedgerSG (or
   the operator's Corppass partner identity) to act for it — a product-level onboarding surface
   with its own failure and support modes;
3. credential custody: the gateway credentials are filing-capable secrets — their storage needs
   the P132 AP-secret treatment (envelope encryption, rotation windows, boot gates) extended to
   a class of credentials whose misuse files statutory returns;
4. the compliance obligations of the Terms of Use (rate limits, data handling) need a product
   review, and the sandbox/test environment story for the portal was not verifiable from the
   public page this session.

### Option B — keep record-then-transcribe (the landed posture)

The P151/P153 declaration + checklist + disclosure, with no submission seam.

**Pros:** already landed, tested, and honest; zero new secret-custody or onboarding surface.

**Cons:** the transcription error class remains (the operator mistypes a figure into myTax);
the audit trail's receipt evidence stays operator-attested.

### Option C — the assisted-transcription middle (partial)

Ship the myTax deep-link + figure-clipboard affordances (open the myTax form pre-referenced,
copy the boxes in the myTax order) without the submission API.

**Assessment:** a UX nicety that does not change the evidence class (still self-attested);
register as a low-cost rider candidate, not a substitute for the ADR decision.

## 3. The decision

**DEFER Option A; keep Option B as the documented posture; revisit on the reopen conditions.**

Rationale: the statutory computation core, the immutability discipline, the structured
declaration, and the disclosure boundary are the load-bearing correctness surfaces, and they
are landed and green. Option A's blockers (1)-(3) are organisational and security-custody work
that would be premature without an IRAS-side onboarding partner and a sandbox environment;
building the seam now would violate the smallest-correct-increment doctrine with a credential
class this codebase has never carried (filing-capable gateway secrets).

## 4. The reopen conditions (any one reopens the evaluation)

1. An IRAS developer-portal subscription is granted (the plan unlocks for the project);
2. A sandbox/test environment for the submission family becomes verifiable;
3. A design for per-org Corppass authorisation UX exists (the operator-facing flow that grants
   LedgerSG the acting-party right);
4. The credential-custody design (the P132 AP-secret pattern extended to filing-capable
   secrets) is written and reviewed.

## 5. What must NOT change while this ADR stands

- The filing dialog's boundary copy ("LedgerSG does not submit to IRAS") and the checklist;
- The `filing_declaration`'s receipt shape (the myTax confirmation is the operator's
  transcription evidence — additive keys only if the integration ever lands);
- The API guide's filing-section boundary notes.

Any change to these surfaces requires superseding this ADR.

## 6. References

- IRAS API Developer Portal — Submission of GST Returns (CorpPass)-apigw product page:
  `https://apiservices.iras.gov.sg/iras/devportal/product/12693` (fetched 2026-12-09 — the
  four endpoints, the 3,500/hour rate limit, the locked GST Submission Plan)
- IRAS — Overview of GST e-Filing Process (the Corppass third-party authorisation model):
  `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/overview-of-gst-e-filing-process`
- Audit report 2, H-02 (`docs/Independent_Code_Review_Audit_Report_2026-12-09_2.md`)
- The P151 landing (the structured declaration): `docs/REMEDIATION_PLAN_2026-12-09_P151.md`

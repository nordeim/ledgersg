# Remediation Plan — P129: the Peppol identity single-sourcing + the full tax-invoice completeness gate (audit 2's H-01 code half + audit 1's F-03)

> **Date:** 2026-12-08 · **Sprint:** P129 · **Session:** 272
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree; re-validated
> finding-by-finding in the P128 plan's §0 ledger). This sprint executes the
> P128 §4 forward register's **first item** — the two strongest remaining
> single-sprint legs:
>
> - **Audit 2's H-01 (High) — the code half.** "Both generator and mapper
>   pin `PROFILE_ID = "urn:peppol:bis:billing"` as a server-side constant,
>   while every checked-in caller fixture feeds
>   `profile_id = "urn:peppol:pint:billing-1@sg-1"` … The generator
>   deliberately ignores the caller's dict (P106 pin), so emitted ProfileID
>   is BIS even when the payload says PINT-SG. CustomizationID passes
>   through, so documents can carry a PINT-SG CustomizationID beside a BIS
>   ProfileID." The audit's fix: "reconcile to the primary IMDA/Peppol
>   PINT-SG source in ONE shared constant, align generator + mapper, gate
>   XML-element equality with a parsing test." The **live sandbox
>   `DELIVERED` receipt** half needs a daemon/network-equipped host — it
>   stays explicitly deferred (the P128 §4 register's own carve-out).
> - **Audit 1's F-03 (Medium).** "`approve_document` has NO customer
>   name/address completeness gate for full tax invoices > S$1,000 (IRAS
>   'Invoicing Customers': full tax invoice must carry customer name AND
>   address; simplified only ≤ S$1,000)." The audit's fix: "At
>   `approve_document` for `SALES_INVOICE` where `org.gst_registered` and
>   `total_incl > 1000`, require `contact.name` and an address, with a
>   typed 400; add tests for the threshold boundary (1000.00 vs 1000.01)."
>
> **Primary-source verification (this session, fetched live before the
> plan was written):** the canonical Singapore PINT-SG pair is
> **CustomizationID = `urn:peppol:pint:billing-1@sg-1`, ProfileID =
> `urn:peppol:bis:billing`** — confirmed by (a) IRAS's own e-Tax guide
> on the GST InvoiceNow requirement ("For PINT SG: urn:peppol:bis:billing.
> (Auto-populated by software)"), (b) IRAS API Services Interface
> Specifications (the sample UBL carries
> `<cbc:CustomizationID>urn:peppol:pint:billing-1@sg-1</…>` +
> `<cbc:ProfileID>urn:peppol:bis:billing</…>`), and (c) IMDA's InvoiceNow
> TX2 data-specification annex. The repo's VALUES were already correct
> (the P95 pin + the P119 gate); the H-01 defects that remain are the
> **two-file duplication** of the constant, the **fixture inconsistency**
> (12+ test fixtures feed the CustomizationID value in the profile_id
> slot), and the **missing XML-element equality gate** (the existing
> `:149` assertion is substring containment, satisfied via the
> CustomizationID passthrough — the audit's own "weak gate" observation).
>
> **Baseline reproduced before any change (this session, survived-sandbox
> shape — PG 17 + both DBs + Redis + venv + node_modules + chromium all
> survived the recycle; only the servers were restarted):** backend
> **2099** (54.31s) · vitest **930/930** · tsc **0** · eslint **0 errors /
> 0 warnings** · mobile-nav **17/17 — the EIGHTY-FOURTH consecutive
> verdict: NO TailwindCSS v4 bug** · mypy ratchet **684≤823** · env sweep
> **zero drift**. Both dev servers up (backend :8000 login 200, web :3000
> 307) against the canonical substrate BEFORE this plan was executed.

## 0. The validation ledger (this session's re-validation of the two 2026-12-08 audits at the P128 tree)

The P128 plan's §0 ledger re-validated both audits finding-by-finding at
the P127 tree; this session re-checked the P129-relevant rows against the
P128 tree (HEAD `b26a9e27` + the session-log commits) before planning:

| ID | Sev | Status at P128 | This session's re-validation |
|---|---|---|---|
| audit 2 H-01 | High | OPEN (code half this sprint) | `xml_generator_service.py:48` pins `PROFILE_ID = "urn:peppol:bis:billing"` with the "duplicated deliberately" P106 comment; `xml_mapping_service.py:69` pins the same value with the rulebook citations; `tests/peppol/test_pint_sg_identity_p119.py` gates the values (correct per this session's primary-source fetches). The remaining defects: the duplicated constant (two files), 12+ fixtures feeding `"profile_id": "urn:peppol:pint:billing-1@sg-1"` (the CustomizationID value in the ProfileID slot — grep-verified this session), and no parsing-based XML-element equality gate (`test_xml_generator_service.py:149` asserts substring containment only). Confirmed. |
| audit 1 F-03 | Medium | OPEN — this sprint | `_validate_gst_registration` (document_service.py:777) checks ONLY the supplier's registration window; `approve_document` (:1000) has no customer-completeness gate; `Contact.address_line_1` is `blank=True` (contact.py:52); the PDF prints `address_line_1|default:""`. `total_amount` (NUMERIC(19,4)) is the total incl. GST; the house `common.exceptions.ValidationError` maps to HTTP 400. Confirmed. |
| audit 1 F-01/F-04/F-06, audit 2 M-*, H-02, H-03 | — | unchanged from the P128 §4 register | Not re-litigated — the P128 §0 ledger holds; the forward register order stands. |

## 1. The design (the legs, TDD RED-first)

### A. The Peppol identity single-sourcing (audit 2's H-01 code half)

**A1 — the shared constant module.** A new
`apps/peppol/peppol_profiles.py` module carries the canonical pair —
`PROFILE_ID = "urn:peppol:bis:billing"`, `CUSTOMIZATION_ID =
"urn:peppol:pint:billing-1@sg-1"` — with the primary-source citations
(IRAS e-Tax guide, IRAS API spec, IMDA TX2 annex, the OpenPeppol PINT-SG
rulebook). BOTH services import from it: the generator keeps its P106
"no mapping-layer import" posture (now it depends on a leaf constants
module — no service-to-service coupling at all), and the mapper's
dict-emission reads the same constant. ONE source of truth; the
two-site disagreement the audit caught becomes structurally
impossible.

**A2 — the generator honours it (unchanged posture).** The generator
still emits `ProfileID` from the server-side pin, never the caller's
dict (the P106 security posture — a hand-built mapped_data cannot
downgrade the document). The value now flows from the shared module.

**A3 — the XML-element equality gate (the parsing test the audit
prescribed).** A NEW test file
`tests/peppol/test_peppol_profile_identity_p129.py`:
- the **single-sourcing gate** — `XMLGeneratorService.PROFILE_ID` and
  `XMLMappingService.PROFILE_ID` are (identity-) the shared module's
  constants, and the module file exists exactly once in the tree;
- the **parsed-XML element equality** — generate a minimal invoice AND
  a minimal credit note, parse with `lxml.etree`, and assert the
  `cbc:ProfileID` element TEXT equals `urn:peppol:bis:billing` and the
  `cbc:CustomizationID` element TEXT equals
  `urn:peppol:pint:billing-1@sg-1` — element-level equality, not
  substring containment (the audit's own distinction);
- the **fixture-consistency sweep** — every peppol test file's
  `"profile_id":` slot carries the canonical ProfileID value (RED at
  the P128 tree: the 12+ PINT-slot fixtures);
- the **mapper-dict consistency** — the mapper's mapped dict carries
  `profile_id` == the shared PROFILE_ID.

**A4 — the fixture alignment.** The 12+ fixtures carrying
`"profile_id": "urn:peppol:pint:billing-1@sg-1"` switch to the canonical
`"urn:peppol:bis:billing"` value (grep-verified list, mechanical value
change; no assertion flips — the generator ignores the slot and the
substring assertions stay satisfied via the CustomizationID passthrough).

### B. The full tax-invoice completeness gate (audit 1's F-03)

**B1 — the gate.** At `approve_document`, for a `SALES_INVOICE` whose
org is GST-registered and whose total incl. GST exceeds S$1,000, the
customer must carry a name and a first address line — the house
`ValidationError` (typed 400). The threshold comparison reads the
SGD-equivalent total (`total_amount` for SGD documents;
`base_total_amount or total_amount` for foreign-currency documents —
the FX base stamp lands at posting; pre-approval FX drafts fall back to
the document-currency total, an approximation registered in §4 with
the REVIEWED-gate backstop). The gate runs INSIDE the existing atomic
block, BEFORE the legal-number allocation (a refused document must not
consume a serial). Non-gst-registered orgs, non-SALES_INVOICE types,
and totals at-or-below the boundary pass unchanged (the simplified
invoice ≤ S$1,000 keeps the current layout — the audit's own "or keep
the current layout" option).

**B2 — the tests.** `tests/invariants/test_tax_invoice_completeness_p129.py`
(the P128 test file's fixture conventions — seed_default_chart via the
SQL function, FY/period, SR tax code, draft invoice, add_line):
- the **RED row** — total 1000.01 incl. GST, contact WITHOUT an
  address: `approve_document` raises the house ValidationError;
- the **boundary row** — total exactly 1000.00 without an address:
  approval SUCCEEDS (the simplified-invoice carve-out; both-modes pin);
- the **compliant row** — total 1000.01 with name + address:
  approval succeeds;
- the **non-registered org row** — gst_registered=False, total > 1000,
  no address: approval succeeds (not a tax invoice);
- the **credit-note row** — SALES_CREDIT_NOTE over the threshold
  without an address: approval succeeds (credit notes are not the
  F-03 instrument);
- the **blank-name row** — the gate's defensive name check (name is
  model-required; the strip-check exists so a whitespace name cannot
  slip the gate).

**B3 — the endpoint leg.** The typed-400 assertion through the approve
endpoint (the integration convention) — the service ValidationError
surfaces as the standard envelope at `/invoicing/documents/{id}/approve/`.

### C. The Docker-stack review round (the standing ask)

The four deployment files (`apps/backend/docker-compose.yml`,
`apps/backend/docker-initdb/02-test-db.sh`,
`apps/backend/backend_api_service_docker.sh`,
`apps/backend/tests/check_docker_health.py`) re-reviewed against the
P93–P128 posture; any genuine defect repaired with the in-step gate
pin updates. The P128 round found the colour-code truncation (2.8.0);
this round re-probes the same surfaces plus the daemon-host ergonomics.
The live build-and-boot proof stays deferred (no Docker daemon in this
sandbox — the P11/P93 constraint, verified standing).

### D. The docs + corpus batch

The P129 plan (this file) · CHANGELOG entry · the manifest bump
(backend 2099 → 2099+N, web 930 unchanged, e2e 81 unchanged, badge
recompute) + the corpus surfaces (README badge/suites/Backend Suite
row; CLAUDE Frontend row; PAD Test Coverage row; DEPLOYMENT
expected-count; the sandbox skill §8 numbers) · the AGENTS/CLAUDE
heads (CLAUDE 2.126.0) · DEPLOYMENT's revision preamble (the F-03
gate step in the from-clone walk) · the API guide 3.63.0 (the
approve-gate semantics + the Peppol identity single-sourcing note) ·
both posters' counts · the worklog + the session_272 log + the
`.env.example` re-verification (the sweep gate — zero drift expected,
no new variables).

## 2. The work items (TDD, RED-first)

- **A1 —** the RED identity suite
  (`tests/peppol/test_peppol_profile_identity_p129.py`): the
  single-sourcing gate FAILS at the P128 tree (the module does not
  exist; the constants are duplicated); the fixture sweep FAILS (the
  12+ PINT-slot fixtures).
- **A2 —** the GREEN: the `apps/peppol/peppol_profiles.py` module; both
  services import it; the fixtures' profile_id slots flip to the
  canonical value.
- **B1 —** the RED completeness suite
  (`tests/invariants/test_tax_invoice_completeness_p129.py`): the
  1000.01-without-address row FAILS at the P128 tree (approval
  succeeds — the missing gate).
- **B2 —** the GREEN: the `_validate_full_tax_invoice_details` helper +
  its call site in `approve_document` (inside the atomic block, before
  the number allocation).
- **C —** the Docker review round + any repair + the gate pins.
- **D —** the docs + corpus batch (manifest bumped FIRST) + the
  verification matrix + the screenshots (the session-272 standing pair)
  + the worklog + the session_272 log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2099+N**) · vitest (**930/930** — the web tree
untouched by both legs) · tsc 0 · eslint 0 errors / 0 warnings · ruff 0
tree-wide · mypy ratchet ≤823 (both legs are typed clean — the shared
module is annotation-free constants) · **e2e:full 81/81 ×2** (the
`/tmp/backend.log` truncation before each run — the §7a OOM lesson;
the e2e substrate's demo documents all carry addresses — the gate is
inert on the canonical data) · rls_smoke 13/13 · the corpus gate
(manifest bumped FIRST) · the Docker static gates (58 docker-named
tests; the p110 14/14 with any version pin) · the doc-truth gates ·
the env sweep (zero drift — no new variables) · the mobile-nav probe
(the EIGHTY-FIFTH verdict) · the screenshots (the session-272 pair,
pixel-verified) · NO schema change (both legs are app-level — the
schema stays v1.2.26).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **The H-01 live half** — the sandbox `DELIVERED` receipt: needs a
   daemon/network-equipped host (Storecove AP round-trip); the code
   half lands this sprint.
2. **Audit 1's F-04** — the PDPA hard-erase payments pre-check + the
   typed 409 + the stale-comment fix + the unallocated-deposit test.
3. **Audit 1's F-01** — the tax-point filed-period typed warning
   (response field + audit row + the payment-UI surface).
4. **Audit 1's F-06** — the historical rate bands for every
   positive-rate system code (schema v1.2.27 §13 rung + the parity
   test).
5. **Audit 2's M-04** (the rate-limit proxy fail-closed boot check) ·
   **M-03** (the period-lock override audit/alert seam) · **M-01's
   ladder** (the next four tables) · **M-06** (the AP-secret rotation
   runbook) · **M-07** (the CSV companion disclosure) · **M-02** (the
   emit classification table).
6. **Audit 1's F-05** (the request-transaction I/O deferral —
   architectural) · **F-08** (CI permissions + SHA pins) · **F-09**
   (the demo-image hardening) · **I-01's remainder** · **I-03** · the
   dev host-split cookie alignment (audit 2's M-05) · the
   stamp-before-status reorder.
7. **The long-term register** (unchanged): audit 2's **H-02**
   MFA/TOTP/WebAuthn + step-up + breach-corpus screening · **H-03's**
   export-consumer propagation legs · the live Docker build proof · the
   live InvoiceNow AP round-trip · IRAS API filing.

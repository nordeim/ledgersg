# Session 272 / P129 — the Peppol identity single-sourcing + the full tax-invoice completeness gate

Continuing the standing sprint — **session 272 / P129**, executing the
P128 forward register's first item (the two strongest remaining
single-sprint legs of the 2026-12-08 audit register). The workspace
survived the recycle (only the servers restarted); all baselines were
reproduced before any change.

**H-01's code half (audit 2, High)** — the Peppol identity
single-sourcing: `apps/peppol/peppol_profiles.py` is the ONE shared
constant module (ProfileID `urn:peppol:bis:billing` + CustomizationID
`urn:peppol:pint:billing-1@sg-1` — the values confirmed live this
session against IRAS's e-Tax guide, IRAS's API Services Interface
Specifications, and IMDA's InvoiceNow TX2 annex; the pre-P129
two-file duplication and the 9 fixtures' profile-slot inconsistency
are structurally gone). Both the XML generator and the mapper import
it; the P129 identity suite gates the single-sourcing by IDENTITY,
the audit's prescribed XML-ELEMENT equality (PARSED assertions on
`cbc:ProfileID`/`cbc:CustomizationID` text, both the Invoice and
CreditNote legs), and the fixture sweep. The live sandbox `DELIVERED`
receipt (H-01's live half) stays registered forward — it needs a
daemon/network-equipped host with a route to a Peppol access point.

**F-03 (audit 1, Medium)** — the full tax-invoice completeness gate:
the approval of a GST-registered org's SALES_INVOICE whose total incl.
GST exceeds S$1,000 now requires the customer's name AND address (IRAS
"Invoicing Customers"; the simplified invoice, ≤ S$1,000, is the
carve-out) — the typed 400 at `approve_document`, INSIDE the atomic
block and BEFORE the legal-number allocation (a refused document never
consumes a serial), with the 1000.00/1000.01 boundary rows, the
non-registered-org, credit-note, and whitespace-name rows. The
canonical substrates (the conftest contact, the bootstrap's
POST+PATCH, the compactor's restored profile, the two e2e spec
contacts) now mint the address.

**The Docker-stack review round (the standing ask):** the four
deployment files re-reviewed against the P93–P128 posture — intact
(the P128 colour repair byte-verified; `bash -n` clean; all 58
docker-named static gates green; no new defect).

**The verification matrix (all green):** backend **2112 ×2** (2099
+13) · vitest **930/930** · tsc 0 · eslint 0 errors / 0 warnings ·
ruff 0 tree-wide · mypy 684≤823 · e2e:full **81/81 ×2** (both runs
post-fix, first-run clean) · rls_smoke **13/13 as `ledgersg_app`** ·
corpus gate green (manifest backend 2112 / web 930 / badge **3123**) ·
Docker static gates **58/58** · doc-truth gates green (re-run after
the doc batch) · env sweep zero drift · mobile-nav **17/17 — the
EIGHTY-FIFTH consecutive verdict: NO TailwindCSS v4 bug** ·
screenshots **1280-1287 — all pixel-verified**.

**The docs batch:** the P129 plan (§0 validation ledger + §4 forward
register) · CHANGELOG · the manifest + the corpus surfaces · the
AGENTS/CLAUDE heads (CLAUDE 2.126.0) · DEPLOYMENT (the P129 revision
preamble) · the API guide 3.63.0 (the F-03 gate note) · both posters
(2112/3123) · the Docker review-round note in README/AGENTS/CLAUDE ·
the worklog + the session_272 log.

**The forward register (P130 candidates):** audit 1's F-04 (the PDPA
hard-erase payments pre-check + the typed 409) · F-01 (the tax-point
filed-period typed warning) · F-06 (the historical rate bands, schema
v1.2.27) · audit 2's M-04 · M-03 · M-01's ladder · H-01's live half ·
the long-term H-02 MFA register.

# Session 326 — P158: The Prescribed-Period Forward Anchor + the RS-AT Attributable-RC Code + the Buyer-Side Debit-Note Netting (audit 1's L-04 + L-07 + L-08; schema rung v1.2.43 DATA-ONLY)

**Date:** 2026-12-10 · **Base:** `5019bd0d` (the user's session-325 record; P157 landed at `28952cbe`)
**Inputs:** the P157 plan's §3 forward register + the session-324/325 records + audit reports 1/2 (2026-12-09); the standing cycle
**Deliverable plan:** `docs/REMEDIATION_PLAN_2026-12-10_P158.md`

## 1. What this session was

The standing cycle, resumed after a **workspace-recycle wipe**: the first
execution of this sprint ran the full recon (baseline 2812 on the rebuilt
stack, the three audit candidates scoped at source, the plan written, all
three legs RED→GREEN, the corpus bump, the Docker gates) but was stopped
prematurely in the screenshot phase, and the sandbox then lost the REPO
directory — every uncommitted line was gone. The durable artifacts were
the files OUTSIDE the repo: the persisted helper scripts (`pdn_twin_flip.py`
— the SQL twin's four flip blocks verbatim; `repin_p158.py` — the 26-pin
version re-pin; `fix_rsat_desc.py` — the VARCHAR(150) description shortening;
`mypy_ratchet.py` — the normalized-class measurer). The re-anchored sprint
re-cloned from the remote HEAD (`5019bd0d`), re-validated EVERY finding at
source before re-editing (the audit wording, the anchor branches, the RS
seed, the four PDN seams — all re-read), and rebuilt the environment from
the persisted PG data directory (PG 17.12 up, Redis 7.2.5 rebuilt, the venv
+ node_modules + chromium-1208 reinstalled — the deb/pip caches made the
legs finish in minutes).

The three legs, re-validated at source:

1. **L-04** — the calendar-aligned anchor branch floors BACKWARD
   (`(m // 3) * 3`) while the offset branch ceils forward; the recompute
   regresses REVIEWED → COMPUTED leaving the stale stamps; the
   `amend_return` naming. The P111 pins all sit at exact anchors — both
   shapes agree there, so no pin moves.
2. **L-07** — all RC input tax is forced through the residual pool; the
   IRAS e-Tax Guide "GST: Reverse Charge Tax on Imported Services" §4.1
   allows direct attribution (full claim). The audit's own remedy: "Add
   an attributable-RC code."
3. **L-08** — the domain confirmation decisive this session: the IRAS
   "Invoicing Customers" page (updated 2026-11-02, rendered and read): a
   debit note "is a document that you issue to a supplier from whom
   credit is due" and "must show the same details required for credit
   notes" — the BUYER's PDN nets; the seller's SALES_DEBIT_NOTE keeps the
   additive direction.

## 2. The three legs (TDD RED-first, all re-run from zero)

- **Leg A — the anchor + the stamps (10 tests, 6 honest RED failures +
  4 pins):** the calendar branch joins the offset branch's forward ceil
  (`return_service.py` — one expression + the contract comment); the
  force recompute clears `reviewed_at`/`reviewed_by_id` on every
  regression to COMPUTED; the `amend_return` docstring gains the honest
  state-naming note. GREEN: the new suite 10/10 + the P111 suite + the
  127-test adjacent blast radius (the P18/P19/P20 contracts, the
  P154 segregation family, the P151 filing declaration, the P156 LPA) —
  all green.
- **Leg B — the attributable-RC catalogue rung (13 tests, 9 honest RED
  failures + 4 pins):** the v1.2.43 schema bump — the header, the
  changelog row (2026-12-10), the §14e RS-AT seed (is_claimable TRUE,
  never residual, Boxes 5/7, the ≤150-char description), the 8%/7% band
  rows in BOTH the seed and the §13 ladder blocks, the guarded ladder
  rung (the WHERE NOT EXISTS anti-join). The P123 CATALOGUE_SPEC gains
  the row (+1 parametrized test); the version-pin family re-pins in-step
  (26 pins + the P123 suite's own header pin, v1.2.42 → v1.2.43). The
  ladder applied to the LIVE dev DB (the existing-host path): first pass
  INSERT 0 2, the idempotence replay INSERT 0 0 — the anti-join guard
  proven. GREEN 13/13; the GL seam's composition pinned evergreen (the
  P106 `rc_claimable_gst` branch already posts the attributable shape).
- **Leg C — the buyer-side debit-note netting (11 tests, 10 honest RED
  failures + 1 pin):** the Python twin's sign CASE gains
  `PURCHASE_DEBIT_NOTE`; the SQL twin's four blocks flip (the three
  purchase-side CASE arms + the Box-14 RC block's document-type sign —
  the pre-existing PCN-RC divergence between the two truths closes in
  the same arm); the GL posting's `is_credit_note` gains the type
  (every tax/RC leg flips uniformly — the one-line core); the aged
  `PAYABLE_TYPES` drops the PDN and the netting set becomes
  `("PURCHASE_CREDIT_NOTE", "PURCHASE_DEBIT_NOTE")` (the `_netting_map`
  takes the type list); the dashboard's `_netted_outstanding` pair
  follows (the mirrored-surfaces contract). The orphan-PDN doctrine
  pinned (no `related_document_id` → neither nets nor counts). GREEN
  11/11 — the parity substrate's honest headline: Box 5 = 1000 − 200 −
  300 = **500** (a PCN's RS line nets Box 5 too — the co-netting catch).

## 3. The verification matrix (all gates re-run from zero)

pytest **2847** (2812 + 34 new + 1 the P123 parametrize row — first full
run clean; the ONE failure on the way was the p91 §13-ladder gate, closed
in-step by the DEPLOYMENT §13 v1.2.43 step) · vitest **1070/1070** ·
tsc/eslint/ruff **0** · mypy ratchet **486 normalized classes HELD** —
**the basis changed this sprint**: the raw-line "701/823" basis is
retired (cache-unstable: a polluted `.mypy_cache` measured 511/514
across two runs of the SAME tree), replaced by the §8a-quater
normalized-class count on a cleared cache (486, reproduced exactly
twice); the sprint's ONE genuinely-new class (the bare `list` in
`_netting_map`) fixed at the source to `list[str]` · e2e:full **86/86**
(first run clean) · rls_smoke **13/13** (the 8001 second instance) ·
mobile-nav **17/17** (verdict #117: NO TailwindCSS v4 bug — the
`[v4] space-y children carry no explicit margins` trap check green) ·
translate **PASS** (the cold-compile artifact once, warm re-run clean) ·
env sweep **zero drift** (`.env.example` matches — 31 backend reads / 34
template keys, 1 web read / 2 keys) · the corpus gate 4/4 (the manifest
**2847/1070/86**, badge **4003** — the P157 bump algorithm: the badge
URL first, the comma-form restore, the six surfaces + the README docker
line) · the fresh-load honest (the census 39/129 + the three RS-AT
bands + the flipped twin body) · the Docker batch re-verified with no
drift (no daemon in this sandbox — the p110/p141 file-contract gates
green at v1.2.43; the four files are version-agnostic: the compose
mounts the schema file, the health checker reads the live version).

## 4. The screenshots (the P157 capture convention)

The canonical 8 at **1692-1699** (credit notes · invoices · the GST F5
panel · the aged AR 1,417.00 · the trial balance · the dashboard mirror
· banking · the mobile nav — DOM-truths verified, md5-unique) + the
sprint's own **1700/1701**: a REAL netting state over a REAL throwaway
substrate — an approved PURCHASE_INVOICE (1,000 + 90) and an approved
PDN correcting it (200 + 18, the `related_document_id` pairing), both
minted through the live API; the dogfood precheck pinned the sprint's
own semantics before the browser walk (the generated F5's Box 5 =
800.00, Box 7 = 72.00; the aged AP nets 872.00 = 1,090 − 218); the
browser rendered the aged AP tab (the netted 872.00) and the F5 panel
(the P146 whole-dollar presentation: "Total taxable purchases 800", the
tax box's exact "72.00"). Five throwaway capture orgs (the failed
re-runs' residue) deactivated in cleanup via the P157 DELETE convention.

## 5. The docs batch

The API guide **3.91.0** + the P158 addendum (the forward-anchor
contract + the stamp cleanup + the RS-AT row + the PDN netting, with
the four curl runbooks) · both posters (the ds1 comment block + the
VISIBLE stale stat corrected 2552 → 2847; the qw4 stat 4003 + the P158
label) · the CHANGELOG **3.91.0** · the DEPLOYMENT §13 v1.2.43 ladder
step + the §16 P158 row + the §7 expected count (the corpus bump) ·
the sandbox skill's §8 counts (the pytest line + **the mypy basis
change**) + the **§8a-septies** lessons (the recycle wipe, the aged
string shape, the parametrize growth, the co-netting catch, the p91
gate, the capture surface's API/UX truths) · this session record ·
the worklog entry. The DEPLOYMENT §1-§16 remains the fresh-host
step-by-step (from `git clone` through both servers + the e2e
checklist) — verified current at every section this sprint touched.

## 6. Forward (the register's next)

1. **L-10** (audit 1) — the ATOMIC_REQUESTS typed-error commit rule:
   document + lint for writes-preceding-raises outside `atomic()`.
2. **I-01** (audit 1) — the PAD metric drift: date-stamp or reconcile.
3. **I-02** (audit 1) — the ~100 root artefacts → `docs/archive/`
   (validated: the doc-gating tests pin only the live documents).
4. **L-04** (audit 2) — the passkey RP localhost defaults: the
   production boot gate's non-localhost assertion.
5. **L-09** (audit 1) — the reset-token race: fixed at source; the
   concurrent-submission pin to add.

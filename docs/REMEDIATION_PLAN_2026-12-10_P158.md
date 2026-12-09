# REMEDIATION PLAN — P158 (2026-12-10, session 326)
## L-04 + L-07 + L-08 (audit 1) — the prescribed-period anchor consistency + the attributable-RC catalogue rung (v1.2.43, DATA-ONLY) + the buyer-side debit-note netting

| Item | Value |
|---|---|
| Input | The P157 plan's §3 forward register + the session-324/325 records + audit reports 1/2 (2026-12-09) + this session's fresh source validation (re-run after the sandbox recycle wiped the first execution's uncommitted tree — every finding re-verified at source before this plan's GREEN edits) |
| Base | `5019bd0d` (the user's session-325 record; P157 landed at `28952cbe`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking/testing/compilation; the refusal-to-invent doctrine — the IRAS texts re-fetched and quoted, never paraphrased from memory |
| Standing gate at base | pytest **2812** · vitest **1070/1070** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet base **486 normalized classes** (the §8a-quater basis: strip `:line:`, sort -u — re-measured this session on a cleared cache; the P157-era "701/823" raw-line basis is retired in favour of the cache-stable normalized basis) · e2e:full **86/86** · rls_smoke 13/13 · the corpus gate 4/4 (the manifest 2812/1070/86, badge **3968**) · mobile-nav 17/17 (verdict #116: NO TailwindCSS v4 bug) · translate PASS · env sweep zero drift |

---

## 0. The validation ledger (this session's source-verified status — the register re-validated at `5019bd0d`)

### The three legs, re-read at source this session

1. **L-04 (audit 1)** — "`return_service.py:105-190, :228-340` — Quarterly generator anchors
   *backwards* to the calendar quarter when no offset is set but *forwards* when an offset
   is set (mid-quarter `start_date`); recompute from `REVIEWED` leaves stale `reviewed_at/by`;
   `amend_return` docstring/state naming stale. Make anchoring consistent and tested; clear
   review stamps on regression." Validated at source this session:
   - The calendar-aligned branch (`return_service.py:236-238`) computes
     `period_start_m = (m // 3) * 3` — a BACKWARD floor. A 10 Feb start generates a period
     beginning 1 Jan, BEFORE the requested start.
   - The offset branch (`:240-241`) computes the FORWARD ceil (`steps = (m - offset) % 3`,
     `m if steps == 0 else m + (3 - steps)`) — the same 10 Feb start with offset 0 lands on
     1 Apr.
   - The P111 contract comment (`:228-231`) documents the forward shape as THE contract:
     "a period STARTS on the first month m (>= the start month) whose (m - offset) mod 3
     == 0". The P111 suite's pins are all exact-anchor starts (Jan/Oct/Dec) — identical
     under both shapes — so no existing pin moves.
   - The recompute (`generate_f5`, `:501-503`) regresses REVIEWED → COMPUTED but leaves
     `reviewed_at`/`reviewed_by_id` populated — stale stamps the segregation gate's own
     comment (`:692-694`) says cannot exist ("a COMPUTED return carries no reviewer
     stamps").
   - `amend_return`'s docstring (`:1019-1027`) names only "(FILED -> AMENDED)" while the
     row's real semantics are the amendment MARKER whose revised figures ride the F7 flow
     (`request_f7` accepts FILED *or* AMENDED, `:1093`) — the naming cleanup the audit's
     third bullet asks for.

2. **L-07 (audit 1, Verified-conservative)** — "`database_schema.sql:3786-3834` — All RC
   input tax is forced through the residual pool (`is_claimable=FALSE,
   is_residual_input_tax=TRUE`); IRAS allows **direct attribution** to taxable supplies
   (full claim). Conservative direction, requires manual override. Add an attributable-RC
   code or per-line attribution." Validated at source this session: the RS row is the ONLY
   reverse-charge code (`is_reverse_charge=TRUE`, seed `:3903-3911`); the P120 correction
   UPDATE (`:3945-3951`) forces `is_claimable=FALSE, is_residual_input_tax=TRUE` on the
   system row AND every org-scoped copy. The IRAS basis (e-Tax Guide "GST: Reverse Charge
   Tax on Imported Services", §4.1, page text fetched and read this session): imported
   services on which input tax is incurred can be directly attributable to the making of
   taxable supplies — the claim is then IN FULL; only the residual (mixed-use) portion
   rides the apportionment. The remedy the audit names — "an attributable-RC code" — is the
   `RS-AT` system catalogue row: `is_claimable=TRUE, is_residual_input_tax=FALSE,
   is_reverse_charge=TRUE`, Box 5 / Box 7 mapped, the full 3-band rate history (9%/8%/7% —
   the P131 doctrine: every positive-rate system code carries the full band history; the
   P120-era RS retrospective-attribution resolution means an RS-AT code must also resolve
   on historical dates). A DATA-ONLY rung (v1.2.43): no columns, no tables — the census
   HOLDS at 39/129/34. `RS` itself is UNCHANGED (the mixed-use pool's fail-closed default
   stands; the audit calls the current direction "conservative", not wrong).

3. **L-08 (audit 1, Assumed→Confirmed)** — "`calculation_service.py:227` — Only
   `*_CREDIT_NOTE` is sign −1; `PURCHASE_DEBIT_NOTE` adds to purchases, whereas IRAS says
   deduct 'debit notes issued' (buyer-issued) from Box 5/7. Confirm the domain meaning of
   the type; document or invert." **The domain confirmation (decisive, this session):**
   the IRAS "Invoicing Customers" page (updated 2026-11-02, rendered and read) — a debit
   note "is a document that you issue to a supplier from whom credit is due" and "must
   show the same details required for credit notes" — i.e. the BUYER's PURCHASE_DEBIT_NOTE
   records credit due FROM the supplier and REDUCES purchases exactly like a credit note;
   the buyer issues it for shortages/returns/price disputes on top of an undisputed
   invoice amount. The SELLER's SALES_DEBIT_NOTE keeps the additive direction (it increases
   what the customer owes — the P11/C-1 "invoice direction" doctrine holds on the sales
   side). The flip's four seams, all validated at source:
   - the Python twin's sign CASE (`calculation_service.py:262`): `LIKE '%%CREDIT_NOTE'`
     only — the PDN adds to Boxes 5/7/14/1/6;
   - the SQL twin `gst.compute_f5_return`: the three purchase-side aggregations (Box 5
     amount, Box 7 gst, residual gst) put PDN in the additive arm; the Box-14 RC block has
     NO document-type sign at all (a PCN carrying an RS line ADDS to Box 14 while the
     Python truth nets it — the pre-existing divergence this leg closes in the same edit);
   - the GL posting (`journal_service.py:478`): `is_credit_note` covers
     `("SALES_CREDIT_NOTE", "PURCHASE_CREDIT_NOTE")` — the P11/C-1 comment "debit notes
     keep invoice direction" named the SALES-side truth; the purchase-side debit note must
     net (Dr AP, Cr expense, Cr GST-input — the PCN's exact legs);
   - the subledger (aged `PAYABLE_TYPES` + `PAYABLE_NETTING_TYPE`; the dashboard's
     `_netted_outstanding` pair): the PDN counts at face value as a payable today.

### The design decisions (the open questions, resolved — recorded for the plan's reviewers)

1. **The anchor contract is the P111 forward shape** ("the first anchor at-or-after the
   start month") — the calendar branch joins the offset branch's ceil. A caller asking for
   periods from 10 Feb gets Apr–Jun first, never a period that predates the request. The
   at-anchor start is identity under both shapes — the P111 pins hold byte-for-byte.
2. **The review stamps clear on EVERY regression to COMPUTED** (the `force_recalculate`
   path), not only from REVIEWED: the row lock already serialises the transition, so the
   clear is one guarded assignment inside the same transaction — a stale stamp can never
   outlive its status. The segregation gate's own comment becomes true at last.
3. **RS-AT is additive, RS is untouched** — the audit's "conservative direction" for the
   mixed-use pool stands; operators move ONLY their directly-attributable RC lines to
   RS-AT. The org-creation seed stops at its 8 core codes (the P123 doctrine); RS-AT is a
   system row filers opt into by use, exactly like TX-RE.
4. **The PDN flip is total across the two truths** (Python twin + SQL twin + GL + both
   subledger surfaces) — a partial flip would trade the audit's cross-ledger divergence for
   a GL↔F5 one. The GL↔F5 invariant suites and the parity batch prove the two truths agree
   after the flip.
5. **The Box-14 RC sign divergence closes WITH this rung** (audit 1's own L-08 fix text
   names only Box 5/7, but the same IRAS semantics govern Box 14 — the buyer's PDN RC
   contribution nets; and the PCN RC netting divergence between the two truths is the
   P148 "two truths, one basis" violation class; both close in the same arm).
6. **The version-pin family re-pins in-step** (v1.2.42 → v1.2.43, the P156/P157
   convention); the P123 catalogue spec gains the RS-AT row (the parity gate's own
   source of truth); the changelog row is dated 2026-12-10.

---

## 1. Leg A — L-04: the prescribed-period anchor + the review stamps (NO schema change)

**RED first** — `tests/invariants/test_prescribed_anchor_p158.py` (10):
- the calendar-aligned mid-quarter start anchors FORWARD (10 Feb → Apr–Jun; 20 Mar →
  Apr–Jun; 5 Nov → next Jan — the year-crossing case), never a period start before the
  request month;
- the at-anchor identity pin (Jan start → Jan–Mar, the P111 shape);
- the offset pair still forward (the P111 contract, re-pinned);
- monthly unchanged (the offset-free doctrine);
- no generated period ever starts before the start month (the invariant across shapes);
- the recompute from REVIEWED clears the stamps (`reviewed_at`/`reviewed_by_id` NULL at
  COMPUTED), the DRAFT recompute is a no-op on the stamps;
- the stamps clear only on regression (a plain COMPUTED recompute does not invent them).

**GREEN** — `return_service.py` only:
- the calendar branch joins the offset branch's forward ceil (one expression + the
  comment);
- `generate_f5` clears the review stamps when the status regresses to COMPUTED;
- `amend_return`'s docstring gains the honest state-naming note (AMENDED is the marker;
  the revised figures ride the F7 flow).

## 2. Leg B — L-07: the attributable-RC catalogue rung (v1.2.43, DATA-ONLY; the census HOLDS at 39/129/34)

**RED first** — `tests/gst/test_rc_attribution_p158.py` (10):
- the RS-AT system row exists in the live catalogue with the full spec (rate 9%,
  is_input TRUE, is_claimable TRUE, is_reverse_charge TRUE, is_residual FALSE,
  Boxes 5/7 mapped, the IRAS §4.1 description);
- the three-band history resolves (9% on 2026 dates, 8% on 2023 dates, 7% on 2015
  dates — the retrospective attribution);
- `RS` itself is UNCHANGED (claimable FALSE, residual TRUE — the conservative pool);
- the schema text pins: the header carries v1.2.43, the changelog's newest row is
  v1.2.43 (2026-12-10), the seed block exists, the ladder rung is idempotent (the
  anti-join shape);
- the GL seam: an RS-AT purchase posts the claimable RC GST to 1600 (the recoverable
  input tax — `rc_claimable_gst`), the RS (non-claimable) portion capitalises into the
  expense (the P106 doctrine), through the real `post_invoice` over a seeded org;
- the twin parity batch extends (the RS-AT row feeds the same boxes the Python truth
  computes);
- the P123 catalogue spec pins (the reserved-guard covers RS-AT; the org seed copies it).

**GREEN** — `database_schema.sql` + the P123 spec:
- header → 1.2.43; the changelog row; the §14e seed rows (RS-AT 9% + the 8%/7% band
  blocks); the §13 ladder rung (the guarded INSERT for existing hosts + the two band
  rows);
- `tests/gst/test_tax_code_catalogue_parity_p123.py`'s CATALOGUE_SPEC gains the RS-AT
  row;
- the in-step version-pin family re-pin (26 pins across the suites that assert the
  header/changelog).

## 3. Leg C — L-08: the buyer-side debit-note netting (the two truths + the books + the subledger)

**RED first** — `tests/gst/test_purchase_debit_note_p158.py` (11):
- the Python twin nets a PDN from Box 5 / Box 7 (a PI + a PDN pair);
- the PDN's RC line nets from Box 14 / Box 1 / Box 6;
- the PCN carrying an RS line nets from Box 14 (the divergence the twin flip closes);
- the SQL twin agrees with the Python truth on the PDN shape (the parity invocation);
- the SALES_DEBIT_NOTE keeps the additive direction (the sales-side pin);
- the GL posting: the PDN posts the PCN's exact legs (Dr AP, Cr expense, Cr GST-input —
  a balanced entry whose AP leg nets the liability);
- the aged payables: the PDN moves from the face-value payable set to the netting set
  (the unapplied PDN nets against its original bill);
- the dashboard's outstanding payables nets the PDN identically (the mirrored-surfaces
  contract);
- the RS-AT interplay pin: a PDN against an RS-AT purchase nets the claimable input tax
  (1600 credit) — the two legs of this sprint compose;
- the no-related_document PDN never nets (the orphan doctrine — the P47 pairing);
- the fresh-load pin: the twin's body in the file is the applied shape (the §13 ladder
  way for existing hosts).

**GREEN** — the four seams:
- `calculation_service.py`: the sign CASE gains `OR d.document_type::text = 'PURCHASE_DEBIT_NOTE'`;
- `database_schema.sql`: the SQL twin's three purchase-side CASE arms move PDN to the
  netting arm + the Box-14 RC block gains the document-type sign CASE (the PCN divergence
  closes in the same arm) — the twin body refresh applies to live hosts via the §13
  ladder's CREATE OR REPLACE (the signature is unchanged — no overload trap);
- `journal_service.py`: `is_credit_note` gains `PURCHASE_DEBIT_NOTE` (every tax/RC leg
  flips uniformly — the one-line core the blast-radius walk proved);
- `aged_service.py` + `dashboard_service.py`: `PAYABLE_TYPES` drops PDN; the payable
  netting set becomes `("PURCHASE_CREDIT_NOTE", "PURCHASE_DEBIT_NOTE")` (the
  `_netting_map` takes the type list).

## 4. Forward (registered, not executed)

1. **L-10 (audit 1)** — the ATOMIC_REQUESTS typed-error commit rule: document the rule
   in the service-layer guidelines (DEPLOYMENT §) + lint for writes-preceding-raises
   outside `atomic()`. Verified (code) by the audit; the P154 P12.7 emit-classification
   table is the precedent surface.
2. **I-01 (audit 1)** — the PAD metric drift (3,612 vs 2,026; PG 16 vs 17; "100%
   Security Score"): reconcile or date-stamp the PAD's Key Metrics — the PAD is
   AGENTS.md (v3.77.0); the honest fix is the date-stamped correction block, not a
   rewrite of history.
3. **I-02 (audit 1)** — the repo-root artefact archive (~100 session reports/plans at
   the root): the doc-gating tests pin only the live documents (validated this session:
   the claims-registry/corpus gates walk `docs/` + README/AGENTS/CLAUDE, never the root
   reports) — an archive move to `docs/archive/` is safe; the live contract files stay.
4. **L-04 (audit 2)** — the passkey RP localhost defaults: the production boot gate
   (the E098-style check) should assert non-localhost RP id/origin on the production
   path only (the dev/test defaults are documented).
5. **L-09 (audit 1)** — the password-reset token race: FIXED at source in a prior
   session (the conditional `UPDATE ... WHERE used_at IS NULL`); the pin to add is the
   concurrent-submission test.

## 5. The verification matrix (the sprint's standing gate)

pytest **2843** (2812 + 10 + 10 + 11, first full run clean) · vitest **1070/1070** ·
tsc 0 · eslint 0 · ruff 0 · mypy ratchet **486 normalized classes HELD** (the cleared-
cache basis; no new classes) · e2e:full **86/86** (verdict #117: the mobile navigation
walks clean — NO TailwindCSS v4 bug) · rls_smoke 13/13 · the corpus gate 4/4 (the
manifest 2843/1070/86, badge **3999** — computed by Python) · the Docker batch gates
PASS (p110/p141 at v1.2.43) · the fresh-load honest (the census 39/129 + the RS-AT
rows + the three bands) · translate PASS · env sweep zero drift · the canonical 8
screenshots + the sprint's own.

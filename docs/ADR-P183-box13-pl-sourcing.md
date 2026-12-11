# ADR-P183 — Box 13's P&L sourcing

- **Status:** Accepted (2026-12-11, the P183 cycle)
- **Deciders:** The owner + the P183 sprint (audit report 2's H-03 + audit report 1's AUD-06 — the standing register's own head after P182)
- **Context:** `docs/REMEDIATION_PLAN_2026-12-11_P183.md` · audit report 2, H-03 + audit report 1, M-08/AUD-06 (Authority: the IRAS "Completing GST returns" page — Box 13 is Revenue, the only non-negative box, and the exclusions: non-operating income such as income from sale/disposal of fixed assets, grants and gross receipts collected on behalf of others; the IRAS GST Reporting FAQ — "it should exclude non-operating income, such as sale/disposal of fixed assets, grants and gross receipts collected on behalf of others", and an error in Box 13 alone does not trigger a correction return: the best-estimate field. The rules re-cross-verified at P183 against the audit's own citation set.)
- **Supersedes:** The pre-P183 Box-13 compute basis (the sales-side document aggregation riding the supply-box branch of `get_f5_box_amounts`) — NOT the supply-side F5 boxes (Boxes 1–8/14 keep the document-line basis, their own statute), NOT the negative-box rule (the P179 Box-13-only refusal stands), NOT the whole-dollar filing presentation.

## The decision

The F5 return's Box 13 (Revenue) moves from the GST-mapped sales-document
aggregation to the accounting basis IRAS defines for it: the period's operating
revenue per the books. Exactly as both audits demand (report 2's H-03: "source
Box 13 from explicitly flagged operating-revenue GL accounts, reconcile to the
subledger and explain differences"; report 1's AUD-06: "source Box 13 from GL
accounts flagged as operating revenue, reconcile against the document sum, and
surface the difference as a warning"). Five rules:

1. **The statutory figure is the GL journal read.** Box 13 = the period's
   operating revenue from the general ledger: journal lines posted to
   REVENUE-typed accounts — `coa.account_type.code = 'REVENUE'` (the seeded
   type-4 family: 4000 Sales Revenue, 4100 Service Revenue, 4200 Other
   Operating Revenue, 4300 Discount Allowed; resolved through the
   `account_type_id` FK with the `account_type` VARCHAR fallback the
   ORM-created accounts ride) — netted `base_credit − base_debit` (the SGD
   base columns; IRAS: the return is in SGD), `journal.entry.entry_date`
   within the F5 period window. Journal-only revenue — manual journals
   crediting revenue accounts (accruals, year-end adjustments) — is INCLUDED:
   it is the P&L truth the document-sum could never see.

2. **The IRAS exclusions ride the COA.** The type-7 OTHER_INCOME family
   (7000 Interest Income, 7600 Other Income — the grants and disposal-gain
   class) and the asset/liability families never feed Box 13: a grant posted
   to 7600 is non-operating income; a fixed-asset disposal's proceeds post
   against the asset family or the other-income gain account, never a
   revenue account; gross receipts collected on behalf of others post to
   liabilities. An operator who posts a grant to a REVENUE account has
   miscoded the books — the reconciliation surfaces it (the variance warns),
   the REVIEWED override remains the remedy. The account-type vocabulary and
   the IRAS exclusion list map one-to-one; the platform adds no second
   classification.

3. **The document-sum survives as the disclosed reconciliation basis.** The
   pre-P183 figure — the sales-side supply-box aggregation the
   characterization suites pin — is kept, disclosed, and reconciled:
   `box13_document_basis` (the document-sum) and `box13_gl_variance`
   (the GL figure minus the document basis) ride the compute payload, the
   stored row, and the F5 panel. A non-zero variance WARNs through the P120
   legacy_fallback_rows pattern: the service warning log, the serializer's
   warnings array, and the panel note — the filer never files a divergent
   figure blind. Divergence sources are legitimate and listed in the note:
   journal-only revenue; document lines posted to non-REVENUE accounts (the
   P182 capital-asset class — in the document basis, excluded from the GL
   basis); the tax-point vs entry_date window difference (a backdated tax
   point lands the document in the F5 window while its journal posted at the
   document date); void reversals landing in a later period.

4. **The supply-side compute is UNCHANGED.** Boxes 1–8 and 14 keep the
   document-line basis — the tax-code routing, the tax-point window, the
   status filters, the P95 base-column doctrine, the P106 GL↔F5 identities,
   the P145 RC attribution, the P158 netting set. One return, two statutes:
   the supply boxes report the GST-timed supplies; Box 13 reports the P&L.
   The stored `gst."return".box13_total_revenue` carries the GL figure; the
   negative-box rule is UNCHANGED (a credit-note-heavy period netting the GL
   revenue negative still refuses at the filing gate — Box 13 is the one
   non-negative box, the P179 rule, `chk_box13_nonnegative` holds).

5. **The entity rules are out of scope, registered.** The IRAS special
   contexts — group representatives, foreign companies without a Singapore
   branch, backdated registration, sole proprietorships joining a
   partnership's values, the F8 retained-asset schedule (M-08) — are
   operator-context declarations the platform does not yet model. This ADR
   registers them in the forward register (the P182 ADR's own convention);
   the monitor's target class is the ordinary filer whose books carry the
   P&L basis.

## The data shape

- **Schema rung v1.2.49 (ADDITIVE-ONLY):** `gst."return"` gains
  `box13_document_basis NUMERIC(19,4) NOT NULL DEFAULT 0` (the disclosed
  document-sum basis) and `box13_gl_variance NUMERIC(19,4) NOT NULL DEFAULT 0`
  (the disclosed divergence). No new tables, no new policies — the census
  39/129/34 holds. The columns persist the reconciliation through the
  review/file lifecycle (the P120 precedent: the disclosure survives the row).
- **The compute payload:** `box13` (the GL figure — the statutory basis) +
  `box13_document_basis` + `box13_gl_variance`, on `get_f5_box_amounts` and
  the SQL twin `gst.compute_f5_return` alike (one implementation basis, one
  truth — the twin writes the same three figures).
- **The API contract:** the guide moves 3.97.0 → 3.98.0 — the F5 detail
  payload's Box-13 basis redefinition + the two disclosed keys + the
  warnings row.

## Alternatives considered

- **The disclosure-only variant** (Box 13 stays document-sourced; the GL
  reconciliation only warns): REJECTED — audit 2's H-03 explicitly demands
  the P&L basis for the stored figure; the document aggregation is not a
  statutory basis for the revenue box, and the misstatement direction is
  both ways (journal-only revenue understates; capital-asset document lines
  overstate).
- **The sub-type-only variant** (only sub-types 401/402 count): REJECTED —
  the seeded type-4 family is the operating-income vocabulary and custom
  revenue accounts must ride in by construction; the sub-type column is
  optional on the ORM path, the account-type resolution is the load-bearing
  seam.
- **The fiscal-period join variant** (the GL read joins
  `fiscal_period_id`): REJECTED — the F5 window is a date range (the twin's
  parameters are dates), and `entry_date` is the books' own period basis;
  a fiscal-period join would diverge from the window the documents read.

## Consequences

- The F5 compute now reads the journal schema (one additional query per
  compute — bounded by the period window, the same class as the
  GL↔F5 reconciliation reads).
- The affected characterization suites flip their Box-13 premises to the
  document-basis disclosure key (the P160/P95 convention) or post their
  books through the production path (the tieout/twin-alignment convention);
  the module truths that hold keep their rows.
- The filer sees the variance note before filing; a REVIEWED override with
  evidence remains the escape hatch for a divergent-but-correct book.

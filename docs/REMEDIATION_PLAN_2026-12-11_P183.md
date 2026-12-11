# REMEDIATION PLAN — P183 (2026-12-11, session 377)

## H-03/AUD-06's Box-13 P&L sourcing — the F5 revenue box's accounting-basis repair (the P182 forward register's own registered head: "H-03/AUD-06's Box-13 GL sourcing (the next head — the operating-revenue GL basis, the entity rules)" + the mandated re-validation batch (the audit pair's landed P179/P182 state, the mobile-nav verdict, the vitest/playwright config review, the owner's `7f09fe1b` session-log update against the static gates) — the SECOND schema rung since P178 (v1.2.48 → v1.2.49, ADDITIVE-ONLY: two disclosed-basis columns on `gst."return"`, NO new tables, NO new policies — the census 39/129/34 holds), the SECOND API contract change since P178 (the guide moves 3.97.0 → 3.98.0: the F5 detail payload's Box-13 basis redefinition + the two disclosed reconciliation keys)

| Item | Value |
|---|---|
| Input | The owner's continuation cycle (refresh → docs → env → audit → mobile-nav → the vitest/playwright config review → the audit pair's standing register → the remediation plan → TDD execution → screenshots → .env.example → the docs/Docker batch → worklog → commit + push). The workspace pulled to `7f09fe1b` (the owner's session-log update carrying `docs/session_376.md` — the raw log of the owner's own P182 session over the pushed `df976c63`) |
| Base | `7f09fe1b` (HEAD at pull; the session-376 log commit over the pushed P182 state) |
| Doctrine | The P10/M-13 honest-ratchet doctrine and the P65/CFG-M1 floor(measured) convention. The P155 refusal-to-invent doctrine. The ADR-first contract (the P182 precedent: a statutory basis is a PRODUCT decision, minuted before the code). The P120 legacy_fallback_rows disclosure pattern (a disclosed divergence WARNs — the filer sees it before filing). The P182 one-sale-two-statutes doctrine: the F5 boxes' own statute and the P&L's own statute are different bases — Box 13's repair must not touch Boxes 1–8/14 (the supply-side compute is UNCHANGED) |
| Standing gate at base | The full matrix is green at base (re-verified this session by code read + execution: the five P179 seams re-read at HEAD — `auth_service.py:239` the `webauthn_required` gate; `mfa_service.py:92,101` the `set_config(..., true)` pair; `return_service.py:70` `NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}`; `filing_reminder_service.py:103` `accepted_at__isnull=False`; `calculation_service.py:83` the ROUND_HALF_UP; the P182 seams re-read — `turnover_monitor_service.py:286-300` the statutory CY basis + `org_policy_service.py` the forecast key; the static gates by execution: the docs-index + count-parity + corpus + census + runbook families 28 rows, the Docker backend stack family 61 rows, the health self-test PASS; the mobile-nav verdict #155 by execution: 17/17 + the translate probe PASS; the environment SURVIVED — PG 17.12 rootless :5432 at v1.2.48 (129 policies, the dev DB live, the P182 columns verified in information_schema), Redis :6379, backend :8000 healthy, app-role :8001, web :3000) |
| The decision (the open question this cycle answers) | **THE GL-SOURCED BOX 13, the supply-side compute UNCHANGED** — Boxes 1–8/14 keep the document-line basis (their own statute: the tax-code routing, the tax-point window, the status filters — the audited aggregation the P95/P106/P145/P148/P158 seams already pin); Box 13 alone moves to the P&L basis: the GL journal lines on REVENUE-typed accounts (`coa.account_type.code = 'REVENUE'`, the seeded 4000/4100/4200/4300 family — the FK path with the `account_type` VARCHAR fallback the ORM fixtures ride), netted `base_credit − base_debit` (the SGD base columns), `entry_date` within the F5 window. The pre-P183 document-sum survives as the DISCLOSED reconciliation basis (`box13_document_basis`) + the variance (`box13_gl_variance` = GL − document) — a non-zero variance WARNs (the P120 pattern: the service log + the serializer warnings array + the REVIEWED-gate review note; the filer never files a divergent figure blind). The IRAS exclusions ride the COA naturally: fixed-asset disposal proceeds (posted to OTHER_INCOME type 7 / the asset family — never type 4), grants (other income), receipts collected on behalf of others (liabilities) — all excluded by the account-type rule; journal-only revenue (manual journals crediting revenue accounts — accruals, year-end adjustments) is INCLUDED (the P&L truth the document-sum missed) |

---

## 0. The mandated review batch (this cycle's re-validation, all verified by code read or execution at `7f09fe1b`)

1. **The audit pair's standing state** — both 2026-12-11 reports' actionable waves landed (P179: AUD-01/02/05/07 + H-01/H-04/H-05; P182: H-02). The five P179 seams + the P182 seams re-read this session (the list above). The register is unchanged and H-03/AUD-06 is its head: `get_f5_box_amounts` feeds Box 13 from the GST-mapped sales lines (`calculation_service.py:378-387` — `boxes["box13"] += amount` rides the supply_box 1/2/3 branch) while IRAS defines Box 13 as the P&L revenue figure (the exclusions: fixed-asset disposals, grants, receipts collected for others; the estimated-revenue basis). Audit 1's M-08 note: "the GL-sourcing leg stays registered"; audit 2's H-03: "Box 13 can be materially wrong even when Boxes 1–8 tie out".
2. **The vitest + playwright configs** — reviewed at the pulled HEAD (`apps/web/vitest.config.ts`, `apps/web/playwright.config.ts`): both wired; the coverage ratchet's floors (whole-suite 74/63/71/74; the per-glob tiers) UNCHANGED this cycle — the cycle's frontend work is the F5 panel's variance note + the type's additive keys, all under the existing include rules.
3. **The mobile navigation menu** — the verdict runner (`scripts/mobile-nav-audit.js`) + the translate probe (`e2e/mobile-nav-ci.spec.ts` P23/FE-M1); verdict #155 recorded by execution this session (17/17 + the translate probe PASS — no TailwindCSS v4 bug; the report `docs/Tailwind-V4-Validation-Report.md` + the `nextjs16-tailwind4`/`tailwind-patterns` skills stand).
4. **The owner's `7f09fe1b` batch** — the session-376 log; the static gates re-run green at it (the docs-index census at the new doc; the count-parity gate agrees with the manifest at 3082/1232/86).
5. **The `.env.example` trio** — re-verified by the sweep gate inside the verification matrix (this cycle adds NO env surface; zero drift expected at the 31 backend + 1 web reads).

**The cycle's live find (H-03, validated at source this session):** `get_f5_box_amounts`'s Box 13 = the sales-side document aggregation (`calculation_service.py:380-382`: `if supply_box in (1,2,3): boxes[f"box{supply_box}"] += amount; boxes["box13"] += amount`); the SQL twin `gst.compute_f5_return` computes the same document basis (its v_box13 rides the SALES_DOCUMENTS block); IRAS's Box 13 is the P&L revenue (operating income — the type-4 REVENUE account family; the exclusions never ride the supply-box branch). Four defect classes confirmed by code read: (1) a grant journal (Cr 7600 Other Income — the seeded type-7 family) never reaches Box 13 through the document path only if it never rides a document — but a grant posted through a manual journal to a revenue-typed account DOES reach it only if the account is type 4 (correct) — the DEFECT is the inverse: a journal crediting a REVENUE account with no document behind it (accruals, adjustments) is INVISIBLE to the document-sum (Box 13 understates the P&L); (2) a fixed-asset disposal posted through the books (Cr the asset/other-income account) with NO sales document never shows in Box 13 (correct outcome, wrong mechanism — the document path simply has no row, so the exclusion is accidental); (3) a document line posted to a FIXED_ASSET-sub-typed account (P182's capital-asset sale — the line's own GL account) feeds the document-sum Box 13 (the misstatement — IRAS excludes the disposal class; the P182 registration basis already excludes it, the F5 Box 13 does NOT); (4) the document-sum's supply-box gating means a document line routed to an out-of-supply-box code never feeds Box 13 even when its GL posting IS revenue (the basis is the tax code's routing, not the P&L).

---

## 1. The ADR (the product decision, minuted FIRST)

### `docs/ADR-P183-box13-pl-sourcing.md`

The decision record for Box 13's P&L sourcing, modeled on the repo's own ADR precedents (`docs/ADR-P182-registration-monitor-statutory-basis.md`):

- **The statutory figure** — Box 13 = the period's operating revenue per the books: the GL journal lines posted to REVENUE-typed accounts (`coa.account_type.code = 'REVENUE'` via the `account_type_id` FK, with the `account_type` VARCHAR fallback for the ORM-created accounts), netted `base_credit − base_debit` (the SGD base columns — the IRAS "return in SGD" doctrine), `journal.entry.entry_date` within the F5 period window. IRAS authority: the "Completing GST returns" page (Box 13 = Revenue, the non-negative box, the exclusions — non-operating income such as income from sale/disposal of fixed assets, grants and gross receipts collected on behalf of others) + the GST Reporting FAQ (the estimated-revenue basis: "it should exclude non-operating income, such as sale/disposal of fixed assets, grants and gross receipts collected on behalf of others"; an error in Box 13 alone does not trigger a correction — the best-estimate field).
- **The exclusions ride the COA** — the type-4 REVENUE family (the seeded 4000 Sales Revenue / 4100 Service Revenue / 4200 Other Operating Revenue / 4300 Discount Allowed) is the operating-income basis; the type-7 OTHER_INCOME family (7000 Interest Income / 7600 Other Income) and the asset/liability families are OUT (the IRAS exclusion list maps 1:1 onto the account-type vocabulary). An operator posting a grant to 7600 or a disposal to the asset family never feeds Box 13; an operator posting a grant to a REVENUE account has miscoded the books (the reconciliation surfaces it, the REVIEWED override stays the remedy).
- **The reconciliation disclosure** — the pre-P183 document-sum survives as the disclosed `box13_document_basis` (the supply-side aggregation the P160 characterization suite pins); `box13_gl_variance` = the GL figure − the document basis; a non-zero variance WARNs through the P120 legacy_fallback_rows pattern (the service warning log + the serializer warnings array + the F5 panel's note). Divergence sources are legitimate: journal-only revenue (accruals — in the GL, invisible to the document path), the tax-point vs entry_date window difference (a backdated tax point lands the document in the F5 window but its journal at the document date), document lines posted to non-REVENUE accounts (the P182 capital-asset class — in the document basis, excluded from the GL basis), void reversals landing in a later period.
- **The stored figure** — `gst."return".box13_total_revenue` carries the GL figure; the two disclosed columns (`box13_document_basis NUMERIC(19,4) NOT NULL DEFAULT 0`, `box13_gl_variance NUMERIC(19,4) NOT NULL DEFAULT 0`) persist the reconciliation through the review/file lifecycle (the P120 precedent: the disclosure survives the row). The negative-box rule is UNCHANGED (the P179 Box-13-only refusal — a credit-note-heavy period netting the GL revenue negative still refuses at the filing gate; `chk_box13_nonnegative` holds).
- **The entity rules** — OUT OF SCOPE this cycle (registered in the forward register, the P182 ADR's own convention): the group-representative / foreign-company / backdated-registration / sole-proprietorship Box-13 contexts and the F8 retained-asset schedule (M-08) are operator-context declarations the platform does not yet model; the ADR's out-of-scope note registers them.
- **The alternatives considered are minuted** — (a) the disclosure-only variant (Box 13 stays document-sourced, the GL reconciliation surfaces the variance) REJECTED: audit 2's H-03 explicitly demands the P&L basis for the STORED figure, and the document basis is not a statutory basis for the revenue box; (b) the sub-type-only variant (only sub-types 401/402, not the whole type-4 family) REJECTED: the seeded type-4 family is the operating-income vocabulary and custom revenue accounts must ride in by construction (the sub_type column is optional on the ORM path — the account_type resolution is the load-bearing seam); (c) the fiscal_period_id join variant (the GL read joins the fiscal period instead of entry_date) REJECTED: the F5 window is a date range, not a fiscal-period row (the twin's parameters are dates), and entry_date is the books' own basis.

## 2. The legs (TDD — the RED evidence is the audit's own H-03 repro list run against the CURRENT service; every leg's GREEN is the new module's measured rows)

### Leg A — the schema rung v1.2.49 (ADDITIVE-ONLY, both databases)

- `database_schema.sql`: the `gst."return"` CREATE TABLE gains the two columns + the column comments (the disclosed reconciliation basis); the header version 1.2.48 → 1.2.49; the rung block + the changelog row land at the schema's tail.
- The idempotent live-DB application (the P120/P178/P182 convention, DEPLOYMENT.md's upgrade matrix row): `ALTER TABLE gst."return" ADD COLUMN IF NOT EXISTS box13_document_basis NUMERIC(19,4) NOT NULL DEFAULT 0, ADD COLUMN IF NOT EXISTS box13_gl_variance NUMERIC(19,4) NOT NULL DEFAULT 0;` — on BOTH databases (dev + test).
- The version-pin family re-pin (`scripts/p183_repin_version_family.py`, modeled on `scripts/p182_repin_version_family.py`): the test files' live pins 1.2.48 → 1.2.49 (the locator-skip convention; a suite's own rung locator keeps its rung version).
- The census: UNCHANGED (no new tables/policies — 39/129/34 holds).

### Leg B — the model + the conformance gate

- `apps/core/models/gst_return.py`: `box13_document_basis` + `box13_gl_variance` fields (DecimalField 19/4, default 0).
- `tests/invariants/test_schema_conformance.py` agreement (the gate that catches model↔DDL drift — the new fields must agree with the DDL exactly).

### Leg C — the service redesign (`calculation_service.py`) + the SQL twin (`gst.compute_f5_return`)

- `_gl_revenue(org_id, start, end)` — the GL read: ONE query over `journal.line` JOIN `journal.entry` JOIN `coa.account` LEFT JOIN `coa.account_type` (`COALESCE(at.code, a.account_type) = 'REVENUE'`), `SUM(base_credit − base_debit)`, `entry_date BETWEEN` — returning the period's P&L operating revenue.
- `get_f5_box_amounts`:
  - the row loop's `boxes["box13"] += amount` RENAMES its accumulator to `boxes["box13_document_basis"]` (the document-sum rides the supply-box branch UNCHANGED — the supply-side boxes 1/2/3 and the RC/P106 branches are untouched);
  - after the loop: `boxes["box13"] = _gl_revenue(...)` (the statutory figure) + `boxes["box13_gl_variance"] = boxes["box13"] − boxes["box13_document_basis"]`;
  - the docstring's box convention moves to the P&L basis (Box 13 = the period's P&L operating revenue; the reconciliation disclosed).
- The SQL twin `gst.compute_f5_return`: the function body gains the same GL read for `v_box13` + the two columns in the INSERT (the twin writes `box13_document_basis` = the document-sum it already computes + the variance); the twin-alignment convention holds (one implementation basis, one truth).

### Leg D — the return service persistence (`return_service.py`)

- `compute_return`/`recalculate`: `gst_return.box13_total_revenue = Decimal(boxes["box13"])` (the GL figure — UNCHANGED line, the value's basis changes) + the two disclosed columns persisted + the non-zero variance warning log (the P120 pattern's exact shape).

### Leg E — the serializers (`apps/gst/serializers.py`)

- The detail serializer's payload gains `box13_document_basis` + `box13_gl_variance` (the `legacy_fallback_rows` shape — top-level detail keys) + the warnings array row at non-zero variance (the disclosure string naming both figures and the remedy: review the reconciliation, correct the books or the code, then pass REVIEWED).

### Leg F — the tests (the audit's own H-03 regression list, TDD-first)

- **NEW `apps/backend/tests/gst/test_box13_gl_sourcing_p183.py`** (riding the p106 module's own fixtures + the conftest account family):
  1. the operating-revenue row — a posted SR sale (4000) → Box 13 = the GL figure (the posted books tie);
  2. the grant row — a MANUAL journal crediting 7600 (Other Income, type 7) → NOT in Box 13 (the IRAS exclusion rides the account type);
  3. the agency-receipt row — a journal crediting 2510/2100 (the liability family) → NOT in Box 13;
  4. the fixed-asset-disposal row — a sales document line posted against a FIXED_ASSET-sub-typed account (the P182 capital-asset class) → the document basis carries it, the GL basis EXCLUDES it, the variance discloses it;
  5. the journal-only-revenue row — a MANUAL journal crediting 4000 with NO document → IN Box 13 (the P&L truth the document-sum missed; the variance = the amount);
  6. the reconciliation keys — `box13_document_basis` + `box13_gl_variance` in the compute payload; the persisted row's columns; the serializer's warnings row at non-zero variance + the quiet-at-zero pin;
  7. the twin alignment — the SQL function's Box 13 + the two columns agree with the service's figures;
  8. the credit-note netting — a posted sales credit note's reversal-direction legs net the GL revenue identically to the document basis;
  9. the negative-Box-13 gate — the GL figure netting negative (a credit-note-heavy period) still refuses at `file_return` (the P179 rule on the statutory figure);
  10. the DDL gate — the two columns exist at the pinned v1.2.49 (the information_schema read, the repin family's own pin convention);
  11. the whole-dollar filing amounts ride the GL figure (the p146 surface);
  12. the FX row — a posted USD sale's base_credit lands the SGD base in the GL (the Box-13 basis is the SGD columns by construction).
- **The premise updates (NOT deletions — the P182 p155 convention):**
  - `test_f5_box_routing_characterization_p160.py`: the module's two box13 rows flip to `box13_document_basis` (the module's purpose is the DOCUMENT routing characterization — the disclosure key IS its truth) + the P183 supersession note;
  - `test_f5_tieout.py`: the fixture's sales documents post through `JournalService.post_invoice` (the production path) → the assertion stays 1600.00 as the GL figure + the premise note;
  - `test_twin_alignment_p148.py`: the `_sale` helper posts → the row stays 100.0000 + the premise note;
  - `test_f5_base_currency_p95.py`: the box13 row flips to `box13_document_basis` (the module's FX truth is the document-side base amounts) + the note;
  - `test_gl_f5_reconciliation_p106.py`: already posts through the production path — expected to stay green (the 4000 postings land the GL basis at the same figures); re-verified in the matrix + the P183 note in the module docstring.

### Leg G — the frontend leg (the F5 panel's variance note — the vitest surface)

- `use-reports.ts`: the GSTReturnDetail interface gains `box13_document_basis: string` + `box13_gl_variance: string` (additive).
- `reports-client.tsx`: the Box-13 variance note (the P124 legacy_fallback_rows note's exact shape — `data-testid="f5-box13-variance-note"`, the warning-class styling, rendering only at non-zero variance: the two figures + the divergence classes + the remedy) + the Box 13 label fix ("Total value of supplies" → "Total value of revenue" — the IRAS form's own noun; the AUD-12 label-drift class).
- The F5 panel suite's rows for the note (the quiet-at-zero pin + the non-zero rendering) — riding the existing reports-page test family.

## 3. The deliverables batch (the owner's mandated extras)

1. **Vitest + Playwright suites/configs** — reviewed and verified aligned (zero threshold changes; the suites are the work: the p183 module + the premise updates + the e2e:full re-run on the remediated tree).
2. **Screenshots** — the canonical 8-page set for the session (`node scripts/capture-screenshots-session.js 377` + `python scripts/verify-screenshots-session.py 377`), slots 2120–2127 under `docs/screenshots/`.
3. **`.env.example`** — the trio re-verified by the zero-drift sweep gate (this cycle adds no env surface).
4. **`docs/DEPLOYMENT.md`** — §7's expected vitest count moves in-step; the §13 ladder row (v1.2.48 → v1.2.49, the idempotent ALTER, both databases); the §16 P183 row; the fresh-host step-by-step guide re-verified.
5. **`API_CLI_Usage_Guide.md`** — **3.97.0 → 3.98.0**: the F5 detail payload's Box-13 basis redefinition (the GL-sourced figure + the two disclosed keys + the warnings row) + the P183 addendum.
6. **`docs/ledgersg_poster.html`** — the counts re-aligned (the badge total with the new rows).
7. **`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`** — §8's counts + the session's own lessons.
8. **The backend Docker four files + the `docker/` z-sandbox family** — re-verified green by the static gates; the expected-totals rows move in-step with the measured counts (the count-parity doctrine); the z-sandbox README/SKILL schema-version pins move to v1.2.49 (the volumes note: the rung is ADDITIVE — a fresh re-initdb carries it; the idempotent ALTER for existing volumes).
9. **The docs batch** — README (the badge/suites surfaces), CLAUDE's Frontend row, PAD's Test Coverage row, AGENTS's twins (the Box-13 row of the F5 Box Model table moves to the P&L basis), CHANGELOG 3.99.16, the corpus bump script (`scripts/bump_status_corpus_p183.py`), the manifest, worklog + `docs/session_377.md`.

## 4. Forward register (registered, not executed)

M-01 (the audit-emit criticality decision) · M-02+M-03 (the rotation/reseal runbook + the ceremony serialization) · M-05 (the reminder outbox) · M-06 (the 4dp summary rounding context) · M-07 (the bounded corpus reader) · M-08 (the F8 retained-asset schedule + the Box-13 entity rules — the ADR's own out-of-scope note: the group-representative / foreign-company / backdated-registration / sole-proprietorship contexts) · AUD-08 (the deactivate factor requirement) · AUD-13 (the compliance-wording product copy) · the mypy tests remainder · the reverse-charge/overseas-vendor registration regimes (the P182 ADR's own out-of-scope note) · the hooks-tier thin siblings (use-reports 51.42%, use-policies 62.96%, use-toast 53.84%).

## 5. The cycle's TODO list (execution order)

- [x] 0. Refresh (git pull to `7f09fe1b`), the mandated doc reviews (session_375, the P182 plan, the worklog, session_376)
- [x] 0a. Environment verified SURVIVED (PG 17.12 at v1.2.48 · Redis · both backends · the web dev server; no setup leg re-ran)
- [x] 0b. The baseline: the five P179 seams + the P182 seams re-read; the configs reviewed; the audit pair's register read; H-03 validated at source (the four defect classes confirmed by code read)
- [x] 0c. The mobile-nav verdict #155 + the translate probe (by execution)
- [x] 0d. The static gates at base (the docs-index + count-parity + corpus + census + runbook families 28 rows, the Docker backend stack family 61 rows — the health self-test PASS)
- [x] Leg A — the ADR (`docs/ADR-P183-box13-pl-sourcing.md`) + the schema rung v1.2.49 (DDL + the idempotent ALTER on both DBs + the repin family script) + the model + the conformance gate
- [x] Leg B — the service redesign + the SQL twin (RED first: the audit's H-03 repro list against the CURRENT service)
- [x] Leg C — the return-service persistence + the serializer payload
- [x] Leg D — the p183 module (the audit's 12-row regression list) + the premise updates
- [x] Leg E — the frontend leg (the type keys + the variance note + the label fix + the suite rows)
- [x] The gate proof: pytest ×2 measured · vitest + coverage gate GREEN (floors UNCHANGED) · tsc/eslint · ruff ×3 · mypy · rls_smoke · mobile-nav verdict #155 POST-change · e2e:full 86/86 · the static gates + the corpus/parity/docs-index/env families
- [x] The deliverables batch (§3, items 1–9)
- [x] worklog + session_377 + the corpus bump + the final commit + the SSH-wrapper push (main only, the key destroyed after)

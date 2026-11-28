# LedgerSG — Remediation Plan (P40 Sprint: The Credit-Note Web Presentation Truth — The Payment-State Semantics + The Original-Invoice Reference + The Entry Path)

**Date:** 2026-11-29 (session 79)
**Base commit:** `62dd4c28` (main — post-P39 + the session-78 log)
**Method for execution:** TDD (RED → GREEN → full gate) for every behavioural change (2 new specs — a backend pytest spec + a frontend vitest spec, plus 1 new e2e spec; their headline gates RED on the base tree for exactly the right reasons — the "Amount Due" red render on a credit note, the absent `related_document` on the detail response, the "Void invoice CN-…" costume, the absent type filter; the control gates PASS on the base tree and must stay green); `skills/` excluded from all checks/tests/compilation; **no schema changes** (v1.2.2 carries forward — every fix is serializer/component level).
**Skills consulted:** `skills/skills-catalog.md` → `tdd` (the red→green loop, the vertical-slice rule, the seam discipline), `code-review`/`code-review-checklist` (Mode C — findings separated from fixes, the severity taxonomy), `debugging-and-error-recovery` (every finding reproduced live at the browser layer before any fix), `rootless-postgresql` (the recycled-sandbox recovery — the data restored + the missing empty-dir set recreated, the DEPLOYMENT.md §3 walkthrough), `agent-browser` (the live probes: the mobile-nav 48th settlement + the credit-note detail-page probes), `nextjs16-tailwind4`/`tailwind-patterns` (consulted for the mobile-nav focus — re-settled clean this session, §1; the payment-state styling changes stay on the established token classes).

---

## 1. Audit inputs (this session's evidence)

- **Repo + docs truth pass:** `git clone https://github.com/nordeim/ledgersg.git` (`62dd4c28`); full reads of `AGENTS.md`, `CLAUDE.md` v2.40.0, `README.md` (badge 1900), `Project_Architecture_Document.md` v3.29.0, `ledgersg_SKILL.md` v2.26.0, `worklog.md`, `docs/session_77.md`, `docs/session_78.md`, the P39 plan + report, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` v3.12.0, `docs/Tailwind-V4-Validation-Report.md`, `skills/skills-catalog.md`.
- **The environment (recovered through the repo's own documented path after the recycle):** rootless **PG 17** on :5432 via `docs/setup_pg_z.sh` + `skills/rootless-postgresql/SKILL.md` — the data directory SURVIVED the recycle (the roles `ledgersg`/`ledgersg_owner`/`ledgersg_app`, both databases, the v1.2.2 schema at 37 dev tables all intact) but the unclean shutdown had lost the EMPTY housekeeping subdirectories + the stale `postmaster.pid`; the set recreated + WAL recovery completed — no data loss, no re-initdb (the DEPLOYMENT.md §3 recovery path, walked live again this session). **Redis 8.0.2** on :6379 relaunched via the conf-file `bind 127.0.0.1 ::1` form (PONG on both loopbacks). The backend venv (Python 3.12.16, Django 6.0.10), the web tree `node_modules` + Playwright chromium re-provisioned; `manage.py check` green (the one documented W001).
- **The baseline reproduction (pre-change, this session — all gates exact):** backend `pytest --reuse-db --no-migrations -q` **1159P/0F/5S (31.18s)** · vitest **698/698 (85 files, 111.53s)** · `npx tsc --noEmit` **0 errors** · whole-tree eslint **0E/0W** · live `test:e2e:full` **43/43 (2.7m)** · `rls_smoke.py` **13/13 as `ledgersg_app`** (the :8001 instance) · `mobile-nav-audit.js` **17/17** (the forty-eighth settlement) · the dedicated Tailwind v4 `translate` probe: **PASS** (mid-flight count 7; `transitionProperty "transform, translate, visibility"`; Escape closes) · `make lint-mechanical` exit 0 · the production ruff count **148** exact · the tests-tree count **73** exact · `npm audit` **0 across dev+prod** · `build:server` green · `prod-csp-smoke.js` **5/5**. **All documented gates reproduced exactly — the P39 state holds.**
- **The named focus — the mobile-nav verdict (forty-eighth settlement):** **WORKING as expected; NO remaining TailwindCSS v4 bug on this surface.** The live probe re-verified the full contract at 375/800/1280 (17/17) and the `translate` probe re-sampled the slide mid-flight — the P23 fix (`transition-[transform,translate,visibility]` in `apps/web/src/components/layout/shell.tsx`) holds. `docs/Tailwind-V4-Validation-Report.md` + the `nextjs16-tailwind4`/`tailwind-patterns` skills consulted — the v4 CSS-first posture and the space-y margin trap stay the documented hazards; neither is present on this surface.
- **The standing test-suite task (vitest + playwright configs):** verified IN PLACE and current — `apps/web/vitest.config.ts` + `apps/web/playwright.config.ts` driving **698 vitest specs (85 files) + 43 e2e specs** — all green this session.
- **The audit (Mode C) of the P39 slice** (commit `3672db9d`, verified in source this session): the `send_email` type gate carries the emailable set {SALES_INVOICE, SALES_CREDIT_NOTE}; `DOCUMENT_TYPES` carries the central `email_noun` registry; the email templates type-gate (noun body, "Total:" on the credit-note branch, the guarded Due Date line); the P39 spec present — **0 new findings in the P39 slice**.
- **The fresh findings (this session's audit — the P39 deferred register's own candidates, re-audited live at the browser layer + one NEW discovery):**
  - **(a) The credit-note payment-state block (the P39 register's candidate — CONFIRMED live):** `invoice-detail-client.tsx:240` — `showPaymentState = !isVoid && !isQuote` — no credit-note branch. Live browser probe on the demo credit note (CN-00001, APPROVED, amount_paid 0.00, amount_due 272.50): the totals column renders **"Amount Paid 0.00"** and **"Amount Due 272.50"** with the due value in `text-alert` RED. A credit note is not a customer debt — the customer does not owe SGD 272.50; the value is the UNAPPLIED CREDIT that nets against the original invoice (INV-00001). The block communicates the money direction exactly backwards (the P6/F-11 payment-state surface, truthful for invoices since P6, was never type-aware).
  - **(b) The detail serializer omits `related_document` (the P39 register's candidate — CONFIRMED live):** `InvoiceDocumentDetailSerializer` (serializers.py:199) omits the field while (i) the LIST serializer carries `related_document_id`, (ii) the CREATE serializer accepts `related_document_id` (P14/H-4: REQUIRED at the service layer for credit notes), (iii) the customer-facing PDF renders the "Original Invoice" block since P37 (the IRAS requirement: "a credit note must show the number and date of the original tax invoice"). Live browser probe: the credit-note detail page renders ZERO occurrences of the original-invoice reference — the operator cannot see which invoice a credit note corrects without downloading the PDF (the compliance-critical reference is invisible on the operator surface while the customer sees it).
  - **(c) The credit-note entry-path gap (NEW this session):** the invoices list hardcodes `type: "SALES_INVOICE"` (invoices-client.tsx:121, the P9/C-2 filter — correct for its original purpose) and NO other UI surface links to a credit note: the quotes list sends its own filter, the banking allocation section filters to SALES_INVOICE/PURCHASE_INVOICE, the dashboard links only to `/invoices/new`. The ONLY surface in the web app that acknowledges credit notes exist is the direct-URL detail page (`/invoices/{cn-id}`) — reachable by pasting a UUID, not by navigation. The web app can neither list nor navigate to a document class its backend fully supports (create, approve, PDF, email since P39, InvoiceNow since P38).
  - **(d) The void dialog's invoice-hardcoded copy (the P39 raw-type-in-a-costume class, on the web surface):** `invoice-detail-client.tsx:596/648` — the dialog title and button hardcode "Void invoice {document_number}" / "Void invoice". Live browser probe on CN-00001: the confirmation reads **"Void invoice CN-00001?"** with the button "Void invoice" — a destructive-action confirmation naming the wrong document class (the `docNoun` variable exists at :108 for the quote variant but the dialog ignores it — the QUOTE surface renders "Void invoice QT-…?" today, the same defect one variant over).

**Combined findings (this session's audit): 0 Critical / 3 High / 1 Low.**

## 2. Findings (verified, with evidence anchors)

### High

**FE-P40-H1 — the credit-note payment-state block presents a credit as a customer debt.**

The payment-state surface (P6/F-11) must be type-aware, mirroring the P39 email-noun pattern: on a credit note, `amount_paid` is the APPLIED credit and `amount_due` is the UNAPPLIED credit (the allocation engine's own vocabulary — "allocated"/"outstanding"). The fix:

- The payment-state block relabels on the credit-note branch: **"Amount Applied"** / **"Amount Unapplied"** (the invoice path stays byte-identical: "Amount Paid" / "Amount Due").
- The unapplied value drops the `text-alert` RED on the credit-note branch (red communicates owed money — exactly backwards for a credit); neutral `text-text-primary` unless fully applied (the `isPaid` green stays — a fully-applied credit note is settled truth).
- The invoice branch stays byte-identical (labels + styling — the pinned `invoice-detail-page.test.tsx:203` gate untouched).

**BE/FE-P40-H2 — the original-invoice reference is invisible on the operator surface.**

The detail serializer gains the nested `related_document` (additive, the P39 register's own fix sketch):

- **`InvoiceDocumentDetailSerializer`** gains a read-only nested `related_document` — `{id, document_number, issue_date}` (a new lightweight `RelatedDocumentSerializer`; the FK is the model's own `related_document` self-FK, `apps/core/models/invoice_document.py:139`). Additive: every existing field keeps its value (the invoice path serializes `null`).
- **`get_document`** (document_service.py:174) gains `select_related("related_document")` — the reference rides the document SELECT; the detail seam stays bounded (no new SELECT touching account/tax_code; the P29 pins stay green; a credit-note detail costs the same bounded query set as an invoice detail — pinned by a new query-parity gate).
- **The frontend renders the block:** a credit note with `related_document` renders a linked badge in the header meta area — **"Original INV-00001"** (aria-label "Original invoice INV-00001") navigating to `/invoices/{related.id}` — mirroring the PDF's "Original Invoice" label (the P37 authority). The `InvoiceDetail` TS type gains the optional `related_document` field.

**FE-P40-H3 — the credit-note entry path: no UI navigation reaches a credit note.**

The invoices list page (the sales-documents surface) gains a type filter — the minimal honest entry path:

- A type select beside the search input (`aria-label="Filter by document type"`): **Invoices** / **Credit notes**, defaulting to Invoices — the default view is byte-identical to today's (every existing list pin green by construction: the `type: "SALES_INVOICE"` query, the heading, the search behavior).
- Selecting "Credit notes" re-queries with `type=SALES_CREDIT_NOTE` and **resets the offset to 0** (the P27 filter-change state-machine lesson — the banking payment-list pattern).
- The heading/subtitle/search placeholder/empty-state copy follow the type (Invoices: unchanged; Credit notes: "Credit notes" / "Manage credit notes issued against your invoices" / "Search credit notes…" / "No credit notes yet — credit notes you issue against invoices appear here."). The "New Invoice" CTA renders only on the invoice branch (credit-note creation is API-only today — a create flow is its own product decision, registered deferred).

### Low

**FE-P40-L1 — the void dialog's invoice-hardcoded copy on non-invoice documents.**

The dialog noun derives from the document type (the existing `docNoun` pattern extended): "Void credit note CN-…?" / "Void quote QT-…?" / "Void invoice INV-…?" (title + button). The description's invoice-specific clause ("paid invoices require a credit note instead") renders only on the invoice branch — on the credit-note/quote branches the generic truth stays ("Voiding posts a reversing journal entry (drafts simply retire) and marks the document VOID. Documents with payment allocations must be unallocated first. This cannot be undone.").

**DOC-P40-L2 — the docs truths roll forward with the sprint** (the standing DOC-L pattern): README badge/counts + the P40 milestone, CLAUDE 2.40.0 → 2.41.0, AGENTS header + the P40 lesson (the entry-path class — a surface that exists only at a URL nobody navigates to is a phantom surface; the register's "presentation semantics only" framing missed that NO path reached the page), SKILL 2.26.0 → 2.27.0, PAD 3.29.0 → 3.30.0, DEPLOYMENT.md (the §7 expected-count truth), the API guide v3.12.0 → v3.13.0 (the P40 addendum: the detail serializer's `related_document` object — an additive field on `GET /documents/{id}/`), ci.yml (the header counts), the worklog + the session-79 log.

## 3. The execution plan (phases, TDD)

### Phase 1 — RED: the new specs

| Task | Test (RED first) |
|---|---|
| T1 | **The backend spec:** NEW `tests/integration/test_credit_note_presentation_p40.py` — **(RED gates, fail on the base tree for exactly the right reasons):** (i) the detail serializer carries `related_document` as `{id, document_number, issue_date}` for a credit note with an original (RED: the key is absent); (ii) the HTTP detail response for a credit note carries the nested reference with the REAL original document number (RED: absent); **(control gates, PASS on the base tree and must stay green):** (iii) the invoice detail response carries every existing field unchanged with `related_document` absent-or-null (the additive contract — the P6/F-11 pins re-asserted from this spec); (iv) the LIST serializer still carries `related_document_id` (the P9/C-6 pin); **(the query-parity gate):** (v) the credit-note detail endpoint issues the SAME bounded set of SELECTs as the invoice detail endpoint (a credit note must not cost more queries than an invoice — the P29 discipline extended to the reference join); **(vi)** the create-with-`related_document_id` round trip: a credit note created through the service serializes its original reference on the detail response (the create → detail journey). |
| T2 | **The frontend spec:** NEW `src/__tests__/p40-credit-note-presentation.test.tsx` — **(RED gates):** (i) a credit-note detail renders "Amount Applied" + "Amount Unapplied" and never "Amount Due"/"Amount Paid" (RED: the invoice labels today); (ii) the unapplied value carries no `text-alert` class on the credit-note branch (RED: `text-alert` today); (iii) a credit note with `related_document` renders the linked "Original INV-…" badge navigating to the original's detail route (RED: nothing today); (iv) the void dialog on a credit note reads "Void credit note CN-…?" with the button "Void credit note" (RED: "Void invoice CN-…?"); (v) the void dialog on the quote variant reads "Void quote QT-…?" (RED: "Void invoice QT-…?"); (vi) the invoices list renders the type filter (label "Filter by document type", options "Invoices"/"Credit notes", default "Invoices"); (vii) selecting "Credit notes" re-queries with `type: "SALES_CREDIT_NOTE"` AND resets the offset to 0 (RED: no filter today — the query never carries the credit-note type); **(control gates, PASS on the base tree and must stay green):** (viii) an invoice detail keeps "Amount Paid"/"Amount Due" + the red due styling byte-identical (the P6/F-11 pin re-pinned from this spec); (ix) an invoice detail without a related document renders no "Original" badge; (x) the void dialog on an invoice keeps "Void invoice INV-…?"; (xi) the default list query keeps `type: "SALES_INVOICE"` (the P9/C-2 pin re-pinned). |
| T3 | **The e2e spec:** NEW `e2e/credit-notes.spec.ts` (backend-gated: `E2E_API_URL`, the session.spec.ts skip convention) — the live journey: the invoices page → the type filter "Credit notes" → the list surfaces the demo credit note row (CN-…) → the detail page renders "Original INV-…" + "Amount Unapplied" (the end-to-end proof of all three High findings in one journey; the demo substrate's CN-00001 → INV-00001 pair is the fixture). |

### Phase 2 — GREEN: the fixes

| Task | Fix | Verification |
|---|---|---|
| T4 | **The serializer:** `RelatedDocumentSerializer` (id, document_number, issue_date — read-only, the nested `source="related_document"`) on `InvoiceDocumentDetailSerializer`; the docstring records the P40 rationale (the P37 PDF pattern extended to the API surface). | T1 (i)/(ii)/(vi) |
| T5 | **The query seam:** `get_document` gains `select_related("related_document")` (the reference rides the document SELECT — one JOIN, no N+1). | T1 (v) |
| T6 | **The payment-state semantics:** `invoice-detail-client.tsx` — the `isCreditNote` branch (derived from `document_type`); the relabelled rows + the neutral unapplied styling; the linked "Original" badge in the header meta (only when `related_document` is present on a credit note). | T2 (i)/(ii)/(iii) |
| T7 | **The void-dialog noun:** the title/button/description derive the noun from the document type (`docNoun` extended: quote / credit note / invoice; the invoice-specific clause branch-gated). | T2 (iv)/(v)/(x) |
| T8 | **The type filter:** `invoices-client.tsx` — the select (Invoices/Credit notes), the offset reset on change (the P27 render-time pattern), the type-aware heading/subtitle/placeholder/empty-state; the CTA branch-gated. | T2 (vi)/(vii)/(xi) |
| T9 | **The TS type:** `InvoiceDetail` gains `related_document?: { id: string; document_number: string; issue_date: string \| null } \| null` (the honest contract). | `tsc` 0 |

### Phase 3 — the full gate matrix + the live contracts + the screenshots

1. The complete gate set on the remediated tree (both backends restarted on the remediated code — the `--noreload` lesson): backend pytest (**expect 1159 + the P40 gates**) · vitest (**expect 698 + the P40 gates, 85+ files**) · `tsc` 0 · whole-tree `eslint` 0E/0W · live `test:e2e:full` (**expect 43 + 1 = 44**) · `rls_smoke` **13/13 as `ledgersg_app`** · `mobile-nav-audit.js` **17/17** (the forty-ninth settlement) · the `translate` probe re-PASS · `build:server` green + `prod-csp-smoke.js` 5/5 · `make lint-mechanical` exit 0 · the production ruff count stays **148** / tests **73** (the new code clean by construction — line-length ≤ 100, no touched lint class).
2. **The live contract re-verification:** on the demo substrate — the credit-note journey through the browser: the invoices page → "Credit notes" → the CN-00001 row → the detail page renders "Original INV-00001" (linked) + "Amount Applied 0.00" / "Amount Unapplied 272.50" (neutral); the invoice detail page stays byte-identical ("Amount Paid"/"Amount Due" red); the void dialog reads "Void credit note CN-00001?"; the API probe: `GET /documents/{CN-00001}/` carries `related_document: {id, document_number: "INV-…", issue_date}`.
3. Screenshots: 8 DOM-verified captures (`docs/screenshots/272-279_*_session79.png`, md5-unique + non-blank pixel-verified, the session-76 capture conventions) — the P40 surfaces featured (the credit-notes list view [the new entry path], the credit-note detail page [the relabelled payment state + the Original badge], the credit-note void dialog [the noun truth], the invoice detail [the byte-stable invoice path]), plus the standing set (the invoices list, the banking payments, the dashboard, the mobile drawer closed/open).
4. The `.env.example` truth verification (the config-readers sweep re-run on the touched files; no new env vars expected — the fixes read DB fields + the document type, not the environment).

### Phase 4 — the docs truth pass

| Doc | Update |
|---|---|
| README.md | the badge/test arithmetic (the suite totals), the status-table rows, the P40 milestone section |
| CLAUDE.md | version 2.40.0 → 2.41.0, the status block, the P40 milestone block |
| AGENTS.md | the header gate row, the P40 lesson (the phantom-surface class — a page reachable only by pasting its URL is not a surface; when the register says "presentation semantics only", check whether any path reaches the surface at all) |
| ledgersg_SKILL.md | the quick-ref numbers, version 2.26.0 → 2.27.0 |
| Project_Architecture_Document.md | the test-count rows, version 3.29.0 → 3.30.0 |
| docs/DEPLOYMENT.md | the §7 expected-count truth (the new spec counts), any drift found corrected |
| API_CLI_Usage_Guide.md | v3.12.0 → v3.13.0: the P40 addendum — the `related_document` object on the document detail response (additive; the invoice path serializes null), the example payload for a credit note |
| worklog.md | the session-79 entry |
| docs/session_79.md | the session log |

## 4. Deferred register (updated, carried forward)

**Fixed this sprint (removed from the register):** the credit-note UI presentation semantics (the P39 NEW registration — the payment-state block + the `related_document` exposure, both confirmed live this session) + the NEW discoveries: the entry-path gap + the void-dialog noun.

**Still deferred (with rationale, unchanged unless noted):**
- **The credit-note creation UI:** the invoices page gains the LIST/DETAIL truth this sprint; a credit-note CREATE flow (the form's related-invoice picker + the P14/H-4 cap UX) is its own product decision with its own form design — registered, not shipped (the API path is the documented creation surface today).
- **The quote detail's converted-invoice link:** the serializer now exposes `related_document` for quotes too (the converted invoice), but the quote detail page renders no link — an additive FE pass with its own vitest pin (the CONVERTED badge pattern exists on the list); registered.
- **The ruff semantic batch — 148 production findings** (unchanged unless the edits touch a lint class — they should not): UP045/UP006/UP007/UP035×105 (typing modernization; the mypy-gate conversation stays the registered precondition), E501×38 + `ruff format` (160 files), S110×4, N818×1.
- **The tests/-tree residual — 73 findings** (E501×73 — the format axis).
- The `unit_code` modeling gap; the Invoice-path BillingReference declaration; BR-CO-11/12/18 (each with its registered precondition); the Storecove adapter's outbound call (the registered unverifiable item); the `/accounts/search/` limit-contract migration; the capped-default flip; the audit-log INSERT policy (DDL); BE-L3/BE-L4 locking; the CSV errors[] strings; dead-letter design; UEN checksum; the NULL-context SELECT tradeoff; H-05b models; PaymentsTab prefill; the TanStack incompatibility; the membership-cache window; the P20-era FE-M2/M3 designs; the credit-note allocation-model decision (P8's register); CI hardening (the mypy gate); the version-story reconciliation — the P21–P39 deferred registers carry forward unchanged.

## 5. Acceptance criteria

- The new backend spec executed: the RED gates RED on the base tree for exactly the right reasons (the absent `related_document` key at both the serializer and HTTP seams); the controls PASS on the base tree; all GREEN after the fixes.
- The new frontend spec executed: the seven RED gates RED on the base tree (the "Amount Due" red render, the absent Original badge, the "Void invoice CN-…" costume, the absent type filter, the missing offset reset); the four controls PASS on the base tree; all GREEN after the fixes.
- The backend suite green (1159 + the P40 gates, 0 failed, 5 skipped); the web suite green (698 + the P40 gates); e2e:full **44/44** on the live stack; `tsc` 0; eslint 0E/0W; `make lint-mechanical` exit 0; ruff production **148** / tests **73** unchanged.
- The live contract re-verification: the browser journey through the type filter reaches CN-00001's detail; "Original INV-…" renders linked; "Amount Unapplied" renders neutral; the void dialog reads "Void credit note CN-00001?"; the invoice detail stays byte-identical.
- `skills/` untouched by code checks; `git status` shows only the intended files.
- Plan + report saved under `docs/` in the `REMEDIATION_*_P40*` convention; the session log `docs/session_79.md`; the worklog updated; 8 pixel-verified screenshots (272-279).

## 6. Open decisions (resolved with judgment)

- **The type filter ships as a two-option select (Invoices / Credit notes), not a "documents" mega-list:** the P9/C-2 lesson named the exact hazard of untyped lists (every document rendered as an invoice); the PURCHASE_* types stay out (no bills surface exists — the registered product gap; the banking make-payment allocation owns bills). Quotes keep their own page (the established IA).
- **The default view stays byte-identical (type=SALES_INVOICE):** every existing list pin (vitest + e2e) stays green by construction; the filter is additive.
- **The payment-state labels are "Amount Applied" / "Amount Unapplied":** the allocation engine's own vocabulary (allocated/outstanding), suffixed "Amount" to mirror the invoice rows' shape; not "Credited"/"Refunded" (a refund is a PAYMENT direction this model does not take — the credit nets against the original invoice).
- **The unapplied value renders neutral, not red:** red on the invoice branch communicates owed money; on a credit note the same signal communicates the exact opposite direction. Green stays for fully applied (`isPaid`).
- **The Original block renders ONLY for credit notes (not quotes):** the quote variant's `related_document` is the CONVERTED invoice — a different semantic (a forward link, not a correction reference) with its own label design; registered deferred, not shipped half-labelled.
- **The serializer nests `{id, document_number, issue_date}`, not the full detail shape:** the PDF's own context contract (the number + the date are the IRAS-required pair); the FE link needs the id; no totals re-serialization (a credit note is capped against the original — the amounts live on the credit note itself).
- **No new e2e beyond the one journey spec:** the type filter + the detail truths are one browser journey; the deeper payment-state matrix stays in the vitest spec (the P38/P39 e2e-minimalism precedent).
- **The static toast copy stays** ("Invoice sent / The invoice has been sent via email." — the P39 §6 decision, unchanged).
- **The UP batch / E501 + format axis / N818 / mypy gate stay out (again):** the registered preconditions are unchanged.

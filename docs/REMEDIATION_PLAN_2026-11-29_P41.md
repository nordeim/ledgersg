# LedgerSG — Remediation Plan (P41 Sprint: The Workflow-Affordance Truth — The Record-Payment Gate + The Converted-Invoice Link + The Noun Costumes)

**Date:** 2026-11-29 (session 82)
**Base commit:** `ec9c9e8f` (main — post-P40 + the session-79/80/81 logs)
**Method for execution:** TDD (RED → GREEN → full gate) for every behavioural change (1 new vitest spec + 1 new e2e test + 1 additive assertion in the existing P40 e2e journey; the headline gates RED on the base tree for exactly the right reasons — the Record Payment CTA rendering on a credit note, the absent converted-invoice link on the quote detail, the invoice-noun loading copy on the quote variant; the control gates PASS on the base tree and must stay green); `skills/` excluded from all checks/tests/compilation; **no schema changes** (v1.2.2 carries forward); **no backend changes** (an FE-only sprint — the one backend-adjacent dimension, the `allocate()` document-type gate, is the P8-registered credit-note allocation-model decision and stays registered, untouched).
**Skills consulted:** `skills/skills-catalog.md` → `tdd` (the red→green loop, the vertical-slice rule), `code-review`/`code-review-checklist` (Mode C — findings separated from fixes, the severity taxonomy), `debugging-and-error-recovery` (every finding reproduced live at the browser layer — plus one executed API probe — before any fix), `rootless-postgresql` (the recycled-sandbox recovery — the data restored + the missing empty-dir set recreated, the DEPLOYMENT.md §3 walkthrough), `agent-browser` (the live probes: the mobile-nav fiftieth settlement + the credit-note Record-Payment probe + the quote-detail probe), `nextjs16-tailwind4`/`tailwind-patterns` (consulted for the mobile-nav focus — re-settled clean this session, §1), `principle-prove-it-works` (the executed allocation probe: the hazard's state mutation observed, then reverted).

---

## 1. Audit inputs (this session's evidence)

- **Repo + docs truth pass:** `git clone https://github.com/nordeim/ledgersg.git` (`ec9c9e8f`); full reads of `AGENTS.md`, `CLAUDE.md` v2.41.0, `README.md` (badge 1921), `Project_Architecture_Document.md` v3.30.0, `ledgersg_SKILL.md` v2.27.0, `worklog.md`, `docs/session_79.md`, `docs/session_80.md`, `docs/session_81.md`, the P40 plan + report, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` v3.13.0, `docs/Tailwind-V4-Validation-Report.md`, `skills/skills-catalog.md`.
- **The environment (recovered through the repo's own documented path after the recycle):** rootless **PG 17** on :5432 via `docs/setup_pg_z.sh` + `skills/rootless-postgresql/SKILL.md` — the data directory SURVIVED the recycle (the roles `ledgersg`/`ledgersg_owner`/`ledgersg_app`, both databases, the v1.2.2 schema with 38 domain + 7 public dev tables intact) but the unclean shutdown had left the stale `postmaster.pid`; removed (no process), the empty housekeeping subdirectories recreated + WAL recovery completed — no data loss, no re-initdb (the DEPLOYMENT.md §3 recovery path). **Redis** on :6379 relaunched via the conf-file `bind 127.0.0.1 ::1` form (PONG on both loopbacks). The backend venv (Python 3.12.16, Django 6.0.10) + the web `node_modules` + Playwright chromium (v1.58.2's matching build) re-provisioned; `manage.py check` green (the one documented W001); the demo substrate re-bootstrapped idempotently (`scripts/bootstrap_demo_substrate_session40.sh`: user/org/contact/invoice/credit-note OK, 79 ledger lines, 13 approved invoices; a NEW quote QT-00001 → INV-00031 pair created through the public API as this session's audit fixture, converted live).
- **The baseline reproduction (pre-change, this session — all gates exact):** backend `pytest --reuse-db --no-migrations -q` **1166P/0F/5S (31.37s)** · vitest **710/710 (86 files, 116.39s)** · `npx tsc --noEmit` **0 errors** · whole-tree eslint **0E/0W** · live `test:e2e:full` **45/45 (2.8m)** · `rls_smoke.py` **13/13 as `ledgersg_app`** (the :8001 instance) · `mobile-nav-audit.js` **17/17** (the fiftieth settlement) · the dedicated Tailwind v4 `translate` probe: **PASS** (mid-flight samples `-96.72% → -69.29% → -40.96%` interpolating; `transitionProperty "transform, translate, visibility"`; Escape closes) · `make lint-mechanical` exit 0 · the production ruff count **148** exact · the tests-tree count **73** exact · `npm audit` **0 across dev+prod** · `build:server` green · `prod-csp-smoke.js` **5/5**. **All documented gates reproduced exactly — the P40 state holds.**
- **The named focus — the mobile-nav verdict (the fiftieth settlement):** **WORKING as expected; NO remaining TailwindCSS v4 bug on this surface.** The live audit re-verified the full contract at 375/800/1280 (17/17 — the closed-aside `visibility:hidden`, the X hit-target, the overlay, the overflow, the console-error class, the space-y margin trap) and the dedicated `translate` probe re-sampled the slide mid-flight — the P23 fix (`transition-[transform,translate,visibility]` in `apps/web/src/components/layout/shell.tsx:289`) holds. `docs/Tailwind-V4-Validation-Report.md` + the `nextjs16-tailwind4`/`tailwind-patterns` skills consulted — the v4 CSS-first posture and the space-y margin trap stay the documented hazards; neither is present on this surface.
- **The standing test-suite task (vitest + playwright configs):** verified IN PLACE and current — `apps/web/vitest.config.ts` + `apps/web/playwright.config.ts` driving **710 vitest specs (86 files) + 45 e2e specs**, all green this session. The P41 sprint adds its own specs to them (§3).
- **The audit (Mode C) of the P40 slice** (commit `3e9ffd44`, verified in source this session): the `RelatedDocumentSerializer` + the additive `related_document` field, `get_document`'s `select_related("related_document")`, the `isCreditNote` payment-state branch + the Original badge, the `voidNoun` derivation, the list type filter (the P27 offset-reset state machine), the `SalesDocType` views — **structurally clean; 0 new findings in the P40 slice itself.** The fresh findings are the sibling affordances the P40 widening EXPOSED (the P39 lesson: when a sprint widens one gate on a surface, sweep the same surface's siblings — P40 made credit notes REACHABLE, so the credit-note detail page's OWN toolbar affordances met real users for the first time).
- **The fresh findings (this session's audit — every defect reproduced live before any fix):**
  - **(a) The Record Payment CTA renders on credit notes (the money-direction workflow hazard):** `invoice-detail-client.tsx:229` — `canRecordPayment = !isQuote && [SENT, APPROVED, OVERDUE, PARTIALLY_PAID].includes(status)` — the gate excludes QUOTES, never credit notes (the P40 sibling of the P38 InvoiceNow-button class: a gate that forgot a type it should exclude). **Live-reproduced end to end:** the CTA renders on the demo CN-00001 (APPROVED) with href `/banking/?receive=1&contact=…&document={CN-id}&amount=272.5000`; the receive-payment form opens prefilled — but the AllocationSection queries `type=SALES_INVOICE` only (allocation-section.tsx:48), so **the prefilled CN allocation entry is INVISIBLE in the form** (no row, no amount input shows it) while the hidden state rides the submit verbatim (receive-payment-form.tsx:112 spreads `allocations`). **Executed proof:** POST `/banking/payments/receive/` with the traced payload → **201** — CN-00001 mutated APPROVED → **PAID**, amount_paid 0 → 272.50, amount_due 272.50 → 0, while the original INV-00001 (1090.00) stayed **un-netted** — the credit consumed by a cash receipt that nets to nothing, the customer's real invoice still outstanding. (The backend `allocate()` carries no document-type gate — the P8-registered allocation-model decision; the probe was reverted by voiding the payment, the substrate restored exactly.)
  - **(b) The quote detail page does not render the converted-invoice reference (the P40 register's own deferred candidate, confirmed live):** the quote QT-00001 converted to INV-00031 through the public API; the quote **detail response** carries `related_document` (the P40 serializer widening applies to quotes too — `{id, document_number, issue_date}`), but the browser probe found **zero occurrences of INV-00031, zero "converted invoice" text, and zero document links** on the quote detail page (its only `/invoices/` links are the nav sidebar + the New Invoice CTA). The quotes LIST shows the CONVERTED badge (P9/C-6); the DETAIL page — the surface the operator opens to act on a quote — shows nothing about where the quote went.
  - **(c) The invoice-noun costumes on the quote variant (the P40 voidNoun costume class, two lines over):** `invoice-detail-client.tsx:170` — the loading state reads **"Loading invoice…"** on the quote variant; `invoice-detail-client.tsx:158` — the no-org guard reads **"Select an organisation to view its invoices."** on the quote variant. The error state already derives `docNoun` correctly (line 191); the loading + guard states were never swept (the same class the P40 fix closed for the void dialog).

**Combined findings (this session's audit): 0 Critical / 1 High / 1 Medium / 1 Low.**

## 2. Findings (verified, with evidence anchors)

### High

**FE-P41-H1 — the Record Payment CTA renders on credit notes and silently submits an invisible allocation against them.**

The Record Payment affordance is an INVOICE workflow (`receive-payment-form.tsx`: "P9/B-3b: settle the contact's open invoices with this payment"; the AllocationSection lists `type=SALES_INVOICE` only). On a credit note the CTA is a money-direction hazard three layers deep: (i) the label promises settling a credit as if the customer paid it; (ii) the deep-link prefill carries an allocation entry the form never displays (the allocation list cannot show it — it queries invoices); (iii) the submit rides the invisible entry verbatim and the backend accepts it (no type gate — the P8-registered model decision), mutating the credit note to PAID while the original invoice stays outstanding. The fix (the P38 InvoiceNow-button pattern — the UI affordance matches the supported workflow, the wider model question stays registered):

- `canRecordPayment` gains `!isCreditNote` — the CTA renders exactly on the document types the receive-payment form supports (invoices; quotes already excluded; bills own the banking make-payment surface).
- The invoice path stays byte-identical (the pinned P9/B-3b contract — the existing `invoice-detail-page.test.tsx:344` gate re-asserted from the new spec).
- **No backend change:** the `allocate()` document-type question is the P8-registered credit-note allocation-model decision — foreclosing it with a hard type gate is a product decision, not a UI-truth fix; the UI gate closes every reachable path to the hazard (the deep-link prefill was the only producer of CN allocations in the UI).

### Medium

**FE-P41-M2 — the quote detail page does not render the converted-invoice reference.**

The serializer has carried `related_document` for quotes since P40 (the converted invoice — `convert_quote_to_invoice` persists `quote.related_document = invoice`); the quotes list surfaces the CONVERTED badge; the quote DETAIL page renders nothing. The operator who converts a quote cannot see which invoice it became without cross-referencing the invoice's own reference text on another surface. The fix (additive — the credit-note Original-badge pattern with the quote-true label):

- The quote variant with `related_document` renders a linked badge in the header meta area: **"Invoice INV-00031"** (`aria-label "Converted invoice INV-00031"`) navigating to `/invoices/{related.id}` — the forward-link semantic (a quote's reference is where it WENT; a credit note's is where it came FROM — the register's "own label design" requirement).
- The credit-note Original badge stays untouched (the P40 gate); a quote without `related_document` (unconverted) renders no badge; the invoice variant renders no converted badge.

### Low

**FE-P41-L1 — the invoice-noun costumes on the quote variant's loading + no-org states.**

The loading state reads "Loading invoice…" and the no-org guard "Select an organisation to view its invoices." on the quote variant — the noun derives from the variant (`docNoun`), exactly as the error state already does. Two lines, both swept with the same fix.

**DOC-P41-L2 — the docs truths roll forward with the sprint** (the standing DOC-L pattern): README badge/counts + the P41 milestone, CLAUDE 2.41.0 → 2.42.0, AGENTS header + the P41 lesson (the affordance-sibling class — when a sprint opens a surface, the surface's OWN toolbar affordances meet users for the first time; sweep them in the same pass), SKILL 2.27.0 → 2.28.0, PAD 3.30.0 → 3.31.0, DEPLOYMENT.md (the §7 expected-count truth), ci.yml (the header counts), the worklog + the session-82 log. **The API guide stays at v3.13.0** — the sprint changes no API contract (the fixes are component-level; the serializer field the quote badge renders has shipped in P40).

## 3. The execution plan (phases, TDD)

### Phase 1 — RED: the new spec

| Task | Test (RED first) |
|---|---|
| T1 | **The vitest spec:** NEW `src/__tests__/p41-workflow-truth.test.tsx` — **(RED gates, fail on the base tree for exactly the right reasons):** (i) a credit-note detail (APPROVED) renders NO "Record Payment" link (RED: renders today with the CN document + amount in its href); (ii) a quote detail whose `related_document` is set renders the linked "Invoice INV-…" badge (aria-label "Converted invoice INV-…") navigating to the invoice's detail route (RED: nothing today); (iii) the quote variant's loading state renders "Loading quote…" (RED: "Loading invoice…" today); (iv) the quote variant's no-org guard reads "Select an organisation to view its quotes." (RED: "…its invoices." today); **(control gates, PASS on the base tree and must stay green):** (v) an invoice detail in each of SENT/APPROVED/OVERDUE/PARTIALLY_PAID KEEPS the Record Payment link, prefilled with the document + amount (the P9/B-3b pin re-asserted from this spec); (vi) an invoice detail in PAID/VOID/DRAFT keeps no Record Payment (re-asserted); (vii) a quote without `related_document` renders no converted badge; (viii) an invoice detail renders no converted badge; (ix) the credit-note Original badge + the Applied/Unapplied vocabulary stay (the P40 pins re-asserted); (x) the invoice variant's loading state keeps "Loading invoice…". |
| T2 | **The e2e additions:** NEW test in `e2e/quotes.spec.ts` — the converted-link journey, self-stocked through the public API (the invoices-pagination-spec precedent): create a DRAFT quote → convert it → open the quote detail → the linked "Invoice INV-…" badge renders → it navigates to the converted invoice's detail page (h1 = the INV- number). PLUS one additive assertion in the existing `e2e/credit-notes.spec.ts` first journey: after the detail-page assertions, the page renders NO Record Payment affordance (the browser proof of H1 on the real demo credit note). |

### Phase 2 — GREEN: the fixes

| Task | Fix | Verification |
|---|---|---|
| T3 | **The Record Payment gate:** `invoice-detail-client.tsx` — `canRecordPayment` gains `!isCreditNote` (the comment records the P41 rationale + the P8-registered model decision the UI gate deliberately does not foreclose). | T1 (i)/(v)/(vi) |
| T4 | **The converted-invoice badge:** `invoice-detail-client.tsx` — `const convertedRef = isQuote ? invoice.related_document ?? null : null;` rendered as the linked Badge "Invoice {document_number}" (aria-label "Converted invoice {number}") in the header meta area, mirroring the Original badge's pattern. | T1 (ii)/(vii)/(viii) |
| T5 | **The noun costumes:** the loading state reads `Loading {docNoun}…`; the no-org guard reads `Select an organisation to view its {isQuote ? "quotes" : "invoices"}.` | T1 (iii)/(iv)/(x) |

### Phase 3 — the full gate matrix + the live contracts + the screenshots

1. The complete gate set on the remediated tree (both backends restarted on the remediated code — the `--noreload` lesson): backend pytest (**expect 1166 unchanged — the FE-only sprint still re-runs the full suite**) · vitest (**expect 710 + the P41 gates, 86+ files**) · `tsc` 0 · whole-tree `eslint` 0E/0W · live `test:e2e:full` (**expect 45 + 1 = 46**) · `rls_smoke` **13/13 as `ledgersg_app`** · `mobile-nav-audit.js` **17/17** (the fifty-first settlement) · the `translate` probe re-PASS · `build:server` green + `prod-csp-smoke.js` 5/5 · `make lint-mechanical` exit 0 · the production ruff count stays **148** / tests **73** (no backend file touched).
2. **The live contract re-verification:** the browser journey on the real substrate — the CN-00001 detail renders NO Record Payment affordance (and keeps Send/PDF/InvoiceNow); the QT-00001 detail renders the linked "Invoice INV-00031" badge navigating to the converted invoice; a SENT invoice detail keeps its Record Payment link prefilled.
3. Screenshots: 8 DOM-verified captures (`docs/screenshots/280-287_*_session82.png`, md5-unique + non-blank pixel-verified, the session-79 capture conventions) — the P41 surfaces featured (the quote detail with the converted-invoice badge, the credit-note detail without the Record Payment CTA) plus the standing set (the invoices list, the credit-notes list, the invoice detail, the banking payments, the dashboard, the mobile nav open).
4. The `.env.example` truth verification (the config-readers sweep re-run on the touched files; no new env vars expected — the fixes read DB fields + the document type, not the environment).

### Phase 4 — the docs truth pass

| Doc | Update |
|---|---|
| README.md | the badge/test arithmetic (the suite totals), the status-table rows, the P41 milestone section |
| CLAUDE.md | version 2.41.0 → 2.42.0, the status block, the P41 milestone block |
| AGENTS.md | the header gate row, the P41 lesson (the affordance-sibling class) |
| ledgersg_SKILL.md | the quick-ref numbers, version 2.27.0 → 2.28.0 |
| Project_Architecture_Document.md | the test-count rows, version 3.30.0 → 3.31.0 |
| docs/DEPLOYMENT.md | the §7 expected-count truth (the new spec counts), any drift found corrected |
| API_CLI_Usage_Guide.md | **reviewed — no contract change (v3.13.0 carries forward; the P41 fixes are component-level)** |
| worklog.md | the session-82 entry |
| docs/session_82.md | the session log |

## 4. Deferred register (updated, carried forward)

**Fixed this sprint (removed from the register):** the quote detail's converted-invoice link (the P40 NEW registration — confirmed live this session + shipped) + the NEW discoveries: the Record Payment CTA on credit notes + the quote-variant noun costumes.

**Still deferred (with rationale, unchanged unless noted):**
- **The credit-note allocation-model decision (P8's register — now the SOLE owner of the backend `allocate()` type question):** the UI gate (P41) closes every reachable producer of CN allocations; whether the API itself should refuse non-invoice allocations in the receive direction (or support a genuine refund model) stays the registered product decision.
- **The credit-note creation UI:** the invoices page gains the LIST/DETAIL truth in P40; a credit-note CREATE flow (the form's related-invoice picker + the P14/H-4 cap UX) is its own product decision with its own form design — registered, not shipped.
- **The ruff semantic batch — 148 production findings** (unchanged unless the edits touch a lint class — they should not): UP045/UP006/UP007/UP035×105 (typing modernization; the mypy-gate conversation stays the registered precondition), E501×38 + `ruff format` (160 files), S110×4, N818×1.
- **The tests/-tree residual — 73 findings** (E501×73 — the format axis).
- The `unit_code` modeling gap; the Invoice-path BillingReference declaration; BR-CO-11/12/18 (each with its registered precondition); the Storecove adapter's outbound call (the registered unverifiable item); the `/accounts/search/` limit-contract migration; the capped-default flip; the audit-log INSERT policy (DDL); BE-L3/BE-L4 locking; the CSV errors[] strings; dead-letter design; UEN checksum; the NULL-context SELECT tradeoff; H-05b models; PaymentsTab prefill; the TanStack incompatibility; the membership-cache window; the P20-era FE-M2/M3 designs; CI hardening (the mypy gate); the version-story reconciliation — the P21–P40 deferred registers carry forward unchanged.

## 5. Acceptance criteria

- The new vitest spec executed: the 4 RED gates RED on the base tree for exactly the right reasons (the Record Payment link rendering on a credit note, the absent converted badge, the "Loading invoice…" copy, the "…its invoices." guard); the 6 controls PASS on the base tree; all GREEN after the fixes.
- The new e2e journey green on the live stack (the converted link navigates to the converted invoice); the credit-notes journey's new Record-Payment assertion green; the full `test:e2e:full` at **46/46**.
- The backend suite green (**1166 unchanged, 0 failed, 5 skipped**); the web suite green (**710 + the P41 gates**); `tsc` 0; eslint 0E/0W; `make lint-mechanical` exit 0; ruff production **148** / tests **73** unchanged.
- The live contract re-verification: the CN detail has no Record Payment affordance; the QT detail's converted badge navigates to INV-00031; a SENT invoice detail keeps its prefilled Record Payment link.
- `skills/` untouched by code checks; `git status` shows only the intended files.
- Plan + report saved under `docs/` in the `REMEDIATION_*_P41*` convention; the session log `docs/session_82.md`; the worklog updated; 8 pixel-verified screenshots (280-287).

## 6. Open decisions (resolved with judgment)

- **The Record Payment fix is UI-gate-only (no backend `allocate()` type gate):** the P8 register owns the allocation-model decision; the P38 precedent (the UI affordance matches the supported workflow while the wider model question stays registered) applies. A hard backend type gate would foreclose a future refund model the register explicitly keeps open; the UI gate closes 100% of the UI-reachable paths to the hazard (the deep-link prefill was the only producer).
- **The converted badge label is "Invoice INV-…" with aria-label "Converted invoice INV-…":** the register's "own label design" requirement — the forward-link semantic (where the quote WENT), distinct from the credit note's backward "Original" reference; "Converted to INV-…" was the runner-up (rejected: the badge pattern pairs a noun + number across both surfaces; the aria-label carries the full semantic).
- **The badge renders on converted quotes regardless of status (no status gate):** the `related_document` presence IS the conversion evidence (the P9/C-6 list-badge contract — "CONVERTED means a linked invoice exists… not the status"); pre-conversion quotes carry null and render nothing.
- **The noun fix uses the existing `docNoun` + a plural branch (no new vocabulary):** "Loading quote…" / "Loading invoice…"; the guard reads the plural ("its quotes." / "its invoices.").
- **The new e2e journey is self-stocked (creates its own quote through the public API):** the invoices-pagination-spec precedent (P26) — a spec that depends on a quote existing would break on a fresh DB's first run (the P25 fresh-host lesson, applied at design time).
- **No new e2e beyond the one journey + one additive assertion:** the deeper affordance matrix stays in the vitest spec (the P38/P39/P40 e2e-minimalism precedent).
- **The API guide needs no version bump:** no request/response contract changes (the serializer field the quote badge renders shipped in P40 and is documented at v3.13.0).
- **The UP batch / E501 + format axis / N818 / mypy gate stay out (again):** the registered preconditions are unchanged.

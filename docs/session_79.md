# Session 79 — P40 Sprint: The Credit-Note Web Presentation Truth

**Date:** 2026-11-29 · **Sprint:** P40 · **Base:** `62dd4c28` (post-P39)
**Plan:** `docs/REMEDIATION_PLAN_2026-11-29_P40.md` · **Report:** `docs/REMEDIATION_2026-11-29_P40_REPORT.md`

## The audit that framed the sprint

The baseline environment recovery walked the DEPLOYMENT.md §3 path again (the recycled sandbox: PG 17's data survived with the roles + both databases + the v1.2.2 schema at 37 dev tables intact, the unclean shutdown had lost the empty housekeeping subdirectories + the stale postmaster.pid — recreated + WAL recovery, no data loss); Redis rebound to both loopbacks via the conf-file form; the venv + node_modules re-provisioned; the demo substrate re-bootstrapped (CN-00001 → INV-00001).

**The baseline reproduced the documented P39 state exactly**: backend 1159P/0F/5S · vitest 698/698 (85 files) · tsc 0 · eslint 0E/0W · live e2e:full 43/43 · rls_smoke 13/13 · **mobile-nav 17/17 (the forty-eighth settlement) + the `translate` probe PASS — no TailwindCSS v4 bug** (the named focus, re-settled clean) · lint-mechanical exit 0 · ruff 148/73 exact · npm audit 0 · build:server green + prod-CSP 5/5.

The audit then re-verified the P39 slice in source (clean) and swept the P39 deferred register's own candidates live:

- **H1 — the credit-note payment-state block** (the registered candidate, confirmed live): the browser probe on the demo CN-00001 found the totals column rendering **"Amount Paid 0.00 / Amount Due 272.50" with the due value in `text-alert` red** — a credit presented as a customer debt (the value is the unapplied credit that nets against the original invoice).
- **H2 — the invisible original-invoice reference** (the registered candidate, confirmed live): the detail serializer omits `related_document` while the list carries the bare id, the create path accepts it (P14/H-4), and the customer-facing PDF has rendered the "Original Invoice" block since P37 (the IRAS requirement) — the operator surface had nothing (zero occurrences, live-probed).
- **H3 — the entry path (the NEW discovery)**: the invoices list hardcodes `type=SALES_INVOICE`; the quotes list sends its own filter; the banking allocation filters to invoices/bills; the dashboard links only to /invoices/new — **NO UI navigation path reaches a credit note AT ALL**. The credit-note detail page is a phantom surface reachable only by pasting its URL.
- **L1 — the void dialog's costume**: the live probe read **"Void invoice CN-00001?"** with the button "Void invoice" (the quote variant renders "Void invoice QT-…?" too) — the P39 raw-type-in-a-costume class, on the web.

## The sprint (TDD)

**RED** — the backend spec's 3 gates failed for exactly the right reasons (the absent `related_document` key at the serializer/HTTP/journey seams); the frontend spec's 8 gates failed for exactly the right reasons ("Amount Unapplied" absent, no Original link, "Void credit note CN-…?" absent, no "Filter by document type", no SALES_CREDIT_NOTE re-query, no "Credit notes" heading); the controls passed on the base tree on both layers.

**GREEN** — the serializer's additive nested `related_document` {id, document_number, issue_date} (the invoice path serializes null) + `get_document`'s `select_related("related_document")` (the reference rides the detail SELECT — the query-parity gate pins that a credit-note detail costs no more document SELECTs than an invoice detail); the component's `isCreditNote` branch (Applied/Unapplied, neutral styling, the invoice path byte-identical) + the linked Original badge; the void dialog's `voidNoun` derivation; the list client's type filter (default byte-identical to the P9/C-2 lockout, the offset reset on change per the P27 state machine, the type-aware copy, the branch-gated CTA).

**The full matrix on the remediated tree**: backend **1166P/0F/5S (+7)** · vitest **710/710 (86 files, +12)** · tsc 0 · eslint 0E/0W · live e2e **45/45 (+2 the credit-notes journey)** · rls_smoke 13/13 · mobile-nav 17/17 (the forty-ninth settlement) · the `translate` probe re-PASS · npm audit 0 · build:server green + prod-CSP 5/5 · lint-mechanical exit 0 · ruff 148/73 unchanged.

**The live contract re-verification**: `GET /documents/{CN-00001}/` → 200 carrying the real reference (`{"document_number": "INV-00001", "issue_date": "2026-01-01"}`); the browser journey through the type filter reaches CN-00001's detail — "Amount Applied" + "Amount Unapplied" (never "Amount Due"), the "Original INV-00001" link navigating to the original invoice, the void dialog reading "Void credit note CN-00001?".

**The deliverables**: 8 DOM-verified + pixel-verified screenshots (272-279, variance 5385-5977); the `.env.example`s re-verified truthful (zero new env readers); the docs truth pass — README badge 1921 + the P40 milestone, CLAUDE 2.41.0, AGENTS + 2 lessons (the phantom-surface class + the type-dependent vocabulary), SKILL 2.27.0, PAD 3.30.0, DEPLOYMENT §7, the API guide v3.13.0 (the P40 addendum), ci.yml, the worklog + this log.

## The lesson (registered in AGENTS.md)

**A surface that no path reaches is a phantom surface.** The P39 register framed the credit-note presentation semantics as "presentation semantics only, no broken promise" — assuming operators could reach the page. They could not: the type-filtered list had silently deleted the document class from the UI while the backend fully supported it (P37-P39 built the PDF, the InvoiceNow channel, the email channel). When a register item says "presentation only", check whether any path reaches the surface at all; and a list filter that locks one document type in is a product decision that owes every fully-supported class an entry path.

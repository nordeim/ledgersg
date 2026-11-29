# Session 85 — P42 Sprint: The Send-Affordance Truth

**Date:** 2026-11-29 · **Sprint:** P42 · **Base:** `1d429e6f` (post-P41 + the session-82/83/84 logs)
**Plan:** `docs/REMEDIATION_PLAN_2026-11-29_P42.md` · **Report:** `docs/REMEDIATION_2026-11-29_P42_REPORT.md`

## The audit that framed the sprint

The workspace had been reset (the repo re-cloned); the environment recovery walked the DEPLOYMENT.md §3 path again — rootless PG 17's data directory SURVIVED the recycle (the roles, both databases, the v1.2.2 schema at 38 domain + 7 public dev tables intact) with the stale `postmaster.pid` (removed; no process) + the lost empty housekeeping subdirectories (recreated; WAL recovery — no data loss); Redis rebound via the conf-file form; the venv + node_modules re-provisioned; the demo substrate re-bootstrapped idempotently (93 ledger lines, 16 approved invoices, 4 APPROVED quotes — the P41 journey's self-stocked growth).

**The baseline reproduced the documented P41 state exactly**: backend 1166P/0F/5S · vitest 726/726 (87 files) · tsc 0 · eslint 0E/0W · live e2e:full 46/46 · rls_smoke 13/13 · **mobile-nav 17/17 (the fifty-second settlement) + the `translate` probe PASS — no TailwindCSS v4 bug** (the named focus, settled clean; the Tailwind-V4 report + the nextjs16-tailwind4/tailwind-patterns skills consulted) · lint-mechanical exit 0 · ruff 148/73 exact · npm audit 0 · build:server green + prod-CSP 5/5.

The audit then verified the P41 slice in source (clean — 0 new findings) and swept the Send-email sibling the P41 sweep surface owns — the P42 discovery path: the P39 plan's OWN inline quote of `canSend` claimed `!isQuote` existed in the source; it NEVER did (verified across every commit since P7) — a transcription error the register carried as fact for three sprints:

- **H1 confirmed live at THREE layers**: the plain Send (email) button rendered ENABLED on the APPROVED quote QT-00004 (the exact status every CONVERTED quote carries — `convert_quote_to_invoice` sets the quote to APPROVED) while the P39 backend gate refuses every quote: (i) the Playwright probe — `visible: true, disabled: false`; (ii) the agent-browser click (the independent tool) — the failure toast verbatim: "Failed to send invoice / Cannot email document. Document type is 'SALES_QUOTE'. Only SALES_INVOICE and SALES_CREDIT_NOTE documents can be emailed."; (iii) the executed API probe — `POST /documents/{QT}/send/` → 400. The same gate also forgot the STATUS dimension (the backend accepts only APPROVED/PARTIALLY_PAID/PAID while the button enabled on SENT/OVERDUE — the P8/G-8 class fixed for the InvoiceNow sibling 33 sprints ago).
- **L1 confirmed in source**: the success toast ignored the response's type-true `message` (carried since P39) and toasted the hardcoded "Invoice sent / The invoice has been sent via email." — mislabelling every emailed credit note as an invoice, and promising "has been sent" for an async Celery action.
- **L2 confirmed in source**: "Bill To" on the quote variant while the customer-facing `quote_pdf.html:113` renders "Quote To".

0 Critical / 1 High / 2 Low. The plan written + validated against the codebase (no vitest/e2e/component pin touches the Send button or the toast — the affordance uncontested by every existing gate; the toast gates' first harness failed for the WRONG reason — the module mock auto-mocked the real hook — fixed with `vi.importActual` before the RED classification was accepted).

## The sprint (TDD)

**RED** — the new spec's 6 gates failed for exactly the right reasons (the Send button ENABLED on the APPROVED quote / the SENT invoice / the OVERDUE invoice, the invoice-costume toast on the credit-note path, the "has been sent" copy on the invoice path, "Bill To" on the quote variant); the 7 controls passed on the base tree (Send enabled on APPROVED/PARTIALLY_PAID/PAID invoices + the APPROVED credit note [the P39 channel], disabled on DRAFT + no-contact-email, "Bill To" on the invoice variant).

**GREEN** — `canSend` mirrors the P39 backend contract exactly (`!isQuote && ["APPROVED", "PARTIALLY_PAID", "PAID"].includes(status) && contact.email`), keeping its always-rendered `disabled={!canSend}` shape; the toast renders the response's own `message` (title "Sent") with the REAL envelope typed (`SendEmailResponse` — the pre-P42 `Invoice` annotation was a type lie); the label derives from the variant (`{isQuote ? "Quote To" : "Bill To"}`).

**The full matrix**: backend **1166P/0F/5S** (unchanged — the FE-only sprint re-ran the full suite) · vitest **739/739 (88 files, +13)** · tsc 0 · eslint 0E/0W · live e2e **46/46** (the converted-link journey gains the Send-disabled assertion) · rls_smoke 13/13 · mobile-nav 17/17 (the fifty-third settlement) · the `translate` probe re-PASS · npm audit 0 · build:server green + prod-CSP 5/5 · lint-mechanical exit 0 · ruff 148/73 unchanged.

**The live contract re-verification**: the APPROVED quote's Send button renders DISABLED (Void/PDF/Print kept, InvoiceNow/Record Payment/Convert absent, "Quote To" renders); the APPROVED invoice KEEPS its Send button enabled ("Bill To" kept); the APPROVED credit note KEEPS its Send button enabled (the P39 channel); the invoice send → 200 with the type-true message, the browser toast rendering "Sent — Invoice email has been queued for sending."

**The deliverables**: 8 DOM-verified + pixel-verified screenshots (288-295, variance 5572-5986); the `.env.example`s re-verified truthful (zero new env readers); the docs truth pass — README badge 1951 + the P42 milestone + the test-breakdown refresh, CLAUDE 2.43.0, AGENTS + 2 lessons (the register's-transcription-error class + the sibling-gate discipline), SKILL 2.29.0, PAD 3.32.0, DEPLOYMENT (the §7/§11 counts + the session-85 revision note with the recycled-playwright-cache caveat), the API guide's P42 no-contract-change note (v3.13.0 carries), ci.yml, the worklog + this log.

## The lessons (registered in AGENTS.md)

**A plan's inline code quote is a claim, not evidence.** The P39 plan quoted `canSend` WITH a `!isQuote` that never existed, then reasoned from the quote — and the register carried the false belief through three sprints because every later probe fired only the dimension the (wrongly quoted) line seemed to leave open. When a plan quotes a line of code as the rationale for NOT probing something, re-read the actual line before trusting the register.

**The sibling button gets the same gate discipline the original got.** P8/G-8 tightened `canSendInvoiceNow` to the backend's exact contract 33 sprints ago — but the email sibling three buttons over kept the loose gate, enabled on statuses and types the backend refuses. When a sprint tightens one affordance's gate to a backend contract, sweep the sibling affordances that hit the SAME contract in the same pass: the backend has one gate; the UI should not carry two buttons with two different opinions of it.

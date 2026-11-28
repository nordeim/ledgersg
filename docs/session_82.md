# Session 82 — P41 Sprint: The Workflow-Affordance Truth

**Date:** 2026-11-29 · **Sprint:** P41 · **Base:** `ec9c9e8f` (post-P40 + the session-79/80/81 logs)
**Plan:** `docs/REMEDIATION_PLAN_2026-11-29_P41.md` · **Report:** `docs/REMEDIATION_2026-11-29_P41_REPORT.md`

## The audit that framed the sprint

The workspace had been reset (the repo re-cloned); the environment recovery walked the DEPLOYMENT.md §3 path again — rootless PG 17's data directory SURVIVED the recycle (the roles, both databases, the v1.2.2 schema at 38 domain + 7 public dev tables intact) with the stale `postmaster.pid` (removed; no process) and the lost empty housekeeping subdirectories (recreated; WAL recovery — no data loss); Redis rebound via the conf-file form; the venv + node_modules + the v1.58.2-matching Playwright chromium re-provisioned; the demo substrate re-bootstrapped idempotently (79 ledger lines, 13 approved invoices) + a NEW quote QT-00001 → INV-00031 pair created + converted through the public API as this session's audit fixture.

**The baseline reproduced the documented P40 state exactly**: backend 1166P/0F/5S · vitest 710/710 (86 files) · tsc 0 · eslint 0E/0W · live e2e:full 45/45 · rls_smoke 13/13 · **mobile-nav 17/17 (the fiftieth settlement) + the `translate` probe PASS — no TailwindCSS v4 bug** (the named focus, re-settled clean; the Tailwind-V4 report + the nextjs16-tailwind4/tailwind-patterns skills consulted) · lint-mechanical exit 0 · ruff 148/73 exact · npm audit 0 · build:server green + prod-CSP 5/5.

The audit then verified the P40 slice in source (clean — 0 new findings) and swept the sibling affordances the P40 widening had EXPOSED (the P39 lesson: P40 made credit notes REACHABLE, so the credit-note detail page's own toolbar met real users for the first time):

- **H1 — the Record Payment CTA on credit notes (reproduced live + executed at the API layer)**: the CTA rendered on the demo CN-00001 (APPROVED) with href `/banking/?receive=1&…&document={CN}&amount=272.5000` — but the receive-payment form's AllocationSection queries `type=SALES_INVOICE` only, so **the prefilled CN allocation entry rode the submit INVISIBLE**. The executed probe (the exact traced payload): `POST /banking/payments/receive/` → **201** — CN-00001 mutated APPROVED → **PAID** (amount_paid 272.50, amount_due 0) while the original INV-00001 (1090.00) stayed **un-netted** — the credit consumed by a cash receipt that nets to nothing. The probe was reverted by voiding (the substrate restored exactly).
- **M2 — the quote detail's converted-invoice link (the P40 register's own deferred candidate, confirmed live)**: QT-00001 converted to INV-00031; the detail response carries `related_document` (since P40) but the browser probe found **zero document links** on the quote detail page (only the nav + the New Invoice CTA) — the list shows the CONVERTED badge; the detail showed nothing.
- **L1 — the quote variant's noun costumes**: the loading state read **"Loading invoice…"** and the no-org guard **"…its invoices."** on the quote variant (the error state already derived `docNoun` — the P40 voidNoun class, two lines over).

0 Critical / 1 High / 1 Medium / 1 Low. The plan written + validated against the codebase (the P9/B-3b pins enumerated — they test the invoice mock only; no CN Record-Payment pin exists to flip).

## The sprint (TDD)

**RED** — the frontend spec's 4 gates failed for exactly the right reasons (the Record Payment link rendering on a credit note, the absent "Converted invoice INV-…" link, "Loading invoice…" on quotes, "…its invoices." on the quote guard); the 12 controls passed on the base tree (the invoice-path Record Payment across all 4 outstanding statuses + its prefill, its absence on PAID/VOID/DRAFT, no badge without a reference / on the invoice variant, the credit-note Original badge + Applied/Unapplied, the invoice loading copy, the invoice guard).

**GREEN** — `canRecordPayment` gains `!isCreditNote` (the UI affordance now matches the supported workflow; the backend `allocate()` type question stays with the P8-registered model decision); the linked **"Invoice INV-…"** badge (aria-label "Converted invoice INV-…") in the quote detail header — the forward-link semantic, the register's "own label design"; `Loading {docNoun}…` + the plural branch on the no-org guard.

**The full matrix on the remediated tree**: backend **1166P/0F/5S (unchanged — the FE-only sprint re-ran the full suite)** · vitest **726/726 (87 files, +16)** · tsc 0 · eslint 0E/0W · live e2e **46/46 (+1 the self-stocked converted-link journey; the credit-notes journey gains the no-Record-Payment assertion)** · rls_smoke 13/13 · mobile-nav 17/17 (the fifty-first settlement) · the `translate` probe re-PASS · npm audit 0 · build:server green + prod-CSP 5/5 · lint-mechanical exit 0 · ruff 148/73 unchanged.

**The live contract re-verification**: the CN-00001 detail renders NO Record Payment affordance (Send/PDF kept); the QT-00001 detail renders the linked "Invoice INV-00031" badge which navigates to INV-00031's detail page; the outstanding invoice INV-00012 KEEPS its prefilled Record Payment link.

**The deliverables**: 8 DOM-verified + pixel-verified screenshots (280-287, variance 5283-6010); the `.env.example`s re-verified truthful (zero new env readers); the docs truth pass — README badge 1938 + the P41 milestone, CLAUDE 2.42.0, AGENTS + 2 lessons (the affordance-promotion class + the model-decision ownership), SKILL 2.28.0, PAD 3.31.0, DEPLOYMENT §7/§9, the API guide's P41 no-contract-change note (v3.13.0 carries — the P40 addendum already documents the quote variant of `related_document`), ci.yml, the worklog + this log.

## The lesson (registered in AGENTS.md)

**An affordance nobody could reach is audited only when someone reaches it.** The Record Payment CTA had excluded quotes but never credit notes since P9 — and for most of its life the bug was UNREACHABLE (the credit-note detail page was a phantom surface until P40 opened the type filter). P40's widening was correct, but it silently PROMOTED every affordance on the newly-reachable surface from dead code to live contract. When a sprint opens a surface, sweep the surface's OWN toolbar affordances in the same pass — the cheap probe: for every CTA on a newly-reachable surface, paste the document type into the workflow the CTA launches and ask "what does THIS type's journey through that workflow look like?"

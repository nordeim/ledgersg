# Session 91 — P45 Sprint: The Follow-Through Truth

**Date:** 2026-11-29 · **Sprint:** P45 · **Base:** `a88e33aa` (post-P44 + the session-90 log)
**Plan:** `docs/REMEDIATION_PLAN_2026-11-29_P45.md` · **Report:** `docs/REMEDIATION_2026-11-29_P45_REPORT.md`

## The session's continuity note

The session itself broke mid-audit (a sandbox-level tool failure after the repo pull and the docs review — every tool call rejected; the restart recovered with the FULL environment intact: PG 17 with the RLS connections live, Redis, both backend instances, the web dev server, the venvs, the node_modules — the first recycle where nothing needed re-provisioning). The audit resumed from the environment check; the §1–§9 fresh-host path stands as re-walked live by session 89.

## The audit that framed the sprint

**The baseline reproduced the documented P44 state exactly**: backend 1166P/0F/5S (29.95s) · vitest 753+8=761/761 (90 files) · tsc 0 · whole-tree eslint 0E/0W · live e2e:full 46/46 (2.6m, first-run green — no cold-compile flake) · rls_smoke 13/13 as `ledgersg_app` · **mobile-nav 17/17 (the fifty-eighth settlement) + the `translate` probe PASS — no TailwindCSS v4 bug** (the named focus, settled clean; the Tailwind-V4 report + the nextjs16-tailwind4/tailwind-patterns skills consulted) · lint-mechanical exit 0 · ruff 148/73 exact · npm audit 0 · build:server green + prod-CSP 5/5. The vitest + playwright configs verified IN PLACE and current (the standing test-suite task).

The audit then walked EVERY surface live (10 authenticated routes + all five report tabs + the banking tabs + the receive dialog — no blank surfaces, no unexpected console errors, no failed requests; the only signals the documented cold-reload `/auth/me/` 401→refresh→retry class, registered INFO-45-1) and compared the money truths against the API (the dashboard exact; the TB balanced at 2,899.40; the BS assets 1,853.00 = liabilities 153.00 + equity 1,700.00; the aged AR 90+ bucket 1,689.50 exact by due-date arithmetic). The pagination-hazard check on the P44 guard's own query: the backend's limit-absent mode returns the FULL matching set (the P24 back-compat contract) — no truncation hazard.

**The fresh finding — the registered deferred item, verified live as session 90's own "suggested next"**: the credit-note creation UI does not exist. The backend fully supports CN creation (P14/H-4 same-contact + P18/BE-M2/M6 locked cumulative cap — tested, real), but no route, no CTA, no form creates one — and the invoice detail's void dialog tells every paid-invoice user *"paid invoices require a credit note instead"* (the P8/G-3 posture) with no in-app follow-through. An instruction whose only fulfillment is the API. **0 Critical / 0 High / 1 Medium / 1 Informational.**

The plan was written and validated against the codebase (the create contract re-read in source — the validation block, the serializer, the fixture patterns; the InvoiceLineRow/TaxBreakdownCard contracts; the e2e self-sufficiency conventions) before execution.

## The sprint (TDD)

**RED (backend)**: the filter spec failed for exactly the right reasons — the param ignored (both CNs returned for any original) and the garbage value not a 400; the additive-controls (the byte-identical param-absent envelope; the empty set for a fresh original) green on the base tree.

**RED (frontend)**: the spec failed on the absent module; once the form existed, its gates drove out three real form defects before GREEN was accepted — the missing customer-mirroring (the schema's customer gate would fail every submit), the flat first-error read (nested line errors never surface via `Object.values(errors)[0].message` — fixed with the error-tree walk), and the form-owner's `methods.watch("lines")` not re-rendering on nested line changes in jsdom (fixed with `useWatch` — the same live-total truth the browser confirmed works both ways).

**GREEN**: the additive `related_document_id` filter (the view param + `list_documents`, UUID-parsed, byte-identical when absent) · the `buildCreditNotePayload` + `remainingCreditable` pure helpers (Decimal-based; VOID CNs excluded — the same arithmetic the backend's locked cap performs) · the `useCreateCreditNote` hook (the CN-true toast + invalidations) + the filter key on `useInvoices` · the `/invoices/[id]/credit-note` route + the `CreditNoteForm` (the ORIGINAL's context header, the contact LOCKED to the original's — the same-contact rule makes a picker a guaranteed 400 — the line editor reusing `InvoiceLineRow` + the GST engine, the remaining-creditable display with the pre-flight warning) · the Issue-credit-note CTA on issued invoices.

**The e2e addition**: one additive block in the credit-notes journey — self-stocked against the `E2E-P45-ORIGINAL` marker invoice (check-then-create + approve through the API), the UI walk (CTA → the form with the remaining-creditable display → the line → the live total 10.90 → submit → the CN detail with the P40 credit framing), the money truth through the API (DRAFT, the original + contact + total exact, surfaced through the NEW filter), and the cap-hygiene void. The P40 row pickers aligned to skip the journey's voided CNs (the intent preserved — the demo credit note's framing, never a voided one's; the status badge lives outside the row link, so the filter applies at the row level).

**The live contract verification**: a CN created through the REAL browser form against a real APPROVED invoice — the money truth exact through the API (DRAFT, related_document, same contact, total 21.8000), the remaining-creditable display reflecting it (1090 − 21.80 = 1068.20), then the hygiene void with the post-void remaining restored to 1090.0000 (the VOID exclusion from the backend's cap, live-verified).

## The full matrix

backend **1171P/0F/5S (+5)** · vitest **771/771 (91 files, +10 — including the 2 hook-coverage gates that keep the coverage ratchet's hooks-tier floor honest, not lowered)** · tsc 0 · eslint 0E/0W · live e2e **47/47 (+1)** · rls_smoke 13/13 · mobile-nav 17/17 (the fifty-ninth settlement) · the `translate` probe re-PASS · npm audit 0 · build:server green + prod-CSP 5/5 · lint-mechanical exit 0 · ruff 148/73 (the additive filter adds no violation) · the coverage ratchet green · schema v1.2.2 (no DDL).

## The deliverables

8 DOM-verified + pixel-verified screenshots (312-319, variance 5327-5930: the CTA on the invoice detail, the form blank, the form filled with the live total, the cap-warning state, the created CN detail with the Original badge, the credit-notes list, the dashboard, the mobile nav open); the `.env.example` sweep (zero drift — the new surface reads no environment variable); the docs truth pass — README (badge 1989, the P45 milestone, the status rows, the test breakdown), CLAUDE 2.46.0, AGENTS (the header truths + the P45 lesson), SKILL 2.32.0, PAD 3.35.0, DEPLOYMENT (the revision note + the §7/§10 expected counts), the API guide **v3.14.0** (the filter documented — a contract addition), ci.yml, the worklog + this log + the P45 report.

## The lesson (registered in AGENTS.md)

**An instruction a UI gives is a promise about a capability — audit every instructional string against the surfaces that can fulfill it.** The void dialog's "paid invoices require a credit note instead" was a dead instruction for 33 sprints while the register carried "the credit-note creation UI — its own product decision" as if it were optional polish. The corollaries: the "product decision" framing can hide a workflow dead-end (the app's own remedy for a paid invoice was unreachable through the app); and the form that fulfills such a promise derives its identity from the object it acts on (the contact LOCKED to the original's — a picker would invite the guaranteed 400 the backend's same-contact rule throws), never from a free choice the backend will refuse.

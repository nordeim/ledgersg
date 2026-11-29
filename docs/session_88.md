Repo cloned successfully on `main` branch. Let me set up a task plan and start reviewing the core documents.
Now let me read the core documentation files. Starting with CLAUDE.md, the architecture document, and the skill doc:
Now let me read ledgersg_SKILL.md and strategic sections of AGENTS.md and worklog.md:
文档审查进展顺利。现在让我检查一下 AGENTS.md 的关键章节和技能目录：
Now let me review the skills catalog and the DEPLOYMENT.md structure:
An existing PG data directory survived the sandbox recycle (same scenario as session 85). Let me check the DEPLOYMENT.md §3 recovery path and the PG state:
PG data survived the sandbox recycle with the documented stale-PID state. Executing the DEPLOYMENT.md §3 recovery path:
WAL recovery complete — roles survived. But `test_ledgersg_dev` is missing. Let me check schema state and recreate it:
`test_ledgersg_dev` already exists (my LIKE pattern missed the `test_` prefix). Dev DB carries the documented 38 domain + 7 public tables. Verifying the test DB and money precision:
Database fully recovered. Now checking Redis and the app environments (per DEPLOYMENT.md §5-§7):
Sandbox recycled: Redis CLI missing, venv/node_modules missing, and Playwright carries only the 1200 build (the documented session-85 caveat — 1.58.2 needs 1208). Let me read DEPLOYMENT.md §5 and provision everything:
Redis is up on both loopbacks. There's a `redis-dev.conf` — let me use the documented conf-file form (bind both loopbacks) as sessions 82/85 did:
Redis up via the conf-file form (PONG both loopbacks). Now provisioning backend venv and web node_modules:
Chromium 1208 provisioned. Now let me start the dev stack using the repo's daemonize convention:
Dev stack is up. Let me verify the web login page renders and re-bootstrap the demo substrate:
Substrate bootstrapped. Now running the baseline gate matrix to reproduce the documented P42 state:
tsc 0, eslint clean. Running live e2e suite, RLS smoke, and the mobile-nav audit:
Mobile-nav 17/17 + translate probe PASS — the fifty-fourth settlement, no Tailwind v4 bug. Completing the remaining baseline gates:
The complete baseline matrix reproduces the documented P42 state exactly (backend 1166P/0F/5S · vitest 739/739 · tsc 0 · eslint 0E/0W · e2e 46/46 · rls 13/13 · mobile-nav 17/17 + translate probe PASS · lint-mechanical 0 · ruff 148/73 · npm audit 0 · build + prod-CSP 5/5). 

Now the audit phase — verifying the P42 slice in source first:
P42 slice verified in source — all three fixes structurally clean. Now sweeping the surface's sibling affordances (the registered P42 lesson discipline). Let me map the toolbar gates:
The P42 lesson discipline: gates using negative exclusions (`!isQuote`) vs the backend's positive sets. Let me check whether purchase-type documents are UI-reachable on this detail page:
UI-reachable types on the detail page are only SALES_INVOICE / SALES_CREDIT_NOTE / SALES_QUOTE (the list filter offers only sales types). Now verifying each toolbar gate against its backend contract:
后端 API 契约已验证。现在检查 InvoiceNow UI 门控（`canSendInvoiceNow = status === "APPROVED" && !isQuote`）——后端还需要 `contact.peppol_id` 和机构 Peppol 设置。让我检查一下这是如何注册/处理的：
The P38 register documents the missing-peppol_id 400 as the designed failure contract (loud, actionable error). Now checking the Convert gate and the lists' affordances:
All detail-toolbar gates verified against their backend contracts. Now sweeping the list surfaces' row affordances:
The quotes list carries no Send affordance (verified). Now sweeping the detail page for remaining type-dependent rendering branches (the noun-costume class):
Email template branches correctly (P39). Checking the `isQuote` derivation and the quotes detail route wiring:
**Audit finding candidate**: `isQuote` derives from the route `variant` prop (P8-era), while `isCreditNote` (P40) derives from the response's own `document_type` — the API truth. A quote id opened under `/invoices/{id}` renders invoice framing with the P42/P41 hazard gates re-opened. Let me check the register and verify reachability:
All in-app links carry correctly-typed ids. One more potential in-app path: the new-document forms push to the detail route. Checking whether the invoice form can ever produce a quote:
`/invoices/new` defaults to SALES_INVOICE and pushes to `/invoices/{id}` — in-app links stay type-correct; the variant mismatch is URL-paste-only reachability. But it re-opens the P42/P41 gates at once (Send 400, InvoiceNow 400, the Record-Payment invisible-allocation chain). Let me verify the P42 e2e assertion and continue the sweep:
The P42 e2e assertion verified. Checking the registered deferred "PaymentsTab prefill" item and hunting more findings:
"PaymentsTab prefill (no producer)" stays deferred. Following the "URL is an input surface" thread — checking the banking receive-payment form's document param handling (the P41 invisible-allocation chain's URL surface):
The URL-params class confirmed. One more chain candidate — does the invoices list read `?type=` from the URL (a pasted SALES_QUOTE would chain into the variant mismatch)?
The list surface is clean (typeFilter is local state, not URL-read). I have one fresh finding candidate: `isQuote` derives from the route variant, not the response's `document_type`. Following the audit discipline — reproduce live before registering:
QT-00007: APPROVED quote with contact email. Now the live browser probe — the quote opened under the `/invoices/` route:
**Finding confirmed live**: the APPROVED quote under `/invoices/{id}` renders INVOICE framing, "Bill To", Send ENABLED, InvoiceNow + Record Payment carrying the **quote id** in the deep-link, Convert absent, converted badge absent. Let me capture the Send-click failure toast to complete the chain:
The complete failure chain captured verbatim. Now the mirror direction — an invoice under `/quotes/{id}`:
The mirror confirmed live: INV-00041 under `/quotes/` renders QUOTATION + Convert → 400 verbatim. Let me sweep for any in-app producer of mismatched document links (payments, dashboard):
All in-app producers verified type-correct — the mismatch is URL-paste-only. Final sweep: any other route-derived branching patterns in the codebase:
The audit is complete: one focused finding class. The `isQuote` route-derivation is the only data-bearing route-derived branch in the codebase (toaster variants are styling-only). Let me formally consult the repo skills for the planning phase:
Before writing the plan, let me complete the P41-hazard chain proof — the Record-Payment deep-link carrying the quote id (does the invisible allocation actually flow through?):
The crude probe didn't complete the form (required fields unfilled). Let me read the form structure and probe properly:
Form validation blocked (amount empty). Let me check the prefill wiring in banking-client:
The prefill seeds contact + allocation; the payment Amount field is separate. Completing the probe with the amount filled:
**The complete P41 hazard chain is proven live via the wrong-route URL**: the quote QT-00007 flipped to **PAID** while its converted invoice INV-00041 stays **DRAFT/0.0000** — a payment allocated against a non-invoice document, un-netted. Let me check whether this corrupted the e2e journey's marker quote:
The journey reuses the marker by reference regardless of status — the suite stays green. But the substrate now carries a corrupted payment; let me repair it via the documented correction engine (void payment):
The unallocate path restores status evidence-based. Repairing the substrate — unallocate the bogus allocation, then void the probe payment:
Substrate repaired — the void correction engine cascaded the allocation removal and restored the quote to APPROVED (a live re-proof of the evidence-based restoration path). The audit is complete. Now writing the P43 remediation plan:
Plan saved. Now validating it against the codebase — first the exact component structure (pre-load block, early returns, error state):
Now mapping every `isQuote`/`backHref`/`docNoun` usage to design the precise edit:
The edit design is validated against the usage map. Now checking the P42 spec's harness conventions for the new spec:
Plan validated: no existing spec pins the mismatched pair (uncontested), all usages mapped. Now Phase 1 — RED: writing the new spec:
10 failed / 4 passed. One control has a test bug of mine (getByRole + not.toBeInTheDocument throws when the element is correctly absent). Let me fix that line and verify each RED failure reason:
**RED verified for exactly the right reasons**: all 9 RED gates fail, all 5 controls pass on the base tree. Phase 2 — GREEN: applying the fix:
Now updating the pre-load JSX references and adding the post-load derivation:
The MultiEdit partially applied. Let me verify the current state of all four edit sites:
The MultiEdit partially applied (edit #1 in, #2-#4 not). The component is currently broken (post-load `isQuote` undefined). Completing the remaining edits immediately:
All edits applied. Running the P43 spec — expecting GREEN:
GREEN — 14/14. Now tsc + eslint, then the additive e2e block:
Now running the changed e2e journey against the live stack:
e2e journey green with the wrong-route block. Phase 3 — the full gate matrix:
Full matrix green (753 vitest = 739+14, e2e 46/46, backend unchanged, ruff 148/73, CSP 5/5). Now the live contract re-verification — the wrong-route self-correction on the real substrate:
Both directions self-correct. Now the screenshot captures — checking the session-85 capture script conventions:
Writing the session-87 capture script (296-303) — 8 distinct pages with the P43 feature surfaces (both wrong-route self-corrections) plus the standing set:
All 8 captures DOM-verified and md5-unique. Writing the pixel verification script:
All pixel-verified. Now the `.env.example` truth sweep on the touched files:
`.env.example`s verified truthful (only the documented `E2E_*` tooling variables — pre-existing). Phase 4 — the docs truth pass. Starting with README:
Now updating the README test-breakdown table and adding the P43 milestone section:
The `<details>` wrapper breaks the flat milestone structure. Removing it to restore the convention:
README done. Now CLAUDE.md (2.43.0 → 2.44.0):
CLAUDE.md done. Now AGENTS.md — header counts + the P43 lesson:
Now ledgersg_SKILL.md and PAD:
Now the PAD (3.32.0 → 3.33.0):
PAD done. Now DEPLOYMENT.md §7 counts + revision note:
Now the API guide review — checking its no-contract-change note convention:
API guide done. Now ci.yml header counts:
Now the P43 report, session log, and worklog entry:
Now the worklog entry:
All docs written. Final change-set review before committing:
The diff is clean and minimal. Quick sanity re-run, then the three commits per the repo convention:
All three commits made on main, tree clean. Now the SSH wrapper push — reading the runbook first:
The documented sandbox-without-OpenSSH scenario. Following the runbook: install paramiko, deploy the shim outside the repo:
Now materializing the operator key outside the repo and verifying it parses:
The remote has moved ahead (non-fast-forward). Fetching to see what's on the remote:
After the fetch, local is strictly ahead by our 3 commits (remote has nothing new). Retrying the dry-run:
Remote is at our base (fast-forward should work). Let me read the wrapper to understand the failure:
The wrapper's default remote is the sibling repo (`ely-beauty`) — the ledgersg push needs the `--remote` override. Retrying with the correct remote:
Dry-run clean (`8a9523a2..3c120b59` fast-forward). Real push:
Push verified by the wrapper (`remote verified: refs/heads/main @ 3c120b5 == local HEAD`). Shredding the operator key and doing the final verification:
The **P43 sprint is delivered and pushed to `main`** — the wrapper verified the remote at `3c120b59 == local HEAD`, the tree is clean, and the operator key is shredded.

## What shipped

**Environment** — PG 17 recovered via the documented §3 path (data survived the recycle; WAL recovery, no data loss), Redis on both loopbacks, full stack daemonized, demo substrate re-bootstrapped.

**Mobile-nav verdict (the named focus)** — **no TailwindCSS v4 bug**: 17/17 at the fifty-fourth + fifty-fifth settlements, the dedicated `translate` probe PASS both times.

**The audit** (Mode C, catalog skills: tdd, code-review, debugging-and-error-recovery, agent-browser, prove-it-works) — the P42 slice verified clean; the fresh finding is the codebase's one data-bearing route-derived branch: **FE-P43-M1** — `isQuote` read the route `variant` (P8-era) instead of the response's `document_type` (the P40 sibling pattern). Live-proven at three layers, including the executed money chain: a quote pasted under `/invoices/{id}` re-opened the P42 Send 400, the P38 InvoiceNow 400, and the P41 invisible-allocation chain end to end (the quote flipped **PAID** while its converted invoice stayed un-netted — substrate repaired via the correction engine, verified).

**The fix (TDD)** — the response owns every data-bearing branch; the wrong route self-corrects. 9 RED gates → GREEN, 5 controls stayed green. Full matrix: backend 1166P/0F/5S unchanged · vitest 739 → **753** (89 files) · e2e **46/46** · tsc 0 · eslint 0E/0W · rls_smoke 13/13 · ruff 148/73 · npm audit 0 · build + prod-CSP 5/5. 8 pixel-verified screenshots (296-303), `.env.example`s verified truthful, full docs truth pass (README badge 1965, CLAUDE 2.44.0, AGENTS + the P43 lesson, SKILL 2.30.0, PAD 3.33.0, DEPLOYMENT re-walked live, API guide reviewed — no contract change, ci.yml, worklog, session log).

Key files: [P43 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-11-29_P43.md) · [P43 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-11-29_P43_REPORT.md) · [session log](/home/z/my-project/ledgersg/docs/session_87.md)

**Suggested next**: the banking form-side `?document=` type guard (registered — the URL surface the P43 probe exposed behind the CTA), the credit-note creation UI, or the standing register (the ruff UP batch, BR-CO-11/12/18).

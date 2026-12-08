I'll continue the task from where we left off. Let me start by checking the workspace state and refreshing the repository.
The repo exists. Let me check git status and pull the latest changes.
Working tree is clean on main. Let me pull the latest changes.
Pull successful — new session docs came down. Let me set up the task plan and start reviewing the core documentation.
These are large status docs. Let me read the other core docs, then the session docs for latest context.
Let me read the latest session docs — these carry the most current state.
The previous session completed P129 and pushed it. Let me read the P129 plan and summary to understand the forward register, plus the worklog tail.
Now let me check the worklog tail and session file history to pin the session/sprint numbering convention.
The picture is clear: previous sprint was **session 272 / P129** (pushed as `fcbbab61`), its transcript was saved by the user as `session_273.md`, so this sprint is **session 273 / P130**. The forward register: audit 1's F-04 (PDPA hard-erase payments pre-check + typed 409), F-01 (tax-point filed-period typed warning), then F-06 (schema v1.2.27), audit 2's M-04/M-03/M-01 ladder.

Let me quickly review the architecture doc and ledgersg_SKILL.md key sections, then check the environment state.
Core docs understood. Now let me check what survived in the sandbox environment and bring up the services.
Environment survived — PG 17 is already running. Let me verify the databases and check Redis.
Let me check the repo's setup scripts and .env for the exact credentials/conventions.
The dev DB has only 13 tables and the test DB is missing — the PG data snapshot partially survived. Let me inspect what's there and review the setup scripts.
The app schema is intact across schemas (core/coa/gst/journal/invoicing/banking/audit). Let me check the schema version and redis, then bring up the stack.
Schema tables intact. Let me check the canonical substrate and test DB state, and verify Redis port.
The whole stack is already running (Redis 6379, backend 8000, web 3000). Let me verify the backend login works and check the canonical demo substrate.
Backend login 200 — substrate intact, stack up. Now let me reproduce the baselines before any change (the standing convention). First, let me get the exact test commands.
Stack verified. Now launching the baseline test suites in the background (the standing convention: baselines BEFORE any change).
While baselines run, let me review the two independent audit reports — the P130 candidates are audit 1's F-04 and F-01.
The audit findings are clear. Let me now validate the F-04 and F-01 code seams in the codebase (while baselines run).
F-04 seam confirmed. Now the F-01 seam in payment_service.
F-01 seam confirmed. Let me check the baseline progress and where the allocation response flows.
M-04 seam understood. Let me check the baseline progress.
**pytest baseline: 2112 passed** — exactly the P129 corpus state. Vitest still running. Let me run the other quality gates meanwhile.
**vitest baseline: 930/930**. Now the mobile-nav probe — the standing TailwindCSS v4 check (86th verdict).
**mobile-nav: 17/17 — the EIGHTY-SIXTH consecutive verdict: NO TailwindCSS v4 bug.** All baselines green. Let me verify the Vitest/Playwright test suite configs (the standing ask).
Vitest/Playwright configs verified and operational. Now let me validate the remaining F-04 seam details (Payment FK + model) and the web payment UI surface for F-01.
All seams validated. Let me review the existing test conventions for the RED suites — the P108 tax-point tests and the P114 PDPA tests.
All seams validated. Let me check existing ratelimit tests and the settings wiring for the M-04 leg.
All seams validated. Now let me write the P130 remediation plan (following the house format).
Plan saved. Let me validate the remaining plan details against the codebase before executing.
Now executing RED-first. Leg A (F-04) — let me check how tests create Payment rows.
Conventions mapped. Now writing the RED suite for Leg A (F-04).
RED failures — but 2 are fixture issues (account code format). Let me check the constraint and fix the fixture.
**RED confirmed with the audit's exact evidence**: `RestrictedError ... 'Payment.contact'` → 500 instead of 409. Now the GREEN leg — the error class first.
Now the payments pre-check in `_hard_delete` plus the stale comment fix.
Now the view's 409 payload branch for the payments reason.
**Leg A GREEN: 18/18.** Now Leg B (F-01) — let me read the P108 helpers to build the RED suite.
The journal posting date matters for the FILED-period scenario. Let me check the clearing entry's date.
Clearing posts at today's date. Now writing the RED suite for Leg B (F-01).
Need a March period for the later-payment fixture. Let me check the crossing failures' reasons too.
The payment must be created BEFORE filing the return (the period lock blocks back-dated postings). Let me restructure the fixture.
Now update the test bodies to file the return AFTER receiving the payment.
**RED confirmed for the right reasons** (3 missing-feature failures + 4 truth pins pass). Now the GREEN leg — the service refactor.
Now initialize the warnings list in `allocate` and stash it on the payment. Let me find the loop start and return.
Now the return path — stash the warnings on the payment, and refactor the warn helper to return the crossing.
Now refactor `_warn_tax_point_crosses_filed_return` to return the crossing return.
Now the view leg — fold the warnings into the allocate response.
The edit clobbered the `PaymentVoidView` class declaration. Let me repair it.
The audit emit likely poisons the transaction. Let me check the `append_event` whitelist for `invoicing.document`.
`invoicing.document` is not emission-whitelisted — the emit raises inside the SECURITY DEFINER function and poisons the transaction. The house-correct app-level design: emit on the whitelisted `banking.payment` row (the live org-bearing subject of the allocation event), with the document identified in `new_data`.
Now update the test's audit-row filter to the payment entity.
**Leg B GREEN: 7/7.** Now the F-01 web leg. Let me check the Payment type import and toast variants.
Now the web leg — add the warning schema, the response type, and the toast surface.
Now the hook — surface the warning toast.
Now add the vitest test for the warning toast surface in the use-banking test file.
Web leg green (+2 tests). Now Leg C (M-04) — let me look at the P11 boot test conventions first.
Now the RED suite for Leg C (M-04).
**RED confirmed (8 missing-feature failures).** Now GREEN — the base knob first.
Now the resolver trust gate.
Now the production boot check — next to the SECRET_KEY fail-fast precedent.
Now the `.env.example` template key.
Now update the P101 resolver tests to the new gated contract, then run the M-04 suite.
**Leg C GREEN: 38/38.** Now let me verify the env sweep and run quality gates on the touched files.
All touched suites green (77 passed, +22 new tests). Now mypy on the touched modules, then the full backend suite.
The ratchet grew 684→697 yet reports OK. Let me check the ratchet script's logic.
The pin is 823 (headroom holds), but the measured count grew +13 — my additions likely contributed. Let me see which errors are in my new code.
My `object | None` annotation causes attr-defined errors. Let me fix with a proper GSTReturn type.
One attributable error — the model-instance stash. Fix with `setattr` (typed-clean, no ignore comments).
685 vs 684 — one attributable error left. Let me locate it.
The +1 is my new untyped-call error on the raise. Fix at source: type the error class's `__init__` (removes all three no-untyped-call errors — a net shrink).
Ratchet still 685 — let me do the definitive diff: stash my changes, count, restore.
Three net-new errors found (the payload dict's inferred literal type + the tuple/list mismatch). Fixing both.
Now fix the view payload typing.
Ratchet shrank 684→681. Two ruff fixables remain — cleaning up.
All gates hold (ratchet 682 — a net shrink of 2). Now web tsc + eslint, then the full backend suite.
While the full suite runs, Leg D — the Docker-stack review round. Let me read the four deployment files.
The 58 static gates pass. Now the live review round on the four files.
Docker posture verified intact (58/58 gates, byte-verified colors). Checking full suite progress.
While the suite finishes, the docs batch — corpus manifest FIRST (the P84 gate).
**Full run 1: 2134 passed.** Launching run 2, then updating corpus surfaces.
Two stale cells: the intro's "930 frontend unit" and the Frontend Unit Tests row (924 — stale since P127). Fixing both.
Corpus gate green. Launch the full vitest suite, then continue the docs batch.
Now the README Backend row note, AGENTS/CLAUDE heads, and the Docker review-round notes.
Now insert the P130 headline paragraphs into CLAUDE.md and AGENTS.md heads.
**Run 2: 2134 passed.** Now DEPLOYMENT.md — the preamble and the reverse-proxy section.
Now the reverse-proxy section — add the TRUSTED_PROXIES requirement.
Now the API guide — the allocate warnings + the erase payments reason.
Now update the P114 erase addendum with the payments reason, and add the allocate warnings note.
Now find the allocate endpoint's main docs section for the warnings note.
The banner note covers the allocate change. Now the posters.
Now the sandbox skill doc — verify and update per this session's experience.
**vitest: 932/932.** Now restart the backend with the remediated code and run the e2e matrix.
Backend restarted (login 200). Now run e2e:full — first the env trio setup.
While e2e runs, re-run tsc + eslint on the whole web tree (post-change).
Green. Now the worklog entry and the session_273 log.
Now the session_273 log (the established rewrite pattern).
The backgrounded e2e died with the tool call. Let me relaunch with nohup detaching properly.
While e2e runs, the screenshots — find the canonical capture script.
**Screenshots 1288–1295 captured, all DOM-truths OK.** Check e2e progress and run rls_smoke + mobile-nav.
**rls_smoke: 13/13.** Now the mobile-nav POST-change re-proof.
Doc-truth gates green. Let me monitor the e2e run while preparing report copies.
The e2e runner died — likely OOM from running concurrent heavy jobs (the rls_smoke second backend + vitest). Re-running cleanly now with nothing else running.
While e2e runs (nothing else heavy this time), write the report copies to download/.
The runner dies deterministically around test 5. Let me run it in the foreground to see the crash.
All gates hold (ratchet 682 — a net shrink of 2). Now web tsc + eslint, then the full backend suite.
While the full suite runs, Leg D — the Docker-stack review round. Let me read the four deployment files.
The 58 static gates pass. Now the live review round on the four files.
Docker posture verified intact (58/58 gates, byte-verified colors). Checking full suite progress.
While the suite finishes, the docs batch — corpus manifest FIRST (the P84 gate).
**Full run 1: 2134 passed.** Launching run 2, then updating corpus surfaces.
Two stale cells: the intro's "930 frontend unit" and the Frontend Unit Tests row (924 — stale since P127). Fixing both.
Corpus gate green. Launch the full vitest suite, then continue the docs batch.
Now the README Backend row note, AGENTS/CLAUDE heads, and the Docker review-round notes.
Now insert the P130 headline paragraphs into CLAUDE.md and AGENTS.md heads.
**Run 2: 2134 passed.** Now DEPLOYMENT.md — the preamble and the reverse-proxy section.
Now the reverse-proxy section — add the TRUSTED_PROXIES requirement.
Now the API guide — the allocate warnings + the erase payments reason.
Now update the P114 erase addendum with the payments reason, and add the allocate warnings note.
Now find the allocate endpoint's main docs section for the warnings note.
The banner note covers the allocate change. Now the posters.
Now the sandbox skill doc — verify and update per this session's experience.
**vitest: 932/932.** Now restart the backend with the remediated code and run the e2e matrix.
Backend restarted (login 200). Now run e2e:full — first the env trio setup.
While e2e runs, re-run tsc + eslint on the whole web tree (post-change).
Green. Now the worklog entry and the session_273 log.
Now the session_273 log (the established rewrite pattern).
The backgrounded e2e died with the tool call. Let me relaunch with nohup detaching properly.
While e2e runs, the screenshots — find the canonical capture script.
**Screenshots 1288–1295 captured, all DOM-truths OK.** Check e2e progress and run rls_smoke + mobile-nav.
**rls_smoke: 13/13.** Now the mobile-nav POST-change re-proof.
Doc-truth gates green. Let me monitor the e2e run while preparing report copies.
The e2e runner died — likely OOM from running concurrent heavy jobs (the rls_smoke second backend + vitest). Re-running cleanly now with nothing else running.
While e2e runs (nothing else heavy this time), write the report copies to download/.
The runner dies deterministically around test 5. Let me run it in the foreground to see the crash.
The 7 failures are all email-token specs — they read the DELIVERED email from `/tmp/backend.log`, which I broke with `rm` + `touch` (the backend kept writing to the deleted inode). Let me verify and fix.
**e2e:full 81/81.** Launching run 2 (truncate the live log in-place this time).
**e2e ×2: 81/81 both.** Now the remaining doc-truth gates that pin the docs I edited (DEPLOYMENT, sandbox skill, API guide).
All gates green. Let me verify the root .env.example and review the full change set before committing.
All requirements verified. Now the final commit + push. Let me read the SSH wrapper instructions.
Push infra intact. Now write the commit message file and commit.
Commit `2005e98d` landed. Now the SSH push — materialize the key and dry-run.
**Push succeeded and remote-verified** (main @ `2005e98d`). Shredding the operator key per the runbook.
**Session 273 / P130 — Complete and Pushed.**

**Push: `2005e98d` on `main`** (remote-verified via the SSH wrapper; both key copies shredded; working tree clean).

**The remediation (TDD RED-first, +22 backend tests → 2134; +2 web → 932; no schema change):**
- **Audit 1's F-04** — the PDPA hard-erase payments pre-check: the unallocated-deposit row reproduced the audit's exact evidence live (`RestrictedError` → the opaque 500); now the typed **409** with `blocked_reason="payments"` + the payment count/dates + the same 5-year derivation, before the atomic delete. The stale `SET_NULL` comment corrected.
- **Audit 1's F-01** — the tax-point filed-period typed warning: the allocate response carries the additive `warnings` array, the audit row lands on the whitelisted payment entity, and the web fires the warning toast (the logging-only era closed; the move itself never blocked).
- **Audit 2's M-04** — the rate-limit proxy fail-closed: the `TRUSTED_PROXIES` per-request trust gate + the production boot check refusing the meta key with an empty list + the spoofed-XFF rows.

**Your mobile-nav question: 17/17 — the 86th consecutive verdict, NO TailwindCSS v4 bug** (re-proven post-change).

**Verification (all green):** pytest **2134 ×2** · vitest **932/932** · tsc 0 · eslint 0/0 · ruff 0 · mypy **682 ≤ 823 — shrunk from 684** (typed error class fixed at source) · e2e:full **81/81 ×2** · rls_smoke 13/13 · corpus badge **3147** · Docker gates 58/58 · doc-truth gates re-run post-docs · env sweep zero drift (`TRUSTED_PROXIES` templated in `.env.example`) · screenshots 1288–1295 pixel-verified.

**Docs batch:** the P130 plan, CHANGELOG, corpus surfaces, AGENTS/CLAUDE heads (CLAUDE 2.127.0), DEPLOYMENT (preamble + reverse-proxy `TRUSTED_PROXIES` requirement), API guide 3.64.0, both posters, sandbox skill, worklog, session_273 log.

Report copies: [P130_SESSION_273_SUMMARY.md](/home/z/my-project/download/P130_SESSION_273_SUMMARY.md) · [REMEDIATION_PLAN_2026-12-08_P130.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-08_P130.md)

**Next steps (P131 register):** audit 1's F-06 (historical rate bands, schema v1.2.27), then audit 2's M-03/M-01 ladder, M-06/M-07/M-02, F-01's stronger blocking semantics, F-05/F-08/F-09, the dev host-split cookie alignment, H-01's live half, and the long-term H-02 MFA register. If you commit the transcript as your usual "update session log", the next session picks up cleanly.

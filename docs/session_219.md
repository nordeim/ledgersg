This is the same instruction template that drives each sprint cycle in this repo's cadence. The previous session (P98) is complete and pushed; this message initiates the next sprint (P99). Let me set up the task plan and begin.
A new remote commit exists — pull it first, then check what it contains.
The entire environment survived the sandbox recycle — PG, Redis, and both dev servers are live. The remote gained a 26-line addendum to session_217.md. Let me read it plus the P98 plan's forward-item register.
The remote addendum is just the session-log record of my prior verification turn. The register for the next sprint (P99) is: **A11 (F5 Boxes 16–21), A14 (account security), A18 (number-at-approval), M-03 (PDPA)**, plus M-06/M-07/M-08, L-04, F-13. Let me read those items in the audit reports and validate them in code.
The register is clear. Now let me verify the live environment is healthy, then reproduce the baselines before scoping the P99 audit.
The domain tables look incomplete — `core.document`, `core.journal_entry`, `core.account`, `core.contact` are missing from the list. Let me verify directly.
The dev DB is in a partial state — domain tables are missing but framework tables and users remain. Let me diagnose the full picture.
The schema is fully intact — the tables live in dedicated schemas (`invoicing`, `journal`, `coa`), 31 domain objects + 103 policies = the documented state. But the demo substrate isn't loaded (0 organisations). Let me reload it.
Substrate loaded. Now let me launch the pytest baseline in the background while I audit the register items in code.
Pytest baseline running. Now auditing register item A11 — the F5 return surface.
A11 confirmed — the model stops at box15. Now the computation service and SQL functions.
The F5 surface is fully mapped. Now let me check the A18 item — document number allocation at draft creation.
Let me check the pytest baseline status and assess A18's blast radius (e2e specs asserting document numbers).
Baseline reproduced: **1526 passed** — exactly the documented P98 state. Let me finish assessing A18's blast radius.
A18 has a real e2e blast radius (specs pin `QT-\d+`/`INV-\d+` at draft) — that's a deliberate user-visible change to register forward, not a quick fix. **Scope decision for P99: A11 (F5 Boxes 16–21 + whole-dollar filing presentation) + L-04 (per-run E2E credentials).**

For A11 I must verify the official IRAS F5 box definitions — never invent statutory content. Let me search.
The official IRAS page surfaced. Let me fetch it for the authoritative box definitions.
Multiple sources converge. Let me fetch two corroborating pages to lock the exact box semantics.
The statutory box semantics are locked and corroborated. Now let me map the implementation surfaces — the `gst.return` DDL, the schema-version ladder, the web F5 view, and the e2e credentials trio.
The web surface is mapped. Now the L-04 item — the e2e credentials trio.
The audit is complete. Let me check the existing GST test layout, then the serializer's box payload surface, before writing the plan.
The audit map is nearly complete. Let me verify the remaining unknowns — the SQL function's INSERT status, the reports-page test pins, and the schema-version gate mechanism.
The version gate self-derives from the changelog — my v1.2.8 bump will be gated automatically. One last mechanism check: how the DDL re-run stays idempotent without destroying data.
The full audit map is complete. One spot-verification of the P98 seams before writing the plan.
The P98 seams are verified in place. The audit is complete — now writing the P99 remediation plan.
Plan saved. Now let me study the existing F5 test conventions before writing the RED tests.
Now writing the RED test file for the P99 batch.
9 RED failures as designed (the 10th — derived-box rejection — already passes and pins the existing behavior). Now the GREEN implementation, starting with the schema DDL.
Now the idempotent ALTER block for existing databases, the SQL function extension, and the version bump.
The ALTER block placement is wrong — it references `gst.return` before the table is created (the file is order-dependent). Let me relocate it after the `CREATE TABLE gst.return` block.
Now the SQL function extension and the version bump.
Now the version header bump and the changelog entry.
Schema DDL complete. Now the model fields.
Now the service changes — the OVERRIDABLE set, `generate_f5`, and `file_return`.
Now the serializer — all 21 box keys plus the `filing_amounts` whole-dollar presentation.
Now apply the schema to both databases — the full re-load convention. Let me check the credentials first.
Test DB verified: 31 tables, 103 policies, **21 box columns**. Now the dev DB + framework tables + substrate.
The dev server runs old code (`--noreload`) against the new schema — the CHECKs bite. Restart it.
The substrate completes with the new schema live. Now run the P99 test file — RED should turn GREEN.
All 10 GREEN. Now the full-suite regression check.
Expected blast radius, three classes: (1) 13 old fixtures that create COMPUTED/FILED returns without the derived pair, (2) the P17 box-type contract, (3) the DEPLOYMENT §13 ladder drift. Fixing each.
Now the P17 non-numeric-box contract failure.
Now the DEPLOYMENT.md §13 version ladder — the drift gate.
**1536 passed** (1526 + 10 new), zero failures. Second suite pass + mechanical gates now.
The P98 test file carries a pre-existing format drift at HEAD (same class as the P98 session's I001 opener). Format both files.
The ratchet passes (596 ≤ 823) but the count moved +1 vs the P98 record (595). Let me find and fix the new error properly.
Backend gates all green. Now the web side — T3: the F5 panel's 21 labels.
The existing test stays green (absent keys render "—"). Now add the P99 vitest case pinning the 21-box panel.
11/11 green. Now T4 — the L-04 creds seam. First check the vitest config's scope and the playwright config.
Let me inventory the exact credential-read shapes across the specs to design the sweep correctly.
All reads sit inside functions — the sweep is clean. Building the seam module, its vitest pin, and the runner.
Now the runner script.
The config already serializes the live suite. Now the 15-spec mechanical sweep.
No prettier config in the web repo — the multiline fills stay as valid syntax. Now the web gates: tsc, eslint, full vitest.
Two fixes needed: the relative import path is wrong (one level too deep) and the test's env cast. Let me see the full tsc error list first.
Import path fixed — only the test's env cast remains. Rewriting the test with `vi.stubEnv`.
The failing test is the repo's orphan-graph gate — my `src/lib/e2e-creds.ts` is unreachable from the Next.js entry surface (it's e2e infrastructure, not product code). Let me check the gate's contract.
Playwright's default testMatch would collect any `*.test.ts` in e2e/ — so the seam moves to `e2e/creds.ts` (bare, uncollected) with the vitest pin staying in `src/lib/__tests__` importing cross-boundary. Executing the move.
All green. Full vitest + eslint now, then the live e2e:full proof under the per-run credentials.
**vitest 849/849** (845 + 4 new). Now the live e2e:full proof — the full gate under per-run credentials.
The per-run user collides on the org UEN (repo-wide unique). Let me check what the script and the e2e specs actually pin.
No live spec pins the demo UEN — only CI mocks. The fix: make the script's UEN env-overridable with the documented default, and mint a unique one per run in the runner. Checking the UEN validation first.
Now the runner mints a unique UEN per run.
The per-run substrate works. Launching the full e2e:full gate under per-run credentials.
The teardown proof works (200 blacklisted) but Playwright ran from the wrong cwd. Fixing.
23 e2e tests already passing under the per-run credentials. While it runs, let me execute the standing mobile-nav audit (the TailwindCSS v4 watch).
**mobile-nav 17/17 — no TailwindCSS v4 bug** (the thirty-seventh consecutive sprint). Now the translate probe.
The mobile-nav spec is part of the in-flight full run (it needs the per-run pair). The standalone audit already passed 17/17. Let me monitor the e2e run's progress.
Two findings: the e2e run was killed when its tool call ended (needs the daemonize pattern), and the email-invitations specs read the backend log at the canonical `/tmp/backend.log` — my restarted backend logs elsewhere. Fixing both.
Two log files with confusingly similar names — let me untangle the actual state of both runs.
Now it's clear: the 63-passed log is the P98 session's old file; my second launch died with 2 failures (the email specs reading the wrong backend log — now fixed); the daemonized run just started fresh. While it runs (~6 min), let me bump the corpus manifest and the six status surfaces.
Manifest bumped. Now the six status surfaces.
Corpus gate green. Now the AGENTS.md and CLAUDE.md status heads — the P99 entry.
The daemon never started (stale pid file from P98). Running the e2e:full in the foreground directly.
**e2e:full 63/63 green under per-run credentials, teardown blacklisted** — the L-04 proof complete. Now the remaining gates: rls_smoke, env sweep, build+CSP.
All gates green. Now the screenshot block for session 218.
The demo return is DRAFT — an interrupted run left it, and step 5's count≥1 branch skips the compute (the exact false-OK class the P50 comment names). Fixing the script and computing the return.
Return is COMPUTED now. Re-running the capture.
All 8 pixel-verified. Now the documentation batch. First check the web `.env.example` for the e2e keys.
Now the API guide 3.33.0 addendum — the F5 payload truth.
Now DEPLOYMENT.md — the e2e runner story and the F5 box-count truth.
Now the promotional posters.
Both posters done. Now the sandbox skill update.
Now the P99 remediation report.
Now the worklog entry and session_218 log.
Now the session_218.md log.
The final verification pass before committing.
All gates green. Reviewing the complete change set before the commit batches.
Three commits in place, tree clean. Now the SSH push — reading the wrapper's usage.
The shim is in place. Writing the key and running the dry-run.
The push is verified (local == remote at `88355cd6`). My key file still exists — shredding it now.
The P99 sprint is complete and pushed to `main` on GitHub (verified: remote ref `88355cd6` == local HEAD, the key shredded after use).

**What happened this session:**

1. **Environment re-entered on the surviving stack** — PG 17 (31 objects / 103 policies), Redis, both dev servers, the substrate reloaded; the P98 baseline reproduced exactly (pytest 1526 ×2).
2. **A11 closed — schema v1.2.8**: the current IRAS F5 form's **Boxes 16–21** landed as typed `gst.return` columns with DB-enforced derived identities (18 = Box 8, 20 = 18 + 19), the compute/filing contracts, the four manual boxes filed with evidence, the serializer's all-21-box payload + the **whole-dollar `filing_amounts` presentation**, and the web panel's full 21-box form (statutory semantics corroborated against IRAS's own help surfaces — never invented).
3. **L-04 closed — per-run E2E credentials**: the runner mints email/password/UEN per run, bootstraps the substrate, and blacklists the refresh token at teardown; the specs' hardcoded demo fallback retired. **e2e:full 63/63 under the per-run user**.
4. **Full gate matrix green**: pytest **1536 ×2** · vitest **849/849** · mobile-nav **17/17** (the 37th consecutive sprint, **no TailwindCSS v4 bug**) · rls_smoke 13/13 · ruff/lint/format 0 · mypy flat · build+CSP 5/5 · badge 2448.
5. All docs aligned (P99 plan + report, session_218, worklog, DEPLOYMENT ladder, API guide 3.33.0, posters, sandbox skill) and screenshots 848–855 pixel-verified.

Key deliverables: [P99 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-06_P99.md) · [P99 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-12-06_P99_REPORT.md) · [session_218](/home/z/my-project/ledgersg/docs/session_218.md) · [worklog](/home/z/my-project/ledgersg/worklog.md)

**Suggested next steps**: the register's forward items — **A18** (number-at-approval; blast radius already validated), **A14** (account security), **M-03** (PDPA) — are queued in the P99 report for the next sprint.

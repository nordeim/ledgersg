I'll continue from where the previous session left off. Since this is a fresh sandbox, let me first check the workspace state, then set up a task plan.
The repo was already cloned in the prior session. Let me set up the full task plan, then refresh the workspace.
The workspace is on `main` with P128 work committed. Let me refresh via git pull.
Workspace refreshed — new files pulled in (session_271/272, setup_leg_*.sh scripts). Now let me read the core docs. First check sizes to plan reading.
I now have the session context — this is session 272/P129 of a standing sprint. Let me read the P128 plan and summary to understand the forward register.
Now I understand the sprint convention — this is session 272/P129. The forward register prioritizes audit 2's H-01 code half + audit 1's F-03. Let me read the core docs and check what survived in the sandbox.
Environment partially survived. Let me check PG binaries and the new setup scripts.
All environment components survived — only servers need restarting. Let me read the sandbox setup skill doc for exact conventions.
I have the full runbook. Now let me start PG and Redis servers (environment survived, processes didn't).
PG is running. Now check Redis:
Counts are 49/37 vs expected 35 — let me check what the extra tables are:
The dev DB carries the Django framework tables (expected post-migrate state); policies = 117 in both DBs — matches the convention. Now check .env files and start dev servers:
Backend up with demo login 200 (substrate intact). Now the web server:
Full stack is up. Let me launch the pytest baseline in the background while reading the core docs.
The README head confirms P128 corpus state (badge 3110). Let me check the heads of the other core docs concisely:
Now let me check the worklog tail and pytest baseline progress:
**Backend baseline reproduced: 2099 passed.** Now launching web baselines in the background and reading the audit reports:
Both audits are fully understood. Let me check the vitest baseline and validate the H-01 and F-03 code seams for the P129 plan:
The H-01 seam is clear. The core question is the correct ProfileID value per the PINT-SG spec. Let me verify against primary sources before planning:
Let me fetch the primary Peppol PINT-SG specification to pin the exact identifier pair:
Primary sources confirm the canonical PINT-SG pair: **CustomizationID = `urn:peppol:pint:billing-1@sg-1`, ProfileID = `urn:peppol:bis:billing`** (per IRAS e-Tax guide + IRAS API spec + IMDA TX2 annex). The repo's values are correct; H-01's real defects are the duplicated constant, inconsistent fixtures, and missing XML-element equality gate. Now let me validate the F-03 seam:
F-03 seam confirmed. Let me check the vitest baseline and the Contact model fields:
Contact model confirms the F-03 seam (name required, address blank-able). Let me examine the existing P119 identity gate test:
P119 already gates the values. The remaining H-01 code half: ONE shared constant (de-duplicated), XML-element equality gate via parsing, and fixture consistency. Now let me validate F-03's document model seam:
Now let me look at existing approval tests to plan the RED tests:
Let me run the remaining readiness gates while vitest finishes, and identify the inconsistent profile_id fixture slots:
All readiness gates green. Let me see the vitest count:
All baselines green (pytest 2099, vitest 930, tsc 0, eslint 0/0, mobile-nav 17/17 — 84th verdict, mypy 684, env sweep zero-drift). Let me check the approve view's error mapping for F-03:
All seams validated. Now let me check the conftest fixtures and the approve endpoint test pattern:
All conventions mapped. Now writing the P129 remediation plan:
Plan saved. Now validating it against the codebase — checking the validation service's ProfileID handling first:
Schematron has no ProfileID rules — fixture changes are safe. Let me read the generator test's mapped-dict pattern for reuse:
Let me check the conftest `period_invoice_with_lines` fixture for the approve-path test conventions:
Interesting — there's an `is_tax_invoice` field. Let me check where it's set:
The PDF already renders "TAX INVOICE" + Bill To — the gap is purely the approval gate. Now writing the RED test suites. First, the Peppol identity suite (A1):
Now the F-03 RED test suite:
Now run the RED suites to confirm they fail for the right reasons:
RED confirmed for the right core reasons, but all 6 F-03 tests fail — let me check the non-RED failures (likely the `user=None` signature issue):
The service dereferences `user.id`. Let me fix the tests to use the `test_user` fixture:
The RED rows are correct. Let me check the credit-note failure detail:
The credit note needs an original-invoice reference. Let me fix that test:
The double-seed collides on the account unique constraint. Let me make the seeding idempotent:
**RED confirmed and clean**: 2 F-03 failures (missing-gate proofs), 4 current-tree truths pass; 5 Peppol failures (missing module + fixture sweep), element-equality pins pass. Now the GREEN legs. First, the shared profiles module:
Now wire the generator to the shared module:
Now wire the mapper:
Now flip the fixture profile_id slots to the canonical value (A4):
All 9 fixture files flipped. Now run the Peppol identity suite for GREEN:
Peppol leg GREEN 7/7. Now the F-03 GREEN leg — the gate in `approve_document`:
The gate references `org` — but `approve_document` only has `org_id`. Let me check and fix:
Now run the F-03 suite for GREEN:
The fixture org is GST-registered by default — the test must flip the org flag:
Both legs GREEN (7/7 + 6/6). Now the full backend suite to catch downstream consumers:
5 downstream consumers need their fixtures updated (contacts without addresses approving >S$1,000 invoices). Let me check them:
The root-cause fix: `create_test_contact` should carry a canonical address (the realistic shape under the new gate). Applying at the fixture source:
All fixed. Full backend suite again:
**Backend: 2112 passed (2099 + 13 new).** Now the quality gates:
ruff clean, mypy holds. Now bump the corpus manifest + surfaces FIRST (per the P84 gate), then run the full verification matrix:
Now let me see which surfaces the drift gate pins, to update them all:
Now update all corpus surfaces with a single script:
Now the README Component-status Backend row and the sandbox skill §8 numbers:
Now the sandbox skill §8 numbers:
Corpus gate green. Now restart the backend with remediated code and run the full verification matrix:
While the suites run, let me do the Docker-stack review round (leg C). Reading the four deployment files:
All 58 Docker static gates green. Let me probe the health check's live seams for genuine gaps this round:
Docker posture verified intact this round. Let me check the background verification runs:
The e2e substrate bootstrap hit the F-03 gate — the substrate's demo contact needs an address. Let me fix the bootstrap script:
The fix must cover the bootstrap POST+PATCH and the compactor's canonical profile. Let me check the compactor's restore block:
The compactor deliberately blanks the address — under the gate, the canonical shape changes. Let me survey the e2e specs for approval paths that would hit the gate:
Safe specs confirmed. Applying the four substrate/spec fixes now:
**pytest ×2: 2112 passed both runs.** Now heal the dev substrate contact and re-run e2e:
**e2e: 81/81.** Launching the second e2e run (×2 convention):
While e2e runs, let me do the docs batch. First the DEPLOYMENT revision preamble:
Now the CHANGELOG entry:
Now the API guide update — check its version banner and approve section:
The apostrophes broke the heredoc — writing a patch script file instead (the house lesson):
API guide updated. Check e2e run progress, then posters:
Posters updated. Now the AGENTS/CLAUDE heads:
Now the Docker review-round notes in README/AGENTS/CLAUDE Docker sections:
Now check the e2e run and verify .env.example files (the user's explicit ask):
`.env.example` files verified — the sweep gate proves zero drift. Waiting for e2e to finish:
**e2e:full 81/81 ×2 both clean.** Now rls_smoke + the demo unlock + mobile-nav:
**rls_smoke 13/13.** The demo unlock needs the absolute socket path:
**mobile-nav 17/17 — the 85th consecutive verdict: NO TailwindCSS v4 bug.** Now the session-272 screenshots:
All 8 captures pixel-verified. Quick visual spot-check of the dashboard:
The repo's pixel-verify script is the evidence standard (all 8 verified). Since I edited e2e spec files, re-run tsc + eslint:
All doc edits happened after pytest run 2 — I must re-run the doc-truth gates to catch any drift:
All gates green. Now the worklog entry and session_272 log rewrite:
Now the report copies and final pre-commit checks:
Now the final commit sequence. First review all changes:
All 42 changes as expected. Now read the SSH wrapper instructions:
Push infrastructure survived (shim + push-venv + wrapper). Now the commit — check the author convention first:
The sprint commits use the nordeim identity. Writing the commit message to a file (the transport-mangling lesson):
Commit landed (fcbbab61). Now the SSH push — materialize the key and verify:
Dry-run green. The real push:
All 15 tasks complete. The session 272 / P129 sprint executed end-to-end and pushed.

## Session 272 / P129 — Complete and Pushed

**Push: `fcbbab61` on `main`** (remote-verified via the SSH wrapper; both key copies shredded).

**The remediation (TDD RED-first, +13 backend tests → 2112; no schema change):**
- **Audit 2's H-01 code half** — `apps/peppol/peppol_profiles.py` is now the ONE shared Peppol identity constant (ProfileID `urn:peppol:bis:billing` + CustomizationID `urn:peppol:pint:billing-1@sg-1`, values confirmed live against IRAS's e-Tax guide, IRAS's API spec, and IMDA's TX2 annex). The generator/mapper duplication is structurally gone; 9 fixtures' profile slots aligned; a new identity suite gates it with PARSED-XML element assertions. The live `DELIVERED` receipt stays registered forward (needs a network host).
- **Audit 1's F-03** — the full tax-invoice gate: approval of a GST-registered SALES_INVOICE above S$1,000 incl. GST now requires customer name + address (typed 400, before legal-number allocation; 1000.00/1000.01 boundary rows; substrates healed).

**Your mobile-nav question: 17/17 — the 85th consecutive verdict, NO TailwindCSS v4 bug.**

**Verification (all green):** pytest 2112 ×2 · vitest 930 · e2e 81/81 ×2 · rls_smoke 13/13 · corpus badge 3123 · Docker gates 58/58 · doc-truth gates re-run post-docs · env sweep zero drift (`.env.example` matches, unchanged) · screenshots 1280-1287 pixel-verified.

**Docs batch:** the P129 plan, CHANGELOG, corpus surfaces, AGENTS/CLAUDE heads (2.126.0), DEPLOYMENT preamble, API guide 3.63.0, both posters, sandbox skill, worklog, session_272 log.

Report copies: [P129_SESSION_272_SUMMARY.md](/home/z/my-project/download/P129_SESSION_272_SUMMARY.md) · [REMEDIATION_PLAN_2026-12-08_P129.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-08_P129.md)

**Next steps (P130 register):** audit 1's F-04 (PDPA hard-erase payments pre-check + typed 409), then F-01, F-06 (schema v1.2.27), audit 2's M-04/M-03/M-01 ladder. If you commit the transcript as your usual "update session log", the next session picks up cleanly.

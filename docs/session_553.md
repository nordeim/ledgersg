Git pull successful — P272 (session 550) is the latest completed wave, and `docs/session_551.md` just landed. The next wave is **P273 (session 552)**. Let me set up the wave plan and start reviewing.
Session 550 (P272) state is clear. Now let me read the P272 remediation plan, completion report, worklog, and CHANGELOG head.
P272 上下文已内化。现在让我检查一下 worklog 和 CHANGELOG 的顶部，以及核心文档的结构。
CHANGELOG and worklog are aligned at P272. Let me review the key AGENTS.md sections (standing gates, test coverage) and the README's current-status block.
Docs aligned at P272. Now let me verify the environment state (PG, Redis, backend, web) — these may not have survived the sandbox handover.
Environment verified: PG 17 (v1.2.89 both DBs, 157 policies), Redis, backend :8000 healthy, web :3000 up. Let me review the P272 commit's actual code changes to begin the audit phase.
P272 changes confirmed at source. Now let me read the full coverage service for the audit phase.
The service reads clean at its arms. Now let me check the view wiring and the file_return coverage rebuild seam (the P263 filing-seam rebuild), plus how manual rows' deadlines are handled at filing.
The views wiring is clean. Now let me audit the full web dialog — the P272 form's newest surface.
The dialog reads honest at its P272 arms. Let me check the e2e coverage spec and the hook's declare payload type — the P272 commit changed the dialog but no e2e spec.
The web wiring is consistent. Now let me check the API guide's documented coverage POST vocabulary — to compare the UI's affordance against the documented contract.
The API contract picture is complete. Let me check how the dialog is opened (reports-client) and what the GET does without `return_id`, plus the vitest module for what's pinned.
The vitest module pins the P272 arms — and its own fixture (row-3, the OUT_OF_SCOPE exclusion) renders a status the form can never create. The finding is crystallizing. Let me verify the test infrastructure and run the baseline slices.
Peppol family 186 green — matches P272. Now the vitest baseline for the dialog module.
13/13 green. Now let me demonstrate the finding live — a scratch spec proving the form's affordance gap (captured, then deleted per the standing doctrine).
**All 5 arms confirmed live** — the UI write arm carries 1/3 of the POST's documented vocabulary, and the callout's own instruction ("declare ... the honest exclusion below") is unactionable. Deleting the scratch per the standing precedent.
Scratch deleted. Now the standing re-validations — Django 6.1 live check first, then the audit-report standing rows.
Django 6.1 re-check: still BLOCKED upstream (2.9.0 pins `Django<6.1`), skipped per owner instruction. Now the audit-report standing rows — targeted pass at source.
All standing rows hold (the "No DDL, ever" doctrine lives at `common/db/backend/base.py:34`). Now let me check whether tests pin the coverage_position return block — for the additive `status` member candidate.
GSTReturn status vocabulary confirmed (DRAFT/COMPUTED/REVIEWED/FILED/AMENDED/EXPIRED — the immutable family is FILED/AMENDED/EXPIRED). Let me verify the vitest/playwright configs are aligned (the standing mandate row) and check the README exec block.
Configs aligned. The audit is complete and the finding is validated. Writing the P273 remediation plan now.
Plan saved. Now executing **Wave A1 — the backend RED module** (TDD).
**RED confirmed: 2/2.** Now A2 — the GREEN fix (one additive line).
GREEN: 188 passed (186 + 2). Now Wave B — let me check the codebase's select-component idiom first.
The native `<select>` with labels is the house idiom. Now writing the RED rows (B1) — appending the P273 describe block to the vitest module.
Fixing a trailing double-semicolon typo from the edit, then running the RED check.
**RED confirmed: 8/8 P273 rows failing, 13 standing green.** Now B2 — the GREEN form fix.
Now the form's render section — the selects, the conditional exclusion reason, the GST disable, the date bounds, and the filed gate.
Now the CoveragePosition type gains `status`.
**GREEN: 21/21.** Now the full web gates — vitest full, tsc, eslint.
Web gates green: vitest **1359/1359** (+8), tsc 0, eslint 0 errors (4 standing warnings). Now launching the full e2e run (the 38th mobile-nav proof) in the background while I proceed with the docs batch.
peppol+gst: 1006 green. While e2e runs, starting Wave C — the API guide's P273 Addendum first.
Now DEPLOYMENT.md — §13's operator row and §7's expected count.
Fixing the file count — the P273 rows went into an existing module (still 165 files).
Now let me check e2e progress and continue with the corpus re-pin — the manifest first.
Manifest re-pinned (badge 6082 = 4637+1359+86). Now running the corpus gates to find every count-bearing surface needing re-aiming.
25 个 corpus 行 — Wave D 系列已识别。让我找出所有陈旧的计数表面。
All surfaces identified. Writing a temporary repin script (outside the repo, per the standing precedent) to re-aim the corpus.
Partial hits — let me inspect the exact remaining forms in each missed file.
p216/p84 green. Re-running the full corpus-gate selection.
Now the CHANGELOG 3.100.6 entry (Wave D).
All 230 corpus rows green. Let me check the z-summary's upstream row structure and the docker runner state after the repin.
The repin's blanket P272→P273 in the z-summary may have mislabeled historical rows. Let me check.
The repin mislabeled the historical P272 row as P273. Restoring it and adding the proper P273 upstream row.
The SKILL's target sentence was relabeled but still describes P272's finding. Rewriting it honestly for P273.
The lessons heading was also mislabeled by the repin. Restoring it and adding the genuine P273 lessons section.
Corpus gates green. The e2e log looks stalled — let me check the process.
The e2e died (the known nohup-reaping class — P267's lesson: use `setsid`). Relaunching durably.
E2E running durably. While it runs — the backend Docker service script version bump, then static gates (mypy/ruff).
That's not the canonical mypy invocation. Let me use the Makefile's canonical commands.
Both mypy ratchets hold (0/0 + 3428/3428). Now the ruff triad — one error appeared earlier; let me find it.
Ruff triad 0/0/0. Now the .env.example sweep (C2) while e2e runs.
.env.example zero-drift confirmed (both deviations documented-by-design). Now the P272 screenshots script pattern for C1.
Writing the P273 screenshot script — the standing 7 + this wave's own surface (the coverage dialog's new full-vocabulary form).
tsc 0 — the script is clean under the project config. Now the wave logs (worklog, session log, completion report) while e2e finishes.
The P272 entry's heading got truncated by my edit. Restoring it.
The P272 heading is restored. Let me add the C+D deliverables paragraph to the P273 worklog entry.
Worklog complete. Now the session log and completion report.
E2E at 46/86, mobile-nav green so far. Verifying the poster's plan links while it finishes.
Poster links verified at P273. Waiting for the e2e to complete.
**E2E 86/86 — the 38th consecutive mobile-nav proof.** Now the screenshots (C1).
7 captures + translate probe green. The coverage dialog capture missed — let me find the actual trigger selector.
**A new audit finding surfaces**: the Coverage action renders only on FILED return rows — but the declaration form's primary use case is the OPEN period. Let me verify with git blame.
The P250 wiring deliberately placed Coverage on FILED rows (the Settlement precedent) — but that makes the P272/P273 declaration form unreachable for its primary use case (the OPEN period). This is the same affordance class as this wave's finding. Let me check the test pins for the wiring.
The r5 row doesn't pin the FILED-only gate — the widening is safe. This reachability arm is this wave's own finding completing itself. Writing the RED rows first.
**RED confirmed: r6 fails** (the COMPUTED row has no Coverage action), r6b control passes. Now the GREEN fix.
GREEN 35/35. The reachability arm changes the counts (vitest 1361, badge 6084). Running the full vitest suite to confirm.
1361/1361, gates clean. Pass-3 corpus re-pin (1359→1361, badge 6082→6084).
All files clean — the misses were already-fixed forms. Running the corpus gates to confirm.
All 230 corpus rows green at 4637/1361/86/badge 6084. Now updating the CHANGELOG, plan, and logs with the reachability arm.
Now the plan amendment, worklog, session log, and completion report updates.
Worklog updated. Now the completion report corrections.
Fixing the remaining interim counts in the completion report's sections 4-5.
Now the session log update with the reachability arm.
All logs aligned. Launching the final post-change e2e run, then re-capturing screenshots while it runs (the P272 precedent).
Still not reachable. Let me diagnose — the demo substrate's returns and the canFileGst state.
The demo substrate has 45 COMPUTED returns — the button should render. The capture script's flaw: it never clicks the **GST F5 tab** where the returns table lives. Fixing the 4b step.
All 8 captures complete, including the coverage dialog. PIL-verifying them now.
Let me visually verify the coverage dialog capture — this wave's own surface.
Visual inspection isn't available — let me verify the dialog's content rendered with a programmatic probe instead.
The e2e runner took over :3000 during its run. Checking its progress.
A failure at test 60 — let me examine it.
The e2e failures cascade from test 38 — the web server died mid-run. Let me examine the runner's server lifecycle.
The runner reuses the standing dev server — which died mid-run. Let me restart it and re-run the e2e cleanly (no concurrent load this time).
E2E relaunched on the fresh server — no concurrent load this time (the P267 lesson). Waiting for it.
**E2E 86/86 — the 38th consecutive proof, post-change, zero failures.** Now the dialog probe against the fresh stack.
**Probe 9/9 PASS** — the full-vocabulary form verified live. Now the warnings-ratchet.
**Warnings-ratchet 196/196.** Now the final full backend suite — the measured count certification.
One p225 row — the README's frontend row. Let me check its exact expectation.
The README's frontend row still says 1359 (pass 3 missed this form). Fixing and re-running.
While the suite runs — recording the final gates' catches in the logs.
**FINAL: 4637/4637 passed, ZERO-SKIP.** Now the schema/census verification and the scripts lint gate.
All gates green. The certification is complete. Final review and commit.
Commit `964f2e7d` landed. Now the SSH-wrapper push — writing the key first.
Push verified — remote main at `964f2e7d` == local HEAD, key shredded by the wrapper. Final verification and cleanup.
**P273 (session 552) — pushed to `main`, commit `964f2e7d` (38 files).**

**Certification:** backend **4637/4637** (4635 + 2, ZERO-SKIP) · vitest **1361/1361** (+10) · e2e **86/86** (the post-change full run — **the 38th** consecutive mobile-nav no-Tailwind-v4-bug proof) · tsc/eslint **0** · mypy **0/0 + 3428/3428** · ruff ×3 **0** · warnings-ratchet **196/196** · badge **6084** · schema HOLDS **v1.2.89** · census HOLDS **157 policies** on both DBs. Remote == local HEAD, key destroyed.

**The wave (TDD, RED-first, validated live before admission):** the read family (P268–P271) and the write seam's evidence honesty (P272) were done, but the UI **affordance** still carried 1/3 of the POST's documented vocabulary. Three arms:
- **Wave A** — the position read's `return` block gains the additive `status` member: the filed-period pre-disclosure (the form gates on FILED/AMENDED/EXPIRED *before* the operator types).
- **Wave B** — the declaration form's full vocabulary: the direction / document-type / supply-type selects, the exclusion reason required when OUT_OF_SCOPE (the A06 invariant's client-side mirror), GST disabled for non-standard supplies, the period-bounded date input, the counterparty honest fallback, and the filed-gate note.
- **The reachability arm (found live at the screenshot capture)** — the P250 wiring placed the Coverage action on FILED rows only, where the POST *refuses*: the form was unreachable for the open periods it exists to serve. Now every non-tombstone row renders it.

**Gates' own catches:** the re-pin script mislabeled two historical records (restored by hand); the second e2e run crashed under a concurrent screenshot capture (the sequential-suites lesson — clean third run 86/86); the p225 gate caught one stale README row the re-pin missed.

Key artifacts: [P273 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P273.md) · [completion report](/home/z/my-project/ledgersg/docs/P273_session552_completion_report.md) · [session log](/home/z/my-project/ledgersg/docs/session_552.md). REGISTERED items (z-mirror rebuild awaiting your feedback, Django 6.1 still blocked upstream, build-side two-way model decisions) stand as documented.

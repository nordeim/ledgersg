The workspace survived this time (repo, PG, Redis, venv, npm all present). Let me verify the pasted instructions, pull the latest, and check state:
`session_245.md` is the committed log of my previous session (244/P110) — the same pattern as session_243. HEAD `e64953af` = P110 complete + the session-245 log. This session is the next standing sprint (246 / P111). The environment layers survived; only the processes need restarting. Let me start the stack and kick off the baseline:
The dev DB carries extra Django-migrate tables (the documented dev-server state; the test DB at 37 = the documented 35+2 suite-time shape — this exact state passed 1860×2 + e2e in session 244). Stack is up: PG (PID 1442 survived), Redis +PONG, backend login 200. Now the web server + baseline matrix:
While the baselines run, let me re-verify the doc status heads and the P110 seams in code, and scope the open register for P111:
**Baselines reproduced: pytest 1860 ×1 (81.56s) + vitest 920/920 (178.66s)** — exact manifest matches. Now the second pytest run + tsc/eslint, then the browser gates:
**Mobile-nav: 17/17 — the 51st consecutive verdict: NO TailwindCSS v4 bug.** Now e2e:full (fresh web restart first) while pytest run 2 finishes:
**pytest 1860 ×2 (81.56s / 60.85s)** — baseline fully reproduced. Now e2e:full:
Pre-change matrix fully green. Now let me scope the P111 register — reading the audit reports' M-08 (F7/F8/prescribed periods) and M-01 (broad excepts) text precisely to pick the sprint:
The P111 register is coming into focus: **R1-M-08 (prescribed periods / F7 / F8 / IGDS boxes)** is the biggest open statutory item, plus **R2-M-02's missing parallel-approval test**. Per the P109 doctrine, I must verify the statutory basis against primary sources before planning:
The statutory basis is verified from primary sources. Now let me check the box18/20 CHECK constraints — critical for the IGDS gating design:
I now have the complete statutory basis verified from primary sources. Let me check the remaining design surfaces (urls, existing period tests) before writing the P111 plan:
I have the complete picture. Now writing the P111 remediation plan — the prescribed-period + F7/F8/IGDS statutory batch (audit R1-M-08) plus the R2-M-02 parallel-approval proof:
Now the RED test files. First, let me check the test fixtures/conventions used by existing GST tests:
Now I'll write the three RED test files:
Good — accounts are keyed by code string (`test_accounts["4000"]`), tax codes by name. Let me fix my test file's fixture usage, then write the F7/F8 test file:
Now the F7/F8 test file:
Now the parallel-approval proof test:
`user=None` works (posted_by_id nullable, peppol unconfigured → no-op). My test needs a real user for `approved_by` FK though — `document.approved_by = user` with None is fine (nullable FK). Let me run the RED suite now:
The `user.id` at the journal-posting call needs a real user. Let me create one:
**The parallel-approval proof PASSES GREEN on the unchanged tree** — exactly as the plan predicted (the P96 doctrine: proof, not fix). R2-M-02's missing test is now pinned. The RED suite stands at 34 RED + 1 GREEN-proof. Now GREEN — P111-A/D schema first:
Now the header bump, the P111 idempotent upgrade block, and the changelog row:
Now the Django model fields for Organisation:
Now apply the schema to the live DBs (the ALTER block) and run the schema tests:
Both DBs applied clean (0 errors — the P110 guard made even the reload idempotent). Now the service layer — the offset arithmetic in `create_return_periods`:
My offset arithmetic draft has redundant/dead code. Let me clean it up with a simpler, correct implementation:
The arithmetic is correct. Now fix the test expectations (offset 3→offset 11 for the Dec-Feb class; offset 3 snap test→offset 2):
The NameError is in the **service** — the import is missing there. Fix:
16/19 green — periods arithmetic fully green. The 3 remaining are the IGDS gating (generate_f5 + serializer). Now P111-D — the IGDS gating in `generate_f5`:
Now the serializer surface — `igds_section` in the boxes block:
The DB CHECK `chk_box18_net` requires box18 == box8 for every non-DRAFT row — so the IGDS suppression needs a schema constraint change (the CHECK must become IGDS-aware). This is the P111 schema leg completing:
The service's own sign convention is `box8 = output - input = +90` for this fixture (my test expected -90 — wrong on my side, box8 = 6−7 = 90−0). Fix the test expectation:
**prescribed_periods_p111: 19/19 GREEN.** Now P111-B/C — `request_f7` + `create_f8_final` in the service, plus the serializer blocks. Let me find where to add them:
Two test bugs on my side: (1) the FILED fixture needs box4 = box1+box2+box3 to satisfy `chk_box4_total`; (2) the F8 due-date should clamp to month END (31 May), not same-day-of-month. Fixing:
Two remaining: the serializer blocks (error_disclosure + final_return_disclosure) and the empty-segment F8 (chk_return_dates requires period_start < period_end). Let me add the serializer blocks and fix the empty-segment shape:
**All P111 test files GREEN: 19 + 15 + 1 = 35 tests.** Now the full backend suite to find in-step pin breaks:
9 expected in-step breaks: 5 version pins (→v1.2.19), the P99 derived-box tests (need the IGDS branch — their org is non-IGDS so box18/20 now stay 0), and the DEPLOYMENT §13 ladder row. Let me fix them:
Now the P99 derived-box tests (the IGDS branch — their org is non-IGDS) and the DEPLOYMENT §13 ladder row:
P99 file green. Now the DEPLOYMENT §13 ladder row for v1.2.19:
**Full backend suite: 1895 passed** (1860 + 35 P111). Now the corpus manifest + six surfaces (1860→1895, badge 2861→2896):
While those run, the docs batch. First the status heads (README rows, AGENTS/CLAUDE P111 entries) and the API guide:
The AGENTS head reads cleanly (P111 → P110 → …). Now the API guide P111 addendum, posters, sandbox skill, DEPLOYMENT preamble, and .env.example:
Ruff clean, 35 P111 tests green. Now the remaining docs (posters, sandbox skill, DEPLOYMENT preamble, .env.example) while vitest finishes:
**vitest 920/920.** Now the browser gates: fresh web restart, e2e:full, then rls_smoke + screenshots:
**e2e:full 81/81** (5.1m). Now rls_smoke + mobile-nav + screenshots + verify:
Two issues: (1) backend login 401 — the e2e run's teardown blacklisted the demo refresh token but login should still work... let me check if the demo user got wiped; (2) the compactor needs the venv python. Also mobile-nav's login timed out (same root cause):
The demo user is gone from the dev DB (the e2e runs' scratch orgs remain, 30 docs). The demo substrate needs re-bootstrapping:
All gates green — screenshots 1072-1079 pixel-verified, mobile-nav 17/17 (the 51st verdict was during the audit; this re-run after the substrate reset confirms again). Now the final gates + worklog + session log + commit:
Both commits are in. Now the push via the SSH wrapper, then the final summary:
The session is complete — everything is done, verified, and pushed.

## Session 246 / P111 — Complete and Pushed

**Git:** `6586104d` (feat) + `ab0aee54` (docs) pushed via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` main — remote verified @ `ab0aee54` == HEAD, working tree clean, operator key shredded.

### What I did

1. **Refresh & review** — Pulled `e64953af` (P110 complete + the session-245 log, which was the committed log of my previous session); reviewed the session logs, P110 plan, worklog, and the doc status heads. The workspace **survived** this recycle (PG/Redis/venv/npm all present) — only the processes needed restarting.

2. **Baselines reproduced before any change** — pytest 1860 ×2, vitest 920/920, tsc/eslint clean, **e2e:full 81/81**, **mobile-nav 17/17 (the 51st consecutive verdict: NO TailwindCSS v4 bug)**, rls_smoke 13/13, all static gates green.

3. **P111 sprint (TDD RED-first, 35 tests → 1895 backend)** — executed **R1-M-08**, the audits' open statutory register, with every basis re-verified against **primary IRAS sources fetched live** (the F7 concession thresholds $3,000/5%-of-Box-4 + 5-year window + 14-day issue window; the F8 1-month due rule + $10,000 assets rule + 30-day application window; the mid-month special-period doctrine; the IGDS e-Tax Guide's Appendix D — Boxes 18–21 are the IGDS section):
   - **A** — `gst_prescribed_offset_months` + the offset arithmetic (the Dec–Feb registrant class modelled; MONTHLY stays calendar)
   - **B** — the F7 request path + `error_disclosure` block (fail-closed: source figures never copied; disclosure only)
   - **C** — the F8 final-return path + `final_return_disclosure` (the last-registration segment; disclosure only)
   - **D** — `igds_approved` + generate_f5's IGDS gate + IGDS-aware box18/20 CHECKs + the `igds_section` read flag
   - **E** — the R2-M-02 **parallel-approval proof** (4 concurrent approvals → unique contiguous legal numbers; GREEN on the unchanged tree, as predicted)
   - Schema **v1.2.19** with 35 objects / 117 policies UNCHANGED.

4. **Full matrix green** — pytest 1895 ×2 · vitest 920 · tsc/eslint/ruff 0 · mypy within ratchet · e2e:full 81/81 (5.1m) · mobile-nav 17/17 · rls_smoke 13/13 · corpus 4/4 (badge 2861→2896) · Docker gates 57/57 · env sweep zero drift · screenshots 1072–1079 pixel-verified. One honest fix along the way: the e2e scratch GC had consumed the demo org (login 401) — restored via the §9 bootstrap + compactor before the captures.

5. **Docs batch** — P111 plan saved to docs/; README/AGENTS/CLAUDE heads + rows; DEPLOYMENT preamble + §13 ladder row; API guide 3.45.0 + P111 addendum; both posters; sandbox skill §8; `.env.example` P111 entry (zero drift, re-swept live); worklog + session_246 log.

A copy of the full report is saved: [P111_SESSION_246_SUMMARY.md](/home/z/my-project/download/P111_SESSION_246_SUMMARY.md). The forward register for the next sprint (P112 candidates: the live Docker build proof, PINT-SG official artefacts, the broad-except narrowing, the P109 apportionment residuals, MFA) is registered in the plan and the session log — send a follow-up message anytime to continue.

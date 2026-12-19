A new session begins. Let me check the workspace state and pull any upstream changes first.
Remote `main` has moved ahead (`7965c794..d0564123`) — a new upstream push landed. Pulling it and surveying what arrived:
The upstream commit is just the session log for my own completed P256 work (`session_519.md` documents the session that pushed `7965c794`). No new code or audit reports landed — so this session's honest work is the **P257 wave: the REGISTERED outstanding items** from the P256 plan, re-validated at source. Let me set up the plan and restart the stopped services:
**Source validation complete — the P257 register is now confirmed:**

1. **H03 deadline arm** — `_earlier_of(doc.due_date, filing_due)` and `_earlier_of(document_date, filing_due)`: neither arm considers the return's **actual filing date** (IRAS: earlier of actual-filed and filing-due) — the audits' row is real.
2. **F7 window** — `period_end + 1825 days` (Dec 31 2023 → **Dec 29 2028**, not the IRAS-exampled Dec 31 2028); `request_f7` carries **no** five-year check at all.
3. **MFA-01** — all three verify sites (enrollment confirm, login, step-up) call the **same** `_matched_counter` (±1 step): the audit's "differ on clock tolerance" reads as **already-parity at this tree** — the honest remedy is the documentation row, not code.
4. **LSG19-M07 fallback** — the `IntegrityError` race fallback returns `raced` **without** the fingerprint comparison the normal replay path carries — a real bug.

Writing the P257 plan now:
Plan saved. Now Wave A — TDD RED first. Writing the test module for the coverage deadline arm:
Now writing the Wave A RED test module:
Setup error — Django 6 removed `timezone.utc`. Fixing to use `datetime.timezone.utc`:
**Wave A RED confirmed for exactly the right rows**: a1/a2/a3/a5 fail on the deadline assertions (a4 passes — the unfiled estimate path is the pre-fix behavior, as designed). Now the GREEN fix — the shared `_coverage_deadline` helper on both arms:
**Wave A GREEN: 5/5.** Regression check on the coverage + peppol families, then Wave B (F7 anniversary + fallback fingerprint):
Peppol family fully green (103/103). Now Wave B — the F7 calendar anniversary + the race fallback fingerprint. Writing the RED module:
Now writing the Wave B RED module:
**Wave B RED for the right rows**: b1/b2/b4 (the helper + gate don't exist), b5 (the seam doesn't exist), b3 passes (elapsed-1825 accidentally accepts the 2-year-old case — it fails on the out-arm assertion? No, it passed because both arms happen to behave; that's fine, the family's boundary doctrine is pinned by the other rows). Now the GREEN implementation:
The helper is module-level, not a class method. Fixing the test's access path:
b1/b2/b4 GREEN. b3's out-arm assertion is too loose — let me tighten it to the typed code:
**All four anniversary rows GREEN.** Now b5 — the race-fallback fingerprint seam. Extracting the helper + the fingerprint check in the fallback:
**Wave B GREEN: 5/5.** Now the regression check on the F7/settlement families (the P244 boundary family must still pass — the 365-day test rows need the calendar rule to hold):
The f2 row's fixture (5×365+1 elapsed days) sits exactly ON the calendar anniversary — under the corrected rule it's still in-window (the audit's own point: elapsed days close it two days early). The P244 test's fixture must move to the calendar doctrine — this is the audit-mandated behavior change, so the old test updates to the new boundary:
**All F7 regression rows green (10/10).** Now Wave C — the supply-type classification. First check the document model's own vocabulary:
I have the full picture: `doc.lines` carries `tax_code` (FK) + `tax_rate`. Writing the Wave C RED module:
**Wave C RED for exactly the right row**: c1 fails (the exempt document collapses to ZERO_RATED — the audit's finding); c2/c3/c4 pass (their labels are correct already). Now the GREEN fix:
The TaxCode needs `effective_from`. Fixing the test fixture:
**Wave C GREEN: 4/4.** All three code waves are done. Regression check on the full peppol + gst families, then Wave D (the doc rows):
**897/897 green across peppol + gst.** Now Wave D — the MFA clock-tolerance policy note + the API guide row:
Now the API guide's P257 addendum (Wave D's second arm + the wave's endpoint contracts):
All four waves done. Now the full certification — launching the full backend suite in the background while I start the corpus re-pin:
While those run — the corpus re-pin to P257 (new counts: backend 4457+14=4471, badge 5886+14=5900):
**All corpus gates green (72+9).** Checking the background certification runs, then the sandbox skill's P257 rebuild-lessons section:
The mypy ratchets drifted (+3 tests, +1 product) — my new wave code introduced typing findings. Fixing them honestly at source:
**Both mypy ratchets GREEN** (tests 3432/3432, product 0/0) and all 14 wave rows still green after the typing fixes. Checking vitest and the full cert:
**vitest GREEN: 1343/1343 (165 files), tsc 0, eslint 0.** While the full cert finishes, the remaining docs: sandbox SKILL P257 section + e2e launch + screenshots:
Now the screenshots (the dev server is up from earlier). Mobile 375px first — login, then the authed pages:
**Mobile-nav discipline verified live again at 375px**: the panel carries `transition-[transform,translate,visibility]` + `translate-x-0` (computed `translate: 0px`, visible) — the Tailwind v4 standalone-`translate` fix holds. Capturing the desktop pages:
All 6 screenshots verified, `.env.example` sweep OK (zero drift). Now the docker health-check family update + worklog/session/completion docs while the cert + e2e run:
Health-check self-test PASS, service script 2.18.0. Now the worklog + session_520 + completion report:
All 9 findings are in my own new test files — the bare gate catches them. Fixing all honestly:
**Ruff clean + lint gate green + all 14 wave rows still passing** after the ruff fixes. The earlier full cert's 2 failures are now closed. Checking the e2e run and re-running the failed-gate subset:
**e2e:full GREEN: 86/86 (exit 0).** Now the final certification re-run (the earlier one had only the 2 lint-gate failures, now fixed — re-running the full suite to confirm 4471/4471):
While the final cert runs, prepare the git commit — stage the SSH key, shim, and check the working tree:
**FULL CERTIFICATION GREEN: backend 4471/4471, exit 0, zero failures.** The complete P257 certification: pytest 4471/4471 · vitest 1343/1343 · e2e 86/86 · tsc/eslint 0 · mypy 3432/0 · all corpus gates. Now commit and push:
Dry-run authenticates. The real push:
**P257 is complete and pushed.** The remote verified `main @ 0972396 == local HEAD`, the operator key is shredded, and the working tree is clean.

## Session summary — P257 (session 520), the REGISTERED families' wave

**What this session was:** the upstream pull brought only the owner's own session-519 push log — no new audit reports and no code changes — so the wave was the P256 plan's own **REGISTERED follow-ons**, each re-validated at source before entering the plan ([REMEDIATION_PLAN_2026-12-19_P257.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P257.md)).

**The certification (all green, all live-run):** backend pytest **4471/4471** (exit 0) · vitest **1343/1343** (165 files) · e2e:full **86/86** · tsc/eslint **0** · the tests mypy ratchet **3432** · the product ratchet **0/0** · ruff bare gate clean · all corpus gates · badge **5900** · schema holds v1.2.87 · census holds 48/157.

**The four waves (14 new test rows, all RED-first):**
- **Wave A** — the coverage deadline's statutory pair: the earlier of the return's **actual filing date** and its filing due date (the IRAS rule; the pre-fix took the doc's own dates). 5 oracle rows.
- **Wave B** — the F7 window's **calendar anniversary** (31 Dec 2023 → 31 Dec 2028, the IRAS worked example; the pre-fix 1825 elapsed days closed 2 days early) now gating **both** `amend_return` **and** `request_f7` (which had no gate at all) + the idempotency race fallback's fingerprint check. 5 rows; the P244 boundary fixture moved to the calendar doctrine in-step.
- **Wave C** — the coverage ledger's supply-type quartet (exempt-tax-code documents read `EXEMPT`, not the collapsed `ZERO_RATED`). 4 rows.
- **Wave D** — the MFA clock-tolerance policy **documented** (the re-validation found the ±1-step tolerance already structurally shared across all three verify arms — the honest remedy was the note, not code).

**Discipline highlights:** the mypy ratchets ran cold at wave-complete and caught the wave's own +3/+1 typing findings (honestly narrowed, no re-pin); the bare ruff gate caught 9 findings in my new test files (all fixed); the mobile-nav Tailwind v4 discipline was live-verified at 375px again (computed `translate: 0px` — no bug); 6 screenshots captured and PIL-verified; `.env.example` sweep zero-drift; the docker family updated (health check no-rung note, service script 2.18.0, z-summary P257 brief).

**Committed & pushed:** `0972396a` on `main` via `docs/ssh_git_wrapper_v3.py` (remote-verified push; key shredded after) — 35 files: 3 source fixes, 3 new test modules, the plan/report/session logs, 6 screenshots, and the full corpus re-pin family.

**The standing register (documented for P258+):** the migration-runner assurance family (report 7's C1/H1 — its own dual-DB acceptance gate); the DB-level settlement backstops; the NEXT z-mirror refresh (standing). IGNORED: the dev/demo-posture family per your standing instruction (the z_sandbox dev environment is unchanged).

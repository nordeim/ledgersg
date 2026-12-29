Starting the next wave iteration (P328). First, let me check the workspace state and pull the latest changes:
All layers survived. Now pull the latest:
The owner's follow-up landed `docs/session_660.md` — their log of the P327 session. Let me read it for feedback and expectations:
The owner's `session_660.md` records the completed P327 wave (my closure report, verbatim). Now for the next wave iteration — P328. Let me bring up the surviving stack:
PG and Redis are both live. Check the dev servers:
The entire stack survived and is serving. Verify the substrate and census:
Full survival shape — census 48/158, rung v1.2.106, demo login 200. Launching the baseline matrix — pytest in background, mobile-nav probe in parallel:
Mobile nav: 17/17 — no Tailwind v4 bug. While pytest runs, the fresh-eyes audit of the P327 changes. First, the same-class sweep — does the **pay** dialog surface typed codes the pay hook also toasts?
The pay dialog has no in-dialog typed-error surface (only MFA branches) — no duplication class there. Now check the review-figures lane:
The review/pay lanes are clean (toast is the only feedback surface). But the **settlement link lane** shows the same duplicate-feedback class I closed at P327 — the hook toasts "Link refused" AND the dialog renders `REFUSAL_COPY[linkErrorCode]` inline. Let me verify:
Confirmed — the settlement dialog surfaces five typed codes in-dialog, while the hook toasts "Link refused" for every ApiError. Let me check what the tests pin:
The dialog tests pin only the in-dialog surface — the hook-level toast for those five codes is unpinned. This is the P327 class on a new lane. Let me sweep systematically for the same pattern across ALL hooks:
The settlement lane is the one same-class residual. Let me also check the banking forms' in-dialog typed surfaces vs their hooks' toasts:
Banking hooks already skip their dialog-surfaced codes. Let me spot-verify two audit-report closures at source (evidence-based re-validation):
M-3/M-4 closures verified at source. For the settlement fix, I need to check the `ApiError.code` optionality — a null code would make the dialog render nothing:
`code?: string` is optional — so the skip must be for non-null codes only (a code-less ApiError leaves the toast as the only feedback). Let me check the remaining alert surfaces for the same class:
The credit-note form's error state is zod-only. Let me check the step-up retry path's error handling — the P326 captured payload re-fires after MFA verification:
**Fresh-eyes find 2 — a blast-radius defect in my own P327 change.** The step-up retry path re-fires with the dialog CLOSED; if the MFA gate runs before the segregation/residual checks, those codes surface first at the retry — where the P327 skip now silences the only feedback. Let me verify the gate ordering:
Confirmed — the step-up gate (line 2280) fires BEFORE the segregation check (line 2533), so on MFA-enabled filers `reviewer_filer_same` surfaces only at the verified retry — where the dialog is closed, the retry callsite handles only the MFA code, and my P327 skip silenced the hook toast. A genuine silent dead end. Let me check the enrolment-retry lane for the same class:
The enrolment panel is informational (no auto-retry). Both finds are confirmed. Let me check how the P326 family drives the step-up retry — the test pattern for Wave B:
The client doesn't import toast yet — Wave B's fix adds it. Let me check the baseline status:
While the baseline runs, let me check the amend dialog lane for the same class:
The amend lane is clean (hook toast only). Let me run the standing per-wave checks while the baseline finishes:
Standing checks hold (pillow 13.0.0, npm audit 0). Writing the P328 remediation plan:
Plan saved. Now Wave A — first find where `useLinkCashEvidence` is tested:
Now writing the Wave A RED rows — first wire the imports and the endpoint mock:
Now the RED rows at the end of the file:
Measure the RED state:
2 rows RED, both controls green. Now the GREEN edit:
Wave A GREEN. Now Wave B — let me check how the P326 family drives the filing submit:
The submit flow is clear. Writing the Wave B RED test file:
Wave B measured RED — the silent dead end is real. Also the baseline completed:
The baseline's 3 failures need identification — likely the corpus-pin machinery detecting the new P328 plan file:
The 3 failures are exactly the poster's plan-link pins detecting the new P328 plan — the machinery working (the manifest count holds at 5386). Now the Wave B GREEN edit:
Wave B GREEN. Quick gates now:
All families green. Launch the first post-change pytest while I re-pin the corpus:
Now the CHANGELOG entry:
Now the version cells and count surfaces:
Now the README surfaces:
Now the remaining count surfaces — TESTING.md, dev-sandbox skill, hostinger, docker family:
Now the API guide addendum with the p207 window measurement:
Now the poster P328 family:
Poster re-aimed. Now the dev-sandbox skill's P328 lesson and the env sweep:
Env sweep zero-drift. Let me verify the AGENTS/PAD row updates took effect:
The 4 failures are corpus-pin rows measured mid-edit. Verify them in isolation now:
Real pin-shape mismatches from my edits. Let me read each assertion:
The p178 regex requires the exact shape — my "(holds at P328)" parenthetical broke it. Fixing:
p178 green. Now p233 g6:
The CHANGELOG claim outran the file cell (2.213.0 vs 2.212.0). Fixing the CHANGELOG:
The P320 grammar lesson bites — my "holds the target at" is not an accepted form. Fixing to "the target HOLDS at":
The regex non-greedy match is hitting an earlier historical sentence. Let me inspect the §0.1 target-sentence ladder:
The regex needs `at \*\*` on one line — my line break broke it. Fixing the sentence shape:
p234 green. Now the p225 README frontend row:
All 4 pins fixed. Re-run the corpus pin families in one sweep:
74/74 corpus pins green. Launch the definitive pytest re-run:
While the definitive run executes, write the worklog and session log:
**Definitive pytest: 5386/0/0.** Now the definitive vitest (web server stopped per the OOM discipline):
**Definitive vitest: 1467/1467 (179 files).** Now restart the web server and run the e2e full suite:
While e2e runs, execute the populated-upgrade drill:
Drill PARITY. Monitor the e2e:
**e2e 86/86 (5.9m)** — the 94th consecutive mobile-nav proof. Now the screenshots:
Now the mobile-nav with the live DOM verification:
The v4-safe shape verified at both states. PIL-verify with MD5 uniqueness (the P327 lesson):
All 4 screenshots unique. Now the rls_smoke gate:
All gates green. Final review and commit:
The diffs are surgical. Stage and commit:
Now the SSH-wrapper push (dry-run first, then the real push):
Final verification of the delivered commit:
The P328 wave is fully delivered — local HEAD == remote `main` at `3ab80448`.

---

# P328 complete — remediation wave executed, committed, and pushed

## What I did

**1. Context refresh + environment.** Pulled the owner's follow-up (`c1351641` — carries only `docs/session_660.md`, their record of the P327 completion; no new audit reports, no code changes). The sandbox arrived in the **full-survival shape** — PG + both databases (rung v1.2.106, census 48/158), Redis, the venv, node_modules, both dev servers, and the demo substrate all alive. `git pull` + readiness probes sufficed; no setup leg re-ran.

**2. Audit-report validation.** The prior eight reports' register re-validated against the P327 tree, with the M-3 (org PATCH unknown-field gate) and M-4 (monthrange fixtures) closures spot-verified at source. Standing rows unchanged per the scope doctrine (dev/demo mirror posture ignored by design, z-mirror owner-side, Django 6.1 skip, H-02/H-03 tax-advice-dependent, pillow watch — PyPI still 13.0.0).

**3. Mobile nav + Tailwind v4 — verified working.** The live probe passed **17/17**, plus DOM verification at both states (compiled `transitionProperty: "transform, translate, visibility"`, `translate: -100%` closed / identity + visible open) — no Tailwind v4 bug, the 94th consecutive proof riding inside the e2e run.

**4. Baseline then fresh-eyes audit → two new finds → P328 wave (TDD, RED-first):**
- **A — the settlement link lane's duplicate feedback**: `useLinkCashEvidence` toasted "Link refused" for every ApiError while the SettlementDialog renders the same typed refusals in-dialog (5 mapped codes + fallback). Closed with the non-null-code skip; code-less ApiErrors and transport faults keep their toasts (the P176 blast-radius boundary honored). RED 2 rows → GREEN + 2 controls.
- **B — the P327 skip's own blast radius (my live catch)**: the backend's step-up gate runs *before* the segregation gate, so on MFA-enabled filers `reviewer_filer_same` surfaces first at the **verified retry** — where the dialog is closed and the P327 skip had silenced the only remaining feedback: the filer verified their MFA code and nothing happened. Closed with the explicit callsite branch, RED 2 rows (StepUpPrompt mock-capture driving the full cycle) → GREEN.

**5. All gates green (executed live):** pytest **5386/0/0** · vitest **1467/1467 (179 files)** · tsc/eslint/ruff ×3 0 · mypy 0/0 + 3428/3428 · e2e **86/86** (5.9m) · drill **PARITY** · rls_smoke **17/17** as `ledgersg_app` · `.env.example` zero-drift (47⊆48, 1⊆2) · npm audit 0 · pip-audit clean. The attempt-measures were honestly recorded: the untouched-tree baseline read 5383+3 (the poster's plan-link pins detecting the new plan file — the machinery working) and the first post-change run read 5382+4 (four re-pin-shape misses on my first pass — the p178 totals-row parenthetical, the p233 CHANGELOG claim, the p234 HOLDS-grammar verb form, the p225 README row — each fixed in-step).

**6. Corpus re-pin + deliverables:** manifest P328/session_661 (backend **holds** 5386 — web-tier-only wave, the P303 grammar honored; vitest 1467; badge 6,939), CHANGELOG 3.149.0, all version/count cells (AGENTS/PAD 3.149.0, SKILL 2.102.0, CLAUDE 2.212.0, API guide 3.115.0 with the p207 window widened to 90000), poster, README, DEPLOYMENT, TESTING, hostinger + docker families (the z-sandbox target sentence now on the exact "the target HOLDS at" grammar), dev-sandbox skill lessons, 4 MD5-distinct PIL-verified screenshots, the plan, session_661 log, and worklog — committed with attribution and **pushed to `git@github.com:nordeim/ledgersg.git` main via the SSH wrapper** (dry-run → push → remote-ref verified → key shredded), commit `3ab80448`.

The vitest/playwright configs, `.env.example`, DEPLOYMENT.md fresh-host guide, backend-Docker family, and the z-sandbox mirror configs were all re-verified current at source — no changes needed beyond the wave's own count cells.

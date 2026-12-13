This is the standing continuation chain — Session 408/P202. The new inputs vs. last session are `docs/session_408.md` and `docs/z-dev-sandbox_containers_start_log_4.md` (the independent mirror-environment verification log). Let me start by refreshing the workspace.
The owner logged my previous verification pass as `docs/session_408.md`. Let me read it and the start_log_4 file.
Session 408 was the verification pass — no new code input. The real P202 input is the forward register + `start_log_4.md` (the independent mirror log). Let me read it fully.
start_log_4 is the informational mirror-refresh log (P200-era) — no new residuals; the mirror is now 2 waves behind (its P201 refresh is owner-side, my job is the docker/ family currency). The real P202 input is the standing forward register. Let me read the P201 plan's forward register and validate the open items against the tree.
The P201 plan's forward register (§2) is P202's input — the "standing-register wave". The actionable rows: the scope-stamped step-up windows (R5-I2), the real DEVICE_LOCK_CAP enforcement + the `_record_wrong_code` race residue (R4/I), the health-token rotation runbook, the hint-cookie domain knob, the mypy tests TAIL, and the RC/OVR ADR. Let me first validate these rows against the tree — starting with the exact audit-report text and the current code state.
R5-I2 in report 5 is the mirror cross-talk, not the step-up scope row. Let me search all five reports for the actual scope-stamped/step-up-window and `_record_wrong_code` findings.
Found the two key findings. Now let me validate them against the current code — the step-up window implementation and `_record_wrong_code`.
The step-up window is confirmed user+session-level (L940-953) — R5-I2 validated. Now the lock ladder and `_record_wrong_code` race.
All three register rows validated at source. Now the confirm seam (where the window is written) and how tests/clients prime it — this defines Leg A's blast radius.
The full step-up topology is mapped. Now let me check how P146 tested the concurrent-increment class (the pattern for the race-row test), the conftest step-up helper (Leg A's re-aim surface), and the hint-cookie knob row.
The P146 house pattern for race pins is confirmed (static source gate + serial functional rows, never flaky threads). Now the remaining register rows — the hint-cookie knob, ADR conventions, and the mypy tail measurement.
The knob design is clear (default stays host-only — dev posture untouched). Now the web client's step-up ceremony call sites — Leg A's largest re-aim surface.
The `-r` flag mangled the display (rg replace-in-output only — files untouched). Retrying correctly.
The client seam is clean — `StepUpPrompt` already holds `scope`; both POSTs just need it threaded. Let me check the e2e helper.
The blast radius is fully mapped. Now let me scope the remaining legs: the mypy tail measurement, the ADR format reference, and the environment status.
The tail is measured (2702 no-untyped-def + 1154 cascade no-untyped-call dominate; the slice will be scoped at execution). Now the remaining references: the ADR format, the health-token knob, the app_user schema block, and the ACRA UEN condition.
The UEN condition re-verified (ACRA still publishes format only — the row stays conditional). For the RC/OVR ADR's statutory basis, let me fetch the IRAS source directly.
The statutory anchors are verified for the ADR. Now let me confirm the environment is still live, then write the P202 plan.
All services live. One more design check for Leg B — how the webauthn twin arm consumes the ladder constants.
The webauthn arm carries the same race shape (L244-264) — Leg B mirrors the CASE fix in both arms, with the cap-window asymmetry by design. Let me map the last re-aim surface: which corpus tests prime the step-up window for filing/role_grants.
The re-aim surface is bounded (~8 modules). Now let me check the schema rung precedent for the app_user column additions.
All design inputs are gathered. Writing the P202 remediation plan now.
Plan saved. Leg A RED first — let me study the p149 module's conventions (the closest priming pattern).
The service-level convention is clear. For the webauthn-finish row, let me check how the p178 module drives the ceremony.
The full pattern is acquired. Writing the Leg A RED module now.
RED measured exactly: 14 failed (the new contract), 1 passed (the ordinary-scope pin). Now GREEN. First the model's step-up columns and the serializer.
Now I'll implement the GREEN: the model column, the schema rung, the service seams, the serializers, and the web client threading.
Now the schema rung. Let me find the v1.2.58 rung tail and the changelog block to append v1.2.59.
Now the header version bump (the version-family gates pin header==changelog-latest). Let me find the header.
Now apply the rung to both live DBs (rung-only, idempotent).
Rung applied. Now the service seams — the `STEP_UP_STAMPED_SCOPES` registry, the `step_up` scope param, and the `require_step_up` coverage rule.
Now the `require_step_up` gate — the coverage rule.
Now the `step_up` confirm — the scope param, validation, and the stamp write.
Now the serializers and views. Let me find `MFAStepUpSerializer` and the webauthn finish serializer.
The test expects the house error envelope. Let me check how serializer-level validation errors render.
The serializer must raise the house `ValidationError` (not DRF's) to get the envelope. Let me verify the house pattern in an existing serializer.
The peppol precedent confirms the pattern. Fixing my serializer to raise the house typed error.
Now the view — thread the scope into the service call.
Now the webauthn finish arm — the serializer and the service function signature.
The payload serializer passes through verbatim — the view pops + validates the scope, the service gains the param. Let me read `finish_assertion`'s head and the stamp block.
I referenced a helper that doesn't exist yet. Let me check the import block and fix it.
Now the assertion-finish view — pop + validate the scope, pass it through.
Now run the Leg A module to measure GREEN progress.
14/15 green. The remaining row fails because `force_authenticate` doesn't mint a sid-carrying token. Let me check how the p137 module drives the view.
The fix — replace `force_authenticate` with the house `_sid_client` pattern.
Leg A GREEN 15/15. Now the re-aim surface — run all the step-up families to find the rows the new contract breaks.
6 re-aim rows — let me examine each precisely.
The two version-gate rows are the expected mid-wave state (the sweep script bumps them in Leg G). The 4 genuine re-aims: step_up→filing rows. Let me re-aim each.
The 4 re-aims are in. Now the web client — thread the scope into both ceremony POSTs.
Now find any other web call sites of the step-up POST and the existing vitest pins.
The vitest module pins the old POST body — re-aim in step (the rows get stronger: they now pin the scope threading).
Now run the prompt vitest module + tsc to verify the client half.
Leg A is fully green. Now let me run the whole security family (needed for Leg B too) plus the gst filing gates to catch any remaining re-aim rows.
That's the version-gate family (swept in Leg G). Re-running without `-x` to see the full picture.
All visible failures are version-family gates. Let me confirm the full 21 are all sweep rows.
All 21 are the sweep family — zero behavioral re-aims missed. Leg A complete. Now Leg B: first check the P146 module's existing static gate on `_record_wrong_code` (it may pin the old shape).
P146's gate pins only the preserved shapes — safe. Writing the Leg B RED module.
Let me clean two sloppy rows in the module before measuring RED.
6 RED rows measured. The recovery-exit row failing needs a look — let me run it verbosely.
The recovery-code row needs its device FK. Fixing the fixture.
The normalization strips dashes — the fixture code must match. Fixing.
The RED shape is exact. Now the GREEN — the constant, the shared CASE builder, and both arms' UPDATEs.
`timedelta` isn't imported at module level — adding it.
Good — already imported. Now the `_record_wrong_code` UPDATE rewrite and the cap copy.
Now the webauthn twin's per-row CASE — the passkey arm keeps rung-3 at its cap.
Two fixes: the lazy `mfa_service` import (circular-free convention) and the static pin precision.
Leg B GREEN + families green. Let me check for any module pinning the old cap copy text.
Leg B complete. Now Leg C — the hint-cookie Domain knob. RED first.
RED measured: 5 failed, 1 pin. GREEN — the knob and the threading.
Now the settings knob in base.py.
Type strictness in my assertions — fixing both rows.
Leg C GREEN 6/6. Now the `.env.example` rows for the knob.
Now run the env zero-drift gate to see what else the knob must reach.
All env-truth gates green. Now Leg D — the mypy third slice. Let me check the annotator's skip conditions for the remaining class.
The annotator's remaining skips need real inference. Let me sample the actual tail rows to find an honest mechanical class.
The P199/P200 classes are exhausted (0 candidates). The third slice needs a new class — let me measure the literal-default-param extension before committing.
1020 "pure-none" defs the tool refuses but my probe accepts — a condition mismatch. Let me diff the tool's probe.
Root cause found: the tool only owns multi-line signatures — 1020 single-line-signature defs (`def test_x():`) were never in scope. That's the honest third slice. Writing the P202 annotator.
1449 annotations across 232 files. Cleaning the needless deepcopy first, then applying.
Two ruff findings in my own new modules — fixing.
Now measure the mypy pin shrink and verify the touched families still pass.
−861 rows. Re-pinning the baseline (the shrink commit).
Pin re-pinned 4314 → 3451. Spot-proving the touched families.
All 4 are sweep rows — Leg D behaviorally green. Now Leg E — the RC/OVR ADR. Let me see the P182 ADR's full section format first.
Now Leg F — the health-token rotation runbook. Let me find the DEPLOYMENT section structure.
Adding the health-token bullet + rotation runbook to §12.
Legs E + F done. Now the version-pin sweep script. Let me read the P201 template.
Writing the P202 sweep script (the P201 convention, v1.2.58 → v1.2.59).
Sweep applied. Now re-run the previously failing version gates.
One p110 row left — let me diagnose it.
The fresh-boot load dies somewhere — let me reproduce manually to find the real error.
My rung's `COMMENT ON COLUMN` used an invalid parenthesized form. Let me check the house style.
Re-verify the fresh-boot load and fix the live-DB comments.
Fresh-boot clean, census 141 holds, docker family 50/50. Full security + core families re-run.
Two expected rows: DEPLOYMENT §13's ladder row (docs) and the scripts-tree lint (my new scripts). First §13.
Now the scripts-tree lint findings on my new scripts.
The import is already at the top — re-lint.
Both gates green. Now launch the full pytest matrix in the background while I do the docs batch.
The CHANGELOG/§16/corpus wait for the matrix numbers. Meanwhile — the API guide. Let me find the step-up section.
Now the guide's version head 3.99.9.
Guide 3.99.9 done. Checking the matrix progress, then the docker family.
While pytest runs (48%) — the docker family. First check what the gates pin on the z-sandbox compose.
No gates pin the z-sandbox compose — adding the knob passthrough.
Now the docker README row 20 + the known-limitation paragraph + env_settings_explained.
Docker family done. Checking pytest, then the head bumps.
Now the AGENTS/CLAUDE head bumps.
The corpus bump script handles those surfaces. Checking pytest.
While it runs — the corpus bump script. Reading the P201 template's structure.
**Full backend matrix: 3537/3537** — exactly the predicted arithmetic (+33). Now the web matrix.
The vitest process died without a summary. Re-running in the foreground.
vitest 1287/1287. Now tsc/eslint re-verify, then launch e2e in the background.
tsc 0, eslint 0. While e2e runs — the corpus bump script with the measured numbers.
All ten surfaces bumped (badge 4877 → 4910). Verify the corpus gates + check e2e.
Corpus gates 10/10. Checking e2e.
The e2e launch got killed with the shell. Relaunching properly.
e2e running. Meanwhile — rls_smoke + static gates re-verify.
Now the CHANGELOG 3.99.35 entry — let me see the P201 entry's full structure to mirror.
The house format is clear. Let me check e2e progress, then write the CHANGELOG entry.
My edit orphaned the P201 entry's header — restoring it.
CHANGELOG restored. Now §16's P202 row in DEPLOYMENT.md.
§16 row landed. Checking e2e progress.
**e2e:full 86/86** — mobile-nav green inside. Let me confirm the 17/17 and run the doc-truth gates.
**Mobile-nav 17/17 — the standing TailwindCSS v4 verdict re-proven.** Full matrix green. Now restart the backend servers with the remediated code, then screenshots.
Both servers serve the P202 code, rls_smoke 17/17. Now the screenshots — let me find the session-407 capture script.
Writing the P202 capture script (session409).
All 7 screenshots captured — distinct sizes = distinct real pages. Now the worklog entry.
Worklog landed. Final pre-commit verification — the full change set + last gate pass.
295 files staged — all intentional. Let me verify the `check_docker_health.py` diff is the legitimate version echo re-aim.
The diff is the annotator's mechanical `-> None` slice. Final gate battery, then commit.
71/71. Now the commit + push. First re-read the SSH wrapper procedure.
The shim survived at `/home/z/my-project/bin/ssh`. Now the commit.
Commit `30417ff6` on main, tree clean. Now the SSH-wrapper push sequence.
Key verified. Now the shim check + dry-run.
Dry-run clean (`b60430b3..30417ff6 HEAD -> main`). The real push.
Push verified. Shredding the operator key per the runbook.
The P202 standing-register wave is complete and pushed. Commit **`30417ff6`** on main, remote-verified (`refs/heads/main @ 30417ff == local HEAD`), 295 files, operator key shredded per the runbook.

## What was delivered (Session 409 / P202)

The input was the P201 forward register (session 408 confirmed the tree clean; start_log_4 was informational). Every row was re-validated at source before any code moved — the plan: [REMEDIATION_PLAN_2026-12-13_P202.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-13_P202.md).

**Legs A–D (TDD, each RED-first):**
- **A — Scope-stamped step-up windows** (report 7's R5-I2): schema rung **v1.2.59 ADD COLUMN ONLY** (`mfa_step_up_scope`, census holds 42/141); `filing`/`role_grants` now demand a window stamped for their own scope — one fresh code no longer opens every gated seam; both factor arms + the web prompt thread the validated scope; fail-closed, additive. RED 14F/1P → GREEN 15/15
- **B — Atomic ladder rung + REAL TOTP cap** (the race residue + N-4): the rung pick moved into the conditional UPDATE (shared `Case()`) in both arms; the 10th lock never self-clears — the recovery-code promise since P194 is now true; the passkey arm keeps the 24h wait (no recovery codes — the asymmetry is the design). RED 6F → GREEN 12/12
- **C — Hint-cookie Domain knob**: `SESSION_HINT_COOKIE_DOMAIN` (default host-only — the dev/mirror posture untouched); the split-host reload-bounce's registered fix. RED 5F → GREEN 6/6
- **D — mypy tests third slice**: the single-line-signature class (1,449 annotations across 232 files), pin **4314 → 3451**

**Legs E–G:** the [RC/OVR regime ADR](/home/z/my-project/ledgersg/docs/ADR-P202-RC-OVR-regime.md) (P203's contract — the box mapping cited-then-coded, never invented) · the health-token rotation runbook (DEPLOYMENT §12) · the P16 UEN condition re-verified (ACRA: format only) · the full docs batch (CHANGELOG 3.99.35, API guide 3.99.9, DEPLOYMENT §7/§12/§13/§16, heads, poster, docker/ family, `.env.example` zero-drift) · the corpus badge 4877 → **4910** · screenshots 998–1005.

**The matrix (all by execution):** pytest **3537/3537** (+33 exactly) · vitest **1287/1287** · e2e:full **86/86** with mobile-nav **17/17** — **no TailwindCSS v4 bug** (the standing verdict re-proven) · rls_smoke **17/17** on the restarted app-role server · tsc/eslint/ruff/mypy all 0.

**Forward register (P203):** the RC/OVR implementation against the ADR · the mypy tail · the mirror's live refresh (v1.2.59 rung + image rebuild — the docker/ SKILL carries the procedure).

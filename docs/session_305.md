I'll continue from where we left off. Let me first check the current state of the workspace and the repo.
The remote has 1 new commit again (the user's pattern). Pulling and inspecting:
`session_303.md` is the user's record of my session-302 work — no new directive, so this session (**304 / P147**) follows the standing cycle with one **new instruction: consolidating the setup-script pairs**. Let me verify the uploaded doctrine, survey the script pairs, and start the baselines:
The uploaded file is the same 722-line doctrine (no new task tail) — so this session (**304 / P147**) is the standing cycle plus the new script-consolidation instruction. Screenshot math confirms session 304 → canonical 1536-1543 (no collision with my 1528). Starting the baselines in the background while I read the script pairs:
The pattern is clear — each pair is the same leg in two generations (the `env-leg-*` wrapper vs the improved idempotent `setup_leg_*`). Checking the other pairs and the doc references:
The consolidation picture is clear (the `env-leg-*` are the older non-idempotent generation; only historical docs reference them). Now reading the F-02 re-auth seams for the P147 plan:
The MFA seams are clear. Now the UI surfaces (the mfa-card + the passkey flow) to size Leg A:
I have the complete picture for all three legs. Writing the P147 plan:
The P147 plan is saved. Checking the baselines + reading the serializer shapes for the RED suite:
pytest baseline exact (2587). Reading the shared verifier's shape for the RED suite:
Writing the Leg A RED suite:
RED shape correct (12 genuine failures + 2 accidental passes that will hold for the right reason after GREEN). Reading the exact service heads for the GREEN anchors:
Checking the deactivate's own missing-password contract (the precedent to match):
The deactivate uses a required-password serializer (the DRF shape for the missing case). Writing the backend GREEN patch:
All baselines exact (2587/1009/17-17/translate). The 5 failures are the missing-password semantics — fixing the tests (blank = missing; the DRF shape on the enroll view):
The 500 = a missing import (MFAEnrollSerializer isn't in the views' import list). Fixing:
Leg A backend GREEN (14/14). Now the churn census — running the full suite to find every old-signature caller:
The expected churn (101 across the helpers). Getting the exact call sites per file:
Most files use `_OLD_PW` ("testpassword123"), the conftest-user files use the literal. Writing an AST-based churn-fix script (reliable for multi-line calls):
30 remain — my p146 files got the fallback password (their constants are named `PW`). Checking the failure distribution:
The remaining churn is the API-driven flows (the helpers POST empty bodies). Finding them:
All remaining failures are API-driven POSTs with old body shapes. Finding every one:
Writing the API-site churn fix:
The remaining 21 decompose into clear classes. Inspecting the key ones:
The register finish 500s — checking the browser-payload serializer's shape:
The view works in the probe — the 500 is in the test's patched helper. Inspecting it:
The helper's finish still has the old shape (my multiline replace missed it). But a missing password should be a typed 400, not a 500 — reproducing the real ceremony to see the true exception:
Found it — `data.pop("password")` without a default raises KeyError when the field is absent. Fixing:
The helper's users lack passwords. Writing the comprehensive fix for all remaining classes:
My semicolon hack broke the nested expression. Repairing properly:
The prelude insertion silently missed (nested mid-line). Fixing all three regions properly with Edit:
**FULL BACKEND GREEN: 2601** (2587 + 14 P147). Now the frontend half — reading the mfa-card's dialog JSX:
I have the full structure. Writing the UI patch (both cards):
The UI landed. Running the web gates to see the pin damage:
The 5 failures are the deliberate re-pins. Reading the mfa-card tests to update:
Full web green (1009/1009, tsc/eslint 0). Now the e2e re-pins — finding the mfa + passkey flows in the specs:
Committing Leg A, then Leg B (the policy rung):
Now Leg B — the policy rung. Reading the four write-policy pairs:
The three version pins + the structural drift gate are clear. Writing the Leg B RED suite (behavioral via the app-role connection):
Fixing the two hazards (uuid4 + the row cleanup to avoid the pollution class):
The app-role connection can't see the test transaction's rows — the class needs `transaction=True`:
Perfect RED (3 fail / 1 keeps passing). Now the GREEN rung — schema edit + both databases + the version pins:
Residue from earlier runs — making the emails run-unique (the standard transactional-test practice):
Leg B GREEN (4/4). Updating the three version pins + running the full suite (the census/drift gates must hold):
18 broke — the rung is blocking something legitimate. Investigating:
The historical rung pins — reading one to understand what they actually assert:
The house convention: each rung's pin gets bumped in-step (the comment chains document the succession). Applying the mechanical bump to all 16:
Two classes left: four `'Version:    1.2.35' in text` pins + my Leg B test's audit-row residue (the trigger fires outside the test transaction). Fixing both:
Backend fully green (2605). Fixing the six line-length errors:
Leg B complete (ruff clean, 93/93, mypy ratchet OK). Now Leg C — the script consolidation:
The living docs are already clean. Adding the consolidation note to the sandbox skill + committing Legs B & C:
All three legs committed. Launching e2e:full in the background + running the remaining web gates:
While e2e runs, the docs batch (backend 2605, badge 3699):
The gate's stale list will tell me exactly what to fix:
Both README and CLAUDE carry the stale rows — global-replacing 2587 → 2605 in both:
Corpus gate 4/4. Now the API guide 3.80.0 + posters (checking e2e progress first):
Now the session record + worklog entry while e2e runs:
E2e at 27/85 clean. While it runs, the Docker gates (the standing verification item):
The Docker cluster's host ports collide with the live dev stack (the P145 session validated it; this session's changes don't touch the Docker surface — the static coherence pins passed in the 2605). Running rls_smoke + checking e2e:
rls_smoke 13/13. Preparing the deploy key + polling e2e:
**E2E:FULL 85/85.** Capturing the session-304 screenshots:
The canonical 8 verified. Now the sprint's surface — 1544 (the re-auth dialog):
1544 captured with the guard verified live (disabled → enabled). Final commit + push:
The session is complete — all commits pushed to `main` and the remote verified. Here is the final report.

## What this session (304 / P147) did

Your `4a1d5106` commit carried `docs/session_303.md` (the record of my P146 work — no new directive), and your message added one **new instruction: consolidating the setup-script pairs**. The baselines reproduced exactly (pytest 2587, vitest 1009, mobile-nav 17/17 — verdict #109: still no TailwindCSS v4 bug), then the P146 forward register's top items executed as three TDD legs.

**1. Leg A — the enrollment/passkey re-auth quartet (F-02, the sharpest open MFA finding):** all four MFA *arming* seams (TOTP enroll + confirm, WebAuthn register begin + finish) now require the caller's password through the shared lockout-aware verifier (the deactivate mirror). A stolen access token can no longer read the raw TOTP secret, arm a factor, or **plant a permanent passkey that survives a password rotation**. The API contract (the enroll's new serializer, the confirm's password field, the webauthn pair's body password), the UI (the mfa-card + passkey-card re-auth dialogs, one collection per flow), and the full churn census (64 AST-updated service calls across 12 files + the API-body re-pins + the vitest/e2e re-pins).

**2. Leg B — the MFA write-policy rung v1.2.36 (F-07, the P146-registered rung):** the four MFA-table write-policy pairs gain the user-id conjunct (applied to the schema file + both databases; census unchanged at 39/129/34; the DEPLOYMENT §13 ladder row; 18 in-step version-pin bumps). The behavioral proof: an app-role connection with no tenant context is refused at the RLS layer; the user-scoped service writes are untouched.

**3. Leg C — the script consolidation (your new instruction):** the older `docs/env-leg-{redis,venv,web}.sh` wrappers and the other-home `docs/setup_pg.sh` variant removed after confirming applicability (the workspace was built via the idempotent `setup_leg_*` generation; only immutable session records name the removed set); the sandbox skill documents the surviving set.

**Live finds worth knowing:** the register-finish `pop` without a default turned the missing-password case into a 500 (fixed — the typed-refusal path must never 500); the RLS behavioral tests required `django_db(transaction=True)` + run-unique emails + an audit-row residue sweep; the corpus surfaces carry the counts in more places than the badge (the gate's stale list named the exact rows).

**Verification (all executed):** pytest **2605** · vitest **1009/1009** · tsc/eslint/ruff 0 · mypy ratchet OK · e2e:full **85/85** (the three re-pinned re-auth flows) · rls_smoke **13/13** · translate PASS · the corpus gate 4/4 (manifest 2605/1009/85, badge 3699). The Docker *static* coherence pins passed in the full suite; the live container cluster was not re-run this session (its host ports collide with the running dev stack, and this sprint's changes don't touch the Docker surface — the P145 session validated it).

**Deliverables:** [P147 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P147.md), [session_304.md](/home/z/my-project/ledgersg/docs/session_304.md), the [worklog](/home/z/my-project/ledgersg/worklog.md) entry, the API guide 3.80.0 + the P147 addendum, both posters, CHANGELOG 3.80.0, all corpus surfaces, and the screenshots **1536-1543** (pixel-verified) + **1544** (the re-auth dialog — the button guard verified disabled-before/enabled-after in the live UI). `.env.example` unchanged and verified (no new config()-read knobs this sprint).

**Forward register (P148):** F-06 (the SQL twin alignment rung), F-12 (jti-bound step-up), F-13 (the pay stub), and audit 2's schema-carrying rows.

**Push:** via the SSH wrapper — `remote verified: refs/heads/main @ c84301a3 == local HEAD`; the key material shredded in both copies.

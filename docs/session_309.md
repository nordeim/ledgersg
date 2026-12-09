The remote has 1 new commit (the user's record pattern). Pulling + reading it:
`session_307.md` is the user's record of my P148 work — no new directive. This is **session 308 / P149**. Starting the baselines + reading the forward register's top designs:
The F-12 design + a new F-14 rider (the 4dp leak) are registered. Checking F-14's current state + reading the step-up seams:
F-14 already landed (P146). Reading the step-up implementation for the F-12 design:
The gate reads whichever stamp is fresher — the device-row stamp is a cross-session vector too. Checking the token minting for the jti design (the refresh-rotation interplay):
The rotation already preserves custom claims — the sid design is cheap here. Verifying the access-token claim inheritance:
Confirmed — the access token inherits custom claims, so the sid design works. Now the payment rung's shape (Leg A). Reading the return model + status vocabulary:
Reading the `file_return` service as the template (the audit pattern + conditional write):
The audit writes are DB-trigger-based (the payment row's audit comes free). Now the final design piece — the mint sites for the sid:
The design is settled. Writing the P149 plan:
The P149 plan is saved. Now Leg A RED — checking the filing tests' fixture pattern for a FILED return:
Writing the Leg A arrival suite (replacing the P148 removal pin):
RED proof: 7/7 fail against the missing rung, baselines exact. Writing the Leg A GREEN patch:
The append point is clear. Writing the Leg A GREEN patch (schema + model + service + route family):
The schema landed on both DBs. Now the code half (model + serializer + service + view + URL):
A live find: the FILED-immutability trigger blocks the payment stamps. Reading the trigger's exemption list:
The trigger must learn the payment exception — the second sanctioned post-filing write. Patching:
The schema text landed but the DB apply used the system python (no psycopg). Applying with the venv:
**Leg A GREEN (7/7).** Now Leg B — reading the step_up writers for the RED suite:
Writing the Leg B RED suite:
RED proof: 12/12 fail. Now the GREEN patch — reading the four seams' caller chains:
All call sites mapped. Writing the Leg B GREEN patch:
The core landed. Now threading the four seams:
The views need the mfa_service import (the grep found none). Adding:
A test bug — parsing the access token as a RefreshToken. Fixing:
**Leg B GREEN (12/12).** Now the churn census — the full suite (the P137 step-up tests may pin the old semantics):
719 failures — something systemic. Checking the shape:
The URL references the view but the class isn't module-level. Checking what happened to the insertion:
The class exists at module level — an earlier import must die. Checking directly:
The urls.py import line — the P148 drop removed it too. Checking:
The missing import broke the whole urlconf (719 failures). Fixing:
The finish view references mfa_service without its import (the 500). Fixing:
The 500s fixed. Reading the p139 step-up-factor tests for the honest re-pin:
The fixture mints the token directly (no sid). The honest fix: mint via `generate_tokens` (the real login path). Checking the p137 tests' clients too:
The re-pin plan is clear. Writing the churn patch (the fixture + the p137/p139 re-pins + the version bumps):
Writing the comprehensive churn patch:
Steps 1-2 landed; the fresh test's email differs. Finishing the patch manually:
The login returns mfa_required for the MFA user — the tests need a sid-carrying client that mints directly. Writing the final fix:
The crash lost the in-memory edits. Re-applying with verified anchors:
The multi-step scripts kept dying mid-way. Doing it with precise Edits now:
The apply loop used count=1 — only the first site swapped. Fixing all:
p137 fully green. The DEPLOYMENT ladder row + the full suite:
One failure left — the ladder row's actual format differs. Reading it:
FULL BACKEND GREEN: **2632**. Fixing the 6 ruff findings:
The mypy count grew 681→688 (though the ratchet still passes). Checking the new errors:
My new code carries the 7-error growth. Fixing the cheap ones honestly:
The ceiling is 823 — 688 has headroom, but fixing the 3 production-file errors anyway:
All green. Committing the P149 execution:
The P149 legs are committed. Launching the e2e round + restarting the 8001 smoke server (the code changed):
Restarting the 8001 server (the documented lifecycle) + the smoke:
rls_smoke 13/13 on the restarted server. The docs batch while e2e runs:
Corpus gate 4/4. Writing the session record + worklog while e2e finishes:
E2e:full finished clean (exit 0), but vitest shows 1 failure. Investigating:
1009/1009 clean (the first run's single failure was a timing flake). Capturing the session-308 screenshots:
The canonical 8 verified + e2e 85/85 confirmed. Capturing 1576 (the sprint surface):
1576 captured. Final commit + push:
The session is complete — all commits pushed to `main` and the remote verified at `3495c2aa`. Here is the final report.

## What this session (308 / P149) did

Your `77adac29` commit carried `docs/session_307.md` (the record of my P148 work — no new directive), so this session followed the standing cycle. The baselines reproduced exactly (pytest 2615, vitest 1009, mobile-nav 17/17 — verdict #109: no TailwindCSS v4 bug, translate PASS), then the forward register's top two items ran as P149 — both backend legs sharing one schema rung **v1.2.38** (COLUMN-ONLY: the census unchanged at 39/129/34).

**1. Leg A — the payment rung (audit 1's M-10, the P148 product call's registered completion):** `gst.return` gains the settlement columns (`paid_at`/`payment_amount`/`payment_reference`); the `pay_return` service restores at the P148-dropped path under the `file_return` template (the row lock, the FILED/AMENDED gate, the one-shot gate, the positive-amount gate, the step-up seam scope `gst_payment`, and the lost-update-safe conditional `UPDATE ... WHERE paid_at IS NULL`); the route family returns. **The live find:** the FILED-immutability trigger blocked the payment stamps on the statutory row — it learned the payment arm (the second sanctioned post-filing mutation, one-shot at the DB level). The 7-test arrival suite replaces the fulfilled P148 removal pin.

**2. Leg B — the sid-bound step-up window (audit 1's M-06b, twice forward-registered):** the window is now session-lineage-bound — a `sid` claim minted once per login, preserved by the refresh rotation, inherited by every access token. `core.app_user` gains `mfa_step_up_sid`; the gate matches the stamp AND the sid; the P137 device-row stamp retired from the gate (it cannot be token-bound); a sid-less token fails closed; the four seams (filing, banking payments, the audit export, role grants) thread the sid. The 12-test suite pins the cross-session isolation, the rotation survival, the device retirement, and the fail-closed posture.

**The churn + live finds worth knowing:** three import-class bugs from the restoration (the urlconf import — 719 failures from one missing name; the finish view's `mfa_service` import — the 500 class; the serializer import — caught by ruff, not the suite), and the MFA-user login paradox in tests (an MFA-enabled user's plain login demands the totp — the honest test shape mints through the real token seam, which the conftest `auth_client` fixture now does for everyone).

**Verification (all executed):** pytest **2632** · vitest **1009/1009** · tsc/eslint/ruff 0 · mypy ratchet OK (684/823) · e2e:full **85/85** · rls_smoke **13/13** (against the restarted 8001 running the P149 code) · the corpus gate 4/4 (manifest 2632/1009/85, badge **3726**) · the mobile-nav/translate probes PASS. `.env.example` unchanged (no new config knobs).

**Deliverables:** the [P149 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P149.md), [session_308.md](/home/z/my-project/ledgersg/docs/session_308.md), the [worklog](/home/z/my-project/ledgersg/worklog.md) entry, the API guide 3.82.0 + the P149 addendum (the pay route restored with the real contract + the sid-binding's consumer-visible consequences), CHANGELOG 3.82.0, both posters, the DEPLOYMENT §13 v1.2.38 ladder row, and the screenshots **1568-1575** (pixel-verified) + **1576** (the reports surface).

**Forward register (P150):** audit 2's schema-carrying rows — H-01 (role-scoped MFA enforcement, now cleaner with the sid plumbing landed), H-02/M-02, H-03, M-04/M-05/M-06 — plus the payment UX if the product wants the web surface.

**Push:** via the SSH wrapper — `remote verified: refs/heads/main @ 3495c2aa == local HEAD`; the key material shredded in both copies.

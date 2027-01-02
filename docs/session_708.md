`docs/session_706.md` is the owner's verbatim capture of my P350 completion — no new code, no rulings, no reports. This is wave **P351 / session 707**. First, verify the environment survived:
Environment fully alive (PG census 50, Redis PONG, venv + node_modules present). Run the standing loop on the mirror:
The standing loop is fully green (20/20, 46/1/47, 8/8, 12/12 — no Tailwind v4 bug, the fourteenth consecutive sprint). Launch the web gates in the background while I do the fresh audit:
Now the fresh audit scope — what the last two waves changed, and the register's remaining rows:
The register's remaining MFA rows: MFAA-08 (source-regex gates — by design, the deterministic-repro doctrine), MFAA-09 (a docstring inaccuracy — fact-resolvable), MFAA-10/11 (by-design informational). Now the fresh audit of the P349/P350 changes. First the key question: does the Docker service stack (the service profile now refusing un-peppered mints) set a pepper?
The compose `backend-env` sets neither `MFA_RECOVERY_PEPPER` nor `MFA_ENCRYPTION_KEY`, yet the service-profile container boots — read the boot gates to understand the allowances, and base.py's key reads:
E098's empty-key + no-rows window is how the contained stack boots clean. But the P350 mint gate now blocks `confirm_enrollment` in that stack (service profile, no pepper). Check `seal()`'s empty-key behavior and the orchestrator:
`seal()` fails closed on a missing key — so the contained backend stack has never been able to enroll TOTP (no `MFA_ENCRYPTION_KEY` in backend-env), and since P350 the confirm would also refuse (no pepper). Check whether the z-sandbox family's env carries them:
The z-sandbox family carries no MFA keys either — that's the owner's mirror-side registered family (F-06 env omissions; noted for their rebuild, not touched per the standing exclusion). But the **backend Docker family is my own P336/D4 deliverable, and its MFA enrolment is fail-closed by construction** — no envelope key (seal dies) and, since P350, no pepper (the confirm refuses). That's the P351 engineering row. Now the fresh audit of the P349/P350 diffs:
The product diffs read clean. Now MFAA-09 — the inaccurate `deactivate` docstring:
Verify the coexistence claim — can a TOTP-enabled user register a passkey?
MFAA-09 confirmed: `begin_registration` has no anti-coexistence guard — a confirmed-TOTP user can hold a passkey too, so the docstring's justification is factually wrong (the behavior is the stricter posture; only the doc lies). The P351 wave is now scoped:

- **B1–B3**: the contained backend stack's MFA enrolment closure — mint the envelope key + pepper into `.docker.env` (the SECRET_KEY pattern), wire the compose env rows, extend the health check.
- **B4**: the compose-truth gate rows (RED first).
- **B5**: MFAA-09's docstring truth fix + source gate.

Read the orchestrator's mint section:
The wave plan is set. Read the health checker and the compose truth gate to place the new rows:
The enforcement chain composes cleanly: compose `:?` (non-empty) + E098 (valid Fernet at boot) + E100 (pepper strength at boot) — no health-checker change needed. The surgical shape is: orchestrator mint + idempotent append, the two compose rows, the gate, and MFAA-09's docstring. Write the P351 plan:
Now B3 — the RED gate. First check the venv's cryptography and the `_env` helper pattern in the P336 gate:
E100's floor is `len < 32`; E098's format check pins "is not a valid Fernet key". Write the RED gate:
Run the RED gate — expecting failures on exactly the defect rows:
All 8 rows RED as intended. Check the boot-chain row's failure reason (its source pins should pass on the current tree):
Path bug — `parents[3]` lands on `apps`, not `apps/backend`. Fix:
The E098 string is split across source lines. Fix the pin to match the actual text:
The intended RED shape: **7 failed / 1 passed** (the boot-chain row pins the already-existing chain). Now the fixes. B1 — the orchestrator:
B2 — the compose rows. Read the anchor context first:
B4 — the deactivate docstring truth fix:
GREEN run:
Two harness issues: the docstring correction re-quotes the dead claim (re-tripping the pin), and the gate's regexes miss the shell quotes around `echo "VAR=..."`. Fix both:
The script aborted before writing (assertion on my own stale anchor). Read the current text and fix cleanly:
The web gates finished (exit 0) — results to check after this fix. Remove the quoted dead claim from the docstring and fix the gate regexes:
**8/8 GREEN.** Regression sweep — the P336 compose truth gate (my compose edit touches its surface), the MFA families, ruff/mypy:
All clean — ruff 0, mypy 0, ratchet 3425. Read the web gates results:
All web gates green (vitest 195/1565 + coverage ratchet, tsc 0, eslint 0). Launch the full backend suite in the background:
Suite running (~12 min). The corpus re-pin — manifest first (6116 → 6124, badge 7777 → 7785):
Now the surfaces sweep — `grep -E` this time (the P350 lesson):
16 of 17 landed; the build script's anchor mismatched. Read the actual text:
Index regenerated with the P351 provenance. Now the CHANGELOG 3.172.0 head:
The corpus battery must wait for the suite (the outbox-overlap lesson). Meanwhile the docker documentation updates — check what the backend-family docs say about the env rows:
`.env.example` zero-drift confirmed (no diff). Boot the local stack for the screenshots — the P350 demo account should still be in the dev DB:
While the stack boots, write the session log skeleton and the worklog entry:
Screenshots **7/7**. Write `docs/session_707.md` while the suite finishes:
Now the dev-sandbox skill's P351 addendum:
Suite still running. Review the gate file's final state while waiting:
While the suite runs, live-verify the append helper's actual behavior on a scratch file (verify state, not just source pins):
The append behavior verified live: idempotent, 44-char Fernet-accepted key, 64-char pepper, 0600 perms preserved. Clean up and wait for the suite:
**6119/4/1 of 6124** — the count lands exactly (+8). The four = the 3 standing environment rows + 1 audit-index timing artifact (the battery is authoritative). Run it:
**Corpus battery 130/130 GREEN — one pass** (the `grep -E` lesson paid off; P350 needed three). Fill the session log's gates and finalize:
Stop the local servers, then the pre-commit review:
Only prose false-positives. Commit:
Now the push — build the shim and stage the key (from this conversation's message, verbatim):
Clean fast-forward. Push for real:
**Pushed and verified: `refs/heads/main @ 7eb4e72b == local HEAD`.** Post-push secret scan, then the notification:
Email delivered (HTTP 200). Record the wave's durable lesson in memory:
The tree is clean, everything pushed and verified. The wave is complete.

## P351 — complete, committed, and pushed

**Push.** Commit `7eb4e72b` on `main` (35 files, no new branch), pushed through `docs/ssh_git_wrapper_v3.py`: `remote verified: refs/heads/main @ 7eb4e72b == local HEAD` — independently confirmed via `ls-remote`. The deploy key and shim are shredded/removed; the pushed diff carries zero key material (the 7 tree hits are the pre-existing wrapper/skill detection strings, none touched). The completion summary was emailed to your AgentMail inbox (HTTP 200).

**The headline — the fresh audit turned on my own P336/D4 deliverable and found a real one.** The contained backend Docker stack set **neither `MFA_ENCRYPTION_KEY` nor `MFA_RECOVERY_PEPPER`**, so its MFA enrolment was fail-closed by construction: `begin_enrollment` dies at `seal()` on the empty Fernet key, and since P350 the confirm would refuse `mfa_recovery_pepper_required`. The stack that promises agent-interactive MFA could never complete a single enrolment — the E098/E100 boot gates are rows-present windows, and a fresh database holds no rows. Closed test-first (gate `test_mfa_enrolment_truth_p351.py`, 8 rows, RED on exactly the 7 defect rows): the orchestrator now mints both keys into `.docker.env` (the SECRET_KEY pattern) plus the **idempotent append** for pre-P351 files — verified live on a scratch file (idempotent, 44-char Fernet-accepted key, 64-char pepper, 0600 perms); the compose carries both as REQUIRED rows; the boot chain (compose/E098/E100) is pinned with the live Fernet proof.

**MFAA-09 closed** — the `deactivate` docstring's "ONE factor per user" justification was factually wrong (TOTP and a passkey CAN coexist; no anti-coexistence guard exists); corrected comment-only — the P190 step-up behaviour is the stricter posture and never depended on it. **MFAA-08/10/11 dispositioned by design.**

**For your rebuild checklist (registered, not touched per your standing exclusion):** `docker/z-dev-sandbox.env` is missing the same two MFA keys — the mirror currently cannot enroll MFA either; both belong in the F-06 env-omission family.

**Gates.** Backend **6119/4/1 of 6124** — the count lands exactly (+8); the four are the 3 standing environment rows + the audit-index timing artifact. The post-re-pin corpus battery: **130/130 GREEN — the first one-pass battery** (the P350 `grep -E` lesson applied). Vitest 195/1565 with the coverage ratchet green; tsc/eslint 0; mypy 3425/3425; ruff clean. The standing loop on the mirror: zero-filing **20/20**, browser probe **8/8**, live harness **46/1/47** (the one failure the registered F-05 row), mobile nav **12/12** — no Tailwind v4 bug, the fourteenth consecutive sprint. Screenshots **7/7** under `docs/screenshots/*-p351*`. Corpus re-pinned **6124 / 1565 / 96 / 7785**; CHANGELOG 3.172.0; schema v1.2.109 holds.

Key documents: [REMEDIATION_PLAN_2027-01-02_P351.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/REMEDIATION_PLAN_2027-01-02_P351.md) · [session_707.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/docs/session_707.md) · [worklog.md](/home/z/projects/draft-7b5b0199-7e69-40eb-953f-074e9ef0cfd1/ledgersg/worklog.md).

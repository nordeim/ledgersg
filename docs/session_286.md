# Session 286 — P138: the P137 register re-executed — the sprint's completion session (the second sandbox-reset recovery)

The continuation session. The prior context ran out mid-sprint —
mid-screenshot-capture, to be exact: the P138 tree was fully landed in
the working directory (54 modified + 10 new files) but the last in-flight
item (the api.blob() transport carrying the typed error code) had just
been written when the context died. The sandbox recycle killed the
backend/web processes but KEPT the tree, PG 17, and Redis — the recovery
was: restart both dev servers against the standing remediated code,
finish the in-flight item, then the verification matrix + the docs
corpus batch + the commit/push.

The sprint being completed: **P138 — the P137 register re-executed
whole** (`docs/REMEDIATION_PLAN_2026-12-08_P138.md`). The P137 sprint
was planned in session 284 and executed to the e2e round-1 gate, but the
first sandbox reset ate the tree before the commit (only the plan +
session logs were pushed at `d0bd55e1`). This session re-landed and
re-executed the register whole — per-operation MFA step-up + the
breach-corpus screening + the security-alert email + the §P136
app-role grants belt-and-braces — riding schema rung **v1.2.32**
(columns + vocabulary only; the census UNCHANGED at 37/123/32).

The recovery survey: `git status` showed the complete P138 diff — the
backend legs (the mfa_service step_up/require_step_up pair, the typed
MfaStepUpRequired 403, the POST /auth/mfa/step-up/ endpoint, the four
seam gates, the breach_screening_service, the
BreachCorpusPasswordValidator, the beat task), the web half (the
mfaStepUp endpoint + the StepUpPrompt component + the four mounts),
the tests (48 backend + 12 web), the docs corpus, and the rung applied
to both live databases. PG (5432) + Redis (6379) survived the recycle;
the backend (:8000) + web (:3000) were restarted — health 401/200 clean,
the plain demo login answering tokens (the MFA substrate OFF as the
e2e contract requires — the live totp_device from the interrupted
capture run was revoked through the direct DB cleanup, the session-284
restore path).

**The in-flight item completed first — the blob-path error-code
transport.** The capture run's 1345 shot (the step-up prompt rendered
by the REAL typed-403 refusal) had failed because the audit-log
export's `api.blob()` threw an ApiError that carried only the status +
the message — the `error.code` the export button branches on never
rode the blob path. The fix (already written at the context cut):
`api.blob()` now passes the envelope's `error.code` +
`error.details` into the ApiError's fourth/fifth params — the
audit-log-card's `error.code === "mfa_step_up_required"` branch lights
up exactly as the JSON path's does. Verified: tsc 0 · eslint 0 ·
vitest **973/973** (118 files).

**The screenshot round (the 8 surfaces, all pixel-verified
non-blank):** `scripts/capture-screenshots-session286.js` — the script
owns the WHOLE MFA ceremony (the API enrollment + the confirm with
real RFC-6238 arithmetic, the second-factor UI login, the capture, and
the restore-on-every-exit try/finally). 1344 the settings export
affordance · **1345 the step-up prompt rendered by the real typed-403**
(the transport fix's proof) · 1346 invoices · 1347 GST F5 · 1348 trial
balance · 1349 dashboard · 1350 banking · **1351 the mobile nav open**
(the standing TailwindCSS-v4 probe — verdict #99 standing, NO v4 bug).
The restore-login's WARNING (the login raced the anti-replay counter)
was closed by the direct DB cleanup + the plain-login verification —
the substrate OFF, the e2e contract preserved.

**The docs corpus completion:** the README's Frontend Unit Tests row
(the unpinned-but-visible surface — the audit-1 I-01 discipline:
961/117 files → **973/118 files** with the P137/P138 batch note); the
p110 Docker static gate's version pin completed to the P136 convention
(the header assert + the v1.2.32 changelog row assert + the v1.2.31
anchor — the prior context's half-edit had the header but a stale
message and no P137 row); the corpus gate re-verified 4/4 against the
manifest (backend 2398 / web 973 / e2e 81 / badge 3452).

**The final verification matrix (this session's re-runs over the
completed tree):** backend **2398 passed, 0 skipped** (63.05s) · ruff 0
tree-wide · mypy ratchet **683≤823 — ZERO growth** (the ratchet
script run through the backend venv) · vitest **973/973** · tsc 0 ·
eslint 0 · the corpus gate 4/4 · the Docker static gates 14/14 ·
e2e:full ×1 clean (the blob-transport change re-proven) · rls_smoke
13/13 as ledgersg_app · mobile-nav 17/17 (the ONE-HUNDREDTH
consecutive verdict: NO TailwindCSS v4 bug — the standing probe the
user's prompt singled out, closed GREEN with the documented v4 fixes
intact).

The commit: the whole P138 sprint + the docs corpus + the worklog +
this session log — committed to main, then pushed through the SSH
wrapper (`docs/ssh_git_wrapper_v3.py` per
`docs/how-to-git-push-using-ssh-wrapper_SKILL.md`).

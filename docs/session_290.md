# Session 290 Log — the P140 sprint (the MFA posture completion: the MFA e2e journey + the P136 MFA-trio ratelimit retrofit)

> The continuation after the context cut: the P139 sprint (the
> WebAuthn/passkey surface — the audit fix list's closure) was complete,
> committed `340b0d99` and pushed with the session-288/289 logs
> (`012093aa`). This session restored the recycled environment from
> scratch, re-verified the standing gates, and executed the next
> prioritized sprint from the forward register — the P139 plan's §4
> rows 1 + 2 (the MFA posture completion).

The environment (the full-scratch rebuild — the deepest recycle yet):
the repo, the Redis build, the backend venv, and the web node_modules
were ALL gone; only the PG data directory (and its deb cache) survived.
The restore walked the canonical skill: PG through the §9
housekeeping-dir repair — this session's own lesson: the NESTED dirs
(`pg_logical/snapshots`, then `pg_logical/mappings`) each killed the
end-of-recovery checkpoint with `could not open directory` until
recreated; the top-level set alone was NOT enough, and the skill's §9
row already documents the full set (the session's walk confirmed it —
the two-step diagnosis is the shape: WAL recovery completes, THEN the
checkpoint probe dies on the first missing nested dir). Redis rebuilt
from source (7.2.5), the venv reinstalled (the `webauthn==3.0.1` pin
held), the web node_modules + the matching chromium-1208 re-pulled,
the .env files re-derived, both dev servers daemonized. The standing
baselines reproduced EXACTLY before any change: backend **2454** ·
vitest **987/987** · e2e:full **82/82** — the manifest's own numbers.

The sprint: the P139 plan's §4 register rows 1 + 2 — the MFA e2e
journey (the TOTP second-factor walk, the passkey spec's sibling; the
FIRST factor never had one) + the P136 MFA-trio ratelimit retrofit
(the step-up view's own docstring's registered row). The plan
(`docs/REMEDIATION_PLAN_2026-12-09_P140.md`) re-validated at HEAD
`012093aa`: the trio views carry no decorators (grep re-executed);
`mfa_view` is a shared GET+POST view (the decorator must be
method-scoped or the status read rides the enroll budget); and the
REAL finding — `mfa_service.deactivate` calls `authenticate()`
directly, which bypasses the P101 account-lockout gate entirely
(`login_user` alone writes the lockout state): the deactivate surface
was a genuine unlimited password-grinding vector for a stolen access
token. The retrofit is that surface's own gate.

**A — the ratelimit retrofit (+9 backend tests, RED-first).** The
four knobs (`MFA_ENROLL_RATELIMIT_IP`/`_USER` +
`MFA_CONFIRM_RATELIMIT_USER` + `MFA_DEACTIVATE_RATELIMIT_USER`, base
defaults 10/min + 5/min + 10/min + 5/min) + the four dotted-path
callables (the P4 mechanism, each docstring carrying its own WHY) +
the three view decorators — the enroll pair **method-scoped to POST**
(django-ratelimit's own `method` parameter; the status GET stays
unlimited, the P139 webauthn-list GET precedent), the development
profile raising all four for the e2e budget. RED: the 5 wiring pins
failed against the untouched tree (after fixing my own three test bugs:
the knob-name mangling, the `^KNOB=` regex vs the house's
`^KNOB\s*=`, and the decorator-block capture regex) — GREEN after
the knobs/callables/decorators. The doctrine tests pin the WHY: a
wrong-password deactivate through the service seam leaves
`failed_login_attempts` untouched (the bypass), while the login path's
five failures lock the account (the contrast pin).

**B — the recovery-code login enablement (+1 web test, RED-first).**
The planning walk's own find: the login `totp_code` input's
`maxLength=6` + `pattern="[0-9]{6}"` physically blocked the backend's
10-char single-use recovery code — a user who lost the authenticator
could NOT sign in through the web app even though `verify_login_code`
supported the fallback (the recovery path is proven in the P136
backend suite, but the UI could never deliver one). The RED vitest
case (typing a 10-char code into the input, asserting the resubmit
carries it) failed under `maxLength=6`; GREEN: the input now takes
both (`maxLength={10}`, the placeholder "123456 or a recovery code").

**C — the e2e-totp helper (+9 web tests, RED-first).** `e2e/totp.ts`
(bare-named — Playwright never collects it, the creds.ts convention):
the RFC-6238 arithmetic on Node's own `crypto` (base32 decode +
HMAC-SHA1 dynamic truncation — no new dependency). Its vitest suite
(`src/lib/__tests__/e2e-totp-helper.test.ts`, importing across the
e2e/ boundary — the creds.ts precedent) pins the arithmetic against
**pyotp's own ground truth**: the test vectors were computed with the
backend venv's pyotp (the exact library the service verifies with) at
the RFC 6238 appendix-B seed's canonical times — the helper's codes
MUST verify server-side, to the digit, at every counter. RED (the
module didn't exist) → GREEN 9/9 on the first run.

**D — the mfa e2e spec (the 83rd).** The full TOTP journey through
the real UI on the per-run pair: the password login → the settings
Two-factor card → "Enable two-factor" → the secret read from
`#mfa-secret` → `currentCode(secret)` confirms the activation → the
recovery-code reveal (8 codes, the FIRST stashed) → the logout → the
password login answers the typed `mfa_required` (the `#totp_code`
step renders) → **THE RECOVERY-CODE FALLBACK LOGIN** (the stashed
code through the code field — the backend consumes the single-use row;
the P140 enablement is what makes this leg walkable) → the logout →
the `#totp_code` step again → `nextStepCode(secret)` (the
anti-replay-safe NEXT-step counter — the P136 suite's own deterministic
trick, no clock-wait) → the dashboard → the teardown (the
password-re-auth'd disable through the card's own flow; the plain
single-factor login re-verified — the substrate doctrine). Three live
lessons folded in: (1) the contaminated pair — a failed run leaves a
confirmed device on the pair, and a re-run with the same pair hits the
`mfa_required` branch at step 1 (the passkey spec's own class — mint
fresh, run once); (2) the strict-mode double-match — the teardown's
off-state assertion double-matched the off paragraph AND the
disabledMessage (scoped to the unique affordance, "Enable
two-factor"); (3) the pair-env bootstrap — the substrate must
bootstrap UNDER the pair's env (the runner's own shape), or the login
fails with invalid credentials.

**The verification matrix (all green):** backend **2463 ×2** (2454 +
9; round 1 183s, round 2 on the live stack) · vitest **997/997** (987
+ 10) · e2e:full **83/83** (82 + 1, 6.8m round 1; the round-2 re-run
clean) · tsc 0 · eslint 0/0 · ruff 0 tree-wide (the one F401
unused-import in the new test file fixed) · mypy **683 = 683 — ZERO
growth** · the corpus gate (the manifest bumped FIRST: backend 2463 /
web_unit 997 / e2e 83 / badge 3543; the six surfaces + the badge
updated — README, CLAUDE, PAD, DEPLOYMENT, AGENTS) · the doc-truth
gates 9 passed · the env sweep zero drift by construction (the four
knobs are settings literals, not config() reads — nothing to template)
· the mobile-nav probe **17/17 — verdict #102: NO TailwindCSS v4 bug**
· the screenshots **1360-1367, all pixel-verified** (1360 the
Two-factor card in the ENABLED state — the enrollment + confirm walked
through the REAL UI; 1361 the login totp step under the REAL typed
`mfa_required` refusal; the canonical standing set 1362-1366; 1367
the mobile nav) — captured by the session-290 script (the session-288
pattern: the per-run pair, the MFA teardown before the mobile leg).

**The docs batch:** the P140 plan + the worklog entry + this log; the
corpus surfaces (the README badge + the intro + the three suite rows +
the expected-output comment; the CLAUDE head 2.136.0 + the Frontend
row; the PAD Test Coverage row; the DEPLOYMENT preamble + the §7
expected-count; the AGENTS head); the CHANGELOG P140 row; the API
guide **3.73.0** (the version head's P140 note + the trio's ratelimit
contract in the P136 addendum); both posters (the P140 comment row +
the numbers; the stale domain stats truth-fixed: 123 → 129 policies,
36 → 39 domain objects); the sandbox skill §8 numbers + the
full-scratch-rebuild matrix note.

**The forward register (P141 candidates — the plan §4):** the
forced-reset escalation for breach-alert hits (now the register's
head — the P138 screening's escalation half) · the passkey
passwordless login (a product decision away) · the H-01 live half
(the standing no-daemon constraint) · audit 1's F-05 deeper half (the
read-only-transaction doctrine, architectural) · the I-03
cash-discount half (the product decision + the schema rung) · the
long-term register (the live Docker build proof, the IRAS API filing).

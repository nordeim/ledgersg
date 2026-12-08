# Remediation Plan — P140: the MFA posture completion (the MFA e2e journey — the TOTP second-factor walk through the real UI + the P136 MFA-trio ratelimit retrofit — the register's rows 1 and 2)

> **Date:** 2026-12-09 · **Sprint:** P140 · **Session:** 290
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree;
> re-validated finding-by-finding in the P128 plan's §0 ledger and every
> P129–P139 plan since). This sprint executes **the P139 plan's §4
> register rows 1 and 2** — "the MFA e2e journey (the playwright
> second-factor walk for the TOTP path)" and "the P136 MFA-trio
> ratelimit retrofit (status/confirm/deactivate — posture parity)". With
> H-02's three legs landed (P136/P137/P138/P139 — the audit's own fix
> list CLOSED), the register's posture rows are the next prioritized
> work: the e2e coverage for the TOTP login factor (the passkey spec's
> TOTP sibling — P139 landed the passkey journey; the TOTP journey, the
> FIRST factor landed, never got one) and the ratelimit posture parity
> for the trio the step-up view's own docstring carries as a registered
> row.
>
> - **The audit's finding (H-02, High — the context):** "password-only
>   auth with good baseline … No TOTP/WebAuthn/passkey …" — the MFA
>   core is now landed in full (TOTP P136, step-up P137, breach
>   screening P138, passkeys P139). The residual this sprint closes is
>   POSTURE, not features: the trio's throttle parity + the e2e walk.
> - **This session's re-validation at HEAD `012093aa`:** the environment
>   was recycled and rebuilt from scratch (PG data restored through the
>   §1 survey + housekeeping-dir recreation; Redis rebuilt from source;
>   both venv and node_modules reinstalled) and the standing baselines
>   reproduced exactly: backend **2454 ×1** (65.84s) · vitest
>   **987/987** · e2e:full **82/82** (the standing manifest, verified
>   before any change). The trio re-probed in full: the three views
>   (`mfa_view` / `mfa_confirm_view` / `mfa_deactivate_view`) carry NO
>   ratelimit decorators (grep re-executed — the step-up view's own
>   docstring at config/ratelimits.py:127–137 carries the retrofit as a
>   registered row); `mfa_view` is a shared GET+POST view (the status
>   GET rides the same function as the enrollment POST — the decorator
>   must be method-scoped or the read rides the write's budget);
>   `mfa_service.deactivate` calls `authenticate()` directly, which does
>   NOT touch the P101 account-lockout state (`login_user`'s own gate —
>   auth_service.py:97–122) — the deactivate surface is a genuine
>   password-grinding vector a stolen access token can drive unlimited.
>   The e2e surface re-probed: the login page's `mfa_required` branch +
>   the `#totp_code` step (login/page.tsx:29–112, 304–340), the
>   MfaCard's full lifecycle UI ("Enable two-factor" → `#mfa-secret` /
>   `#mfa-code` / "Confirm activation" → the recovery-code reveal →
>   "Disable two-factor" / `#mfa-password` / "Confirm disable"), and the
>   `_matched_counter` ±1-step window (mfa_service.py:96–106 — the
>   P136 test suite's own `_next_step_code` deterministic trick) —
>   confirmed executable exactly as planned.
>
> **The design doctrine:** both legs are POSTURE on the landed P136
> core — no schema change (v1.2.33 holds), no new endpoints, no web
> source change. The ratelimit retrofit follows the house knob pattern
> (settings literals + dotted-path callables + the development raise
> for the e2e budget; the testing profile stays RATELIMIT_ENABLE=False
> — the suite self-limits, so the gate is the static wiring pin, the
> P137 precedent). The one new mechanic: `mfa_view`'s decorator is
> **method-scoped** (`method="POST"` — django-ratelimit's own API,
> decorators.py:14) so the status GET stays unlimited like every other
> authenticated GET in the tree (the P139 webauthn list precedent);
> the enrollment POST alone carries the budget. The e2e journey rides
> the P139 passkey spec's own structure (the per-run pair, the serial
> journey, the substrate teardown) with the TOTP helper module doing
> the RFC-6238 arithmetic in-spec (Node crypto — no new dependency;
> base32 decode + HMAC-SHA1 dynamic truncation, pinned by its own
> vitest suite against the RFC 6238 appendix-B test vectors).

## 0. The validation ledger (this session's re-validation at HEAD `012093aa`)

| ID | Sev | Status | This session's re-validation |
|---|---|---|---|
| the register row 1 (the MFA e2e journey) | posture | OPEN — this sprint | No `mfa`/`totp` e2e spec exists (the e2e/ tree re-read — passkey.spec.ts is the only MFA-family spec; the TOTP login factor has zero e2e coverage). The UI surfaces the journey walks re-read in full (the login `#totp_code` step + the MfaCard lifecycle). The `_matched_counter` ±1 window makes the deterministic no-clock-wait code generation executable (the P136 suite's own `_next_step_code` pattern). |
| the register row 2 (the P136 trio ratelimit retrofit) | posture | OPEN — this sprint | The trio views carry no decorators (grep re-executed). The deactivate leg is the real gap: `authenticate()` bypasses the login lockout entirely (auth_service.py:116–122 reads the lock state; `login_user` alone writes it). The knob/docstring/test conventions re-read (P137's mfa_stepup trio at ratelimits.py:127–137, base.py:355–370, test_mfa_step_up_p137.py:290–302). |
| the register's rows 3–8 | — | FORWARD (unchanged) | The forced-reset escalation for breach-alert hits; the passkey passwordless login; the H-01 live half (the no-daemon constraint); audit 1's F-05 deeper half; the I-03 cash-discount half; the long-term register (the live Docker build proof, the IRAS API filing). |

## 1. The design (the legs, TDD RED-first)

### A. The P136 MFA-trio ratelimit retrofit (the backend leg)

**A1 — the knobs.** Four settings literals in `config/settings/base.py`
beside the MFA_STEPUP block (the same comment doctrine — the P140
retrofit note):

- `MFA_ENROLL_RATELIMIT_IP = "10/minute"` — the begin POST's per-IP
  budget (the login pair's own posture: the surface is authenticated,
  the budget is the flood guard).
- `MFA_ENROLL_RATELIMIT_USER = "5/minute"` — the begin POST's per-user
  budget (a human enrolls once; the spam vector is pending-device-row
  churn, already bounded to one live row — this is the belt).
- `MFA_CONFIRM_RATELIMIT_USER = "10/minute"` — the confirm POST's
  per-user budget (the code brute-force surface is already covered by
  the device-scoped 5×/15-min lockout; this is defense in depth).
- `MFA_DEACTIVATE_RATELIMIT_USER = "5/minute"` — the deactivate POST's
  per-user budget (THE real gap: the password re-auth through
  `authenticate()` bypasses the P101 account lockout — a stolen access
  token can grind passwords here unlimited; the knob is the surface's
  own gate).

`config/settings/development.py` raises all four for the local e2e
budget (`120/minute`-class, the WEBAUTHN pair's own raise pattern —
the mfa e2e spec enrolls/confirms/deactivates per run). The testing
profile is untouched (RATELIMIT_ENABLE=False holds — the suite
self-limits).

**A2 — the callables.** `config/ratelimits.py` gains the four dotted
path callables beside `mfa_stepup_user` (the same docstring doctrine,
each carrying the retrofit's own rationale; the deactivate callable's
docstring carries the authenticate-bypass note — the WHY).

**A3 — the decorators.** `apps/core/views/auth.py`:

- `mfa_view`: the pair (`ip` + `user_or_ip`) scoped `method="POST"`
  (django-ratelimit's own parameter — the shared GET+POST view's read
  half stays unlimited, the P139 webauthn-list GET precedent).
- `mfa_confirm_view`: `user_or_ip` at `mfa_confirm_user`.
- `mfa_deactivate_view`: `user_or_ip` at `mfa_deactivate_user`.

**A4 — the tests (RED-first).**
`tests/security/test_mfa_ratelimit_retrofit_p140.py` (~10 tests):
the knob-existence pins (the four settings present + non-empty), the
dotted-path wiring pins (the three view decorators carry the new
paths — the P137 static-pin pattern), the method-scoping pin (the
enroll decorator carries `method="POST"` — the status GET's own
protection), the development-raise pin (the dev profile's four knobs
are ≥ the base budget), and the doctrine test (the deactivate
surface's `authenticate()` call does not touch the account lockout —
the reason the knob is the surface's real gate, asserted by driving a
wrong-password deactivate through the service seam and reading
`AppUser.failed_login_attempts` unchanged).

### B. The MFA e2e journey (the web leg — the TOTP second-factor walk)

**B1 — the helper.** `e2e/totp.ts` (bare-named so Playwright's
testMatch never collects it — the creds.ts convention): the RFC-6238
arithmetic on Node's own `crypto` (no new dependency): `base32Decode`
(the RFC 4648 alphabet), `totpAt(secret, counter)` (HMAC-SHA1 +
dynamic truncation, the 6-digit zero-pad), `currentCode(secret)`
(counter = now//30), and `nextStepCode(secret)` (counter+1 — the
deterministic anti-replay-safe code, the P136 `_next_step_code`
trick: the ±1 window accepts it and its counter is strictly greater
than the confirm's).

**B2 — the helper's own vitest suite (the RED leg).
`src/lib/__tests__/totp-helper.test.ts` (~7 tests, importing across
the e2e/ boundary — the creds.ts precedent): the RFC 6238 appendix-B
test vectors (the 8-byte secret's codes at T=59…T=111…), the base32
decode round-trips (the empty string, the 1-byte, the 5-byte padding
cases), the next-step determinism (strictly the current counter + 1),
and the 6-digit zero-pad shape. RED first — the helper does not exist.

**B3 — the spec.** `e2e/mfa.spec.ts` (backend-gated by `E2E_API_URL`,
serial, one journey test — the passkey spec's own structure):

1. the password login (the per-run pair) → the dashboard;
2. the settings page → the Two-factor card → "Enable two-factor" →
   the enrollment step renders (the QR + `#mfa-secret`);
3. read `#mfa-secret`'s value → fill `#mfa-code` with
   `currentCode(secret)` → "Confirm activation";
4. the recovery-code reveal renders (`aria-label="the recovery-code
   reveal"` — 8 codes) — the FIRST code is stashed for the fallback
   leg;
5. the logout;
6. the password login now answers the typed `mfa_required` — the
   login page branches into the "Two-factor code" step (`#totp_code`
   input renders);
7. THE RECOVERY-CODE FALLBACK leg: fill `#totp_code` with the stashed
   recovery code → the sign-in → the dashboard (the backend's
   `verify_login_code` consumes the single-use row — the fallback
   contract proven e2e);
8. the logout → the password login → the `#totp_code` step again →
   `nextStepCode(secret)` (the anti-replay-safe counter) → the
   dashboard;
9. THE TEARDOWN (the substrate doctrine — the passkey spec's own
   contract): the settings → "Disable two-factor" → `#mfa-password`
   → "Confirm disable" → the card's off state; the logout; the plain
   single-factor login re-verified (the later specs' password logins
   stay single-factor — the per-run pair ends MFA-free).

### C. The documentation batch

The corpus manifest bumped FIRST (backend 2454+N / web_unit 987+M /
e2e 82+1 → 83 / the badge recomputed) + the six pinned surfaces (the
README badge + the suites rows; the AGENTS/CLAUDE heads at 2.136.0;
the PAD row; DEPLOYMENT's expected-count) + the CHANGELOG P140 row +
the API guide 3.73.0 (the trio's ratelimit contract — the 429 shape
documented at the three endpoints' sections) + both posters (the
numbers row) + the sandbox skill §8 (the rebuilt-from-scratch
numbers) + the worklog entry + the session_290 log + the screenshots
(the sprint's two surfaces — the enabled Two-factor card + the login
to tp step — plus the canonical standing set).

## 2. The work items (TDD, RED-first)

- **A —** the RED retrofit suite (`test_mfa_ratelimit_retrofit_p140.py`)
  → the knobs (base + development) → the callables → the three
  decorators → GREEN.
- **B —** the RED helper suite (`totp-helper.test.ts`) → `e2e/totp.ts`
  → GREEN → the `mfa.spec.ts` journey (standalone against the live
  pair, the passkey spec's mint-fresh doctrine) → the full e2e
  re-run.
- **C —** the docs batch (the manifest FIRST) + the screenshots + the
  worklog + the session log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2454+N**) · vitest **987+M/987+M** · tsc 0 ·
eslint 0 errors / 0 warnings · ruff 0 tree-wide · mypy ratchet
**683≤823 — ZERO growth** · e2e:full **83** (the mfa spec rides the
gated set — its teardown restores the substrate; the suite re-run ×2
clean) · rls_smoke **13/13** · the corpus gate (the manifest bumped
FIRST) · the Docker static gates (unchanged — no Docker surface
moves) · the doc-truth gates (re-run AFTER the doc batch) · the env
sweep (zero drift by construction — the four new knobs are settings
literals, not config() reads) · the mobile-nav probe (the verdict
#102) · the screenshots (pixel-verified) · **schema v1.2.33 UNCHANGED**
(no rung this sprint — the posture-only doctrine, pinned by the
existing header/census pins).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **The forced-reset escalation** for breach-alert hits (the P138
   breach-corpus screening's escalation half — the security-alert
   email + the audit row exist; the forced password reset on the next
   login does not) — now the register's head.
2. **The passkey passwordless login** (the discoverable-credential
   flow — begin without email/password; a product decision away).
3. **The H-01 live half** — the sandbox `DELIVERED` receipt (the
   standing no-daemon constraint).
4. **Audit 1's F-05 deeper half** — the read-only-transaction
   doctrine for the PDF route (architectural).
5. **Audit 1's I-03's cash-discount half** — the prompt-payment
   cash-discount display (the product decision + the schema rung).
6. **The long-term register (unchanged):** the live Docker build
   proof (the no-daemon constraint, standing) · the IRAS API filing.

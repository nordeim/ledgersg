# REMEDIATION PLAN — P147 (2026-12-09, session 304)
## The enrollment/passkey re-auth quartet (F-02) + the policy-expression rung v1.2.36 (F-07) + the setup-script consolidation

| Item | Value |
|---|---|
| Input | The P146 plan's §9 forward register + audit report _3 (`docs/Independent_Code_Review_Audit_Report_2026-12-09_3.md`); this session's fresh source validation below |
| Base | `4a1d5106` (the user's session-303 record; P146 landed at `bfb9b8e0`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking |
| Standing gate at base | pytest **2587** · vitest **1009/1009** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK · e2e **85/85** · rls_smoke 13/13 · mobile-nav 17/17 (verdict #109) · translate PASS |
| New instruction this session | Consolidate the env/setup `.sh` script pairs (after confirming applicability) — Leg C |

---

## 0. The validation ledger (this session's source-verified status)

| ID | Sev | Status | The evidence (re-read at `4a1d5106`) |
|---|---|---|---|
| **F-02** — enrollment + passkey registration carry no password re-auth; the enroll response hands back the raw secret (audit 1's M-05, sharpened) | Medium (High impact conditional on token theft) | **OPEN — this sprint (Leg A)** | `mfa_view`'s POST body is empty (`views/auth.py:638-663` — `begin_enrollment(_mfa_caller(request))`, no password); `MFAConfirmSerializer` carries only `code`; both webauthn register views are `IsAuthenticated`-only. The asymmetry is proven in-repo: `deactivate` requires the password (`mfa_service.py:276-281` via the P145 `verify_password_with_lockout`). **The attack:** a stolen 30-minute access token can (a) read the TOTP secret + arm it — bricking the victim's login; (b) register an attacker passkey — **permanent passwordless access that survives a password rotation**. **The v1 design (the P146 §9.1 registration): password-only re-auth at all four seams** — `begin_enrollment(user, password)`, `confirm_enrollment(user, code, password)`, `begin_registration(user, password)`, `finish_registration(user, payload, password)` — each verifying via the shared lockout-aware verifier (the deactivate mirror). The UI collects the password ONCE per flow (the dialog) and sends it with each call. The API break is deliberate (the same posture as P145's recovery-code maxLength); the API guide gets the 3.80.0 delta. |
| **F-07** — the totp/webauthn RLS write policies lack the user-id conjunct (audit 1's L-03, sharpened) | Medium (defense-in-depth) | **OPEN — this sprint (Leg B)** | The write policies are `WITH CHECK (core.current_org_id() IS NULL)` alone (`database_schema.sql:6371-6379` totp_device, `:6401-6409` totp_recovery_code, the webauthn pairs at `:6563+`, `:6595+`) — any org-less context (including an unauthenticated one) satisfies them at the RLS layer. The P146 §8b registration: `AND core.current_user_id() = user_id` on the four INSERT/UPDATE policy pairs — expression-only, the policy COUNT invariant (129 holds, 39/34 too), header 1.2.35 → 1.2.36, the rung section + changelog row, applied to BOTH databases. The middleware sets `current_user_id` on every authenticated auth-namespace path (`tenant_context.py:129-140`) so the service writes pass; the rls_smoke (the app-role reader) is unaffected. |
| **The script pairs** — `docs/env-leg-{redis,venv,web}.sh` vs `docs/setup_leg_{redis,venv,web}.sh` | — | **OPEN — this sprint (Leg C, the new instruction)** | Each pair is the SAME leg in two generations: the `env-leg-*` (no `pipefail`, no idempotence, blind `set -x`, `/tmp/env-*.done` markers) vs the `setup_leg_*` (idempotent, error-typed, `set -uo pipefail`). Only historical records reference the old generation (`docs/prompt-to-review-4.md`, `docs/session_301.md` — both immutable session records, not living docs). **Applicability confirmed:** my workspace was built via the `setup_leg_*` generation; the running services do not depend on the script files. **Consolidation:** delete the three `env-leg-*.sh` (the strictly-worse generation); the sandbox skill + DEPLOYMENT reference only the surviving set. `setup_pg.sh` vs `setup_pg_z.sh`: checked — the skill + `setup_leg_pg.sh` reference `setup_pg_z.sh` (the current installer); `setup_pg.sh`'s references need a grep before disposition. |
| **F-06** — the SQL twin diverges from the Python truth | Medium | **FORWARD (§4)** | A function-body-only rung (align Box-1/Box-13/Box-9/basis + the INSERT idempotence) — no production caller; not this sprint's lane (Leg B takes the rung slot). |
| **F-12** — the user-wide step-up window | Medium | **FORWARD (§4)** | The jti-bound design (which claim to bind; the refresh-rotation interplay). |
| **F-13** — the `pay_return` stub | Info | **FORWARD (§4)** | The product call (drop the route vs ship the payment columns); the honest 400 + the documented debt register stand. |

---

## 1. Leg A — the enrollment/passkey re-auth quartet (F-02)

**Backend (the four seams, the deactivate mirror):**
1. `mfa_service.begin_enrollment(user, password)` — verify first (the typed `invalid_credentials` from the shared verifier, the P101 lockout accounting rides it), then the pending-row mint. 
2. `mfa_service.confirm_enrollment(user, code, password)` — verify before the code check.
3. `webauthn_service.begin_registration(user, password)` — verify before the challenge mint.
4. `webauthn_service.finish_registration(user, payload, password)` — verify before the attestation work (the payload's `password` key is popped by the view and passed separately; the WebAuthn payload shape stays clean).
5. The serializers: `MFAConfirmSerializer` gains `password` (required, `write_only`); a new `MFAEnrollSerializer` (`password` required) on the enroll POST; the two webauthn register views read the password from `request.data` and refuse typed when missing.

**Frontend (the one-collection-per-flow design):**
- The mfa-card's enroll dialog gains the password field (the deactivate flow's own style); `handleBegin` sends `{password}`, `handleConfirm` sends `{code, password}`.
- The passkey-card's add flow gains the same field before the ceremony; `handleAdd` sends `{password}` at the begin and `{...payload, password}` at the finish.

**The churn census (expected movement, deliberate):** every test helper calling the four services gains the password param (the P136/P137/P140/P142/P145/P146 MFA/webauthn files — the helpers are 1-3 lines each); the e2e mfa spec + the passwordless spec's passkey-add re-pin (the dialog's password input); the mfa-card/passkey-card vitest.

**RED suite:** `tests/security/test_enrollment_reauth_p147.py` — (1-3) the enroll trio (missing/wrong/right password, the wrong one increments the P101 counter), (4-6) the confirm trio, (7-9) the register begin/finish trio at the view level (the API shape: the missing password is the serializer's typed refusal), (10) the source gate (all four seams call `verify_password_with_lockout`).

## 2. Leg B — the policy-expression rung v1.2.36 (F-07)

The six `ALTER POLICY ... USING/WITH CHECK` statements (totp_device INSERT/UPDATE, totp_recovery_code INSERT/UPDATE, webauthn_credential INSERT/UPDATE, webauthn_challenge INSERT/UPDATE — the four pairs), each gaining `AND core.current_user_id() = user_id` on the write half; the header 1.2.35 → 1.2.36; the rung section before the changelog + the changelog row; applied to BOTH databases (dev + test) in-lockstep with the file. **The gates:** the census UNCHANGED (39/129/34 — the policy COUNT is expression-invariant); the p103 drift gate re-syncs (the file and the DB carry the same expression); the version pins (grep the tree for `1.2.35` — the docker cluster's comment + any test pins move in-step). **The RLS functional test:** a new test asserting an org-less, user-less context cannot INSERT a totp_device row (the app-role connection without the user context), while the user-scoped write passes.

## 3. Leg C — the setup-script consolidation (the new instruction)

Delete `docs/env-leg-redis.sh`, `docs/env-leg-venv.sh`, `docs/env-leg-web.sh` (the older generation of each pair — no living doc references them); keep the `setup_leg_*` set + `setup_pg_z.sh`; disposition `setup_pg.sh` by its reference census. Update the sandbox skill's §2 (the leg list) + DEPLOYMENT's setup section to reference only the consolidated set, with the note that the three obsolete wrappers were the pre-P126 generation.

## 4. Forward (registered, not executed)

1. **F-06** — the twin alignment rung (Box-1 RC deemed-supply, Box-13 tax-code join, Box-9 ZP semantics, the legacy fallback basis, the apportionment basis, the INSERT idempotence).
2. **F-12** — the jti-bound step-up window.
3. **F-13** — the pay-stub product call.
4. **Audit 2's schema rows** (H-01 role-scoped MFA enforcement — now MORE reachable with Leg A landed: the re-auth makes the enforcement window cleaner; H-02/M-02 the structured declaration; H-03 DNC; M-04 F7 assist; M-05 parity CI; M-06 corpus gauge).

## 5. The verification matrix (the sprint's standing gate)

pytest green (2587 + ~10 Leg A + ~2 Leg B, minus nothing) · vitest green (1009 + the re-pinned cards) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK · the corpus gate 4/4 (the manifest bump) · e2e:full 85/85 (re-pinned) · rls_smoke 13/13 · the mobile-nav 17/17 + translate probes · the Docker gates 52/52 · the screenshots (session 304: the canonical 8 at **1536-1543** + the sprint's own surface **1544** the re-auth dialog) · the corpus surfaces (README/CLAUDE/PAD/DEPLOYMENT/sandbox skill — with the consolidated script list) · the API guide **3.80.0** (the four endpoints' password requirement) · both posters · `docs/session_304.md` + the worklog entry.

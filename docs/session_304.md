# Session 304 — P147: The Enrollment/Passkey Re-Auth Quartet + the MFA Write-Policy Rung + the Script Consolidation

**Date:** 2026-12-09 · **Base:** `4a1d5106` (the user's session-303 record; P146 landed at `bfb9b8e0`)
**Inputs:** the P146 plan's §9 forward register + audit report _3, the user's standing cycle + the new instruction (consolidate the setup-script pairs)
**Deliverable plan:** `docs/REMEDIATION_PLAN_2026-12-09_P147.md`

## 1. What this session was

The standing cycle again: refresh (the user's `4a1d5106` carried `docs/session_303.md` — the record of my P146 work, no new directive), baselines exact (pytest 2587, vitest 1009, mobile-nav 17/17 — verdict #109: no TailwindCSS v4 bug, translate PASS), then the forward register's top items as P147. The user's new instruction this session — consolidate the env/setup `.sh` pairs — became Leg C.

## 2. The three legs (TDD RED-first)

- **Leg A — F-02 the enrollment/passkey re-auth quartet** (the sharpest open MFA finding): all four arming seams (`begin_enrollment`, `confirm_enrollment`, `begin_registration`, `finish_registration`) now verify the caller's password through the P145 shared lockout-aware verifier (the deactivate mirror) — a stolen access token can no longer read the raw TOTP secret, arm a factor, or **plant a permanent passkey that survives a password rotation**. The API contract: the enroll's new `MFAEnrollSerializer`, the confirm's `password` field, the webauthn register pair's body password (the finish pops it from alongside the credential payload). The UI: the mfa-card + passkey-card re-auth dialogs (one collection per flow). The churn: 64 AST-updated service calls across 12 files + the API-body re-pins + the vitest/e2e re-pins. 14 tests.
- **Leg B — F-07 the MFA write-policy rung v1.2.36** (the P146-registered rung): the four MFA-table write-policy pairs (totp_device, totp_recovery_code, webauthn_credential, webauthn_challenge — INSERT + UPDATE each) gain `AND core.current_user_id() = user_id`; applied to the schema file + BOTH databases; the census UNCHANGED at 39/129/34; the DEPLOYMENT §13 ladder row; **18 in-step version-pin bumps** (the succession convention across the historical rung tests); the 4-test behavioral suite (the app-role connection pair: the org-less user-less context cannot write, the user-scoped context still does).
- **Leg C — the setup-script consolidation** (the new instruction): the older `docs/env-leg-{redis,venv,web}.sh` wrappers + the other-home `docs/setup_pg.sh` variant removed (the applicability confirmed: the workspace was built via the idempotent `setup_leg_*` generation; no living doc references the removed set — only immutable session records); the sandbox skill carries the consolidation note.

## 3. The live finds this session

- **The register-finish `pop` KeyError:** `data.pop("password")` without a default 500s when the field is absent — `pop("password", "")` (found by the probe after a 500 in the churn; the typed-refusal path must never be a 500).
- **The transactional-test isolation shapes:** the app-role RLS tests need `django_db(transaction=True)` (the fixture user must be really committed for the cross-connection FK) + run-unique emails + the audit-row residue sweep (the trigger fires on the committed insert, outside the test transaction — the P136 audit pins see the stale rows otherwise; the p146_mfa_db_sweep precedent, scoped).
- **The CLAUDE/README twin rows:** the corpus surfaces carry the counts in more places than the obvious badge — the gate's stale list named the exact two README surfaces; the global replace closed them.

## 4. The verification matrix

pytest **2605** (2587 + 18: 14 Leg A + 4 Leg B; the corpus gate 4/4 — the manifest 2605/1009/85, badge 3699) · vitest **1009/1009** (the mfa/passkey cards re-pinned in place) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy ratchet **RATCHET OK** (684, zero growth) · the mobile-nav probe **17/17 (verdict #109: NO TailwindCSS v4 bug)** · translate PASS · e2e:full **85/85** (the three re-pinned flows: the mfa enroll re-auth + the two passkey-add re-auths) · rls_smoke **13/13** · the screenshots (session 304: the canonical 8 at **1536-1543** + the sprint's own surface **1544** the re-auth dialog) · the corpus surfaces (README/CLAUDE/PAD/DEPLOYMENT §7 + §13's ladder row/the sandbox skill with the consolidated script list) · the API guide **3.80.0** + the P147 addendum (the four endpoints' password requirement — the API-breaking delta documented) · both posters · `docs/session_304.md` + the worklog entry.

## 5. The docs surfaces updated

The manifest + the six corpus surfaces, the CHANGELOG 3.80.0 row, the API guide 3.79.0 → 3.80.0 + the P147 addendum, both posters (the ds1 P147 head entry, the qw4 stat 3699), the sandbox skill (the consolidated script set + the note), DEPLOYMENT (§7's expected count + §13's v1.2.36 ladder row), this session log, and the worklog entry.

## 6. The forward register (P148 candidates)

The plan's §4: F-06 (the SQL twin alignment rung), F-12 (the jti-bound step-up window), F-13 (the pay-stub product call), and audit 2's schema-carrying rows (H-01 the role-scoped MFA enforcement — now cleaner with Leg A's re-auth landed; H-02/M-02 the structured filing declaration; H-03 DNC; M-04 F7 assist; M-05 parity CI; M-06 the corpus gauge).

# Session 302 — P146: The Post-P145 Follow-Up Audit + the MFA-State Atomicity Sprint

**Date:** 2026-12-09 · **Base:** `da2b8ac3` (P145 landed at `48088016`)
**Inputs:** `docs/prompt-code-review.md` (the coding-specialist doctrine + this session's task: the comprehensive MFA/GST audit report), the P145 forward register, the two prior 2026-12-09 audit reports
**Deliverable plan:** `docs/REMEDIATION_PLAN_2026-12-09_P146.md`

## 1. What this session was

The user's `da2b8ac3` commit carried `docs/prompt-code-review.md` — the third audit mandate: *a comprehensive code review/audit analysis report, highlighting bugs, issues and gaps in functionality and regulatory compliance, paying particular attention to MFA and GST return implementations, as a markdown deliverable*. Two parallel deep-read agents validated the deferred register at source (every file:line quote fresh), then the report drove the P146 remediation (the code-only legs) under the standing TDD discipline.

## 2. The audit report (the primary deliverable)

**`docs/Independent_Code_Review_Audit_Report_2026-12-09_3.md`** — the third in the series:

- **P145 verified-closed at source** (all seven rows re-validated at HEAD).
- **The deferred register validated: 11 confirmed / 3 refuted** — the refutations with evidence: audit 1's M-11 (amend semantics are correct + routed + wired), L-05 (the historical rate bands ARE seeded + date-resolved fail-closed), L-08 (uniform debit/credit sign), audit 2's M-07 sharpened half (the `uq_totp_device_live` partial unique index prevents the second-device lockout reset).
- **9 fresh-eye findings, all Medium or below:** the TOTP anti-replay race (N-1), the finish-path state gap (N-2), the unthrottled webauthn surfaces (N-3), the pending-device lockout reset (N-4, informational), the Box-4 truncation gap + the dead `filing_amounts` surface (N-1/N-2 of the GST hunt), the SQL twin's non-idempotence (N-3), the Box-13 basis split (N-4), the 4dp list leak (N-5).
- **The severity table: 0 Critical / 0 High / 7 Medium / 6 Low / 3 Informational** — an honest verdict: no hidden Critical or High; the open material is second-order hardening.

## 3. The P146 sprint (TDD RED-first, five code-only legs)

- **Leg A — the MFA-state atomicity sweep (F-01/M-02 + N-1):** the F() wrong-code increment + the conditional lock, the rowcount-checked recovery-code consume (the P145 L-09 shape), the conditional anti-replay pin (`last_used_counter__lt=matched` inside the UPDATE — one TOTP code can no longer verify twice concurrently), the FOR-UPDATE device rows (`_confirmed_device` owns the lock — the file_return house pattern; the dead-method gate forced the clean delegation). 11 tests.
- **Leg B — the MFA-lifecycle session revoke (F-03/M-06a):** the public `blacklist_all_user_tokens` seam called at all four arming/disarming events (confirm, deactivate, passkey register-finish, remove) — the stolen-session eviction, the change_password posture (the acting access token rides out its TTL). 7 tests.
- **Leg C — the WebAuthn hardening triplet (F-08/L-02 + F-09 + F-10):** the kind-scoped challenge supersede + the typed `webauthn_challenge_mismatch` (the cross-ceremony consumption + the cross-kind DoS closed), the account-state gates re-run at `finish_assertion`, the three missing `@ratelimit` decorators + the register knob pair. 8 tests.
- **Leg D — the negative-box filing gate (F-04/M-08's code half):** the typed `negative_box_value` refusal at the statutory boundary (the value boxes gated — IRAS accepts no negative value box, the carry-forward remedy; the tax boxes exempt for the s26 credit shape) + the override entry validation. 5 tests.
- **Leg E — the whole-dollar filing surface (F-05/L-04 + F-14):** Box 4 joins `_WHOLE_DOLLAR_BOXES`, the filer-facing panel consumes `filing_amounts` (the myTax transcription surface — dead code no more), the 2dp list quantize; the reports-page vitest re-pin (25/25). 3 backend tests.
- **Leg F — the policy-expression rung (F-07):** **forwarded per the plan's own fallback clause** (§8b of the plan carries the full registration — the four write-policy pairs' user-id conjunct, the v1.2.36 rung mechanics).

## 4. The live finds this session

- **The e2e→pytest clone pollution:** a non-`--reuse-db` pytest run clones the dev DB (which the e2e mfa/passkey journeys pollute with MFA artifacts) — the P136 audit-trail pins saw the stale rows and failed. The sweep script (`scripts/p146_mfa_db_sweep.py`) restores both databases to the pre-journey MFA-clean state; the operator lesson (always `--reuse-db`; sweep after e2e) is registered here.
- **The box-identity CHECKs bit my first Leg-E fixture** (box8 must equal box6 − box7) — the honest fixture derives the dependent boxes.

## 5. The verification matrix

pytest **2587** (2552 + 35, the corpus gate 4/4 green — manifest 2587/1009/85, badge 3681) · vitest **1009/1009** · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy ratchet **RATCHET OK** · the mobile-nav probe **17/17 (the verdict #109: NO TailwindCSS v4 bug)** · the translate probe PASS · the screenshots: the canonical 8 (**1520-1527**, pixel-verified) + the sprint's own surface (**1528** the whole-dollar filing panel) · e2e:full — the post-change round (see the worklog's completion row) · rls_smoke 13/13.

## 6. The docs surfaces updated

The manifest + the six corpus surfaces (README badge/intro, CLAUDE, PAD, DEPLOYMENT §7, the sandbox skill) + the CHANGELOG 3.79.0 row + the API guide **3.79.0** with the P146 addendum (the API-consumer-visible deltas: the lifecycle token revocation, `webauthn_challenge_mismatch`, the finish-path refusals, the register rate limits, `negative_box_value`, the Box-4 filing presentation) + both posters (the ds1 P146 head entry, the qw4 stat 3681) + this session log + the worklog entry.

## 7. The forward register (P147 candidates)

The plan's §9 carries the itemised register: F-02 (the enrollment/passkey re-auth design — the sharpest open MFA finding: a stolen token can plant a permanent passkey), F-06 (the SQL twin alignment rung), F-12 (the jti-bound step-up window), F-13 (the pay stub product call), F-07 (the policy rung, fully registered), and audit 2's schema-carrying rows.

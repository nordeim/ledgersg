# ADR-P172 — The MFA TTL doctrine (300 s step-up / 120 s challenge)

Date: 2026-12-10 · Status: Accepted · Scope: `apps/core/services/mfa_service.py`, `apps/core/services/webauthn_service.py`

## Context

Audit 2 (2026-12-09) named the two TTL constants — the step-up window
`MFA_STEP_UP_TTL_SECONDS = 300` and the WebAuthn challenge TTL
`WEBAUTHN_CHALLENGE_TTL_SECONDS = 120` — as hardcoded values whose only
record was a code comment (the P100 doctrine line). The audit's ask was
minimal: "recommend a one-line comment pointing at the ADR if the values
are ever challenged." This note is that record.

## Decision

The values stay as reviewed **domain rules, not knobs**:

- **300 s step-up**: the re-authentication window matches the short-lived
  second-factor memory of a user mid-task (file a return, approve a
  payment). Longer widens the replay surface of a stolen step-up stamp;
  shorter forces re-verification inside a single guided flow and
  measurably degrades the filing UX. 300 s is the compromise the P100
  sprint validated against the filing/payment seams.
- **120 s challenge**: the WebAuthn challenge must cover the browser's
  own ceremony latency (the biometric prompt) but nothing beyond it —
  a challenge that lives long is a challenge that can be relayed. 120 s
  is roughly twice the slowest observed platform-authenticator prompt.

Both constants are deliberately NOT settings-exposed: making them knobs
invites per-deployment weakening of security timing without any review
gate. Any change to either value is a change to THIS ADR — write a new
one, with the threat-model reasoning, and move the constant in the same
commit.

## Consequences

- The constants keep their in-code doctrine comments; this ADR is the
  citable record they point at.
- No behavior change; no test change; the pinning tests
  (`tests/core/test_step_up_sid_p149.py`, the challenge-TTL rows in
  `tests/security/test_webauthn_p139.py` — the P174 correction: the
  120 s challenge rows live there, never in the step-up suite)
  stay the executable contract.

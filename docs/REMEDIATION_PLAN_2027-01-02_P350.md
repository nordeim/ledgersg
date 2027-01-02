# REMEDIATION PLAN — 2027-01-02 — P350

> **Wave:** P350 (session 705) — the MFA-register completion wave: MFAA-01 and MFAA-04 closed, MFAA-02/07 dispositioned
> **Baseline:** `main` @ `11f70379` (the owner's session_704 record) · schema rung **v1.2.109 holds** (no schema-file edit this wave) · CHANGELOG 3.170.0 → **3.171.0**
> **Consumes:** the MFA register's remaining actionable rows — **MFAA-01** (the un-peppered recovery-code mint) and **MFAA-04** (the discarded `_record_success` rowcount) closed test-first; **MFAA-02** dispositioned (the decoy parity already landed; the residual is protocol-inherent); **MFAA-07**'s CHECK-rung proposal annexed for the v1.2.110 family

## 0. Standing exclusions (unchanged)

The dev/demo mirror posture (the mirror's `MFA_RECOVERY_PEPPER` stays EMPTY — the P254 record's own "no mirror knob change"), the z-mirror rebuild, Django 6.1, `skills/`, the v1.2.110 rung family (MFAA-07's proposal joins it as documentation), the tax-owner/accounting-owner rulings.

## 1. The validation ledger (verified at HEAD `11f70379` before planning)

| Source | Row | Verdict at HEAD | Disposition |
|---|---|---|---|
| MFAA-01 (Low) | "an un-peppered recovery-code mint is accepted at runtime; only the next boot gate (E100) refuses it" | **Verified**: `_recovery_digest` (`mfa_service.py:101-117`) mints plain sha256 when the pepper is empty; E100 (`boot_gates.py:653`) refuses only *rows-present + no-pepper* at the next `check --database` — the FIRST mint in an un-peppered serving deployment is the window (no rows → clean boot → un-peppered rows → the NEXT boot refuses). The z-sandbox mirror deliberately runs the pepper EMPTY (the P254 record: "the knob rides its empty dev default in the mirror — no compose change") — so the refusal must be a **serving-posture** behaviour, never a dev/testing one | **FIXED test-first** (Wave B2) — `MFA_RECOVERY_PEPPER_REQUIRED` (a profile literal: `False` in base, `True` in production + service — never env-driven, so turning the protection off is not an operator choice); the mint seam refuses typed at the top of both mint sites; dev/testing/mirror byte-identical |
| MFAA-04 (Low) | "`confirm_enrollment` discards the `_record_success` rowcount; the row lock lives in its own atomic block" | **Verified**: `confirm_enrollment:845` calls `_record_success(device, matched)` bare, while the login arm (`:1132`) and the step-up arm (`:1242`) both honour `False` with the typed `invalid_totp` (the P146/F-01c anti-replay treatment). The two-block shape (the P340 lock block + the P184 mutation block) is the design; the conditional UPDATE is its compensation — but the confirm DISCARDS the loss | **FIXED test-first** (Wave B1) — the login arm's own one-line treatment, mirrored |
| MFAA-02 (Low) | "the passwordless *begin* response is not fully indistinguishable: the allow-list size and real credential IDs are disclosed" | **Verified at source**: the unknown-email AND no-credential tiers both answer `_synthesized_options()` (`webauthn_service.py:820-826`) — the response-shape parity landed at P194/M-05. The residual: a user WITH live passkeys receives their REAL credential IDs (the browser needs them to build the assertion — the allow-list ceremony requires it). The discoverable-credential (empty allow-list) alternative is a real UX redesign | **BY DESIGN** (registered: the protocol-inherent residual; the discoverable-credential redesign stays a design row) |
| MFAA-07 (Low, hygiene) | "no CHECK constraints on the MFA tables; DELETE protection relies on GRANT/REVOKE rung ordering" | **Verified**: the four MFA tables carry exactly one CHECK (`webauthn_challenge.kind`); the DELETE protection is the GRANT/REVOKE ladder + the partial uniques. A CHECK family is DDL — the v1.2.110 rung family | **PROPOSAL ANNEXED** (Wave B3 — `docs/MFAA07_MFA_CHECK_RUNG_PROPOSAL_P350.md`: the concrete CHECKs, the rung shape, the owner's release decision unchanged) |
| MFAA-08–11 (Informational) | the concurrency-serialisation source-regex gates; the deactivate docstring; the force-burn recovery set; the fail-open audit legs | Carried (P346's register) | REGISTERED (informational) |
| The P348/P349 changes | The two FK sites + three gates; the two `is_active` guards | Re-read: sound. The `is_active` coverage map is complete (the password login `:234`, the passkey begin `:739` + finish, the rotation; the TOTP/recovery lanes ride the password login; the passwordless begin filters `is_active=True` at lookup) | Carried |
| The standing loop | zero-filing **20/20 exit 0**; the browser probe **8/8**; the live harness **46/1/47 exit 1** (the one failure the registered mirror-side F-05 row); the mobile nav **12/12, zero page errors**; vitest **195/1565** with the coverage ratchet green; tsc 0; eslint 0 | Verified (every run executed this wave) | The baseline holds |

## 2. Waves

### Wave A — the fresh audit (DONE, Verified)

§1's ledger.

### Wave B — the two closures + the annex (TDD)

- **B1 — MFAA-04:** `if not _record_success(device, matched):` in `confirm_enrollment` → the typed `invalid_totp` (the login arm's :1132 shape verbatim). Gate `tests/security/test_confirm_rowcount_p350.py` (2 rows: the P146 source-gate pattern — the conditional shape appears in the confirm's body; the behavioural row — a monkeypatched losing `_record_success` wrapper (the real call, then `False`) refuses the confirm, nothing arms, nothing mints).
- **B2 — MFAA-01:** the `MFA_RECOVERY_PEPPER_REQUIRED` profile marker + `_gate_mint_pepper()` at the top of both mint sites. Gate `tests/security/test_recovery_mint_pepper_gate_p350.py` (4 rows: the confirm refuses in the serving posture with NOTHING landing — no codes, no confirm stamp; the regenerate refuses the same posture; the dev posture (REQUIRED=False, no pepper) still mints plain; the peppered serving posture mints normally).
- **B3 — MFAA-07's annex:** the proposal document (no code).

### Wave C — corpus re-pin + documents + delivery

The manifest to P350 / session_705 / the observed figures (backend 6110 → 6116, badge 7771 → 7777); the surfaces the gates name; CHANGELOG 3.171.0; the version cells; `docs/session_705.md`; `worklog.md`; the dev-sandbox skill addendum; the `.env.example` pepper-row comment (the serving-profile refusal note); a screenshot set; the commit + push + email.

## 3. ToDo

| # | Item | Status |
|---|---|---|
| 1 | Wave A — the fresh audit | DONE (§1) |
| 2 | Wave B1 — MFAA-04 + gate (2 rows) | DONE |
| 3 | Wave B2 — MFAA-01 + gate (4 rows) | DONE |
| 4 | Wave B3 — MFAA-07's proposal annex | DONE |
| 5 | Wave C — the re-pin, the documents, the screenshots, the commit + push + email | DONE |
| 6 | F-05; GSTA-01/02/03/06/07; F-04/GSTA-04/05/08; MFAA-02 (design); MFAA-05 (ruling); MFAA-08–11; F-06…F-12; the v1.2.110 family (MFAA-07's proposal annexed); M-01b; a live Docker boot | REGISTERED — owner rulings (unchanged) |

## 4. Gates recorded this wave

In `docs/session_705.md`: the backend zero-skip run, the vitest run with the coverage ratchet, the live audit scripts, the mobile-nav 12/12, the corpus gates after the re-pin.

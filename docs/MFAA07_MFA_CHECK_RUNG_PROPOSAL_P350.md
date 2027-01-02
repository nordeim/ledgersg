# MFAA-07 — the MFA tables' CHECK-constraint rung: the proposal annex

> **Status:** PROPOSED (P350, session 705) for the **v1.2.110 rung family** — the owner's release decision unchanged; no DDL landed this wave.
> **The report's claim (2027-01-02_1, MFAA-07, Low, hygiene):** "no CHECK constraints on the MFA tables; DELETE protection relies on GRANT/REVOKE rung ordering."

## 1. The verified posture at HEAD (v1.2.109)

The four MFA tables carry exactly **one** CHECK between them (`webauthn_challenge.kind` — the ceremony vocabulary). The integrity posture today:

| Guard | Site | The class |
|---|---|---|
| `uq_totp_device_live` (partial unique on `user_id WHERE revoked_at IS NULL`) | `core.totp_device` | one live device per user |
| `uq_webauthn_credential_live` (partial unique on `credential_id WHERE revoked_at IS NULL`) | `core.webauthn_credential` | one live row per credential id |
| `uq_webauthn_challenge_live` (partial unique per (user, kind) unconsumed — the P185 backstop) | `core.webauthn_challenge` | one live challenge per ceremony |
| The GRANT/REVOKE ladder | cluster | DELETE denied to `ledgersg_app`; the app role never deletes MFA rows (the residue doctrine — `revoked_at` stamps, never row removal) |
| The service seams | `mfa_service` / `webauthn_service` | every writer validates |

The auditor's point stands: the **invariants live in the service layer and the privilege ladder**, not in the tables — a future writer (a new service, a manual psql session as the schema role) could land `failed_attempts = -1` or `lock_count = -7` and nothing would refuse at the boundary.

## 2. The proposed CHECK family (the v1.2.110 shape)

All additive `DO $$ ... EXCEPTION WHEN duplicate_object THEN NULL END $$` blocks (the rung idiom), the census HOLDS 48/158 (a CHECK moves neither count):

```sql
-- core.totp_device
ALTER TABLE core.totp_device ADD CONSTRAINT chk_totp_attempts_nonnegative
    CHECK (failed_attempts >= 0);
ALTER TABLE core.totp_device ADD CONSTRAINT chk_totp_lockcount_nonnegative
    CHECK (lock_count >= 0);
ALTER TABLE core.totp_device ADD CONSTRAINT chk_totp_confirmed_before_revoked
    CHECK (revoked_at IS NULL OR confirmed_at IS NULL OR confirmed_at <= revoked_at);

-- core.totp_recovery_code
ALTER TABLE core.totp_recovery_code ADD CONSTRAINT chk_recovery_used_before_revoked
    CHECK (used_at IS NULL OR revoked_at IS NULL OR used_at <= revoked_at);

-- core.webauthn_credential
ALTER TABLE core.webauthn_credential ADD CONSTRAINT chk_webauthn_signcount_nonnegative
    CHECK (sign_count >= 0);

-- core.webauthn_challenge
ALTER TABLE core.webauthn_challenge ADD CONSTRAINT chk_challenge_expiry_after_creation
    CHECK (expires_at > created_at);
ALTER TABLE core.webauthn_challenge ADD CONSTRAINT chk_challenge_consumed_after_creation
    CHECK (consumed_at IS NULL OR consumed_at >= created_at);
```

The `NOT VALID → VALIDATE` two-phase option (the P336 pattern) applies if the live volumes make a full-scan validation expensive — at MFA-table sizes it does not; the direct constraint is fine.

## 3. What the rung does NOT change

- No DELETE path opens (the residue doctrine holds — the CHECKs are write-boundary invariants, not lifecycle changes).
- No service-layer validation is removed (the CHECKs are the backstop, the seam remains the first line).
- The GRANT/REVOKE ladder is untouched (the auditor's "relies on rung ordering" observation is about depth, not a defect — the CHECK family adds the layer beneath it).

## 4. The gate that lands with the rung

`tests/security/test_mfa_check_rung_v1_2_110.py` (the house pattern): the schema-source pins (each CHECK present in `database_schema.sql`), the live-catalog pins (each constraint exists on the loaded DB), and the behavioural rows (a negative `failed_attempts` / `sign_count` insert is refused; a `confirmed_at > revoked_at` row is refused). The rung's version-pin family re-aims in-step (the house sweep).

— proposed at P350; the v1.2.110 release decision stays the owner's.

# LedgerSG MFA Audit — Evidence

**Date:** 2027-01-02 · **Repo:** `draft-7b5b0199…/ledgersg` (schema rung v1.2.109) · **Mode:** read-only
**Quick check:** `grep -n "totp\|webauthn\|passkey\|recovery_code\|mfa" apps/backend/database_schema.sql | wc -l` → **230**

## Summary

| Severity | Count |
|---|---|
| Critical | 0 |
| High | 0 |
| Medium | 0 |
| Low | 7 (MFA-01 … MFA-07) |
| Informational | 4 (MFA-08 … MFA-11) |

**What is solid.** The TOTP secret is Fernet-sealed at rest (`enc:` prefix, `unseal` hard-refuses plaintext, boot gate E098 refuses a missing/rotated key), enrolment is verify-before-enable behind a password re-auth, codes are compared with `hmac.compare_digest` on encoded bytes, replay is blocked by a conditional-UPDATE timestep pin with a one-shot skipped-window exception, and the lockout ladder (5 strikes → 15 min / 1 h / 24 h, never-clearing cap at the 10th lock) is computed atomically inside a single UPDATE. WebAuthn uses the maintained `webauthn==3.0.1` verifier with RP ID, origin and the sealed single-use challenge (conditional consume + partial unique index), and clone detection on the sign counter. Recovery codes are 128-bit random, digest-stored, single-use via rowcount-proof conditional UPDATE, and regeneration is step-up-gated and audited. Step-up windows are scope-stamped, session-lineage (sid) bound and 5-minute TTL'd, with the typed 403 `MfaStepUpRequired` / `MfaEnrolmentRequired`. Arming/disarming TOTP and adding/removing a passkey revoke every outstanding refresh token and stamp `access_revoked_before` + bump `token_version`, which the refresh rotation re-checks under a row lock. RLS on the four MFA tables is owner-scoped and fail-closed (SELECT `current_user_id() = user_id`; INSERT/UPDATE additionally demand `current_org_id() IS NULL`; no DELETE policy, DELETE revoked); audit triggers redact `secret`, `code_hash`, `challenge`, `public_key`. Both management commands run reads and writes under `common.tenant_context.user_context()`. The frontend keeps the secret and recovery codes in component state only, shows them once, and never touches localStorage/sessionStorage/console. The `/api/v1/auth/mfa/` status endpoint is `IsAuthenticated` and returns only the caller's own posture. The production default `REQUIRE_FILING_MFA=True` (production.py and service.py) is safe.

---

### Schema object inventory (database_schema.sql)

| Object | Line(s) |
|---|---|
| `CREATE TABLE core.totp_device` | 7288 |
| `uq_totp_device_live` (unique on user_id WHERE revoked_at IS NULL) | 7307 |
| `CREATE TABLE core.totp_recovery_code` (`code_hash CHAR(64) UNIQUE`) | 7314 |
| `CREATE POLICY rls_select_totp_device` | 7348 |
| `CREATE POLICY rls_insert_totp_device` / `rls_update_totp_device` | 7358 / 7366 (re-ALTERed 7880 / 7885) |
| `CREATE POLICY rls_select/insert/update_totp_recovery_code` | 7395 / 7405 / 7413 (7890 / 7895) |
| `TRIGGER trg_audit_totp_device` / `trg_audit_totp_recovery_code` | 7427 / 7432 (`audit.log_change`) |
| `GRANT SELECT, INSERT, UPDATE, DELETE ON core.totp_device, core.totp_recovery_code TO ledgersg_app` | 7444 |
| `ALTER TABLE core.totp_device ADD COLUMN last_step_up_at / lock_count / skipped_window_start` | 7460 / 8757 / 13031 |
| `CREATE TABLE core.webauthn_credential` | 7547 |
| `uq_webauthn_credential_live` (unique credential_id WHERE revoked_at IS NULL) | 7563 |
| `CREATE TABLE core.webauthn_challenge` (CHECK kind IN registration/login/step_up/passwordless) | 7570 (CHECK re-ADDed 7867) |
| `uq_webauthn_challenge_live_kind` (unique (user_id, kind) WHERE consumed_at IS NULL) | 7601 (8451) |
| `CREATE POLICY rls_select/insert/update_webauthn_credential` | 7625 / 7639 / 7647 (7900 / 7905) |
| `CREATE POLICY rls_select/insert/update_webauthn_challenge` | 7676 / 7685 / 7693 (7910 / 7915) |
| `CREATE FUNCTION core.claim_webauthn_credential(TEXT)` (SECURITY DEFINER, latest body 14466; REVOKE FROM PUBLIC + GRANT 11305-11306) | 7717 |
| `TRIGGER trg_audit_webauthn_credential` / `trg_audit_webauthn_challenge` | 7757 / 7762 |
| `GRANT SELECT, INSERT, UPDATE, DELETE ON core.webauthn_credential, core.webauthn_challenge TO ledgersg_app` | 7769 |
| `REVOKE DELETE` on all four tables | 13780-13783 (rung v1.2.98) |
| Redaction in `audit.log_change` (secret / code_hash / challenge / public_key) | 3291-3313 |
| Audit vocabulary (CHECK + `append_event` whitelist incl. RECOVERY_CODE_USED, v1.2.107) | 1918-1940, 6152 |

---

### MFA-01 — Un-peppered recovery-code mint is allowed at runtime; only the next boot refuses
**Severity:** Low
**Location:** `apps/backend/apps/core/services/mfa_service.py:109-114` (`_recovery_digest`), `:852-859` (mint in `confirm_enrollment`), `:1010-1018` (regenerate); `config/settings/boot_gates.py:689-718` (E100)
**Evidence:**
```python
pepper = getattr(settings, "MFA_RECOVERY_PEPPER", "") or ""
if pepper:
    return hmac.new(pepper.encode(), raw.encode("ascii"), hashlib.sha256).hexdigest()
return hashlib.sha256(raw.encode("ascii")).hexdigest()
```
```python
if outstanding and not _pepper:   # boot_gates.py:707 — only rows + no pepper is an error
```
**Impact:** A production deployment whose operator has not set `MFA_RECOVERY_PEPPER` boots clean (0 rows + no pepper = CLEAN). The first TOTP enrolment silently mints 8 plain-SHA-256 rows; from then on every subsequent process start fails E100 ("N outstanding recovery-code row(s) with no MFA_RECOVERY_PEPPER"). Security impact is small because the codes are 128-bit random (not brute-forceable even unsalted); the real cost is an operational boot failure after the first enrolment, plus the dual-read path permanently accepting un-peppered digests.
**Recommended fix:** Refuse (or at least `logger.error` + metric) the mint when `MFA_RECOVERY_PEPPER` is empty under the production/service profile, mirroring the boot gate at the write seam; document the pepper as a hard prerequisite in the first-enrolment runbook.
**Confidence:** Verified

### MFA-02 — Passwordless begin is not fully indistinguishable (allow-list size and real credential IDs disclosed)
**Severity:** Low
**Location:** `apps/backend/apps/core/services/webauthn_service.py:789-850` (`begin_passwordless`), `:768-786` (`_synthesized_options`)
**Evidence:**
```python
user = AppUser.objects.filter(email=email.lower(), is_active=True).first()
if user is not None:
    ...
    if not has_live_credential(user.id):
        return _synthesized_options()
...
allow = [PublicKeyCredentialDescriptor(id=_b64url_decode(row.credential_id))
         for row in WebauthnCredential.objects.filter(user=user, revoked_at=None)]
```
The decoy carries exactly one random descriptor; a real caller receives N real credential IDs.
**Impact:** An unauthenticated caller who knows an email can (a) distinguish accounts holding two or more passkeys from unknown/passkey-less/single-passkey accounts by counting `allowCredentials`, and (b) obtain the real credential IDs (public handles, but handed to any prober). The existing test (`test_passwordless_begin_uniform_p194.py`) pins the status code and the decoy's presence, not the descriptor count.
**Recommended fix:** Pad the decoy/synthesized response to a fixed allow-list size (or always return a fixed-size list of random descriptors when the real set is smaller), and consider returning real IDs only after the browser proves it holds one (discoverable-credential flow with an empty allow-list).
**Confidence:** Verified

### MFA-03 — `totp_code` with a lone surrogate raises UnicodeEncodeError (500) and skips failure accounting
**Severity:** Low
**Location:** `apps/backend/apps/core/services/mfa_service.py:323-324`; `apps/backend/apps/core/serializers/auth.py:58-63`
**Evidence:**
```python
expected = _totp(secret).at(candidate * TOTP_STEP)
if hmac.compare_digest(expected.encode(), code.encode()):
```
```python
totp_code = serializers.CharField(... max_length=64, ...)   # LoginSerializer — any string
```
The P179 fix moved `compare_digest` onto bytes to avoid `TypeError` for non-ASCII input, but `code.encode()` (UTF-8) still raises `UnicodeEncodeError` for a lone surrogate such as `"\ud800"`, which Python's `json.loads` accepts.
**Impact:** An authenticated-password caller can turn the second-factor submit into an unhandled 500 instead of the typed `invalid_totp`, and `_record_wrong_code` is skipped for that request (no strike counted). No bypass — the login still fails — but it is the same malformed-input class the P194/M-09 rung closed on the WebAuthn side. `MFAConfirmSerializer` / `MFAStepUpSerializer` are unaffected (`^\d{6}$`).
**Recommended fix:** Use `code.encode("utf-8", "ignore")` / `errors="surrogatepass"` (or reject non-printable input in the serializer) so the comparison never raises and the strike is recorded.
**Confidence:** Verified

### MFA-04 — `confirm_enrollment` discards the `_record_success` rowcount; its row lock lives in its own atomic block
**Severity:** Low
**Location:** `apps/backend/apps/core/services/mfa_service.py:780-785`, `:838-841`
**Evidence:**
```python
with transaction.atomic():
    device = (TotpDevice.objects.select_for_update()
              .filter(user=user, revoked_at=None).first())
...
with transaction.atomic():
    _record_success(device, matched)        # return value ignored
    device.confirmed_at = timezone.now()
```
`verify_login_code` and `step_up` treat `False` from `_record_success` as the typed refusal; the confirm arm does not.
**Impact:** Over HTTP the request-spanning transaction keeps the FOR UPDATE lock, so two concurrent confirms serialise and the second sees `confirmed_at` set → `mfa_already_enabled`. Outside a request (a shell or future management command) the inner atomic block releases the lock on exit, and two same-code confirms could both pass the `confirmed_at is None` check and mint 16 recovery codes + two `MFA_ENABLED` rows. No current non-HTTP caller exists.
**Recommended fix:** Check the return value (`if not _record_success(...): raise ValidationError(code="invalid_totp")`) and move the device read into the same atomic block as the mutation tail, as `regenerate_recovery_codes` does with `_confirmed_device`.
**Confidence:** Verified

### MFA-05 — The 14-day grandfather window is renewable by a second factor-less privileged actor, and `REQUIRE_FILING_MFA` hard-gates only the filing-family seams
**Severity:** Low
**Location:** `apps/backend/apps/services` → `apps/core/services/org_policy_service.py:373-410` (`stamp_enrolment_windows`), `apps/core/services/mfa_service.py:1339-1364` (`_gate_privileged_enrolment`), `apps/gst/services/return_service.py:2406-2418`; `REQUIRE_FILING_MFA` consult sites: return_service.py 2406, 3581, 3843, 4068, 5043, 5426 only
**Evidence:**
```python
stamped = AppUser.objects.filter(
    Q(pk__in=covered_factorless)
    & (Q(mfa_enrolment_deadline__isnull=True) | Q(mfa_enrolment_deadline__lte=now))
).update(mfa_enrolment_deadline=now + timedelta(days=ENROLMENT_WINDOW_DAYS), ...)
```
```python
if deadline is not None and deadline > now:
    return          # _gate_privileged_enrolment — the same column the re-save renews
```
**Impact:** A factor-less privileged actor cannot self-renew an expired window (the `org_policy` gate refuses first), but a second factor-less manager whose window is still active can re-save the MFA policy and re-issue a fresh 14 days to the first — and vice versa — indefinitely, so a pair of privileged admins can keep the whole account population factor-less. Within any active window, `require_step_up` passes factor-less privileged actors on every step-up seam. `REQUIRE_FILING_MFA=True` closes only filing, F7 amend and GST payment; payments (`payment_service.py:177/265/482/661`), exports (`audit_log.py:174`), role grants (`membership_service.py:226/369/431`), org deactivation, GST registration (`return_service.py:4478`), bank details (`banking/views.py:164`) and coverage corrections (`coverage_service.py:1419`) remain reachable without a second factor inside the window. Production defaults are safe for statutory filing; the gap is defence-in-depth for the other crown-jewel seams.
**Recommended fix:** Bound renewals (e.g. a per-user renewal counter or a hard lifetime cap), require the rescuing actor to hold a confirmed factor, and consider extending the `REQUIRE_FILING_MFA` strict profile to payments/exports/role grants.
**Confidence:** Verified

### MFA-06 — `is_active` is not re-checked at the passkey assertion finish or on refresh rotation
**Severity:** Low
**Location:** `apps/backend/apps/core/services/webauthn_service.py:875-1161` (`finish_assertion` — no `is_active` read); `apps/backend/apps/core/services/auth_service.py:483-872` (`refresh_access_token` — no `is_active` read)
**Evidence:** `awk` over both ranges for `is_active` returns nothing; only `begin_login` (`webauthn_service.py:739`) and `begin_passwordless` (`:817`, `is_active=True` filter) consult it.
**Impact:** An account deactivated during the 120-second ceremony still receives a minted token pair and session cookies at the finish; its refresh lineage then keeps rotating for the refresh lifetime. No data is exposed — SimpleJWT's `get_user` (via `CORSJWTAuthentication`) refuses every access token for an inactive user — so this is a session-hygiene residue rather than an auth bypass.
**Recommended fix:** Add `if not user.is_active: raise ValidationError(code="invalid_credentials")` after the signature verification in `finish_assertion`, and refuse rotation in `refresh_access_token` when `user_row.is_active` is false (blacklisting best-effort).
**Confidence:** Verified

### MFA-07 — No CHECK constraints on the MFA tables; DELETE protection depends on rung ordering
**Severity:** Low (hygiene)
**Location:** `apps/backend/database_schema.sql:7288-7301` (totp_device), `:7547-7558` (webauthn_credential), `:7444` / `:7769` (GRANT … DELETE), `:13780-13783` (REVOKE DELETE)
**Evidence:**
```sql
GRANT SELECT, INSERT, UPDATE, DELETE ON core.totp_device, core.totp_recovery_code TO ledgersg_app;   -- 7444
...
REVOKE DELETE ON core.totp_device FROM ledgersg_app;   -- 13780 (rung v1.2.98)
```
There is no `CHECK (secret LIKE 'enc:%')`, `CHECK (failed_attempts >= 0)`, `CHECK (lock_count >= 0)` or `CHECK (sign_count >= 0)`.
**Impact:** The "never plaintext at rest" and "no DELETE" guarantees are enforced only in application code (`seal()`, the residue doctrine) and by a GRANT-then-REVOKE pair that are ~6,300 lines apart; a rung applied to a held volume out of order leaves DELETE granted. RLS (no DELETE policy) already blocks deletes at the policy layer, so this is belt-and-braces only.
**Recommended fix:** Add the CHECK constraints as an additive rung and move the REVOKEs next to the GRANTs (or drop DELETE from the GRANT entirely).
**Confidence:** Verified

### MFA-08 — Concurrency-serialisation claims are pinned by source-regex gates, not executed parallelism
**Severity:** Informational
**Location:** `apps/backend/tests/security/test_mfa_ceremony_serialization_p185.py:419-456`; `test_webauthn_ceremony_hardening_p172.py:147`
**Evidence:**
```python
assert "select_for_update" in begin_src, ...
assert begin_src.index("select_for_update") < begin_src.index("TotpDevice.objects.create")
```
**Impact:** The P146/P185 race fixes are sound by construction (conditional-UPDATE rowcount proofs, in-UPDATE `Case()` ladder), but no test drives two real threads/connections through the same device or recovery row; a future refactor could keep the tokens present while breaking the ordering.
**Recommended fix:** Add one `TransactionTestCase` per seam that races two threads against `select_for_update` using a barrier and asserts exactly one success.
**Confidence:** Verified

### MFA-09 — `deactivate` docstring's "ONE factor per user" claim is inaccurate; TOTP and a passkey can coexist
**Severity:** Informational
**Location:** `apps/backend/apps/core/services/mfa_service.py:899-905`; `apps/backend/apps/core/services/webauthn_service.py:449-490` (`begin_registration` has no `_refuse_totp_precedence`)
**Evidence:** `require_factor_add_window` lets a confirmed-TOTP holder register a passkey after a `factor_add` step-up; `login_user` then always routes through TOTP (`device.confirmed_at is not None` branch), and the passkey remains usable for step-up.
**Impact:** No security gap — disabling TOTP still requires a step-up window and the passkey keeps the account MFA-protected; the comment misstates the model and could mislead a future "unless another factor remains" change.
**Recommended fix:** Correct the docstring; optionally surface "2 factors registered" in `status()`.
**Confidence:** Verified

### MFA-10 — A password-holder can force-burn the recovery set and force an operator unlock
**Severity:** Informational (design trade-off)
**Location:** `apps/backend/apps/core/services/mfa_service.py:619-624` (recovery use resets the whole ladder incl. the cap), `:1132-1139` (recovery accepted under lock)
**Evidence:**
```python
TotpDevice.objects.filter(user=user, revoked_at=None).update(
    failed_attempts=0, locked_until=None, lock_count=0)
```
**Impact:** Anyone holding the password can lock the device with 5 probes; each recovery code the legitimate user spends clears the lock and the attacker can re-lock. After 8 cycles the user has no codes left and needs `mfa_unlock_totp_device`. The attacker gains nothing but denial of service; lock emails (`notify_totp_device_locked`) fire on every lock.
**Recommended fix:** None required; consider a longer ladder at the cap rung for password-verified no-code probes, or an emailed "device under attack" notice with a one-click freeze.
**Confidence:** Reasoned

### MFA-11 — Non-lifecycle MFA audit rows ride the fail-open leg
**Severity:** Informational
**Location:** `apps/backend/apps/core/services/mfa_service.py:280-297` (`_emit_mfa_audit` default leg), `:631` (RECOVERY_CODE_USED consume), `:1257` (MFA_STEP_UP), `:454` (MFA_DEVICE_LOCKED); `webauthn_service.py:151-171`, `:284`
**Evidence:**
```python
except Exception:  # noqa: BLE001 — audit emission must not break the MFA flow
    logging.getLogger(__name__).warning("audit emission failed for %s user=%s", ...)
```
**Impact:** Enrol (`MFA_ENABLED`), disarm (`MFA_DISABLED`), passkey add/remove and recovery regeneration emit `critical=True` (fail-closed, atomic with the mutation). The consume, step-up and lock rows are logged + counted in `emit_failed` but can be lost; this is exactly how the pre-v1.2.107 `RECOVERY_CODE_USED` row was silently dropped. Acceptable per the documented availability doctrine.
**Recommended fix:** None required; keep `emit_failed` on the health-surface alarm.
**Confidence:** Verified

---

### Scope items verified correct (no finding)
1. **TOTP** — sealed secret (`common/mfa_crypto.py:69-132`), pending→confirmed via `confirm_enrollment` with password re-auth and valid code (`mfa_service.py:750-876`), ±1-step skew (`:306-326`), replay pin + one-shot `skipped_window_start` (`:329-373`, `:463-538`), F() counter + in-UPDATE ladder (`:400-460`), constant-time compare (`:324`).
2. **WebAuthn** — `verify_registration_response` / `verify_authentication_response` with `expected_rp_id` / `expected_origin` / unsealed challenge (`webauthn_service.py:531-536`, `:1053-1064`); 32-byte sealed challenge, 120 s TTL, conditional consume (`:316-362`, `:636-643`, `:1110-1117`); sign-count clone check with the counter-0 synced-passkey exception (`:1031-1038`); passwordless UV required (`:1045`, `:1063`); every route rate-limited (`views/auth.py:1069-1325`).
3. **Recovery codes** — 128-bit `token_hex(16)`, peppered HMAC or plain SHA-256 digest, single-use via `filter(pk, used_at=None).update()` rowcount (`mfa_service.py:605-643`), regeneration step-up + audited with `regenerated: true` (`:953-1033`), remaining count only in `status()` (`:1036-1061`).
4. **Step-up** — registry + stamped set equal, sid + scope + TTL triple (`mfa_service.py:1376-1555`); 403 contract in `common/exceptions.py:179-251`; production default `REQUIRE_FILING_MFA=True` (`config/settings/production.py:222`, `service.py:88`).
5. **Session/revocation** — `_blacklist_all_user_tokens` stamps cutoff + bumps epoch (`auth_service.py:1641-1681`); called inside the atomic tail for arm/disarm/passkey add/remove; refresh re-checks cutoff under `select_for_update` (`:777-797`); refresh tokens only ever minted after the factor passes (`login_user:362-363`, `finish_assertion:1161`); cold-login `mfa_locked` rendered (`apps/web/src/app/(auth)/login/page.tsx:173-192`).
6. **RLS** — see inventory; `core.current_user_id()` is `NULLIF(current_setting(...,''), '')::uuid` so `user_context`'s empty-string restore is safe (`database_schema.sql:192-199`, `common/tenant_context.py:85-104`).
7. **Audit** — all MFA words in both the CHECK vocabulary and the `append_event` whitelist; DB-trail redaction at `database_schema.sql:3291-3313`.
8. **Management commands** — `mfa_reseal_devices.py:107-137,163-193` and `mfa_unlock_totp_device.py:129-135,172-180` read and write under `user_context()`; audit row critical.
9. **Frontend** — `mfa-card.tsx` state-only (`:189-226`), shown-once with copy/`.txt` download; no storage/console use in any MFA component.
10. **Status endpoint** — `views/auth.py:894-929`, `IsAuthenticated`, caller-scoped.

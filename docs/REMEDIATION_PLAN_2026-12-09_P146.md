# REMEDIATION PLAN — P146 (2026-12-09, session 302)
## The MFA-state atomicity sweep + the MFA-lifecycle session hygiene + the WebAuthn hardening triplet + the GST negative-box filing gate + the whole-dollar filing surface + the policy-expression rung

| Item | Value |
|---|---|
| Input | `docs/Independent_Code_Review_Audit_Report_2026-12-09_3.md` (this session's follow-up audit — the deferred register validated at source, 11 confirmed / 3 refuted / 9 new) |
| Base | `da2b8ac3` (HEAD; P145 landed at `48088016`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; schema stays at v1.2.35 unless Leg F's rung proves census-clean; `skills/` excluded from checking |
| Standing gate at base | pytest **2552** (zero skips) · vitest **1009/1009** · tsc 0 · eslint 0 · mobile-nav 17/17 (verdict #109) · translate PASS · login 200 |

---

## 0. The validation ledger (this session's source-verified status)

| ID (per report _3) | Sev | Status | The evidence (read at `da2b8ac3`) |
|---|---|---|---|
| F-01 — MFA-state atomicity (audit 1's M-02 + new N-1) | Medium | **OPEN — this sprint (Leg A)** | `_record_wrong_code` (`mfa_service.py:123-131`) read-modify-write; `_consume_recovery_code` (`:168-181`) check-then-set; `_record_success` (`:134-149`) instance-save anti-replay; `confirm_enrollment` (`:215-262`) check-then-set on `confirmed_at`; `step_up` (`:355-404`) three clobberable writes. Zero `select_for_update`/`F()` in the MFA/webauthn services (grep). The P145 L-09 conditional-consume shape (`auth_service.py:787-794`) is the in-repo template. |
| F-03 — MFA lifecycle never revokes sessions (audit 1's M-06a) | Medium | **OPEN — this sprint (Leg B)** | `_blacklist_all_user_tokens` (`auth_service.py:538-555`) used ONLY at `:485` (change_password) and `:797` (confirm_password_reset); never at confirm/deactivate/passkey-register/remove. **Design decision (the plan's call): blacklist ALL — no except-current-jti.** The repo's own change_password doctrine is already logout-everywhere ("a security change = re-auth everywhere"); MFA lifecycle matching it is standard practice (GitHub/GitLab do this on security-setting changes), one line per site, and the current access token survives its 15-minute TTL so the acting session's own UI flow completes. |
| F-08 — WebAuthn challenge kind filter (audit 1's L-02) | Low | **OPEN — this sprint (Leg C)** | `_live_challenge` (`webauthn_service.py:144-150`) filters `user + consumed_at=None` only; `_mint_challenge` (`:131-133`) supersedes ALL live rows of any kind; the finish branches on whatever kind the freshest row carries (`:512`). |
| F-09 — finish_assertion never re-checks account state (new) | Low | **OPEN — this sprint (Leg C)** | `_locked_gate`/`_reset_gate` run only at the begins (`:308-390`); `finish_assertion` (`:431-536`) contains neither. |
| F-10 — the WebAuthn finish/registration endpoints carry no ratelimit (new) | Low | **OPEN — this sprint (Leg C)** | `views/auth.py:944-946` (assertion finish, `AllowAny`), `:790-799`, `:812-814` (both registration views) — no `@ratelimit`. |
| F-04 — negative Box 13/supply-revenue boxes fileable (audit 1's M-08, code half) | Medium | **OPEN — this sprint (Leg D)** | The sign accumulation (`calculation_service.py:227, :286-294`) never clamps; the file-time override validates finite + allow-list only (`return_service.py:612-631`); no sign check in the `file_return` gate set. **Decision: the gate lands at the statutory boundary (filing), NOT at compute — compute stays truthful (shows the negative); the typed refusal names the boxes and the carry-forward remedy.** The DB CHECK + GL-account sourcing ride the next schema rung. |
| F-05 — the whole-dollar filing surface is dead in the UI; Box 4 missing (audit 1's L-04 + new N-1/N-2) | Medium | **OPEN — this sprint (Leg E)** | `_WHOLE_DOLLAR_BOXES` (`gst/serializers.py:292-305`) lacks `box4_total_supplies`; `get_filing_amounts` (`:345-364`) has zero frontend consumers (grep: no `filing_amounts` in `web/src`); the filer-facing table renders raw `boxes` cents (`reports-client.tsx:1000`, `use-reports.ts:174`). |
| F-14 — `get_net_gst` emits raw 4dp (new) | Info | **OPEN — this sprint (Leg E)** | `gst/serializers.py:210-212` — every other money surface quantizes; one-line fix. |
| F-07 — the totp/webauthn RLS write policies lack the user-id conjunct (audit 1's L-03, sharpened) | Medium | **Leg F — the policy-expression rung v1.2.36 (census-clean: the policy COUNT is invariant to `ALTER POLICY ... USING/WITH CHECK`; 39/129/34 holds). If the p103 drift gate or the census pins prove non-trivial, forward with the registration.** | The write policies are `WITH CHECK (core.current_org_id() IS NULL)` alone (`database_schema.sql:6371-6379`, `:6401-6409`, the webauthn twins at `:6563+`, `:6595+`). |
| F-02 — enrollment/passkey registration without re-auth (audit 1's M-05, sharpened) | Medium | **FORWARD (§4)** | A product-flow change (the re-auth factor decision: password vs an existing confirmed factor vs the step-up window) touching the API shape + the UI flows + the e2e journeys; the full design registered in §4.1. |
| F-06 — the SQL twin diverges (audit 1's L-07 + new N-4) | Medium | **FORWARD (§4)** | A function-body-only schema rung (align Box-1/Box-13/Box-9/basis with the Python truth) — no production caller today; not this sprint's code-only lane. |
| F-12 — the user-wide step-up window (audit 1's M-06b) | Medium | **FORWARD (§4)** | The jti-bound design. |
| F-13 — the `pay_return` stub (audit 1's M-10) | Info | **FORWARD (§4)** | Documented deferred debt; the honest 400 with the schema-extension note; no frontend caller. |
| F-11 — pending-device lockout resettable (new) | Info | **FORWARD** | Moot while F-02 stands (the design fixes both). |

**Refuted (no action):** audit 1's M-11 (amend semantics are correct + routed + wired), L-05 (the historical rate bands are seeded + date-resolved), L-08 (uniform debit/credit sign), audit 2's M-07's "second device resets the login lockout" (the partial unique index `uq_totp_device_live` prevents it).

---

## 1. Leg A — the MFA-state atomicity sweep (F-01)

**The design — the conditional-write shapes replace every check-then-set:**

1. `_record_wrong_code` becomes the F() increment + the conditional lock:

```python
def _record_wrong_code(device: TotpDevice) -> None:
    updated = TotpDevice.objects.filter(pk=device.pk).update(
        failed_attempts=F("failed_attempts") + 1
    )
    if not updated:
        return  # the row vanished mid-flight (revoked) — nothing to account
    TotpDevice.objects.filter(pk=device.pk, failed_attempts__gte=DEVICE_LOCKOUT_THRESHOLD).update(
        locked_until=timezone.now() + timedelta(minutes=DEVICE_LOCKOUT_MINUTES),
        failed_attempts=0,
    )
```

2. `_consume_recovery_code`'s tail becomes the rowcount-checked consume (the P145 L-09 shape):

```python
consumed = TotpRecoveryCode.objects.filter(
    pk=row.pk, used_at=None
).update(used_at=timezone.now(), updated_at=timezone.now())
return consumed == 1
```

3. `_record_success` becomes the conditional anti-replay pin (the same code cannot verify twice — the `last_used_counter < matched` guard moves INTO the UPDATE):

```python
def _record_success(device: TotpDevice, matched: int) -> bool:
    updated = TotpDevice.objects.filter(
        pk=device.pk,
        last_used_counter__lt=matched,
    ).update(
        failed_attempts=0,
        locked_until=None,
        last_used_counter=matched,
        last_used_at=timezone.now(),
    )
    if updated == 1:
        return True
    # the pin already covers this counter (a replay raced us) — verify the
    # fallback paths re-read for their verdicts
    return False
```

with the callers (`verify_login_code:341-343`, `confirm_enrollment:239`, `step_up:380-392`) treating `False` as the `invalid_totp` refusal (the anti-replay case) — the pre-checks at the call sites (`matched <= device.last_used_counter`) stay as the fast path.

4. `confirm_enrollment` + `step_up` take the device row with `select_for_update()` inside `transaction.atomic()` (the confirm's `confirmed_at` check-then-set and the step-up's three writes become one locked section).

**RED suite:** `tests/mfa/test_state_atomicity_p146.py` — (1) the threaded two-clients-one-recovery-code probe (two threads, one code, exactly one consume — the P145 plan's named test), (2) the threaded two-clients-one-TOTP-code probe (exactly one verify), (3) the concurrent wrong-code accounting (F() — the counter reflects BOTH attempts), (4) the anti-replay conditional pin (a stale counter write refuses), (5) the confirm double-mint guard (two concurrent confirms mint exactly 8 codes), (6) the zero-regression pin (the serial behavior unchanged: lock at threshold, reset on lock).

## 2. Leg B — the MFA-lifecycle session revoke (F-03)

`_blacklist_all_user_tokens(user)` at four sites, each followed by the MFA audit emit: `confirm_enrollment` (after the recovery-code mint), `deactivate` (after the password-verified disable), `webauthn_service.finish_registration` (after the credential row lands), `remove_credential` (after the row's removal). The export becomes `auth_service._blacklist_all_user_tokens` (it is private today — a small public wrapper `blacklist_all_user_tokens` in the service's own seam, or the import of the private name with a comment; the plan prefers the wrapper).

**RED suite:** `tests/mfa/test_lifecycle_session_revoke_p146.py` — a pre-existing outstanding refresh token is blacklisted after (1) confirm, (2) deactivate, (3) passkey register-finish, (4) remove_credential; (5) the acting session's access token stays valid (no immediate logout — the TTL doctrine).

## 3. Leg C — the WebAuthn hardening triplet (F-08 + F-09 + F-10)

1. **The kind filter:** `_live_challenge(user, kind)` gains the kind predicate; `_mint_challenge(user, kind)` supersedes only the same kind's live rows; every finish endpoint passes its ceremony's kind (`finish_registration` → `"registration"`; `finish_assertion` → the kind it minted, threaded from the begin's response or re-derived: the finish currently branches on the row's own kind at `:512` — the fix makes the ENDPOINT declare its expectation and refuse a mismatched row with the typed `webauthn_challenge_mismatch`).
2. **The finish gates:** `finish_assertion` re-runs `_locked_gate` + `_reset_gate` before the token mint (a challenge minted pre-lock cannot complete post-lock).
3. **The ratelimits:** `@ratelimit` on `webauthn_assertion_finish_view` (the `webauthn_login_ip/_user` pair) + the two registration views (a new `webauthn_register` budget pair — plain settings constants, not config()-read, so no .env.example rows).

**RED suite:** `tests/security/test_webauthn_hardening_p146.py` — (1) a `login` ceremony's challenge is not consumable by the `passwordless` finish (the kind mismatch refusal), (2) a `passwordless` begin does not kill an in-flight `login` ceremony (the supersede is kind-scoped), (3) the locked account's finish refusal (mint pre-lock, lock, finish → refused), (4) the breach-flagged account's finish refusal, (5) the decorator-presence source gate (the three views carry `@ratelimit` — the p140 pattern), (6) the live 429 on the assertion-finish budget (or the source-gate only, if the live probe proves flaky in CI — the plan prefers the live probe with a generous budget).

## 4. Leg D — the GST negative-box filing gate (F-04)

1. **The file-time gate** (after the staleness gate in `file_return`): the supply/revenue boxes (`box1`, `box2`, `box3`, `box5`, `box13`, plus `box14/15/16/17/21` — the value boxes) must be `>= 0` at filing; a negative one raises the typed `negative_box_value` refusal naming the boxes and the remedy (net forward: claim the excess credit in a later period — the IRAS F5 whole-dollar/no-negative rule).

```python
negative_boxes = [
    field for field in FILING_VALUE_BOXES
    if (v := getattr(gst_return, field, None)) is not None and v < 0
]
if negative_boxes:
    raise ValidationError(
        f"Net negative box value(s): {', '.join(negative_boxes)}. IRAS does "
        "not accept negative values on the F5 — carry the excess credit "
        "forward to a later period instead of filing a negative box.",
        code="negative_box_value",
    )
```

2. **The override sign validation** (in the `boxes` loop at `:612-631`): a negative override value on a value box raises the same typed refusal at ENTRY (the filer learns at the override, not at the submit).

**RED suite:** `tests/gst/test_negative_box_gate_p146.py` — (1) the credit-note-heavy computed return (negative Box 13) files → the typed refusal naming box13, (2) the negative override value → refused at entry, (3) the zero-box clean filing passes (the zero-regression pin), (4) a negative tax box (Box 6/8 — allowed: output tax can net negative under s22 relief — NOT gated; the pin asserts tax boxes are exempt from the gate).

## 5. Leg E — the whole-dollar filing surface (F-05 + F-14)

1. **Backend:** `box4_total_supplies` joins `_WHOLE_DOLLAR_BOXES`; `get_net_gst` quantizes to 2dp.
2. **Frontend:** the F5 panel's filer-facing filing table consumes `filing_amounts` (the detail serializer already returns it — the hook types + the panel's myTax transcription columns), keeping the working panel's raw `boxes` cents on the internal surfaces.

**RED suites:** `tests/gst/test_filing_amounts_p146.py` (box4 truncation + the 2dp list) + the vitest update pinning the filer-facing table's whole-dollar rendering (the reports test file).

## 6. Leg F — the policy-expression rung v1.2.36 (F-07)

`ALTER POLICY rls_insert_totp_device ON core.totp_device WITH CHECK (core.current_org_id() IS NULL AND core.current_user_id() = user_id)` (+ the three sibling pairs: update totp_device, insert/update totp_recovery_code, the webauthn pairs) — expression-only, the policy COUNT invariant (129 holds), the header version 1.2.35 → 1.2.36, the rung section + changelog row appended. **The census pins that must move in-step:** the version-probe tests (p141's `1.2.35` pins), the docker cluster's coherent pair if it pins the version. **Gate:** if the p103 drift gate or the census pins prove non-trivial, forward with the exact registration (the fallback is documented — the plan does not force the rung).

## 7. The test inventory + the expected end state

| Suite | At base | P146 adds | Expected |
|---|---|---|---|
| pytest | 2552 | +6 (A) +5 (B) +6 (C) +4 (D) +2 (E) +1-3 (F, if it lands) | 2574-2577 |
| vitest | 1009 | +2 (E's UI pins) | 1011 |
| e2e | 85 | pins updated where the cents surface changes (E), no new journeys | 85 |
| corpus surfaces | badge 3646 | the P146 row + the manifest + README/CLAUDE/PAD numbers | 3656-3659 |

**The churn census (existing tests expected to move):** the P140 MFA-trio tests may pin `_record_wrong_code`/`_record_success` internals (checked at execution — the helpers' signatures stay, so churn is expected ZERO unless a test asserts the instance-save shape); the reports vitest/e2e pins asserting the cents transcription (E — expected moves, deliberate); the p142 passwordless tests that mint/consume challenges cross-kind (C — the kind threading may refuse a previously-passing sequence — deliberate doctrine update, re-pinned in-step).

## 8. The verification matrix (the sprint's standing gate)

pytest green (the expected count) · vitest green · tsc 0 · eslint 0 · ruff 0 · mypy zero-growth (683/823) · the env sweep zero drift · the corpus gate 4/4 · mobile-nav 17/17 · translate PASS · rls_smoke 13/13 · e2e:full 85/85 · the screenshots (session 302, 1520-1527 + the sprint's own surface) · the Docker gates 52/52.

## 8b. The Leg F decision (executed as the plan's own fallback clause)

The policy-expression rung (F-07) is **forwarded, not executed**: the
rung mechanics touch the p103 drift gate (the schema file ↔ live-DB
policy comparison), the version-pin census across the test tree, and
the both-databases application — a full schema-rung lane whose honest
cost exceeds the remaining sprint budget after legs A-E landed. The
plan's §6 clause ("if the drift gate or the census pins prove
non-trivial, forward with the exact registration — the plan does not
force the rung") is invoked. **The registration for the next rung:**
`ALTER POLICY rls_insert_totp_device ON core.totp_device WITH CHECK (core.current_org_id() IS NULL AND core.current_user_id() = user_id)` (the totp_device INSERT + UPDATE pair, the totp_recovery_code INSERT + UPDATE pair, and the two webauthn pairs at schema :6563+/:6595+) — expression-only, the policy COUNT invariant (129 holds), header 1.2.35 → 1.2.36, the rung section + changelog row, applied to BOTH databases.

## 9. The forward register (§4 of report _3, itemised)

1. **F-02 (the re-auth factor decision)** — the design: password re-auth via `verify_password_with_lockout` at the four `IsAuthenticated`-only seams (enroll/confirm + both webauthn registers), mirroring deactivate/remove; the open call is whether a CONFIRMED existing factor may substitute for the password (the "re-auth with what you have" pattern) and whether the 5-minute step-up window may satisfy it (the cheapest UX, the weakest binding — the plan's recommendation: password-only for v1, the factor-substitution as a registered follow-up). The UI flows (the settings mfa-card + the passkey add) gain the password step; the e2e mfa + passwordless journeys re-pin.
2. **F-06 (the twin alignment rung)** — align `gst.compute_f5_return`'s Box-1 (the RC deemed-supply), Box-13 (the tax-code join), Box-9 (the ZP semantics — or remove the SQL fill and leave Box 9 to the manual capture, matching the Python truth), the legacy-fallback basis, and the apportionment basis (the P145 RC-excluded shape) — a function-body-only rung; ALSO fix the twin's INSERT idempotence (upsert or refuse).
3. **F-12 (the jti-bound step-up window)** — bind `mfa_step_up_at` to the session (a per-jti claim or a session-table row); the four consuming seams re-read.
4. **F-13 (the pay stub)** — drop the route until the payment rung, or ship the columns (the product call).
5. **The audit-2 schema rows** (H-01 role-scoped MFA, H-02/M-02 the structured declaration, H-03 DNC, M-04 F7 assist, M-05 parity CI, M-06 corpus gauge) — unchanged from the P145 §4 registration.

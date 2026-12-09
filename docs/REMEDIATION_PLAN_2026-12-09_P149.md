# REMEDIATION PLAN — P149 (2026-12-09, session 308)
## The payment rung (F-13's completion) + the sid-bound step-up window (F-12) — one schema rung v1.2.38

| Item | Value |
|---|---|
| Input | The P148 plan's §3 forward register + audit report _3 (`docs/Independent_Code_Review_Audit_Report_2026-12-09_3.md`); this session's fresh source validation below |
| Base | `77adac29` (the user's session-307 record; P148 landed at `e2d517ca`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking |
| Standing gate at base | pytest **2615** · vitest **1009/1009** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (681) · e2e **85/85** · rls_smoke 13/13 · mobile-nav 17/17 (verdict #109) · translate PASS · the corpus gate 4/4 (manifest 2615/1009/85, badge 3709) |

---

## 0. The validation ledger (this session's source-verified status)

| ID | Sev | Status | The evidence (re-read at `77adac29`) |
|---|---|---|---|
| **The payment rung** (F-13's registered completion — "ship the columns"; audit 1's M-10) | Medium | **OPEN — this sprint (Leg A)** | The P148 drop removed the whole stub family (the URL + `GSTReturnPayView` + `GSTReturnPaymentSerializer` + the service method) — the 2-test removal pin (`tests/gst/test_pay_stub_dropped_p148.py`) holds the family gone. `gst.return` has NO payment columns (the model `apps/core/models/gst_return.py` — only the boxes + the attribution block + `computed_at`/`filed_at`-family stamps); the status vocabulary is DRAFT/COMPUTED/REVIEWED/FILED/AMENDED (`:21-27`). The audit writes are DB-trigger-based (no service-level audit calls — the covered-table triggers do it). **The design (the registered product call): ship the columns — `paid_at TIMESTAMPTZ`, `payment_amount NUMERIC(19,4)`, `payment_reference VARCHAR(100)` on `gst.return`; the service restores at the dropped path under the `file_return` template (`select_for_update` + the typed gates); the one-shot semantics (a second payment → the typed 409); only a FILED/AMENDED return is payable; the step-up gate rides the same seam discipline (scope `"gst_payment"`). The route + serializer + view restore; the detail serializer gains the payment fields; the P148 removal pin is REPLACED by the arrival suite (its own docstring says "the payment rung's tests return with the real rung").** |
| **F-12** — the user-wide step-up window (audit 1's M-06b, audit _3's F-12) | Medium | **OPEN — this sprint (Leg B)** | `app_user.mfa_step_up_at` (`app_user.py:136-144`) is written by BOTH factor paths (`mfa_service.py:482`, `webauthn_service.py:530`-ish) and read by `require_step_up` (`mfa_service.py:493-545`) which ALSO reads the P137 device-row stamp ("whichever is fresher"); four seams consume it (filing `return_service.py:517`, banking payments `payment_service.py:627`, the audit export `audit_log.py:163`, role grants `membership_service.py:370`). **Any session's step-up opens the window for EVERY session of that user; the device-row stamp is the same cross-session vector (it cannot be token-bound — no column).** The rotation plumbing ALREADY preserves custom claims across refresh rotation (`auth_service.py:325-345` copies the org claims to the successor), and SimpleJWT's `refresh.access_token` copies all claims except `no_copy_claims` (verified at the installed library source, `tokens.py:393-407`) — **the sid design is cheap here: a `sid` (session-lineage id, uuid4 hex) minted once per login lineage, preserved by rotation, inherited by every access token.** The gate binds the stamp to the sid: `mfa_step_up_at` + a new `mfa_step_up_sid` column; the step-up writes both; `require_step_up(user_id, scope, sid)` passes only when the stamp is fresh AND `mfa_step_up_sid == sid`. The device-row stamp RETIRES as a gate source (kept as the diagnostic write); a sid-less caller (a token without the claim — pre-change lineage) always REFUSES (fail-closed: an unbindable window is no window; the re-login is the remedy, documented in the typed refusal). The mint point: `generate_tokens` (`auth_service.py:230-246`) — the single non-test `RefreshToken.for_user` site; every login path funnels through it. |
| Audit 2's schema-carrying rows (H-01, H-02/M-02, H-03, M-04, M-05, M-06) | — | **FORWARD (§3)** | Feature-shaped (the role-scoped MFA enforcement, the structured declaration, the parity CI pair, the corpus gauge) — not this sprint's lane; both P149 legs close registered rung-shaped items instead. |
| F-14 (the 4dp net-GST leak) | Info | **CLOSED (P146)** | `serializers.py:210-215` already carries the P146/F-14 quantize — re-verified at this base; no action. |

---

## 1. Leg A — the payment rung (schema v1.2.38, the gst.return payment columns)

1. **The schema:** `gst.return` gains `paid_at TIMESTAMPTZ NULL`, `payment_amount NUMERIC(19,4) NULL`, `payment_reference VARCHAR(100) NULL` — column-only (the census UNCHANGED at 39/129/34; the rung section + the changelog row + the ladder row; both databases).
2. **The model + serializer surfaces:** the three fields on `GSTReturn`; the detail serializer exposes them (read); the list stays lean.
3. **The service** `pay_return(org_id, return_id, actor, payment_date, payment_amount, payment_reference)`: the `file_return` template — `select_for_update`, the step-up gate (`scope="gst_payment"`, AFTER the row lock), the FILED/AMENDED gate, the one-shot gate (`paid_at IS NULL`), the amount > 0, the conditional `UPDATE ... WHERE paid_at IS NULL` (the lost-update-safe write), the typed refusals with the remedy in every message.
4. **The route family restored:** the URL (`returns/<uuid:return_id>/pay/`), the view (`GSTReturnPayView` — the org-member + can_file_gst permission set, the wrap_response), the serializer (`GSTReturnPaymentSerializer`: the date + the positive amount + the reference ≤ 100 chars).
5. **The tests:** the arrival suite REPLACES the P148 removal pin (that file's own contract: "the payment rung's tests return with the real rung") — the FILED-payment happy path (the row stamped + the 200), the non-FILED refusal, the one-shot refusal, the amount gate, the audit trigger row (the covered-table trigger writes it), the route-presence pin.

## 2. Leg B — the sid-bound step-up window (schema v1.2.38, the app_user sid column)

1. **The schema:** `core.app_user` gains `mfa_step_up_sid VARCHAR(32) NULL` — column-only, the same rung.
2. **The mint:** `generate_tokens` sets `refresh["sid"] = uuid4().hex` beside the org claims (every login lineage: the password, passwordless, and MFA-completion paths all funnel here).
3. **The rotation:** the successor copy gains the sid (beside `default_org_id`/`default_org_name`) — the window survives a mid-session refresh.
4. **The step-up writers:** `mfa_service.step_up` + the webauthn step-up path gain the sid param; both write the stamp + the sid atomically.
5. **The gate:** `require_step_up(user_id, scope, sid)` — the ONLY freshness source is the user-level stamp, and it passes only when `mfa_step_up_sid == sid`; the device-row stamp retires from the gate (the diagnostic write stays); `sid=None` always refuses (the fail-closed typed 403 names the re-login remedy).
6. **The four seams:** the filing (`return_service.py:517`), the banking payments (`payment_service.py:627`), the audit export (`audit_log.py:163`), the role grants (`membership_service.py:370`) — each service/view gains the sid param threaded from the view's `request.auth.get("sid")`; the callers' source gate pins the threading.
7. **The tests:** the cross-session isolation (A steps up → B refuses — RED today), the same-session pass, the rotation survival (the step-up survives the token rotation — the sid design's whole point), the device-row retirement (a fresh device stamp alone refuses — RED today), the sid-less fail-closed (RED today), the mint/rotation/seam source gates, the column pin.

## 3. Forward (registered, not executed)

1. **Audit 2's schema-carrying rows** — H-01 (role-scoped MFA enforcement), H-02/M-02 (the structured declaration), H-03 (DNC parity CI), M-04 (F7 assist), M-05 (parity CI), M-06 (the corpus gauge).
2. **The payment UX** — the web surface for the payment recording (the filed-return card's payment panel) if the product wants it; the API is the P149 surface.

## 4. The verification matrix (the sprint's standing gate)

pytest green (2615 − 2 the removal pin + ~6 the arrival + ~7 the sid suite ≈ **2626**) · vitest 1009/1009 (no frontend change) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK · the corpus gate 4/4 (the manifest + badge surfaces) · e2e:full 85/85 (the MFA specs ride the sid automatically — the fresh logins mint it) · rls_smoke 13/13 · the mobile-nav 17/17 + translate probes · the screenshots (session 308: the canonical 8 at **1568-1575** + the sprint's own surface **1576**) · the API guide **3.82.0** (the pay route restored with the real semantics) · both posters · `docs/session_308.md` + the worklog entry.

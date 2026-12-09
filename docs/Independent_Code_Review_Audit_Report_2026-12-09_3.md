# LedgerSG — Code Review & Compliance Audit Report (3rd in the series — the post-P145 follow-up)
### Focus: MFA (TOTP + WebAuthn) and GST F5 return implementation — the deferred register validated at source

| Item | Value |
|---|---|
| Repository | `https://github.com/nordeim/ledgersg` (local workspace `/home/z/my-project/ledgersg`) |
| Commit audited | `da2b8ac3` (HEAD; P145 landed at `48088016`) |
| Mode | **C — Audit / Review** (findings validated at source; the remediation of the code-only subset follows as P146 per the standing cycle) |
| Stack | Django 6.0.10 + DRF + PostgreSQL (SQL-first, RLS) backend; Next.js 16 / React 19 frontend |
| Skills applied (from `skills/skills-catalog.md`) | `code-review-and-audit` (tiered pipeline, severity matrix, report format), `security-and-hardening`, `verification-and-review-protocol` (evidence-before-claims) |
| Inputs | `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `docs/session_300.md` + `docs/session_301.md` (the P145 records), `docs/REMEDIATION_PLAN_2026-12-09_P145.md` (§4 forward register), the two prior 2026-12-09 audit reports |
| Method | Full reads of the MFA stack (`mfa_service.py`, `auth_service.py`, `webauthn_service.py`, the auth views/serializers, the RLS policies) and the GST stack (`return_service.py`, `calculation_service.py`, the GST serializers/views, `database_schema.sql` DDL + the `gst.compute_f5_return` SQL twin) at HEAD; every deferred finding re-validated with fresh-eyes evidence; a fresh-eye hunt for new findings on both surfaces |
| Environment | The live dev stack (PG 17 rootless, Redis, backend `:8000`, web `:3000`); standing baselines reproduced before the audit: pytest **2552**, vitest **1009/1009**, tsc 0, mobile-nav probe **17/17** (verdict #109 — no TailwindCSS v4 bug), translate probe PASS |

> **Confidence legend:** **Verified** = executed/observed here · **Reasoned** = inferred from code, not executed · **Assumed** = depends on a stated assumption. All file:line quotes below were read at source at `da2b8ac3` this session.

---

## 1. Executive summary

**Overall verdict:** the P145 remediation landed correctly (every P145 row re-verified at source below), and the deferred register holds no hidden Critical or High severity material. This follow-up audit re-validated the **MFA and GST** deferred findings at source: **11 confirmed, 3 refuted** (three of the deferred claims do not survive scrutiny — good news, each with the evidence), and the fresh-eye hunt found **9 new findings, all Medium or below**. The codebase remains unusually mature; the open material is second-order hardening (concurrency atomicity in the MFA state machine, MFA-lifecycle session hygiene, RLS write-policy narrowing) and GST presentation correctness (negative boxes, whole-dollar filing surface, the SQL twin's drift from the Python truth).

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| High | 0 | — (P145 closed the four Highs; verified below) |
| Medium | 7 | F-01 … F-07 (the confirmed deferred: M-02, M-05, M-06, L-03's write half, M-08, L-07; plus new N-1) |
| Low | 6 | F-08 … F-13 (L-02, L-04+N-1/N-2, new N-2, N-3, twin idempotence) |
| Informational | 3 | F-14 … F-16 (N-4, N-5, M-10 as documented debt) |

**The five things to fix first (the P146 register)**

1. **F-01 — the MFA state machine is non-atomic at five seams** (the wrong-code counter, the recovery-code consume, the anti-replay pin, the confirm mint, the step-up writes): two concurrent requests can consume one single-use recovery code twice, verify one TOTP code twice, or halve the effective 5-strike lockout. The repo already proved the conditional-consume fix shape in P145 (L-09's reset tokens).
2. **F-02 — a stolen token can plant a permanent passkey** (the WebAuthn register pair carries no password re-auth — the sharpened variant of audit 1's M-05; the TOTP enroll/confirm pair has the same hole and hands the raw secret back).
3. **F-03 — arming/disarming MFA never revokes existing sessions** (`_blacklist_all_user_tokens` exists, is used by change-password and password-reset, and is called by no MFA lifecycle event — an attacker holding a refresh token keeps rotating sessions right through the user's MFA arming).
4. **F-04 — a negative Box 13 (and negative Boxes 1/2/3/5) is computable, storable and fileable today** — IRAS does not accept negative box values on the F5; the excess credit must be carried forward, not filed negative.
5. **F-05 — the filer-facing whole-dollar surface exists but is dead code in the frontend** (`filing_amounts` truncates correctly for 10 boxes but no UI consumes it; the user transcribes cents into myTax), and Box 4 is missing from the truncation set.

---

## 2. What P145 verified-closed (re-validated at source this session)

| Prior ID | The fix | Re-verified at HEAD |
|---|---|---|
| audit 1's H-01 | RC-excluded apportionment/De Minimis basis | `return_service.py:347-357` (the P145 basis construction); the P120 expectations now IRAS-correct |
| audit 1's H-02 | The filing-gate triplet (no-DRAFT, open-period, stale-computation) | `return_service.py:507-561` — all three gates present, under `select_for_update` (`:491-495`) |
| audit 1's H-03 (disclosure half) | The filing-confirmation dialog + the myTax boundary copy | `use-reports.ts` + `reports-client.tsx` (the dialog); DEPLOYMENT/API-guide rows landed |
| audit 1's H-04 | WebAuthn counter-0 rule | `webauthn_service.py:462-470` (the spec-correct guard) |
| audit 1's M-03 | The shared lockout verifier at 4 seams + ratelimits on both views | `verify_password_with_lockout` + the two `@ratelimit` decorators |
| audit 1's L-01 + audit 2's M-01 | 128-bit recovery codes, `compare_digest`, normalisation | `mfa_service.py:250` (`token_hex(16)`); the login input `maxLength={32}` |
| audit 1's L-09 | Conditional reset-token consume | `auth_service.py:787-794` (rowcount-checked) — **the fix shape F-01 reuses** |

**Standing positive controls re-run this session (do not regress):** pytest 2552 (zero skips), vitest 1009/1009, tsc 0, mobile-nav 17/17 (verdict #109), translate probe PASS, login 200 on the live stack.

---

## 3. Findings (ordered by severity)

### F-01 — MFA-state atomicity: five non-atomic seams (audit 1's M-02, extended; + new: the anti-replay race) — **Medium · Verified at source**

**Location:** `apps/backend/apps/core/services/mfa_service.py` (`:123-131`, `:134-149`, `:168-181`, `:215-262`, `:315-343`, `:355-404`)

**Evidence (quoted at source):**
- `_record_wrong_code` (`:123-131`): `device.failed_attempts += 1` on an instance fetched with a plain `.first()` (`:56`) — read-modify-write; two concurrent wrong codes both read 0 and both write 1 (one increment lost → the effective 5-strike lockout inflates).
- `_consume_recovery_code` (`:168-181`): filter `used_at=None` → `.first()` → `row.used_at = now(); row.save()` — check-then-set; two concurrent logins presenting the same code both pass the filter (single-use broken under race).
- `_record_success` (`:134-149`): instance-save on `last_used_counter` — two concurrent requests presenting the SAME TOTP code both read the pin before either writes (**the anti-replay guarantee documented at `:14-16` is only serially effective**).
- `confirm_enrollment` (`:215-262`): check-then-set on `confirmed_at` (`:226-230` read, `:240-241` write) — two concurrent confirms with the same code both pass anti-replay (`:237-238`) → both mint 8 recovery codes (16 rows) + two MFA_ENABLED audits.
- `step_up` (`:355-404`): three separate non-atomic writes (`:380-392`, `:396`).

**Impact:** the lockout can be raced to accept more wrong codes; a single-use recovery code can be consumed twice; one TOTP code can verify twice concurrently (replay inside its 90-second window). Grep confirms zero `select_for_update`/`F()` uses across the MFA/WebAuthn services today.

**Fix (the P145 L-09 shape, applied to the MFA machine):** `F()`-increment the wrong-code counter; conditional `UPDATE ... WHERE used_at IS NULL` (rowcount==1) for the recovery-code consume; conditional `UPDATE ... WHERE last_used_counter < matched` for the anti-replay pin; `select_for_update()` on the device row inside `transaction.atomic()` for confirm/step-up; plus a threaded two-clients-one-code regression test.

### F-02 — Enrollment and passkey registration carry no password re-auth; the enroll response hands back the raw secret (audit 1's M-05, sharpened) — **Medium (High impact conditional on token theft) · Verified at source**

**Location:** `apps/backend/apps/core/views/auth.py:633-636` (enroll), `:664-666` (confirm), `:790-836` (both WebAuthn register endpoints); `mfa_service.py:190-262`, `webauthn_service.py:207-246`

**Evidence:** all four endpoints are `IsAuthenticated`-only (the two register views plus ratelimits, nothing else); the confirm serializer (`serializers/auth.py:60-66`) carries only `code`; `begin_enrollment` returns `{"secret": secret, "provisioning_uri": uri}` (`mfa_service.py:212`); the deactivate path DOES require the password (`views/auth.py:694-696` → `mfa_service.py:276-281`) — the asymmetry proves the seam is known.

**Impact:** a stolen access token (30-minute TTL) can (a) read the TOTP secret and confirm it — arming an attacker-controlled second factor, and (b) register an **attacker passkey — converting temporary token theft into permanent passwordless access that survives a password rotation**. The TOTP variant also bricks the victim's login until they deactivate with their password (a denial-of-service at minimum).

**Fix:** require password re-auth via `verify_password_with_lockout` at the four seams (mirroring deactivate/remove), with the re-auth factor decision (password vs an existing confirmed factor) registered as the open product call.

### F-03 — The MFA lifecycle never revokes existing sessions (audit 1's M-06a) — **Medium · Verified at source**

**Location:** `apps/backend/apps/core/services/auth_service.py:538-555` (the helper), used only at `:485` (change_password) and `:797` (confirm_password_reset)

**Evidence:** `_blacklist_all_user_tokens` blacklists every `OutstandingToken` for a user; `confirm_enrollment`, `deactivate` (`mfa_service.py:215-295`), and `finish_registration`/`remove_credential` (`webauthn_service.py:207-246, 558-583`) never call it.

**Impact:** an attacker holding a refresh token when the user arms MFA (or strips it) keeps rotating sessions indefinitely — the MFA lifecycle never evicts them. (The converse is also true: disarming MFA does not clear the user's own stale sessions.)

**Fix:** call the helper at all four lifecycle events, blacklisting **all tokens except the current session's jti** (the acting session must survive its own ceremony) — the except-current-jti variant is the one design decision to make explicit.

### F-04 — Negative Box 13 / negative supply-revenue boxes are computable, storable and fileable (audit 1's M-08, the code half) — **Medium (regulatory) · Verified at source**

**Location:** `apps/backend/apps/gst/services/calculation_service.py:227, :286-294` (the sign + accumulation); `return_service.py:292, :612-631` (storage + the override allow-list); `serializers.py:547` (`DictField` — no sign validator); `database_schema.sql:772-808` (every box `NUMERIC(19,4)` with **no** non-negative CHECK)

**Evidence:** a credit-note-heavy quarter drives Box 13 (and Boxes 1/2/3/5) negative through the compute path (`sign` = −1 applied to `amount` and `gst_amount`; no clamp anywhere); the file-time `boxes` override accepts `{"box13_total_revenue": "-5"}` (finite + allow-listed key only); nothing in `file_return`'s gate set checks box signs. The web UI is not the entry surface (its file mutation sends only `filing_reference` — `use-reports.ts:268-273`), so the override path is API-only.

**Impact:** IRAS does not accept negative values on the F5 — the excess credit must be carried forward or claimed in a later period. A filer following the tool's numbers transcribes a negative box into myTax and has the return rejected (or worse, files a wrong self-assessment).

**Fix:** a file-time typed refusal on negative supply/revenue boxes (the staleness-gate shape: name the boxes, state the carry-forward remedy) + sign validation on the file-time override. The DB CHECK (status-gated) and the GL-account sourcing ride the next schema rung. **Decision registered:** compute stays truthful (it shows the negative) — the gate belongs at the statutory-boundary (filing), not at the arithmetic.

### F-05 — The whole-dollar filing surface is dead code in the frontend, and Box 4 is missing from it (audit 1's L-04 + new N-1/N-2) — **Medium (regulatory presentation) · Verified at source**

**Location:** `apps/backend/apps/gst/serializers.py:292-305` (`_WHOLE_DOLLAR_BOXES` — lacks `box4_total_supplies`), `:345-364` (`get_filing_amounts`); the frontend renders raw `boxes` cents (`reports-client.tsx:1000`; `use-reports.ts:174`) — zero grep hits for `filing_amounts` in `web/src`

**Evidence:** `filing_amounts` truncates the 10 value boxes (1,2,3,5,13,14,15,16,17,21) toward zero — but omits Box 4 (a value box presented in cents next to truncated components), and no consumer exists: the filer-facing UI transcribes cents into myTax.

**Impact:** the myTax transcription surface (the P145 dialog's whole point) shows cents where IRAS wants whole dollars — and Box 4 inconsistently. The backend already solved this; the frontend never wired it.

**Fix:** add Box 4 to the set; wire the filer-facing table to `filing_amounts` (keeping raw `boxes` on the working panel); update the e2e/vitest pins that assert the cents surface.

### F-06 — The SQL twin `gst.compute_f5_return` diverges from the Python truth on four boxes and the apportionment basis (audit 1's L-07, extended by new N-4) — **Medium · Verified at source**

**Location:** `database_schema.sql:2124-2433` (the twin) vs `calculation_service.py:228-321` + `return_service.py:347-357` (the Python truth)

**Evidence (the divergences):** Box 1 — Python adds RC value to Boxes 1/6/8 (the P95 deemed-supply rule, `:313-321`); the SQL Box-1 query sums only the tax-code-mapped sales (`:2124-2142`). Box 13 — Python counts only supply-box 1/2/3 lines (INNER JOIN `gst.tax_code`, `:234-236`); SQL sums all sales lines including out-of-scope (`:2346-2362`). Box 9 — SQL fills it from `ZP` purchases (`:2321-2331`); Python never does. The apportionment/De Minimis basis — Python is the P145 RC-excluded basis; SQL is the pre-P145 `v_box1 + v_box2` (`:2291`, `:2311`). The legacy fallback — Python `COALESCE(NULLIF(base_line_amount,0), line_amount)`; SQL reads `base_line_amount` raw. **No production caller** — only three test files invoke the twin. New: the twin **INSERTs** a return row per call (`:2383-2433`) — a second call for the same period trips the UNIQUE (`:873`) (idempotence, Low).

**Impact:** the codebase carries two statutory computations that disagree; the "two truths, one basis" doctrine (`calculation_service.py:160-161`) is broken for any operator/migration that invokes the SQL function. Low immediate risk (no production caller), High confusion risk.

**Fix:** single-source the compute (align the twin's Box-1/Box-13/Box-9/basis semantics with the Python truth — a function-body-only schema rung, census unchanged), or delete the twin (a census-moving rung). Registered for the next rung, not P146 (code-only sprint discipline).

### F-07 — The totp/webauthn RLS write policies allow ANY org-less connection to write ANY user's rows (audit 1's L-03, the sharpened half) — **Medium (defense-in-depth) · Verified at source**

**Location:** `database_schema.sql:6371-6379` (totp_device), `:6401-6409` (totp_recovery_code), the webauthn twins (`:6563+`, `:6595+`)

**Evidence:** the write policies are `WITH CHECK (core.current_org_id() IS NULL)` **alone** — no user-id conjunct. The middleware sets `current_user_id` but not `current_org_id` on authenticated auth-namespace paths (`common/middleware/tenant_context.py:129-140`), so the service writes pass; but an unauthenticated connection (both NULL) also satisfies the policy — at the RLS layer, any org-less context can INSERT/UPDATE any user's device rows. All current service queries are user-scoped, so this is a weakening of the safety net, not a live hole (the views' permission classes gate first).

**Fix:** `WITH CHECK (core.current_org_id() IS NULL AND core.current_user_id() = user_id)` on the four INSERT/UPDATE policy pairs — a policy-expression-only rung (census unchanged: the policy COUNT does not move).

### F-08 — The WebAuthn challenge lookup does not filter by kind; minting supersedes across ceremonies (audit 1's L-02) — **Low · Verified at source**

`webauthn_service.py:144-150` (`_live_challenge` filters `user + consumed_at=None` only) and `:131-133` (`_mint_challenge` supersedes ALL live rows of any kind) + `:512` (the finish branches on whatever kind the freshest row carries). A `passwordless` begin kills an in-flight `login`/`step_up` ceremony (cross-kind DoS); a challenge minted under one ceremony's gates can be finished under another's endpoint. Bounded impact (the challenge must still be signed by a real credential). Fix: thread the expected kind through `_live_challenge` and each finish endpoint.

### F-09 — `finish_assertion` never re-checks account state (new) — **Low · Verified at source**

`webauthn_service.py:308-390` runs `_locked_gate`/`_reset_gate` only at the begins; `finish_assertion` (`:431-536`) contains neither — a challenge minted inside its 120-second TTL before the account locks or breach-flags can still be finished into a full JWT pair. Fix: re-run both gates at the finish, before `generate_tokens`.

### F-10 — The WebAuthn finish + registration endpoints carry no rate limits (new) — **Low · Verified at source**

`views/auth.py:944-946` (assertion finish, `AllowAny`, no `@ratelimit`) and `:790-799`, `:812-814` (both registration endpoints) — while every begin has a budget. Signature verification bounds brute force; the unthrottled surface is the error-shape oracle. Fix: the `webauthn_login_ip/_user` pair on the finish + a registration budget.

### F-11 — The pending-device lockout is resettable by re-enrollment (new) — **Informational · Verified at source**

`begin_enrollment` (`mfa_service.py:203-210`) revokes a pending predecessor and creates a fresh row with `failed_attempts=0`. Moot in practice while F-02 stands (the enroll response hands the secret to the token holder anyway). The LOGIN-path lockout is NOT resettable this way (a confirmed device cannot be replaced — `mfa_service.py:196-202` + the `uq_totp_device_live` partial unique index at `database_schema.sql:6330-6332`).

### F-12 — The user-wide step-up window (audit 1's M-06b) — **Medium, forwarded with the design · Verified at source**

`app_user.py:136-144` (the single `mfa_step_up_at` stamp), written by both factor paths (`mfa_service.py:396`, `webauthn_service.py:530`), consumed at four seams (filing, payments, audit export, role grants) — any session's step-up opens the 5-minute window for every session of that user. The fix (jti-bound window) is a design decision (which jti claim to bind; refresh-rotation interplay) — registered, not executed this sprint.

### F-13 — The `pay_return` stub raises unconditionally on a registered route (audit 1's M-10) — **Informational (documented deferred debt) · Verified at source**

`return_service.py:885-910` (the typed refusal names the schema extension), route `urls.py:47`, serializer `serializers.py:560-565`; **no frontend caller** (grep: no `returnPay` in `web/src` — the UI never exposes it). The 400 is the documented honest behavior. Recommendation: drop the route until the payment-tracking rung lands, or ship the columns — a product call, registered.

### F-14 — `GSTReturnListSerializer.get_net_gst` emits raw 4dp (new) — **Informational · Verified at source**

`serializers.py:210-212` — every other money surface quantizes to 2dp; this one leaks the stored 4dp. One-line fix, rides the P146 filing-surface leg.

### Refuted this session (the deferred claims that do NOT survive scrutiny — evidence preserved)

| Claim | Verdict | Evidence |
|---|---|---|
| audit 1's **M-11** — FILED returns can be re-filed / amend semantics undocumented | **REFUTED** | `FILEABLE_STATUSES = {COMPUTED, REVIEWED}` (`return_service.py:59`) + the file gate (`:507-513`); `amend_return` (`:698-728`) + `request_f7` (`:731-793`) exist, are routed (`urls.py:39`), wired in the UI, and documented; the immutability gate on recomputation is explicit (`:261-266`, "the filed return is the statutory record") |
| audit 1's **L-05** — the 9% rate is hardcoded with no historical handling; pre-2024 periods compute wrong | **REFUTED** | The F5 boxes read the per-line stamped `base_gst_amount`; the rate is date-resolved per document with a fail-closed effective-window check (`document_service.py:465-480`), and the historical bands ARE seeded (8% 2023, 7% 2007-2022 — `database_schema.sql:3887-3923` + every positive-rate code) |
| audit 1's **L-08** — debit-note sign inconsistency | **REFUTED** | One uniform sign column (`calculation_service.py:227`) — debit +1 / credit −1 applied identically to amount and GST on both sides; the SQL twin mirrors it |
| audit 2's **M-07** (the sharpened half) — "a second device resets the login lockout" | **REFUTED** | A confirmed device cannot be replaced (`mfa_service.py:196-202`); the partial unique index `uq_totp_device_live` (`schema:6330-6332`) enforces one live row per user |

---

## 4. MFA control matrix (the state at HEAD, post-P145)

| Control | State | Reference |
|---|---|---|
| TOTP secret sealing (Fernet) | ✅ | `mfa_crypto.py`, the E098 boot gate |
| TOTP verification before activation | ✅ | `confirm_enrollment` verifies (`:233-239`) then activates (`:240-241`) |
| ±1-step window (90s acceptance) | ✅ | `mfa_service.py:100` |
| Anti-replay pin | ⚠️ serially effective only (F-01) | `:341-343` + `:134-149` |
| Recovery codes 128-bit, single-use, compare_digest | ✅ (P145) | `:250` |
| Recovery-code login throttled | ✅ shares the login budgets + the device counter | `config/settings/base.py:362-364`, `mfa_service.py:336-339` |
| Device-scoped 5×/15-min lockout | ⚠️ raceable (F-01) | `:123-131` |
| Deactivate requires password + lockout-aware | ✅ (P145) | `mfa_service.py:276-281` |
| Enrollment re-auth | ❌ (F-02) | the four `IsAuthenticated`-only endpoints |
| MFA lifecycle session revoke | ❌ (F-03) | the unused helper |
| WebAuthn counter-0 spec rule | ✅ (P145) | `webauthn_service.py:462-470` |
| WebAuthn challenge kind isolation | ❌ (F-08) | `:144-150` |
| Finish-path state re-checks | ❌ (F-09) | `:431-536` |
| Finish/registration rate limits | ❌ (F-10) | the three unthrottled views |
| RLS on the MFA tables | ⚠️ write policies too broad (F-07) | `schema:6371-6409`, `:6563+` |

## 5. GST F5 conformance matrix (the state at HEAD, post-P145)

| IRAS rule | State | Reference |
|---|---|---|
| RC value excluded from the ratio/De Minimis basis | ✅ (P145) | `return_service.py:347-357` |
| Apportionment % rounded to a whole number (HALF_UP) | ✅ | `calculation_service.py:383-389`; DB `0..100` CHECK |
| No negative box values filed | ❌ (F-04) | the five negative-reachable boxes |
| Whole-dollar value boxes | ⚠️ backend only, dead in UI; Box 4 missing (F-05) | `serializers.py:292-364` |
| Historical rate correctness | ✅ (refuted L-05) | the date-resolved rate + the seeded bands |
| Filed-period immutability | ✅ | the service gates + the DB period-lock trigger |
| The filing disclosure (LedgerSG does not submit to IRAS) | ✅ (P145) | the dialog + the docs rows |
| Single statutory truth | ⚠️ the SQL twin diverges (F-06) | the four boxes + the basis |

---

## 6. The recommended P146 order (TDD, code-only legs + the one policy rung)

1. **Leg A — the MFA-state atomicity sweep** (F-01): F() counters, conditional consumes, `select_for_update`, the threaded two-clients-one-code test.
2. **Leg B — the MFA-lifecycle session revoke** (F-03): the except-current-jti blacklist at all four lifecycle events.
3. **Leg C — the WebAuthn hardening triplet** (F-08 + F-09 + F-10): kind-filtered challenges, finish-path gates, the three missing rate limits.
4. **Leg D — the negative-box filing gate** (F-04): the typed refusal + the override sign validation.
5. **Leg E — the whole-dollar filing surface** (F-05 + F-14): Box 4 into the set; the filer-facing UI consumes `filing_amounts`; the 2dp list quantize.
6. **Leg F — the policy-expression rung** (F-07): the four write-policy pairs gain the user-id conjunct (v1.2.36, policy-only, census unchanged).
7. **Forwarded with designs:** F-02 (the re-auth factor decision), F-06 (the twin alignment rung), F-12 (the jti-bound window), F-13 (the product call on the pay stub), audit 2's schema-carrying rows (H-01/H-02/H-03/M-02/M-04/M-05/M-07).

## 7. Limitations

The audit was static-read + live-stack verified (login, health, the full suites) but did NOT execute the concurrency exploits (the races are established by code reading, not thread probes — the P146 threaded test will execute them). The IRAS box rules cited ride the two prior audits' primary-source fetches plus the repo's own documented citations; no new external fetch was made this session. The `skills/` folder was excluded from checking per the standing instruction.

## 8. Hand-off

This report is the third in the 2026-12-09 series and the direct input to `docs/REMEDIATION_PLAN_2026-12-09_P146.md`. The code-only legs (A-E) execute this session; F (the policy rung) rides the schema-rung ladder if the rung mechanics stay census-clean; the forwarded rows carry their designs in §6.7.

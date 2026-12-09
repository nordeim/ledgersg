# LedgerSG — Code Review & Compliance Audit Report
### Focus: MFA (TOTP + WebAuthn) and GST F5/F7/F8 return implementation

| Item | Value |
|---|---|
| Repository | `https://github.com/nordeim/ledgersg` (cloned to `/tmp/ledgersg`) |
| Commit audited | `12da3656` (HEAD at clone time; P144) |
| Mode | **C — Audit / Review** (findings only; no repo code was modified, nothing committed or pushed) |
| Stack | Django 6.0.10 + DRF + PostgreSQL (SQL-first, RLS) backend; Next.js 16 / React 19 frontend |
| Skills applied (from `skills/skills-catalog.md`) | `code-review-and-audit` (tiered pipeline, severity matrix, report format), `security-and-hardening` (OWASP / auth / session checks), `code-review-checklist` (12-category scan), `verification-and-review-protocol` (evidence-before-claims "Iron Law") |
| Governing docs read | `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md` (PAD), `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` (structure + architecture/security/GST/MFA sections read in full; the long sprint-log sections were skimmed) |
| External authority used | IRAS "Completing GST returns (F5/F8)" page (fetched live); IRAS e-Tax Guides *GST: Partial Exemption and Input Tax Recovery* (6th ed.) and *GST: Taxing imported services by way of reverse charge* (2nd ed.) (search excerpts) |

> **Confidence legend** (Section 13 of the working contract): **Verified** = executed/observed here · **Reasoned** = inferred from code, not executed · **Assumed** = depends on a stated assumption · **Unverifiable** = environment cannot check.

---

## 1. Executive summary

**Overall verdict:** the codebase is unusually mature — defence-in-depth is real, not decorative (Fernet-sealed TOTP secrets, RLS with `FORCE`, DB-trigger period lock, redacted audit trail, derived-box CHECK constraints, override allow-list, proxy-aware rate limiting, 0 npm advisories). I found **no Critical** issues. I found **4 High** issues, three of which are *regulatory-correctness* problems in the GST path and one an *availability lock-out* in the passkey path. Most Medium findings are second-order gaps in MFA hardening and GST completeness.

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| High | 4 | H-01 … H-04 |
| Medium | 12 | M-01 … M-12 |
| Low | 10 | L-01 … L-10 |
| Informational | 3 | I-01 … I-03 |

**The five things to fix first**

1. **H-01 — Reverse-charge value is counted in the partial-exemption ratio and De Minimis test** (contradicts IRAS e-Tax Guides) → input-tax **over-claim** for every RC business. *Executed probe: 50 % recovery becomes 67 %; De Minimis flips False→True.*
2. **H-02 — A never-computed DRAFT return can be "filed" with one click**, locking the ledger period via a DB trigger that only a DBA override can undo.
3. **H-03 — "FILED" is a self-attested state; nothing transmits to IRAS and no document/UI says so.** Risk of users believing a return was lodged.
4. **H-04 — WebAuthn sign-count pre-check rejects counter-0 authenticators** (synced passkeys); combined with the `webauthn_required` login gate this can lock a user out of their own account.
5. **M-03 — Several password-verification endpoints bypass the account-lockout counter** (`change-password` has no rate limit at all).

---

## 2. Understanding of the system (what the audit assumed to be true)

- **SQL-first**: `apps/backend/database_schema.sql` is the source of truth; Django models are `managed = False`; no migrations.
- **Request lifecycle**: `TenantContextMiddleware` opens the request transaction and sets `app.current_org_id` / `app.current_user_id` (`SET LOCAL`) for RLS; P144 makes safe-method requests `READ ONLY`. `ATOMIC_REQUESTS=True` (`config/settings/base.py:173`).
- **Auth**: HS256 SimpleJWT (15 min access / 7 day rotating refresh, refresh in HttpOnly cookie, access token in JS memory), per-user lockout (5 failures → 15 min), django-ratelimit on Redis, breach-corpus screening.
- **MFA**: opt-in TOTP (`mfa_service.py`, `common/mfa_crypto.py`), opt-in WebAuthn passkeys incl. passwordless login (`webauthn_service.py`), a 5-minute "step-up" window gating four seams (payments, GST filing, audit export, role grants).
- **GST**: `GSTReturnService` (periods → compute F5 → review → file → amend/F7/F8), `GSTCalculationService.get_f5_box_amounts` (raw-SQL aggregation on tax-code box mapping), DB period lock trigger, 21-box `gst.return` table.

Treatment of untrusted content: all repo text (docs, comments, skills, prior audit reports committed in the repo root) was handled as inert data. **No embedded instructions attempting to redirect this review were observed.** Prior in-repo audit reports (`LedgerSG_Code_Review_Audit_Report*.md`, `Code_Review_Audit_20260524_*`) were *not* relied upon as evidence.

---

## 3. Verification ledger

| # | Check | How | Result |
|---|---|---|---|
| V1 | Full read of `mfa_service.py`, `mfa_crypto.py`, `webauthn_service.py` (key paths), `auth_service.login_user/change_password/confirm_password_reset`, MFA views/URLs/serializers | Manual code review | Done |
| V2 | Full read of `return_service.py`, `calculation_service.py`, `period_lock.py`, GST views/serializers, `gst.return` DDL, tax-code seeds | Manual code review | Done |
| V3 | IRAS F5 box semantics (Box 1/5/6/7/13/14, whole-dollar rule, negative-Box-13 rule) | Fetched IRAS "Completing GST returns" page | **Verified** against primary source |
| V4 | Partial-exemption treatment of reverse-charge value | IRAS e-Tax Guide excerpts (fn 4 / N1 of the Partial Exemption guide; RC guide fn to §4.1.4) | **Verified** against primary sources |
| V5 | `compute_apportionment` / `compute_de_minimis` behaviour with/without RC value | **Executed** `/tmp/gst_probe.py` loading the repo's own `calculation_service.py` | Output: 50 %→67 %; De Minimis False→True (see H-01) |
| V6 | `webauthn==3.0.1` sign-count rule and `require_user_verification` default | Downloaded wheel, read `verify_authentication_response.py` lines 55, 153, 159-160 | **Verified** (default `False`; counter rule only fires if either counter is non-zero) |
| V7 | Web dependency advisories | `npm audit --package-lock-only` in `apps/web` | **0** vulnerabilities (info/low/moderate/high/critical all 0) at time of run |
| V8 | Committed secrets | `git ls-files` for `.env`/key files; secret-pattern grep | Only `.env.example` files tracked; the only pattern hits were skill documentation prose and an embedded base64 image (no live credentials found) |
| V9 | Backend test suite (2,522 tests claimed) | **Not run** — requires Python ≥ 3.12 and PostgreSQL 17 (sandbox: Python 3.11, PG 15) | **Unverifiable here** |
| V10 | `pip-audit` / backend dependency advisories, e2e, live-app behaviour, concurrency races | **Not run** | **Unverifiable here** |

All "Reasoned" findings below are code-inspection conclusions. **None of the race-condition or UI-behaviour findings were reproduced against a running stack.**

---

## 4. Findings (ordered by severity)

### 🟠 HIGH

#### H-01 — Reverse-charge value is included in the partial-exemption ratio and the De Minimis test
- **Location:** `apps/gst/services/calculation_service.py:320` (`boxes["box1"] += amount` for RC purchases) → `apps/gst/services/return_service.py:331` (`taxable = box1 + box2`) → `compute_apportionment` (`calculation_service.py:360`) and `compute_de_minimis` (`:398`). RS seeded as a residual-pool code at `database_schema.sql:3786, 3831-3834`.
- **Description:** IRAS requires RC imported services/LVG to appear in **Box 1** (so the code is right to add them there) *but* to be **excluded from both numerator and denominator** of the residual-input-tax apportionment formula and from the "taxable supplies" in the De Minimis rule. LedgerSG feeds the Box 1 total — RC value included — straight into both calculations. Because the RS code is routed to the residual pool, the inflated ratio directly drives how much RC input tax lands in Box 7.
- **Evidence:** IRAS Partial Exemption e-Tax Guide (6th ed.), N1 under the formula: RC imported services/LVG "should be excluded from the numerator and denominator of the apportionment formula"; RC guide (2nd ed.) fn to §4.1.4: taxable supplies for De Minimis "shall exclude the value of imported services subject to reverse charge". **Executed probe** (taxable 100,000; exempt 100,000; RC 100,000; residual pool 1,000):
  `IRAS-correct → (50 %, 500.00)` vs `as wired → (67 %, 670.00)`; De Minimis (exempt 12,000 / taxable 150,000 / RC 400,000, 1 month): correct = `False` (ratio 7.41 %), as wired = `True` (ratio 2.14 %).
- **Impact:** Over-claimed input tax (and a wrongly satisfied De Minimis disclosure) for precisely the population RC applies to — partially exempt businesses. IRAS penalties of up to 200 % of over-claimed GST (IRAS page) are the downside. The conservative REVIEWED gate does not catch it because it is a *computed* figure.
- **Severity:** High (regulatory correctness, direction = over-claim).
- **Recommended fix:** In `generate_f5`, compute `ratio_taxable = box1 − rc_value − customer_accounting_value − (box15+box16 marketplace values) + box2`, where `rc_value` is the Box 14 figure computed in the same query; pass the same basis to `compute_de_minimis`. Add RED-first tests: (a) RC purchase present ⇒ ratio equals the RC-excluded ratio; (b) De Minimis stays False where only RC inflates the denominator; (c) a sales-only return is unchanged (zero regression).
- **Confidence:** **Verified** (formula behaviour executed; IRAS rule from primary sources) / **Reasoned** (that `generate_f5` passes the RC-inclusive Box 1 — read at `return_service.py:331`; not executed end-to-end).

#### H-02 — A DRAFT (never computed) or not-yet-ended return can be filed with one click; filing permanently locks the period
- **Location:** `return_service.py:56` (`FILEABLE_STATUSES = {"DRAFT","COMPUTED","REVIEWED"}`), `file_return` (`:409-600`); UI: `apps/web/src/app/(dashboard)/reports/reports-client.tsx:~596-640` (the **File** button is disabled only when `status === "FILED"`; `fileReturn.mutate({ returnId })` sends no reference, no boxes, no confirmation). Lock: `period_lock.py` + the §11f DB trigger (`core.enforce_gst_period_lock`).
- **Description:** (1) Filing from `DRAFT` is allowed, so a shell period with all-zero boxes becomes `FILED`. (2) There is no check that `period_end` has passed, so an open period can be filed. (3) There is no staleness check (ledger changed after `computed_at`). (4) The UI performs the transition on a single click with no confirmation, no reference field and no warning about the consequence. Once `FILED`, `assert_not_gst_locked` and the DB trigger refuse every posting dated in the period; the only documented escape is a session-level GUC override with a ticket by an operator.
- **Impact:** An accidental click can (a) record a false nil return and (b) freeze the books for the period. The failure is silent in the data model (a normal-looking FILED row) and expensive to unwind.
- **Severity:** High (data integrity + statutory record + irreversibility). Attenuated by the `can_file_gst` permission and (for MFA users) the step-up window.
- **Recommended fix:** `FILEABLE_STATUSES = {"COMPUTED","REVIEWED"}`; refuse when `today_sgt <= period_end`; refuse when any document/journal dated in the period is newer than `computed_at` (or recompute inside the filing lock); UI: confirmation dialog stating "this locks the period", required `filing_reference`, and disable *File* unless `COMPUTED`/`REVIEWED`. Tests: file-from-DRAFT refused; file-before-period-end refused; stale-computation refused.
- **Confidence:** **Reasoned** (code inspection of service + component; not executed). No existing test asserts refusal of DRAFT filing (grep of `tests/` found none).

#### H-03 — "FILED" is self-attested; no IRAS submission exists and nothing tells the user
- **Location:** `file_return` (`:409`) writes `status="FILED"`, `filed_at`, and an *optional free-text* `iras_confirmation` (`VARCHAR(50)`, no uniqueness, no format check); `apps/web/src/hooks/use-reports.ts:263` comment says "file with the IRAS"; docs: grep of `README.md`, `docs/DEPLOYMENT.md`, PAD and API guide for *myTax / Corppass* shows **no statement** that submission happens out-of-band. IRAS: returns are filed through myTax Portal under Corppass "GST (Filing and Applications)".
- **Description:** LedgerSG prepares figures and records a state transition. That is a legitimate product scope, but it is nowhere disclosed to the operator, and the one-click UI plus the success toast ("Your F5 return has been marked as filed") is ambiguous. A user can reasonably believe the return reached IRAS.
- **Impact:** Late-filing/non-filing penalties for a return the user thought was lodged; an audit trail that shows `FILED` with no acknowledgement number.
- **Severity:** High (regulatory exposure caused by a UX/documentation misrepresentation).
- **Recommended fix:** Rename the action ("Mark as filed in myTax"), make `filing_reference` mandatory with format validation, show a persistent notice ("LedgerSG does not submit to IRAS — submit in myTax, then record the acknowledgement"), document the boundary in README/DEPLOYMENT/PAD, and show unreferenced FILED rows as "unconfirmed". Evaluate IRAS's developer/API route as a roadmap item (not verified here).
- **Confidence:** **Verified** (code + docs grep) for the behaviour/absence of disclosure; **Reasoned** for the user-impact claim.

#### H-04 — WebAuthn sign-count pre-check rejects counter-0 authenticators (synced passkeys) → possible account lock-out
- **Location:** `apps/core/services/webauthn_service.py:465` (`if counter <= row.sign_count: raise …webauthn_sign_count_stale`); registration stores `sign_count=verified.sign_count or 0` (`:241`); gate: `auth_service.login_user` raises `webauthn_required` for any user with a live credential and no TOTP device.
- **Description:** The WebAuthn spec and the pinned library (`webauthn==3.0.1`, `verify_authentication_response.py:159-160`) only treat a non-increasing counter as clone evidence **when either the stored or the new counter is non-zero**. Many platform/synced passkeys (iCloud Keychain, Google Password Manager) always report `0`. For them `0 <= 0` is true, so the repo's *stricter* pre-check rejects every assertion — the library check that follows is never reached.
- **Impact:** A user who registers such a passkey is then **forced** by the password-login gate into a ceremony that can never succeed; passwordless login is equally dead; password-reset does not remove passkeys; passkey removal needs an authenticated session. Net: self-inflicted lock-out unless the user also holds TOTP or an operator intervenes. The e2e suite uses a CDP *virtual* authenticator that increments its counter, so the defect is structurally invisible to the existing tests.
- **Severity:** High (availability / account recovery; affects a mainstream authenticator class).
- **Recommended fix:** Delete the pre-check (the library already enforces the spec rule) or change it to `(counter > 0 or row.sign_count > 0) and counter <= row.sign_count`. Add a unit test with `authenticatorData` counter `0` stored `0` (must pass) and `5` stored `5` (must fail). Provide a recovery path (operator passkey reset audited as `MFA_PASSKEY_REMOVED`, or email-proven passkey reset).
- **Confidence:** **Verified** against library source (rule difference); **Reasoned** for end-to-end lock-out (not executed with a real counter-0 authenticator).

---

### 🟡 MEDIUM

#### M-01 — Passkey user verification (PIN/biometric) is never required, yet passkey possession is a sole factor for passwordless login
- **Location:** `webauthn_service.py` — `generate_registration_options`/`generate_authentication_options` called without `user_verification`; `verify_authentication_response(...)` at `:473` called without `require_user_verification=True`; `begin_passwordless` (`:352`).
- **Evidence:** library signature `require_user_verification: bool = False` (`verify_authentication_response.py:55`); `grep -n "require_user_verification\|user_verification"` over the service returns nothing.
- **Impact:** A roaming security key without a PIN (or any authenticator that skips UV) yields a full session by touch alone — single-factor possession, below NIST AAL2 for passwordless.
- **Fix:** Require UV for `passwordless` challenges (`require_user_verification=True`, options `user_verification="required"`); keep `preferred` for the second-factor kinds if desired. **Confidence:** Verified (default + absence) / Reasoned (impact).

#### M-02 — TOTP/recovery-code state changes are non-atomic (lost-update and double-spend races)
- **Location:** `mfa_service.py:121` (`_record_wrong_code`: read-increment-save on the model), `:150` (`_consume_recovery_code`: filter → `.first()` → save), `:289-326` (`verify_login_code`), `:329` (`step_up`), `:201` (`confirm_enrollment`); no `select_for_update()`/`F()`/conditional UPDATE anywhere in the module.
- **Description:** N parallel wrong guesses each read `failed_attempts = k` and write `k+1`, so the 5-strike device lock can be reached late or never; two parallel logins can both consume the same recovery code; the anti-replay `last_used_counter` check can pass twice for one code; parallel `confirm_enrollment` calls can mint two recovery sets.
- **Impact:** Weakens (does not remove) brute-force/replay controls; bounded by per-IP/user rate limits (5-10/min), so Medium.
- **Fix:** `transaction.atomic()` + `select_for_update()` on the device row for every verify path; `TotpDevice.objects.filter(pk=…).update(failed_attempts=F("failed_attempts")+1)`; recovery consumption as `UPDATE … SET used_at=now() WHERE id=… AND used_at IS NULL` and check `rowcount == 1`. Add a threaded test (two clients, one code).
- **Confidence:** **Reasoned** (not reproduced).

#### M-03 — Password-verification endpoints bypass the lockout counter; `change-password` has no rate limit
- **Location:** `login_user` increments `failed_login_attempts` (`auth_service.py:149`); **not** incremented by `webauthn_service.begin_login` (`:290` — `authenticate()` failure just raises), `mfa_service.deactivate` (`:246`), `webauthn_service.remove_credential`, or `auth_service.change_password` (`:370`, `user.check_password`). `change_password_view` (`views/auth.py:~268`) has **no** `@ratelimit` decorator (every other credential-bearing view does).
- **Impact:** An attacker who has only a short-lived access token (or who uses the `webauthn/login/begin/` oracle: 200 = correct password) can guess passwords without ever tripping the P101 lock. `webauthn/login/begin` is limited per-IP/user; `change-password` is limited by nothing but hash cost.
- **Fix:** One shared `verify_password_with_lockout(user, password)` used by all four sites (F()-increment, lock at threshold, audit `ACCOUNT_LOCKED`); add `ratelimit` to `change_password_view`; test that 5 wrong `change-password` attempts lock the account.
- **Confidence:** **Verified** by code reading (absence of increment/decorator); impact **Reasoned**.

#### M-04 — Pre-authentication account-state oracles contradict the "no-enumeration" doctrine
- **Location:** `webauthn_service.py:254-287, 352-398` (`_locked_gate` / `_reset_gate` run **before** the decoy tier); `auth_service.py:128-135` (`account_locked` vs `invalid_credentials`).
- **Description:** `POST /auth/webauthn/passwordless/begin/` with no credential returns the typed `password_reset_required` for a breach-flagged *existing* account and `account_locked` for a locked one, but the decoy 200 for everything else. That discloses (a) that the email exists and (b) that its password appears in the breach corpus. The docstring of the same function claims the opposite ("ALL answer the SAME … shape"). The password `login` path has the same lock-state oracle after five attempts against a known email.
- **Fix:** Return the synthesized decoy for locked/flagged accounts at the *begin* step and surface the typed error only after possession is proven (finish), or document it as an accepted disclosure. **Confidence:** Verified (code).

#### M-05 — MFA enrollment needs only an access token (no re-authentication)
- **Location:** `views/auth.py` `mfa_view` POST / `mfa_confirm_view`; `mfa_service.begin_enrollment/confirm_enrollment` (`:176, :201`). Deactivation requires the password (`:246`), enrollment does not.
- **Impact:** A hijacked session (XSS on the in-memory access token, shared workstation) can enrol the attacker's authenticator and receive the recovery codes; the legitimate user's next login then demands a second factor they do not hold, and password reset does not touch MFA. Only the (still-logged-in) user can undo it, with the password.
- **Fix:** Require password re-auth (or a fresh step-up) at `begin`; email a notification on `MFA_ENABLED`/`MFA_DISABLED`; revoke other sessions on enable (see M-06). **Confidence:** Reasoned.

#### M-06 — MFA lifecycle does not revoke sessions; step-up is user-wide and covers only four seams
- **Location:** `confirm_enrollment`/`deactivate` perform no token blacklisting (contrast `change_password`, which calls `_blacklist_all_user_tokens`). `require_step_up` call sites (grep): `payment_service.py:627`, `return_service.py:481` (filing), `views/audit_log.py:163`, `membership_service.py:370` — **only these four**. The window is stamped on the user (`app_user.mfa_step_up_at`), not bound to a session/token; the `scope` argument is informational only.
- **Un-gated sensitive seams (examples):** `change_password`, MFA deactivate, passkey removal, GST **review / generate / amend / F7 / F8**, tax-code and GST-setting writes, PDPA erasure/subject-export, bank-account changes, period/fiscal operations.
- **Impact:** A pre-existing (possibly stolen) refresh token survives MFA enablement for up to 7 days; a step-up performed in one session satisfies every other session of that user for 5 minutes.
- **Fix:** Blacklist all refresh tokens on MFA enable/disable (keep the current session); bind the window to the JWT `jti` and scope; extend gating to the list above. **Confidence:** Verified (grep) / Reasoned (impact).

#### M-07 — No segregation of duties between review and filing
- **Location:** `review_return` (`return_service.py:385`) stores `reviewed_by`; `file_return` stores `filed_by`; nothing compares them. The P108 "review gate" for overrides is satisfied by the same person.
- **Impact:** The control the audit trail advertises (a human review before filer-written figures) can be self-approved. IRAS's own Corppass model separates Preparer and Approver.
- **Fix:** Enforce `reviewed_by != filed_by` when the org has ≥ 2 `can_file_gst` members (or whenever overrides are present); surface the exception explicitly for single-person orgs. **Confidence:** Verified (absence in code).

#### M-08 — Box 13 (Revenue) is derived from sales documents, can go negative, and the PAD misdescribes it
- **Location:** `calculation_service.py:294` (`box13 += amount` for supply boxes 1-3); PAD GST table ("13 | Total revenue | = Box 4"); no `CHECK (box13_total_revenue >= 0)` in `database_schema.sql:~792-870`; `OVERRIDABLE_BOX_FIELDS` accepts negative overrides.
- **Evidence (IRAS, fetched):** Box 13 = "Revenue"/"Turnover" from the P&L, **excluding non-operating income such as disposal of fixed assets**; "may be different from the amount declared in Box 4"; "**negative amounts are not allowed in Box 13**".
- **Impact:** Sales of business assets (Box 1) are counted as revenue; out-of-scope operating revenue is not; a credit-note-heavy period yields a negative Box 13 that the myTax form rejects. (IRAS tolerates best-estimate revenue, and Box-13-only errors don't trigger an F7, so exposure is limited.)
- **Fix:** Source Box 13 from revenue GL accounts for the period (excluding asset-disposal accounts); clamp ≥ 0 in the service; add the DB CHECK; reject negative Box 13 overrides; correct the PAD. **Confidence:** Verified (rule) / Reasoned (code path).

#### M-09 — Partial-exemption method is a subset of IRAS's rules (apart from H-01)
- **Location:** `compute_apportionment` (`calculation_service.py:360`), `generate_f5` (`:331-345`).
- **Gaps (IRAS Partial Exemption guide, 6th ed.):** (a) Regulation-33 exempt supplies belong in the **numerator** (`ES33`/`ESN33` exist in the seed but are summed into one `exempt` figure); (b) no Regulation-35 (5 % non-reg-33) test; (c) no incidental-exempt-supply deduction (reg 29(3)); (d) **no longer-period adjustment** — IRAS says each period's claim is only provisional; the code only *mentions* it (`serializers.py:408-415`, `calculation_service.py:406`); (e) De Minimis is disclosure-only by design.
- **Impact:** Wrong recovery rate for financial-service and mixed-use businesses; no year-end true-up → latent under/over-claims.
- **Fix:** Model reg-33 vs non-reg-33 separately; add the reg-35 flag; add a longer-period adjustment workflow (computed on the F5 of the last period of the longer period); label the current figure "provisional". **Confidence:** Verified (IRAS text + code reading).

#### M-10 — GST registration-threshold monitoring and GST payment tracking are not implemented
- **Location:** `gst.threshold_snapshot` is DDL + audit trigger only (`database_schema.sql:941, 2870`); `grep` for `threshold_snapshot` in `*.py` returns **no** model/service/view. `GSTReturnService.pay_return` (`:809`) unconditionally raises ("GST payment tracking is not implemented"), and the payment endpoint therefore always answers 400.
- **Impact:** A non-registered SMB has no S$1 M turnover alerting (the product's stated GST-compliance promise, PAD "GST compliance" schema row); filed returns cannot be reconciled to payment (due-date penalties, S$5 de minimis).
- **Fix:** Either implement or remove/hide the endpoint and state the gap in README "known limitations"; add a retrospective/prospective turnover test job writing `threshold_snapshot`. **Confidence:** Verified (grep + code).

#### M-11 — "Amend" semantics: documentation promises a versioned amendment; code flips a status and corrections need a DBA override
- **Location:** `amend_return` (`:621`) only sets `FILED → AMENDED` and appends a note; an `AMENDED` row can never be re-filed (`FILEABLE_STATUSES`); `generate_f5` comment ("corrections go through /amend/ which creates a new linked version") and PAD say otherwise; `request_f7` (`:654`) creates a separate DRAFT F7 with figures left to the operator. Because `AMENDED` is also period-locked, correcting ledger entries in that period requires the `ledgersg.period_lock_override` GUC (DB-operator action).
- **Impact:** Operators following the docs will find no revised-figures version; error correction under IRAS's F7 rules is manual and outside the app.
- **Fix:** Align docs/comments to behaviour now; roadmap an F7 compute path that reuses `get_f5_box_amounts` on the corrected ledger. **Confidence:** Verified.

#### M-12 — MFA is optional everywhere; no organisation policy can require it for privileged roles
- **Location:** `require_step_up` ("a factor-less actor passes silently"; `mfa_service.py:381`).
- **Impact:** The people who can file GST, export the audit log or grant roles can do so with a password only. PDPA s24 requires "reasonable security arrangements" for personal data held; a policy knob for Owners/Accountants is the usual evidence of that.
- **Fix:** Add an org setting `require_mfa_for_roles` enforced at login/refresh and at `can_file_gst` seams. **Confidence:** Reasoned (design gap, not a defect).

---

### 🟢 LOW

| ID | Location | Finding | Fix | Confidence |
|---|---|---|---|---|
| L-01 | `mfa_service.py:104`, `:150-170`, `serializers/auth.py:45-60` | TOTP code compared with `==` (not `hmac.compare_digest`); no digit/length validation or `max_length` on `code`/`totp_code`; recovery codes are unsalted SHA-256 of 40-bit `token_hex(5)` with no case/space normalisation (uppercase or spaced entry always fails) | `compare_digest`; `RegexField(r"^\d{6}$")` for TOTP; normalise recovery input; ≥ 80-bit codes | Verified (code) |
| L-02 | `webauthn_service.py:144-162, 223, 483` | `_live_challenge` ignores challenge `kind` (a `registration`-kind challenge consumed by an assertion falls into the step-up branch); library exception text echoed to the client; challenge consumption is not conditional (`consumed_at IS NULL`) | Filter by expected kind; generic client message + server log; conditional UPDATE | Reasoned |
| L-03 | `database_schema.sql:6371-6378` | `totp_device` RLS lets any auth-namespace request (`current_org_id() IS NULL`) SELECT/UPDATE **every user's** row; RLS is therefore not an isolation layer there (ORM filters are the only guard) | Add `current_user_id() = user_id` to the NULL-org branch for UPDATE; document the pre-auth SECURITY DEFINER alternative | Verified (DDL) |
| L-04 | `return_service.py:105-190, :228-340` | Quarterly generator anchors *backwards* to the calendar quarter when no offset is set but *forwards* when an offset is set (mid-quarter `start_date`); recompute from `REVIEWED` leaves stale `reviewed_at/by`; `amend_return` docstring/state naming stale | Make anchoring consistent and tested; clear review stamps on regression | Reasoned |
| L-05 | `serializers.py:292` | Whole-dollar presentation covers Boxes 1/2/3/5/13/14/15/16/17/21 but IRAS: *only Boxes 6 and 7 carry cents; "all other boxes" are whole dollars* (Boxes 9-12 omitted; Box 4 shown to 2 dp though IRAS derives it from entered whole-dollar boxes). No cross-box checks (15-17 ⊂ Box 1; 9 ⊂ Box 5; 10-12 ⊂ Box 7) | Extend the set; compute Box 4 presentation as the sum of truncated boxes; add cross-box validators on override | Reasoned (literal IRAS text) |
| L-06 | `database_schema.sql:~3640-3790`, `calculation_service.py:24` | Tax-code seed rows start `2024-01-01` (no 7 %/8 % history) and `DEFAULT_GST_RATE = 0.09` is a silent fallback for lines without a rate | Seed historical rates or hard-fail on pre-2024 documents; remove the silent default | Verified (code) |
| L-07 | `database_schema.sql:3786-3834` | All RC input tax is forced through the residual pool (`is_claimable=FALSE, is_residual_input_tax=TRUE`); IRAS allows **direct attribution** to taxable supplies (full claim). Conservative direction, requires manual override | Add an attributable-RC code or per-line attribution | Verified (conservative) |
| L-08 | `calculation_service.py:227` | Only `*_CREDIT_NOTE` is sign −1; `PURCHASE_DEBIT_NOTE` adds to purchases, whereas IRAS says deduct "debit notes issued" (buyer-issued) from Box 5/7 | Confirm the domain meaning of the type; document or invert | **Assumed** |
| L-09 | `auth_service.py:651-722` | Password-reset confirm reads the token then checks `used_at` without a row lock — two concurrent submissions with the same token can both succeed | `select_for_update()` or conditional UPDATE on `used_at IS NULL` | Reasoned |
| L-10 | `common/exceptions.py:213` + `settings/base.py:173` | Handled `LedgerSGException`s return a normal `Response`, so `ATOMIC_REQUESTS` **commits** the request on every typed domain error (intentional for lockout counters; only unexpected errors `set_rollback`). A service that writes then raises `ValidationError` outside its own `transaction.atomic()` leaves partial state | Document the rule in the service-layer guidelines; lint for writes preceding raises outside `atomic()` | Verified (code) |

---

### ⚪ INFORMATIONAL

- **I-01 Documentation drift.** PAD "Key Metrics (P57)" states 3,612 tests while its own Test Breakdown table (P48) states 2,026; PAD says PostgreSQL 16 / "30 relations … 33 tables + 1 view" while README/DEPLOYMENT say PostgreSQL 17 / 39 objects; PAD §Security claims a "100 % Security Score". Reconcile or date-stamp. *Confidence: Verified (text).*
- **I-02 Repository hygiene.** ~100 session artefacts (status reports, plans, prior audit reports incl. `.docx`/`.pdf`) sit at the repo root; `AGENTS.md` is 6,174 lines and `CLAUDE.md` 2,250. Valuable history, but it buries the live contract. Move to `docs/archive/`.
- **I-03 Self-reported metrics not independently verified.** Test counts (2,522 backend / 1,005 web / 85 e2e), zero-lint claims and the RLS census were *not* reproduced here (V9/V10).

---

## 5. MFA deep-dive: control matrix

| Control | Status | Notes |
|---|---|---|
| TOTP secret at rest | ✅ Fernet `enc:` envelope, key rotation window, prod boot gate `E098`; plaintext hard-fails (`mfa_crypto.py`) | Strong |
| TOTP secret in audit trail | ✅ Redacted by the audit trigger (`database_schema.sql:2622-2645`) | Strong |
| TOTP library | ✅ `pyotp` (no hand-rolled HMAC), ±1 step window, anti-replay counter | Strong; see M-02 for atomicity |
| Device lockout | ⚠️ 5 failures / 15 min, device-scoped | Race-prone (M-02) |
| Recovery codes | ⚠️ 8 × single-use, hashed | Non-atomic consume, 40-bit, unsalted (M-02, L-01) |
| Login gate ordering | ✅ Password verdict first (`mfa_required` is not a password oracle); breach/forced-reset gates ordered correctly | Strong |
| Enrollment protection | ❌ No re-auth | M-05 |
| Deactivation | ✅ Password re-auth + audit; ⚠️ not step-up gated, no session revoke | M-03, M-06 |
| Step-up window | ⚠️ 5 min, user-wide, 4 seams | M-06 |
| Passkey registration/assertion | ⚠️ RP-id/origin pinned, sealed challenges, 120 s TTL | H-04, M-01, L-02 |
| Passwordless login | ⚠️ Gates reuse lockout/forced-reset | M-01, M-04 |
| Rate limits on MFA endpoints | ✅ per-IP + per-user, Redis, proxy-aware resolver (`common/ratelimit.py`) | `change-password` missing (M-03) |
| Enforcement policy | ❌ Opt-in only | M-12 |

## 6. GST F5/F7/F8 deep-dive: IRAS box conformance

| Box | IRAS rule (fetched) | LedgerSG | Verdict |
|---|---|---|---|
| 1 | Std-rated supplies, net of credit notes; includes deemed supplies and RC imported services | `f5_supply_box=1`, credit notes sign −1, `DS` code, RC added at `:320` | ✅ |
| 2 / 3 | Zero-rated / exempt (financial FX gain-loss as absolute value) | Mapped by tax code; FX gain/loss not computed | ✅ / manual |
| 4 | Derived 1+2+3 | Recomputed server-side + `chk_box4_total` | ✅ |
| 5 | Taxable purchases; **exclude disallowed-input-tax expenses**; include ZR, imports, RC, MES/IGDS imports | `TX-E`/`BL` → no Box 5; `ZP`/`ME`/`RS` → Box 5 | ✅ |
| 6 / 7 | 2 dp; output tax tracked separately; claimable input tax only | `is_claimable`/box mapping; override evidence trail | ✅ (RC claim: L-07, H-01) |
| 8 | Derived 6−7 | `chk_box8_net` | ✅ |
| 9-12 | Scheme/manual boxes | Manual override with REVIEWED gate + reason ≥ 10 chars | ✅ (presentation L-05) |
| 13 | P&L revenue, ≥ 0, ≠ Box 4 | Derived from Box 1-3 documents | ❌ M-08 |
| 14 | RC value, also in Box 1 | ✅ both | ✅ |
| 15-17 | Marketplace / LVG, also in Box 1 | Manual only, no cross-check | ⚠️ L-05 |
| 18-21 | IGDS section only | Gated by `igds_approved` (P111) | ✅ |
| Timing | Earlier of invoice or payment | `COALESCE(tax_point_date, document_date)`; payment moves tax point back; crossing a filed period is a typed 409 | ✅ |
| Rounding | Per-line, half-up, cent level | `calculate_line_gst` (`100.05 × 9 % = 9.00`, **executed**) | ✅ |
| Lock after filing | — | App guard + DB trigger + evidenced override seam | ✅ (strong) |
| Filing channel | myTax / Corppass | None (H-03) | ❌ disclosure |

## 7. Positive controls verified (do not regress)

- Override allow-list (`OVERRIDABLE_BOX_FIELDS`), NaN/Infinity rejection, reason-required trail, derived boxes always recomputed under the row lock.
- `select_for_update()` on generate/review/file/amend/F7; savepoint-wrapped period creation with `IntegrityError` handling.
- Period lock as app guard **and** DB trigger with a ticketed, evidenced override.
- SQL in `get_f5_box_amounts` is parameterised (only `%s` placeholders are interpolated, from a module constant).
- Secrets: `SECRET_KEY` gate (≥ 50 chars, not a known default), MFA key boot gate, no committed secrets, `npm audit` 0 advisories.

## 8. Regulatory compliance summary (scope: GST F5 + MFA-related PDPA obligations)

| Regime | Requirement | Status |
|---|---|---|
| IRAS GST | Accurate F5 boxes in SGD with whole-dollar/2 dp rules | Mostly conformant; **H-01, M-08, L-05** |
| IRAS GST | Partial-exemption standard method | Partial; **H-01, M-09** |
| IRAS GST | Reverse charge accounting | Boxes 1/5/6/14 correct; ratio contamination **H-01**; direct attribution **L-07** |
| IRAS GST | Filing via myTax | **Out of band and undisclosed — H-03** |
| IRAS GST | Registration threshold (S$1 M) monitoring | **Not implemented — M-10** |
| IRAS GST | Error correction (F7 concession tests) | Disclosure/thresholds shown; F7 figures manual — **M-11** |
| PDPA (s24 security) | Reasonable security for personal data | Strong baseline; MFA optional **M-12**; credential-guessing gaps **M-03** |
| NIST 800-63B | Passwordless = UV required | **M-01** |

*Out of scope for this pass (not audited):* InvoiceNow/Peppol, banking reconciliation, PDPA consent/erasure flows beyond their step-up coverage, frontend a11y.

## 9. Recommended remediation plan (TDD order)

| Order | Items | First failing test to write |
|---|---|---|
| 1 (this week) | H-01 | RC purchase + exempt sales ⇒ rate equals RC-excluded rate |
| 1 | H-02 | `file_return` on `DRAFT` / before `period_end` raises |
| 1 | H-04 | counter-0/counter-0 assertion accepted; 5/5 rejected |
| 1 | H-03 | filing without reference refused; notice text present in UI test |
| 2 | M-03, M-05, M-06, M-01 | 5 wrong `change-password` calls lock the account; enrollment requires password; MFA enable revokes other refresh tokens; passwordless w/o UV refused |
| 2 | M-02 | two-thread recovery-code consume ⇒ exactly one success |
| 3 | M-07, M-08, M-09 | reviewer == filer refused (≥ 2 filers); negative Box 13 refused; reg-33 numerator |
| 4 | M-10, M-11, M-12, L-*, I-* | roadmap/documentation |

## 10. Limitations and how to close them

- The backend suite, `pip-audit`, e2e and any concurrency repro need **Python ≥ 3.12 + PostgreSQL 17**; commands to run on a conforming host: `cd apps/backend && pytest -q`, `pip-audit`, `cd apps/web && npm run test && npm run build && npm run e2e`.
- Findings tagged *Reasoned* should be turned into failing tests (Section 9) before fixing; none were reproduced live.
- H-04 should be confirmed with a real counter-0 authenticator (e.g. an iCloud/Google synced passkey) against a staging stack.
- IRAS text was retrieved from the public site and search excerpts; confirm against the current e-Tax Guide editions before changing statutory computations.
- The audit did not commit or push anything to `nordeim/ledgersg` (no write access in this environment; findings-only by mode).

## 11. Hand-off

- **Fixed:** nothing (audit mode).
- **Verified:** IRAS rules (V3/V4), RC-in-ratio arithmetic (V5), WebAuthn library behaviour (V6), npm advisories (V7), absence of tracked secrets (V8).
- **Remaining / deferred:** all findings above; V9/V10 unverifiable here.
- **Suggested commit grouping once fixed:** (1) `fix(gst): exclude RC value from apportionment + De Minimis`; (2) `fix(gst): refuse filing of DRAFT/open periods + confirmation UX`; (3) `fix(mfa): webauthn zero-counter rule + UV`; (4) `fix(auth): shared lockout-aware password verifier + change-password ratelimit`; (5) `docs: filing boundary, Box 13, amend semantics, metric reconciliation`.

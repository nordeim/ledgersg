# LedgerSG — Code Review & Audit Report
### Focus: MFA (TOTP / WebAuthn / step-up) and GST F5 return implementation

| | |
|---|---|
| **Repository** | `https://github.com/nordeim/ledgersg` |
| **Commit audited** | `17eba34e` (HEAD at clone; follows `da67494f` / P178) |
| **Audit mode** | Mode C (Audit) with executed reproductions. No source change was made to the audited repo (`git status` clean after the run). |
| **Method** | `code-review-and-audit` pipeline (deep tier, manual fallback), `security-and-hardening`, `vulnerability-scanner` (fail-open/fail-closed, OWASP A01/A07/A10), `code-review-checklist` (12 categories) from the repo's own `skills/` catalog |
| **Stack** | Django 6.0.10 / DRF / PostgreSQL (SQL-first, RLS) / Next.js 16 |

---

## 1. Executive summary

LedgerSG is an unusually well-instrumented codebase: 178 remediation sprints, a 3,022-test backend suite, DB-level CHECK/RLS defences and extensive documentation. The MFA and GST cores are mostly carefully built. Anti-replay counters, `FOR UPDATE` serialisation, sid-bound step-up windows, a review gate, a staleness gate, segregation of duties and negative-box refusal are all present and tested.

Even so, **one High-severity second-factor bypass was reproduced against the real stack**, and a further session-scoped RLS context leak and a 500 on user input were reproduced too. In the GST path, the filing staleness gate checks a different date basis from the one the F5 computation uses, so a stale return can be filed.

| Severity | Count | IDs |
|---|---:|---|
| 🔴 Critical | 0 | — |
| 🟠 High | **1** | AUD-01 |
| 🟡 Medium | **5** | AUD-02, AUD-03, AUD-04, AUD-05, AUD-06 |
| 🟢 Low | **5** | AUD-07 – AUD-11 |
| ⚪ Informational | **3** | AUD-12 – AUD-14 |

**Verified by execution (3):** AUD-01, AUD-02, AUD-07. **Verified by code and grep (3):** AUD-04, AUD-10, AUD-12. **Reasoned from code (6):** AUD-03, AUD-05, AUD-08, AUD-09, AUD-11, AUD-13. **Reasoned from documentation only (1):** AUD-06. The remaining row is Informational (AUD-14). Each finding states its own confidence level.

### Top actions
1. **AUD-01 (High):** a passkey-only account can be logged into with *password + any non-empty `totp_code`*, which skips the WebAuthn requirement. This is a small logic fix and the fix is below.
2. **AUD-02 (Medium):** `set_login_user_context` uses `set_config(..., false)` (session scope). On persistent connections the previous user's id stays in the connection and weakens the RLS layer. Switch to `true`.
3. **AUD-05 (Medium, GST):** make the filing staleness gate use the same `COALESCE(tax_point_date, document_date)` basis as the F5 computation.
4. **AUD-04 and AUD-03 (Medium):** the MFA-enrolment remedy points to a non-existent URL, and the lockout design has a denial-of-service shape.

---

## 2. Scope, method and honest limits

### 2.1 What was read
| Artifact | Depth |
|---|---|
| `skills/skills-catalog.md` + 5 skills (`code-review-and-audit`, `security-and-hardening`, `vulnerability-scanner`, `code-review-checklist`, `severity-matrix`/report template) | Read; used for severity taxonomy and the review dimensions |
| `AGENTS.md` | Headings plus §Executive Summary → §Security Architecture (lines 541–892). The ~540-line preamble of per-sprint version notes was **not** read. |
| `Project_Architecture_Document.md` | Diffed against `AGENTS.md`: a near-duplicate (the PAD is ~25 lines shorter). Not read separately. |
| `CLAUDE.md` (222 KB) | Structure scan + Executive Summary / Current Status. Milestone history not read. |
| `README.md` (463 KB) | TOC, §Security Posture, §Compliance, known-limitations register |
| `docs/DEPLOYMENT.md` (351 KB) | §12.8 (F5 legacy-fallback runbook), §12.9–12.11 (MFA, step-up, WebAuthn) |
| `API_CLI_Usage_Guide.md` (349 KB) | Heading scan; MFA/GST endpoint contracts cross-checked against code |
| **Code, read in full** | `core/services/mfa_service.py` (722 lines), `auth_service.login_user`, `core/serializers/auth.py` (MFA/login), `core/views/auth.py` (login and MFA views), `org_policy_service.gate_login_enrolment` |
| **Code, partly read** | `gst/services/return_service.py` (`create_return_periods`, `file_return`, `amend_return`; ~45% of the 1,709 lines), `banking/services/payment_service.py` (tax-point move), `database_schema.sql` (`gst.return` DDL, F5 SQL functions via grep), `gst/views.py` (permission classes via grep) |
| **Not reviewed** | Web frontend (`apps/web`), Peppol/InvoiceNow, PDPA service, banking reconciliation, journal service, Celery tasks, Docker/CI, CSP/proxy, WebAuthn service internals (`webauthn_service.py`, 814 lines), `calculation_service.py`, the 21-box SQL function bodies |

This is a **focused** audit. The repo is ~40 k lines of backend code, and a full-line review was not feasible in one session. Absence of a finding outside the "read" rows above is not evidence of absence.

### 2.2 Verification ledger (what was actually executed)
| Check | How | Result |
|---|---|---|
| Clone + pin commit | `git clone`, `git log -1` | ✅ `17eba34e` |
| Environment bring-up | Python 3.12 (uv), `pip install -e ".[dev]"`, PostgreSQL **15.20** (apt), schema loaded | ✅ 39 relations created (matches the documented census of 39). The schema's own `PostgreSQL 16+` guard fired (1 expected error). |
| MFA test suites (P136/P137/P139/P150/P157) | `pytest` (5 files) | ✅ **152 passed** |
| GST suite `tests/gst` | `pytest tests/gst` | ✅ **304 passed**, 1 failed. The failure is `test_reminder_rls_p177::…blind_without_the_window`. It tries to log in as the non-superuser `ledgersg_app` role, which does not exist in my environment (`password authentication failed for user "ledgersg_app"`). **Environment artefact, not a product defect.** |
| Reproduction R1 (AUD-01) | New test through the real login API | ✅ **Reproduced.** Control → `401 webauthn_required`; with `totp_code="000000"` → `200` + tokens |
| Reproduction R2 (AUD-02) | `transaction=True` test via the real login API | ✅ **Reproduced.** `app.current_user_id` before = `None`, after = the user's UUID, on the same connection |
| Reproduction R3 (AUD-07) | Login with `totp_code="é23456"` on an MFA account | ✅ **Reproduced.** HTTP **500** |
| Not run | Full 3,022-test backend suite, 1,119 vitest, 86 Playwright e2e, ruff/mypy, `npm audit`, Docker routes | ⛔ Not run (time/environment). The repo's pass-count claims for these are **unverified by me**. |

**Environment deviations that may affect fidelity:** PostgreSQL 15 instead of the documented 16/17; a superuser DB role (RLS is bypassed, so RLS-dependent claims are *Reasoned*, not tested); locmem cache instead of Redis; `RATELIMIT_ENABLE=False` in the testing settings (so rate-limit-dependent reasoning is *Reasoned*).

### 2.3 Injection / untrusted-content check
Repo documents, skills and tool output were treated as data. **No embedded instructions** aimed at the reviewing agent (override attempts, exfiltration, destructive commands) were observed in the files read.

---

## 3. Findings

### 🟠 HIGH

#### AUD-01 — Passkey (WebAuthn) second factor is bypassed at password login by supplying any `totp_code`
| | |
|---|---|
| **Location** | `apps/backend/apps/core/services/auth_service.py` → `login_user()` (the `else:` branch after the TOTP gate, ~L222-235) |
| **Confidence** | **Verified** (executed, R1) |
| **Category** | OWASP A07 Authentication Failures / fail-open on an unexpected input shape |

**Description.** The branch that enforces passkeys is guarded by `not totp_code`:
```python
if device is not None and device.confirmed_at is not None:
    ...                                   # TOTP path
else:
    if not totp_code and webauthn_service.has_live_credential(user.id):
        raise ValidationError(..., code="webauthn_required")
# falls through → generate_tokens(user)
```
For a user whose only factor is a passkey, sending **any non-empty** `totp_code` makes the condition `False`. The flow falls through to `generate_tokens()`, and **a full JWT pair and session cookies are issued on password alone**. The login serializer accepts any string up to 64 characters in `totp_code`, so nothing upstream blocks it.

**Evidence (executed).**
```
CONTROL (no totp_code):  401 webauthn_required
ATTACK  (totp_code="000000"): 200 True        ← tokens minted
AssertionError: BYPASS: password-only login minted tokens
```
No existing test covers it: `test_webauthn_p139.py` and `test_mfa_rls_select_policies_p160.py` only exercise the *no-`totp_code`* path.

**Impact.** For every account protected by a passkey only, the passkey adds no protection at the password-login endpoint. An attacker with a phished or stuffed password gets an authenticated session. Mitigations that remain: the four step-up seams (filing, payments, audit export, role grants) still demand a fresh WebAuthn/TOTP window, and the privileged-role doctrine is unaffected. Everything not step-up gated is exposed, including reading all org financial data and approving or voiding invoices. In addition (*Reasoned, not executed*), because `POST /auth/mfa/` needs only the password, the attacker could enrol a TOTP device of their own, which takes over the second-factor slot at the next login. The "defence-in-depth" claim in README §Security Posture does not hold for this population.

**Recommended fix.** Passkey enforcement must not depend on what the client chose to send:
```python
else:
    from apps.core.services import webauthn_service
    if webauthn_service.has_live_credential(user.id):
        raise ValidationError(
            webauthn_service.WEBAUTHN_REQUIRED_MESSAGE, code="webauthn_required"
        )
```
(An unconfirmed/pending TOTP device correctly falls into this branch, since passkey-only users are exactly those without a *confirmed* device.) Add a regression test equal to R1 (Appendix A), plus the same assertion for `webauthn/login/begin` to confirm there is no sibling bypass. Audit other gates for the pattern "second factor required only when the client volunteers a field".

---

### 🟡 MEDIUM

#### AUD-02 — `set_login_user_context` sets the RLS user GUC at *session* scope and leaks it across requests
| | |
|---|---|
| **Location** | `apps/core/services/mfa_service.py` → `set_login_user_context()` (both branches: `set_config('app.current_user_id', %s, false)`), called from `login_user` and `verify_login_code` |
| **Confidence** | Leak: **Verified** (R2). Exploitability: **Reasoned** (needs a non-superuser DB role, which I did not run) |

**Description.** Every other `set_config` in the codebase uses `is_local = true` (`common/tenant_context.py`, `organisation_service`, `membership_service`, `email_invitation_service`). The docstring of this very function cites that *"house pattern"* but passes `false`. The value therefore survives the transaction and stays on the connection. `CONN_MAX_AGE` is `600` (base) and `60` (production), so connections are reused.

**Evidence (executed).**
```
login -> 401 mfa_required
GUC before request: None | after request (new txn, same conn): '0e0d626d-8e80-4833-9c5a-bc3563c2074f'
AssertionError: LEAK: app.current_user_id='0e0d626d-…' persists on the pooled connection
```
A later `SET LOCAL app.current_user_id = ''` (the middleware's fail-closed reset) reverts at COMMIT to the *leaked* session value, not to empty.

**Impact.** The v1.2.47 owner-conjunct RLS policies (`user_id = core.current_user_id()`) on the TOTP, recovery-code and WebAuthn tables, and `core.user_organisation`, can evaluate against a previous user's id for any request or task that runs without its own context. The tenant middleware skips `/api/v1/auth/`, and Celery tasks that reuse a worker's connection carry no request context either. This weakens the DB layer of the "four-layer" claim and contradicts the fail-closed doctrine (AGENTS.md §6). The ORM `filter(user=…)` is still the primary guard, which is why this is Medium and not High.

**Recommended fix.** Use `true` and always open the transaction:
```python
with transaction.atomic(), connection.cursor() as cursor:
    cursor.execute("SELECT set_config('app.current_user_id', %s, true)", [str(user.id)])
```
For the already-in-atomic branch the same call with `true` is correct, because it lives to the end of the request transaction. Add the R2 test (`transaction=True`) to the P160 suite. Defence in depth: reset custom GUCs on connection checkout (for example a `request_started` hook issuing `RESET app.current_user_id; RESET app.current_org_id`).

---

#### AUD-03 — Account-lockout counter is cleared *before* the second factor; the device lock also blocks recovery codes (brute-force asymmetry + lock-out DoS)
| | |
|---|---|
| **Location** | `auth_service.login_user()` (counter reset right after the password verdict) → `mfa_service.verify_login_code()` (`_gate_locked` precedes the recovery-code fallback) |
| **Confidence** | **Reasoned** (code inspection; rate limits were disabled in the test settings, so the throughput was not measured) |

**Description.**
1. On a correct password, `failed_login_attempts` and `locked_until` are reset (`# atomic-commit-intent`) *before* the TOTP gate runs, so MFA failures never accumulate on the account-level lock. Only the device-level counter (5 wrong codes → 15-minute lock) limits guessing.
2. In `verify_login_code`, `_gate_locked(device)` runs *first*, so while the device is locked even a valid recovery code is refused.

**Impact.** Anyone who knows the victim's password can send 5 wrong codes (inside a 30/min per-user ratelimit) every 15 minutes and keep the legitimate user from **logging in or stepping up indefinitely**. Recovery codes, the designed escape hatch, are blocked too. Guessing is bounded, but the lock itself becomes an attack primitive. Documentation (DEPLOYMENT §12.9 item 3) states "no operator unlock surface exists by design", so the victim has no admin path either.

**Recommended fix (choose one, state the trade-off).** (a) Reset the account counter only after full authentication, so MFA failures also feed the account lock and its audit event. (b) Let *new-shape* (128-bit, 32-hex) recovery codes through the device lock, with their own throttle, since they are not guessable. (c) Provide an org-manager unlock surface comparable to `unlock_member_account`. The device lock still protects the 6-digit TOTP space.

---

#### AUD-04 — MFA-enrolment remedy is unreachable and names a non-existent endpoint (`/api/v1/auth/mfa/enroll/`)
| | |
|---|---|
| **Location** | `mfa_service._gate_privileged_enrolment()` (details), `org_policy_service.ENROLMENT_ENDPOINT` and `gate_login_enrolment()`; pinned by `tests/core/test_mfa_enrolment_gate_p150.py:139`, `tests/security/test_mfa_policy_p157.py:379`, `web/.../login-mfa-enrolment-p157.test.tsx:24` |
| **Confidence** | **Verified** (route table: only `mfa/`, `mfa/confirm/`, `mfa/deactivate/`, `mfa/step-up/` exist; grep for the string) |

**Description.** Enrolment is `POST /api/v1/auth/mfa/` (also what DEPLOYMENT §12.9 documents). The 403 `details.enrolment` and the 401 login message both direct users to `/api/v1/auth/mfa/enroll/`, which is a 404. Worse, `gate_login_enrolment` refuses a factor-less listed-role user **at login** once the 14-day window has passed. No token is minted, and `POST /auth/mfa/` is `IsAuthenticated`, so the instructed action cannot be performed even with the right URL. The only exit is "ask your organisation manager to re-save the MFA policy".

**Impact.** A fail-closed gate that is working as designed, but its remedy text is wrong and, for the login case, self-defeating. Past-window listed-role users, who are exactly the people the control targets, are locked out until a human intervenes. Three tests assert the incorrect string, so the defect is *protected* by the suite.

**Recommended fix.** Correct the constant to `/api/v1/auth/mfa/` and update the three pins. For the login case, either allow a restricted "enrolment-only" token (scope-limited JWT that only permits `/auth/mfa/*`) or state the manager-resave remedy as the primary instruction.

---

#### AUD-05 — GST filing staleness gate uses `issue_date`; the F5 computes on `COALESCE(tax_point_date, document_date)`
| | |
|---|---|
| **Location** | `gst/services/return_service.py` → `file_return()` (P145 staleness gate: `InvoiceDocument.objects.filter(issue_date__gte=period_start, issue_date__lte=period_end, updated_at__gt=computed_at)`) vs `gst/services/calculation_service.py:295` and the schema's `gst.compute_f5_return` (`COALESCE(d.tax_point_date, d.document_date) BETWEEN …`) |
| **Confidence** | **Reasoned** (the two predicates and the date-moving code are all read; `issue_date` is confirmed to map to the `document_date` column; no end-to-end test was run) |

**Description.** `payment_service` (L785-787) moves a SALES document's `tax_point_date` *back* to an earlier payment date when a payment is allocated (IRAS earlier-of rule). `issue_date` is unchanged. Scenario: the June return is computed, then a payment dated 28 June is allocated to an invoice dated 3 July. The invoice's tax point moves into June and its `updated_at` is later than `computed_at`. The gate only inspects documents whose `issue_date` is in June, so it does **not** see the change. The filing proceeds with figures that omit that supply's output tax (Boxes 1/6 under-stated).

**Impact.** Silent under-declaration of output tax on a statutory return. Likelihood depends on how often payments are back-dated after computation, but the control exists *precisely* to catch this class (audit 1 H-02, gate 3), and its predicate is on the wrong column. Under-declared GST is a penalty/voluntary-disclosure (F7) matter for the registrant. Severity is Medium by the edge-case rule; treat it as High for GST release gating if back-dated payments are common in your user base.

**Recommended fix.** Use the same basis as the computation:
```python
from django.db.models import Q
period = (Q(tax_point_date__range=(start, end))
          | Q(tax_point_date__isnull=True, issue_date__range=(start, end)))
stale_document = InvoiceDocument.objects.filter(
    period, org_id=org_id, updated_at__gt=gst_return.computed_at
).exists()
```
Add a RED-first test: compute → allocate an earlier-dated payment to a later-dated invoice → `file_return` must refuse. Also consider the reverse case (a document that previously sat in the period and was voided or re-dated).

---

#### AUD-06 — F5 Box 13 "Revenue" is document-sourced, not P&L revenue-sourced (registered, open)
| | |
|---|---|
| **Location** | `AGENTS.md` §GST F5 Box Model (`Box 13 = Σ approved sales documents`); CHANGELOG/P178 text: "the GL-sourcing leg stays registered" |
| **Confidence** | **Reasoned from documentation only.** The compute path for Box 13 was **not** read. Treat as unverified until checked. |

**Description.** IRAS defines Box 13 as the period's revenue from the profit-and-loss account (operating income; excluding fixed-asset disposal proceeds, grants and amounts collected for others), and it is acknowledged to differ from Box 4. A document-sum can diverge from the ledger (journal-only revenue, credit-note timing, non-operating income posted to revenue accounts). The maintainers already track this as an open product decision (P178, report 1 M-08).

**Impact.** Mis-stated Box 13. IRAS treats it as a best-estimate field, and, per a secondary source (`business-software.com`, not IRAS primary), an error in Box 13 alone does not trigger a correction return, so this is Medium and not High. It is still a regulatory-accuracy gap for a platform that advertises "IRAS 2026 Compliant".

**Recommended fix.** Source Box 13 from GL accounts flagged as operating revenue, reconcile against the document sum, and surface the difference as a warning (the existing GL↔F5 reconciliation invariant is the natural home).

---

### 🟢 LOW

| ID | Finding | Location | Evidence | Fix | Confidence |
|---|---|---|---|---|---|
| **AUD-07** | **HTTP 500 on non-ASCII `totp_code`.** The login serializer accepts any string ≤ 64 chars. For MFA accounts it reaches `hmac.compare_digest(str, str)`, which raises `TypeError` for non-ASCII `str`. Only reachable after a correct password, so it is not a bypass. The 500 (rolled back by `ATOMIC_REQUESTS`) means the device failure counter is not incremented for that attempt. | `mfa_service._matched_counter()`; `LoginSerializer.totp_code` | R3: `NON-ASCII totp_code -> 500` | Validate `totp_code` against `^[0-9A-Za-z\- ]{1,64}$` in the serializer, or compare bytes (`.encode()`) with a try/except that maps to `invalid_totp`. | **Verified** |
| **AUD-08** | **MFA deactivation needs only the password.** `deactivate()` does not require a current TOTP/recovery code or passkey assertion, and does not check the privileged-role doctrine. Anyone with a hijacked session plus the password can strip the factor within the grandfather window. Fail-closed later: privileged actors without a factor are refused at seams after the window. | `mfa_service.deactivate()` | Code read | Require a fresh step-up (or the factor itself) to disable; block disable for privileged members unless another factor remains. | Reasoned |
| **AUD-09** | **`amend_return` has no step-up gate.** It irreversibly marks FILED → AMENDED (no way back; only F7 follows) with `CanFileGST` only. `file_return` and `pay_return` are gated; the DEPLOYMENT §12.10 "four sensitive seams" list omits it. | `return_service.amend_return`; `require_step_up` call sites | grep: only L713 (file) and L1640 (pay) in `gst/` | Add `require_step_up(filer_id, scope="amend", sid=…)` for parity. | Reasoned |
| **AUD-10** | **Service layer accepts a blank `filing_reference`.** P176 made it required at the API serializer, but `file_return(...)` still does `iras_confirmation = filing_reference or ""`. CLI/Celery/shell callers bypass the evidence rule. | `return_service.py` (`iras_confirmation = filing_reference or ""`); `serializers.py:749` | Code + serializer read | Enforce non-empty (and `VARCHAR(50)`) at the service boundary. | Verified (by code) |
| **AUD-11** | **`create_return_periods(periods=N)` counts skipped periods.** `for _ in range(periods)` with `continue` on existing periods means "create 12" can create fewer. Cosmetic/ergonomic; quarterly/monthly date arithmetic itself reads correct. | `return_service.create_return_periods` | Code read | Loop until N *created*, or document the semantics as a window. | Reasoned |

---

### ⚪ INFORMATIONAL

- **AUD-12 — Documentation drift (Verified by reading).**
  - `AGENTS.md` / PAD §"GST F5 Box Model" lists only boxes 1–8, 13, 14 and labels **Box 14 "Reverse charge supplies"**. On the current IRAS form Box 14 is the *"imported services / low-value goods under reverse charge"* declaration, and Boxes 9–12 and 15–21 are missing from that table. The code and schema are the 21-box model.
  - `README.md` §Known limitations says *"F7/F8 return types — … no generation path exists"*, but `return_service` implements `request_f7`, `propose_f7_figures`, `propose_lpa` and `create_f8_final`.
  - `AGENTS.md` is internally inconsistent: Key Metrics "4,227 Tests Passing" (3022 + 1119 + 86) vs the Test Breakdown row "Total Passing 4,110".
  - PostgreSQL version statements vary (README badge `16+`, schema guard `16+`, AGENTS text "17 verified").
- **AUD-13 — "FILED" is a self-attested record, not an IRAS submission.** There is no IRAS API integration. The platform records the filer's declaration (with the myTax reference at the API level, a SHA-256 declaration digest and structured overrides). The product copy "IRAS Compliant" and the README badges ("IRAS 2026 Compliant", "security audit findings closed") are self-assertions. Recommend neutral wording, for example "supports preparing IRAS F5 figures; submission is made on myTax", and keeping the P159 claims-registry doctrine. The declaration digest (`snapshot_sha256`) is an integrity checksum, not tamper-evidence (no key or hash-chain).
- **AUD-14 — Verification-environment finding.** The schema's PostgreSQL ≥ 16 guard aborts only its own `DO` block under `psql` without `ON_ERROR_STOP`; everything else loads on PG 15. Fine for the sandbox, but note that this guard is advisory under default `psql` flags.

---

## 4. GST F5 compliance matrix

Reference: current IRAS F5 (21 boxes, checked via the IRAS myTax help text and 2025–2026 secondary descriptions; the current primary IRAS page was not fetched, so box semantics are *Reasoned*).

| Box | IRAS meaning | LedgerSG implementation | Assessment |
|---|---|---|---|
| 1–3 | Std-rated / zero-rated / exempt supplies (excl. GST) | Computed per tax-code `f5_supply_box`, on tax-point basis | ✅ consistent |
| 4 | = 1 + 2 + 3 | Derived; `chk_box4_total` | ✅ DB-enforced |
| 5 | Taxable purchases (excl. disallowed input tax) | Computed (`f5_purchase_box`) | ✅ (not deep-verified) |
| 6 | Output tax due | Computed; override allowed with evidence | ✅ |
| 7 | Input tax and refunds claimed | Computed, claimable only, apportionment (P109) | ✅ with disclosed residuals (README) |
| 8 | = 6 − 7 | Derived; `chk_box8_net` | ✅ DB-enforced |
| 9–12 | MES/3PL imports; tourist refunds; bad-debt relief; pre-registration | Manual numeric boxes with override evidence + review gate | ✅ acceptable (IRAS asks Yes/No + amount) |
| 13 | Revenue (from P&L) | Document-sourced | ⚠ AUD-06 |
| 14–17 | RC imported services / marketplace / LVG declarations | Manual numeric boxes | ✅ representation; label drift in docs (AUD-12) |
| 18 | = Box 8 | Derived; `chk_box18_net` | ✅ |
| 19, 21 | Deferred import GST / IGDS goods value | Manual (IGDS-only) | ⚠ README itself notes 18–21 are IGDS-scoped yet computed for every filer; confirm they are left blank for non-IGDS filers |
| 20 | = 18 + 19 | Derived; `chk_box20_total` | ✅ |
| Due date | 1 month after period end | Last day of the following month (monthly and quarterly, offset-anchored) | ✅ read-verified |
| Negative boxes | IRAS accepts none | Refused at entry and at the filing boundary; DB CHECK on Box 13 (P178) | ✅ |
| Late filing | Penalties assessed by IRAS | Reminders D-14/D-3/D+1; late flag (tests exist); no penalty invention | ✅ (flag logic not read) |
| Records (5 yr) | Retain 5 years | Append-only `audit.event_log`; PDPA retention logic not reviewed | ⚠ not verified |
| Filing integrity | Figures = books at filing time | Review gate, staleness gate, segregation of duties, step-up | ⚠ staleness basis AUD-05 |
| F7 / F8 | Voluntary disclosure / final return | Implemented (docs say otherwise: AUD-12) | ✅ exists; depth not reviewed |
| GST rate | 9% | Documented 9% SR; rate bands tested (`test_historical_rate_bands_p131`) | ➖ not independently verified |

---

## 5. MFA review matrix

| Control | Finding |
|---|---|
| TOTP crypto | `pyotp` (no hand-rolled HMAC); secret Fernet-sealed; constant-time compare ✅ (but AUD-07) |
| Anti-replay | `last_used_counter` pinned in the `UPDATE … WHERE`; concurrent same-code verify loses ✅ |
| Lockout accounting | `F()` increments, conditional lock ✅ (design issue AUD-03) |
| Recovery codes | 128-bit, sha256 at rest, single-use conditional consume ✅. Legacy 40-bit codes still accepted (documented) |
| Enrol / confirm / deactivate re-auth | Password re-auth; sessions revoked on arm/disarm ✅ (deactivate strength AUD-08) |
| Login gate | TOTP ✅; **passkey ✗ (AUD-01)** |
| Step-up window | sid-bound, 300 s TTL, fail-closed for sid-less callers ✅; coverage gap on `amend_return` (AUD-09) |
| Privileged-role doctrine | 14-day grandfather window + typed refusal ✅; remedy text/URL wrong, login dead-end (AUD-04) |
| RLS on MFA tables | owner-conjunct policies ✅; GUC scope bug (AUD-02) |
| Rate limiting | Per-endpoint knobs present on all MFA/WebAuthn views ✅ (not exercised: disabled in test settings) |
| Audit trail | `MFA_ENABLED/DISABLED/STEP_UP/PASSKEY_*` auth-shape rows ✅; failed-audit swallowed with a warning (acceptable, documented) |

---

## 6. Positive observations
- Strong separation of concerns: SQL-first schema, service layer, DB CHECKs mirroring statutory identities (`chk_box4/8/18/20`, Box 13 non-negative at FILED).
- Concurrency handled deliberately (`select_for_update`, conditional `UPDATE`, savepoints around unique-violation races).
- Honest-documentation culture (claims registry, correction notes, known-limitations register); the GST Box 13 concern is already pre-registered by the maintainers.
- The filing gate stack (review → segregation of duties → staleness → negative-box → step-up) is a mature control design. AUD-05 is a predicate error inside an otherwise good control, not a missing control.
- MFA test depth is high (152 MFA tests pass in an independent environment).

---

## 7. Recommended remediation order
| # | Action | Finding | Effort |
|---|---|---|---|
| 1 | Always refuse passkey users at password login; add R1 regression test | AUD-01 | S |
| 2 | `set_config(..., true)` + connection-checkout GUC reset; add R2 test | AUD-02 | S |
| 3 | Staleness gate on tax-point basis + RED-first test | AUD-05 | S |
| 4 | Fix enrolment URL, update 3 pins, design the enrolment-only token | AUD-04 | M |
| 5 | Lockout redesign (reset after full auth; recovery-code path under lock) | AUD-03 | M |
| 6 | Serializer charset for `totp_code`; step-up on deactivate and amend; service-level `filing_reference` | AUD-07/08/09/10 | S |
| 7 | Box 13 GL sourcing and reconciliation warning | AUD-06 | M-L (product decision) |
| 8 | Reconcile docs (box table, F7/F8, metrics, PG version) and soften compliance badges | AUD-12/13 | S |

**Hand-off.** Nothing was committed or pushed. This was a read-only audit of a third-party repository I have no write access to, and the request was for a report. Findings AUD-01, 02, 05 and 07 each have a reproduction or a described RED test (Appendix A) that can be dropped into `tests/security/` before the fix. AUD-05 has no executed repro; its test is described in the finding.

---

## Appendix A — Reproduction harness (executed)
Scratch tests used for R1–R3. They were run against the clone and removed afterwards (the repo tree is unchanged). They import the repo's own helpers `_enroll_passkey`/`_enroll_totp` from `tests/security/test_webauthn_p139.py`. The versions below are condensed; the executed versions also printed the control and the status codes.

```python
import pytest
from django.db import connection, transaction
from rest_framework import status
from tests.security.test_webauthn_p139 import LOGIN, _OLD_PW, _enroll_passkey, _enroll_totp


@pytest.mark.django_db
def test_R1_passkey_only_user_logs_in_with_password_plus_junk_totp_code(api_client, test_user):
    _enroll_passkey(test_user)
    r1 = api_client.post(
        LOGIN, {"email": test_user.email, "password": _OLD_PW, "totp_code": "000000"}, format="json"
    )
    assert r1.status_code == status.HTTP_401_UNAUTHORIZED   # FAILS today: 200 + tokens


@pytest.mark.django_db(transaction=True)
def test_R2_login_context_guc_is_session_scoped_and_leaks(api_client, test_user):
    with transaction.atomic():
        _enroll_totp(test_user)
    api_client.post(LOGIN, {"email": test_user.email, "password": _OLD_PW}, format="json")
    with connection.cursor() as c:
        c.execute("SELECT current_setting('app.current_user_id', true)")
        assert c.fetchone()[0] in (None, "")                 # FAILS today: the user's UUID


@pytest.mark.django_db
def test_R3_non_ascii_totp_code_on_mfa_account_is_a_server_error(api_client, test_user):
    with transaction.atomic():
        _enroll_totp(test_user)
    api_client.raise_request_exception = False
    r = api_client.post(
        LOGIN, {"email": test_user.email, "password": _OLD_PW, "totp_code": "é23456"}, format="json"
    )
    assert r.status_code < 500                               # FAILS today: 500
```

### Re-running
```bash
cd apps/backend
# PostgreSQL ≥16 + schema loaded into test_ledgersg_dev; non-superuser role recommended to exercise RLS
export SECRET_KEY=<throwaway> DB_HOST=localhost DB_USER=<role> DB_PASSWORD=<pw> DB_NAME=test_ledgersg_dev
pytest tests/security/test_zz_audit_repro.py -s      # expect 3 failures until AUD-01/02/07 are fixed
pytest tests/security/test_mfa_*.py tests/security/test_webauthn_p139.py tests/gst -q
```
My environment: Python 3.12.16, Django 6.0.10, PostgreSQL 15.20 (superuser role), locmem cache. Use `--ds` with a settings module that overrides `CACHES` if Redis is unavailable.

## Appendix B — Skills applied
| Skill (repo `skills/`) | Used for |
|---|---|
| `code-review-and-audit` | Tiered pipeline, severity matrix, report structure; Python runners not used (the skill's own *Native CLI Fallback Protocol* applied: manual review plus `pytest`) |
| `security-and-hardening` | Broken-authentication checklist (session/MFA), "fail-closed" review |
| `vulnerability-scanner` | OWASP A01/A07/A10 mapping; fail-open vs fail-closed table (found AUD-01) |
| `code-review-checklist` | 12-category sweep: correctness, security, performance (N+1 not examined in depth), tests, docs |

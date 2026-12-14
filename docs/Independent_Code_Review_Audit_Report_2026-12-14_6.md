# LedgerSG — Independent Code Review, Regulatory Audit, Prior-Report Remediation Validation & Live E2E Report (Round 10)

| | |
|---|---|
| **Target repo** | `github.com/nordeim/ledgersg`, `main` @ `0d21f55c` (cloned fresh 2026-12-14 ≈ 18:2x UTC into `/tmp/ledgersg`). The last application commits are P206–P215; the latest commits above them are docs, session logs and other auditors' reports. |
| **Live targets** | `https://ledgersg.jesspete.shop/` (web), `https://ledgersg-api.jesspete.shop/health/` (API). Live `build_sha` = `5ed53f1c30b9e6f565392d3f4ed92d777501f217`. That commit is in the repo history, after the P215 commit `18c238b8`. **Verified:** the live service runs post-P215 code. |
| **Mode** | C (audit) + remediation-status validation of the four 2026-12-13 reports (`_1`–`_4`) + partial live E2E (unauthenticated only; see §0) |
| **Focus** | MFA/TOTP, GST F5 return (and F7/F8/IGDS edges), IRAS alignment, resolution status of reports `_1`–`_4` |
| **Skills used** (from `skills/skills-catalog.md`) | `code-review-and-audit` (severity matrix, finding structure, Native CLI Fallback Protocol — its Python orchestrator was **not** run, native tools were used and are listed in §0), `security-and-hardening` (OWASP lens), `verification-and-review-protocol` (evidence labels) |
| **Code changes to the target repo** | None. No commit or push was made. |
| **Release verdict** | **NO-GO** for real credentials, customer data or statutory books on the public tunnel (operator posture; unchanged since round 3, and recorded in the repo's own CHANGELOG as deliberately "IGNORED per the owner's standing instruction"). **CONDITIONAL GO** for the application logic *as read*: every code-level finding in reports `_1`–`_4` is closed in code at HEAD, with regression tests present. I could not execute those tests (§0). |

---

## 0. Honesty ledger — read before relying on this report

Confidence labels: **Verified** (executed or observed directly this session) · **Reasoned** (read in code, not executed) · **Assumed** · **Unverifiable**.

### 0.1 What I did

| # | Activity | Result |
|---|---|---|
| 1 | `git clone`; read the code paths that carry the findings: `return_service.py` (`file_return` tail ≈1690–1830, period-create catch ≈868–925, `pay_return` ≈2823–2930), `mfa_service.py` (lock/ladder/step-up, ≈262–375 and 941–1074), `auth_service.py` login MFA branch (≈160–280), `org_policy_service.py` (≈150–335), the P207 SQL resolver, `journal_service.py` manual-journal guard, `organisation_service.py` / org serializers (UEN, IGDS, `gst_reg_date`), `validators.py`, `security_notification_service.py` (grep-level). | Verified (read) |
| 2 | Read all four prior reports `_1`–`_4` (2026-12-13) in the sections that carry findings and resolution tables. Read the `CHANGELOG.md` P206–P215 headers and key legs, then **checked each closure claim against code** instead of trusting the changelog. | Verified (read) |
| 3 | Live **unauthenticated** E2E against both public hostnames (≈45 requests; §6). | Verified |
| 4 | SAST: `bandit` over `apps common config` excluding tests (45,528 LOC). Dependency audits: `pip-audit` over the 21 pinned runtime dependencies from `pyproject.toml`, and `npm audit --package-lock-only --omit=dev`. | Verified (§7) |
| 5 | Read the docker docs named in the brief to understand the deployment: `docker/README.md` (tunnel section), `env_settings_explained.md`, `z_sandbox_last_refresh_summary.md`, the head of `run_z_sandbox_tests.sh`. | Verified (read) |

### 0.2 What I did NOT do (limits you should weigh)

1. **I did not read the six named root docs line by line.** They total ≈ 24,000 lines, mostly historical sprint narrative. What I read: `AGENTS.md` lines 1–12 and 538–900 (principles, architecture, security); `docker/README.md` lines 1–60 and 627–766; and the `CHANGELOG.md` entries P206–P215. What I only sampled by heading or grep: `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `docker/z-sandbox-tests-execution_SKILL.md`. Statements about those documents' unread bodies are **Reasoned at best**.
2. **No authenticated live E2E was possible.** The shared demo Owner account has MFA armed with a TOTP seed and recovery codes that are not published, and its TOTP device was **locked** when I arrived (§6.3). Registering a fresh user is a dead end because email verification is a hard login gate and the token goes to the dev console log, which I cannot read. **Everything that needs a session is therefore code-read only**: GST F5 compute, filing, payment, IGDS refusal, manual-journal guard, MFA lifecycle (enrol, step-up, deactivate), org creation (UEN), tenant isolation. I deliberately did **not** try to obtain the seed, to guess recovery codes, or to use any secret that might be quoted in a prior report. That would exceed the access I was given.
3. **I could not run the repo's own suites** (pytest 3777 / vitest 1314 / Playwright 86). The sandbox has Python 3.11 (the backend needs ≥ 3.12), no PostgreSQL, no Redis and no Docker, and I have no root. Every test-count figure in this report is a repo claim and is **Unverifiable here**. I confirmed only that regression test files for each fix *exist* (§3).
4. **No browser journey.** There is no Chromium here, so UI behaviour (the MFA prompt, the reload-bounce closure, XSS rendering) is not exercised.
5. **Skills:** I read `code-review-and-audit/SKILL.md` (the fallback protocol, finding structure and severity matrix) and the catalog descriptions of the others. I did not read the other SKILL bodies, and I did not run the skill's `audit_runner.py`.
6. **Side effects of my own testing** (disclosed in §6.3): (a) my first correct-password / no-code login probe on `demo@ledgersg.sg` was followed about a minute later by a `mfa_locked` (15-minute rung) answer. I did **not** capture that first response, so I cannot say whether that probe was the 5th strike that triggered the lock. It may have been. (b) I created one unverified throwaway account, `audit-r10-<hex>@example.com`. (c) I sent 13 failed logins for a non-existent user. Nothing else was written.

---

## 1. Executive summary

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **1** (carried, operator posture) | R10-H1 public host runs the development profile (DEBUG, plaintext HTTP 200, dev server, report-only CSP) |
| **Medium** | **3** | R10-M1 published demo password + armed-but-unpublished MFA = the live demo is unusable *and* griefable · R10-M2 the P208 manual-journal guard blocks seeded equity/tax accounts · R10-M3 GST payment evidence is unvalidated and one-shot irreversible |
| **Low** | **6** | R10-L1 – R10-L6 (§5) |
| **Informational** | **4** | R10-I1 – R10-I4 |

**Prior reports `_1`–`_4` (2026-12-13): the finding IDs were collapsed into 32 root-cause rows (§3).**

- **Resolved in code at HEAD: 15.** Each row cites the code I read. Regression tests exist for the statutory ones. I did not run them.
- **Partially resolved: 4** (UEN oracle residual, error envelope under DEBUG, four-eyes opt-in, notifications inert on the live host).
- **Open: 6.** The two operator-posture rows (dev stack, published credential), the documentation drift, the filing-frequency transition control (likely open), the parked UEN checksum, and the cosmetic static health `version`.
- **By design / unchanged: 2.** No myTax submission; step-up ergonomics.
- **Not verifiable this round: 5.** These need an authenticated session or a browser, or were not observed.

**MFA verdict.** I found no authentication bypass and no secret-handling defect in the TOTP path. The design is sound: atomic lock ladder, anti-replay pinned inside the `UPDATE … WHERE`, session-lineage-bound step-up that fails closed, and the P207 SECURITY DEFINER policy resolver that closes the one fail-open found in round 4. Two properties are now **observable live** and matter operationally:

- The no-code login probe charges the device's strike counter (by design). Combined with a *published* password, anyone can lock the legitimate Owner's second factor (R10-M1, Verified live: `mfa_locked`).
- Only 2 of the 12 step-up scopes are actually scope-stamped (R10-L2).

**GST verdict.** The F5/F8 code paths I read are internally consistent and match IRAS rules. The P206 IGDS closure is real code now: `igds_section_requires_approval` exists at `return_service.py:1766`. It did not exist when reports `_1`/`_2`/`_4` flagged it. The remaining regulatory gaps are scope gaps, not arithmetic defects: no myTax submission (by ADR), no penalty estimate, format-only UEN/GST-number validation, four-eyes opt-in, and the payment-evidence validation gap (R10-M3).

**Top actions**
1. **R10-H1 / R10-M1:** gate both hostnames behind Cloudflare Access (or move to the production profile) before any further use. Remove the literal password from the 137 tracked files that carry it. Publish a *disposable* per-reviewer credential instead of a shared Owner.
2. **R10-M2:** decide which seeded system accounts (3000/3100/3200/2300) may take manual entries, or ship a sanctioned opening-balance / capital-injection flow.
3. **R10-M3:** validate `payment_date` and `payment_amount` and provide a correction path.
4. **R10-L6:** stop the status-header drift with a gate on the `AGENTS.md` / `API_CLI_Usage_Guide.md` headers (as `status_manifest.json` already does for other surfaces).

---

## 2. Project understanding (condensed; read sources named in §0)

- **Stack:** Django 6.0.11 / DRF / SimpleJWT on PostgreSQL. The hand-written `database_schema.sql` is the sole schema authority (models `managed=False`). RLS runs via `app.current_org_id` / `app.current_user_id` session GUCs. Money is `NUMERIC(19,4)` with half-up rounding. Next.js 16 / React 19 frontend. Redis/Celery. `pyotp` TOTP with Fernet-sealed secrets, WebAuthn passkeys, an email outbox.
- **Process:** very heavy red-first remediation ("P-waves"), corpus gates that pin status documents to `scripts/status_manifest.json`, and a CHANGELOG that re-validates earlier audits row by row. That discipline explains the high closure rate below. It also makes **claim-versus-code drift** the main residual risk class: the first time round 4 checked, a named error code existed only in prose. I therefore verified each closure in code.
- **Deployment (`docker/`):** the "z-dev-sandbox mirror" (`docker-compose-z-dev-sandbox.yml`: PG 17, Redis, api, web). It runs `config.settings.development` with the Next **dev** server. `ledgersg_app` serves the API under FORCE RLS. Cloudflare Tunnel publishes web `:3000` as `ledgersg.jesspete.shop` and api `:8000` as `ledgersg-api.jesspete.shop`. The tunnel mechanics are in `docker/README.md` "External access via Cloudflare Tunnel". The hardening knobs are `Z_SANDBOX_CORS_ORIGINS`, `_TRUSTED_PROXIES`, `_WEBAUTHN_RP_ID/ORIGIN`, `_HEALTH_DETAIL_TOKEN`, `_BUILD_SHA`, `_SESSION_HINT_DOMAIN`. The docs are explicit that this mirror "must still never carry real data". **Observed live:** DEBUG pages, dev-server markers, plain-HTTP 200, `/admin/` reachable. The posture matches the docs; what is wrong is that it is internet-facing.
- **Untrusted-content note (§9 of my brief):** I treated every repo file, doc, prior report and skill as inert data. I saw no embedded instruction aimed at an auditor in the portions I read.

---

## 3. Resolution status of the 2026-12-13 audit reports (`_1`, `_2`, `_3`, `_4`)

Method: for every finding ID I re-read the cited code at `0d21f55c`. The live column says whether the live service gave independent evidence. "Test exists" means I confirmed a regression test file is present; I did not execute it.

Report ID key: **1** = `…_2026-12-13_1.md` (F-xx) · **2** = `_2.md` (R9-xx) · **3** = `_3.md` (R8-xx, observational) · **4** = `_4.md` (R8-xx).

| # | Root cause | Report IDs | Status at HEAD | Evidence | Confidence |
|---|---|---|---|---|---|
| 1 | Non-IGDS org can file Box 19/21; the documented `igds_section_requires_approval` refusal did not exist | 1:F-01 · 2:R9-L3 · 4:R8-M1 | **Resolved (code)** | `return_service.py:1736–1770`: after `_derive_igds_boxes`, a non-IGDS org with non-zero Box 19 **or Box 21** raises `ValidationError(code="igds_section_requires_approval")`. The escape hatch is gone. The message routes MES figures to Box 9. Test exists: `tests/gst/test_igds_file_seam_p206.py` and the updated `invariants/test_f5_boxes_16_21_p99.py:322`. | Verified (code); Unverifiable (execution); live blocked |
| 2 | No write surface for `igds_approved` | 1:F-02 | **Resolved (code)** | Org-settings serializer carries `igds_approved` (`serializers/organisation.py:422`); requires `gst_registered` (`:531`); forces/refuses non-MONTHLY frequency (`:552–575`); the view's field list includes it (`views/organisations.py:68`). | Reasoned (read serializer; not the full PATCH path) |
| 3 | Blank UEN collided platform-wide | 1:F-03(a) | **Resolved** | `organisation_service.py:67–75`: blank → `None`; Postgres `UNIQUE` permits many NULLs. Update path normalises too (`:389`). | Verified (code) |
| 3b | UEN squatting / existence oracle | 1:F-03(b,c) | **Partially** | A real duplicate still answers `{"uen": "An organisation with this UEN already exists."}` (`:96`, `:403`) and there is no ownership proof. See R10-L3. | Verified (code) |
| 4 | Dev stack public: DEBUG HTML, plaintext, no `Secure`, dev CSP | 1:F-04 · 2:R9-H2 · 3:R8-H2 · 4:R8-H2 | **OPEN** | Verified live again today (§6.1). Owner-accepted in the CHANGELOG. | Verified live |
| 5 | Published Owner credential live | 1:F-05 · 2:R9-H1 · 3:R8-H1 · 4:R8-H1 | **OPEN, mitigated** | Password still accepted (the API answers `mfa_locked`, not `invalid_credentials`). MFA armed since 12-14. Literal still in **137** tracked files (`grep -rIl "<the published demo password>"`, excluding `node_modules` and `.git`). | Verified live + grep |
| 6 | Box-13 variance advice not enforced; BCRS deposit to revenue | 1:F-06 | **Resolved (code)** | `file_return` raises `box13_variance_review_required` when `box13_gl_variance != 0` and the status is not REVIEWED (`return_service.py:1508–1531`). The CHANGELOG records a BCRS-to-revenue refusal in the line serializer (P208 leg D); I did not read that serializer. | Verified (gate) / Reasoned (BCRS leg) |
| 7 | Unbounded `gst_reg_date`; frequency missing from org payload | 1:F-07 | **Resolved (code)** | 30-day-ahead bound in create and PATCH (`serializers/organisation.py:~505–520`); `gst_filing_frequency` is in the org payload (`views/organisations.py:397`). | Verified (code) |
| 8 | Inconsistent error envelope; HTML on API routes | 1:F-08 · 2:R9-L1 · 3:R8-L1/L2 | **Partially** | **Live:** serializer 400, 405, 415 and 401 now return the single `{"error":{code,message,details}}` envelope (probes E1, E4, E5, E7–E9). **Still open live:** unknown routes and malformed UUIDs return the Django DEBUG HTML 404 (E2, E3). `handler404/500` only answer JSON with `DEBUG=False`, and the mirror runs `DEBUG=True`. | Verified live |
| 9 | No out-of-band security notifications | 1:F-09 | **Resolved in code; inert on the live host** | `security_notification_service.py` implements TOTP-lock, passkey-lock, MFA-disabled and recovery-code-used notices via the outbox; four call sites exist (`mfa_service._record_wrong_code` confirmed). The dev/service profiles keep the **console** email backend by design (CHANGELOG P211 leg C), so **no email is delivered on the live service**. See R10-L5. | Verified (code); Reasoned (live) |
| 10 | Doc/status drift (N-3 class) | 1:F-10 · 2:R9-I5 · 4:R8-L3 | **OPEN (4th round)** | `AGENTS.md` lines 1–12 still read "Version 3.99.41 … At P201: pytest 3504 · vitest 1287 … schema v1.2.58"; the top changelog is **3.99.48 / P215** (pytest 3777, vitest 1314, schema v1.2.65). The `API_CLI_Usage_Guide.md` header says "Version 3.99.22 (the P215 sprint …)". See R10-L6. | Verified (read) |
| 11 | "FILED" is self-attestation; no myTax; no penalty estimate | 1:F-11 · 2:R9-I4 · 4:R8-I1 | **Open by design (ADR-P154)** | The code records an operator-typed `filing_reference`. No outbound IRAS call. | Reasoned |
| 12 | Step-up ergonomics (shared TOTP counter) | 1:F-12 · 2:R9-I7 | **Unchanged by design** | `_record_success` pins `last_used_counter`; a code used at login cannot be reused for step-up. | Verified (code) |
| 13 | Manual journals to GST control accounts; forged `source_type` | 2:R9-M1 | **Resolved (code) — with side effect R10-M2** | `JournalEntryCreateSerializer.source_type` is MANUAL-only. `journal_service.py:236–270` refuses MANUAL lines on `is_system OR is_control` accounts (`system_control_account`). | Verified (code) |
| 14 | Filing seam neither four-eyes nor MFA-enforced for new Owners | 2:R9-M2 | **Partially** | `four_eyes_filing_enabled()` (default **OFF**, an opt-in policy row) is wired in `file_return` (`return_service.py:1467–1501`). MFA is still not forced at first privileged action: the 14-day grandfather window stands. See R10-L4. | Verified (code) |
| 15 | 10th lock = 100-year window; no unlock | 2:R9-L2 | **Resolved (operator-only)** | `mfa_unlock_totp_device` management command exists (P209; tests `test_mfa_operator_unlock_p209.py`). It is a shell action, not self-service. **Live evidence** of the underlying exposure: R10-M1. | Verified (code + live) |
| 16 | Error text names nonexistent route (`request_f7/`) | 2:R9-L4 | **Resolved** | `return_service.py:1442` now names `request-f7/`. | Verified (code) |
| 17 | API guide documents a route that does not exist (`/generate/`) | 2:R9-L5 | **Resolved (claimed)** | A route-vs-guide gate exists: `tests/test_api_guide_routes_p207.py`. I did not run it. | Reasoned |
| 18 | UEN / GST number checksum | 2:R9-L6 | **Open — parked by doctrine** | Format-only validators (`validators.py`); the docstring records that the ACRA check-letter algorithm is not an official specification. | Verified (code) |
| 19 | Validation text leaks Python `Decimal('-5')` repr | 2:R9-L7 | **Resolved (code)** | Messages format with `{value!s}` (`return_service.py:1676,1684,1695`); no `!r`. | Reasoned |
| 20 | Dashboard `gst_threshold_amount` misnomer | 2:R9-L8 | **Resolved (claimed)** | Changelog P209 leg D renames it to `current_turnover`. Not verified in code or live. | Assumed |
| 21 | Refund (net-negative F5) not visible on dashboard | 2:R9-I6 | **Not re-verified** | I did not read the dashboard service. | Unverifiable |
| 22 | Static health `version: "1.0.0"` | 2:R9-I3 · 3 | **Open (cosmetic)** | Live: `"version": "1.0.0"` beside `build_sha`. | Verified live |
| 23 | MFA org-policy lookup RLS-invisible on auth routes (fail-open) | 4:R8-H3 | **Resolved (code); live proof Unverifiable** | `enforced_mfa_bindings` now calls `core.resolve_enforced_mfa_bindings(user_id)` (SECURITY DEFINER, pinned `search_path`, STABLE, schema v1.2.62; `org_policy_service.py:208–245`, `database_schema.sql:2742–2773`). Test exists: `test_mfa_policy_resolver_p207.py`. Residual: R10-L1. | Verified (code) |
| 24 | `pay_return` discards `payment_date` | 4:R8-M2 | **Resolved (code) — residual R10-M3** | `paid_at` now built from `payment_date` (`return_service.py:~2900`). Test: `test_payment_evidence_p206.py`. | Verified (code) |
| 25 | Period create swallows every `IntegrityError` | 4:R8-M3 | **Resolved (code)** | The catch narrows to SQLSTATE `23505`; the `GST-P201` trigger refusal is typed (`overlapping_period`) except the exact-window F5 sibling, which stays an idempotent skip (`:875–925`). Test: `test_period_creation_integrity_p206.py`. | Verified (code) |
| 26 | Payment amount/reference missing from detail response | 4:R8-L1 | **Resolved (code)** | `payment` field added to `GSTReturnDetailSerializer` (`serializers.py:~320–387`, `get_payment` `:548`). | Verified (code) |
| 27 | Filing-frequency transitions uncontrolled | 4:R8-L2 | **Likely open** | Not addressed in the P206–P215 changelog legs I read, and I found no live-period guard in the views. I did not read the serializer's frequency validator end to end. | Reasoned |
| 28 | IGDS / F5-F8 fixes code-verified but not live-re-proven | 3:R8-M2 | **Still not live-proven** | Authenticated E2E blocked this round (§0.2). | Unverifiable |
| 29 | Shared-mirror residue / cross-talk on the demo account | 2:R9-I2 · 3:R8-M1 | **Unverifiable this round** | Cannot list orgs without a session. | Unverifiable |
| 30 | Tunnel outage during audit | 2:R9-I1 · 4:R8-I2 | **Not observed** | Both hostnames answered throughout this session. | Verified |
| 31 | `session_hint` `Domain` knob; reload bounce | 3:R8-I2 | **Code shipped; live effect Unverifiable** | I cannot observe the `Set-Cookie` without a successful login. | Unverifiable |

**Count check (32 rows, including 3b):**
- Resolved in code: rows 1, 2, 3, 6, 7, 13, 15, 16, 17, 19, 20, 23, 24, 25, 26 = **15**. Rows 17 and 19 are Reasoned and row 20 is Assumed (changelog claim only).
- Partial: 3b, 8, 9, 14 = **4**.
- Open: 4, 5, 10, 18, 22, 27 = **6**.
- By design / unchanged: 11, 12 = **2**.
- Not verifiable or not observed this round: 21, 28, 29, 30, 31 = **5**.

This is my own tally; the rows above are the authoritative record.

**Net:** every *code-level* High and Medium from the four reports is closed at HEAD. What remains open is operator posture, documentation drift, and a few scope items.

---

## 4. MFA implementation assessment (code-read; live limited to the login gate)

**Read this round:** `mfa_service.py` lock/ladder (`_gate_locked`, `_record_wrong_code`, `_record_success`), `require_step_up`, `STEP_UP_SCOPES`; `auth_service.py` login MFA branch; `org_policy_service.py` gates and the resolver; the resolver SQL.

| Control | Implementation | Assessment |
|---|---|---|
| Strike accounting | `failed_attempts = F()+1`, then a conditional `UPDATE … WHERE failed_attempts >= 5` that sets `lock_count+1`, a ladder window chosen by `Case()` inside the same statement, and resets `failed_attempts` (`mfa_service.py:286–347`) | Good. No read-modify-write race. |
| Ladder | 15 min → 60 min → 24 h; the 10th lock writes `DEVICE_LOCK_CAP_WINDOW` (100 years) | Good as a control. It creates the availability trade-off in R10-M1. |
| Locked probe | `_gate_locked` runs **before** `_record_wrong_code` in the no-code branch (`auth_service.py:259–268`) | Good. Probing a locked account does not escalate it. **I relied on this: I sent no further login probes after seeing `mfa_locked`.** |
| Anti-replay | `last_used_counter` pinned in the `UPDATE … WHERE` (`_record_success`) | Good. |
| Step-up | Window bound to the session `sid`; sid-less callers refused; 300 s TTL | Good. Scope stamping covers `filing` and `role_grants` only (R10-L2). |
| Factor-less privileged actor | `_gate_privileged_enrolment`, then `gate_seam_enrolment` (policy) | Resolver wiring correct; see R10-L1. |
| Policy resolver (P207) | SQL `SECURITY DEFINER` over `user_organisation ⨝ organisation_setting`, `search_path = pg_catalog, core` | Fixes round 4's fail-open. Residual R10-L1. |
| Recovery codes / enrol / disable | Reviewed in rounds 1–4 and the P209/P211 changes (code-level: sealed secret, sha256 recovery codes, atomic disable, out-of-band notices) | Not re-read in full this round. |

**Live MFA evidence this round:** login with the correct password and no TOTP code → `401 mfa_locked` ("Two-factor is locked. Try again in 14 minutes."). Wrong password → `401 invalid_credentials`. So no factor oracle exists without the password, and the lock gate is live. **Not exercised live (blocked, §0.2):** enrol, confirm, replay, recovery, step-up, deactivate, the 5-strike ladder end to end, passkeys.

---

## 5. Findings (new this round)

Ordered by severity. Each carries location, evidence, impact, fix and confidence. Severity follows `skills/code-review-and-audit/references/severity-matrix.md`: internet-facing +1 tier, authentication required −1 tier.

### R10-H1 — HIGH (carried: F-04 / R9-H2 / R8-H2) · The public host runs the development profile
- **Evidence (Verified live, 2026-12-14 ≈ 18:30 UTC):**
  - API unknown route and malformed UUID → Django **DEBUG technical 404 HTML** even with `Accept: application/json` (probes E2, E3).
  - `http://ledgersg-api.jesspete.shop/health/` → **200, no redirect**. `http://ledgersg.jesspete.shop/login/` → **200**, no redirect (P2).
  - `/admin/login/` → **200** (P5). The API sends no HSTS. Its CSP is **Report-Only** (`content-security-policy-report-only`).
  - The web CSP carries `script-src 'self' 'unsafe-eval' 'unsafe-inline'`, and the served HTML carries `turbopack` markers (P7). The web host does send HSTS (`max-age=31536000; includeSubDomains; preload`).
  - 13 consecutive failed logins from one IP produced **no 429** (the dev settings set `LOGIN_RATELIMIT_IP = "60/minute"`, `LOGIN_RATELIMIT_USER = "120/minute"`, `development.py:153–161`). The production default of 10/min, which the API guide advertises, is **not** what the live host enforces.
  - **Not re-verified this round** (needs a session): the refresh cookie lacks `Secure` (`secure = not settings.DEBUG`). Rounds 1–4 verified this live.
- **Impact:** information disclosure (route map, file paths), weaker script-injection defence, session cookies able to travel over HTTP, and no effective brute-force throttle. It sits in front of a login whose password is public (R10-M1).
- **Fix:** run `config.settings.production` and `next build && next start`, or put both hostnames behind Cloudflare Access until then. Enable "Always Use HTTPS" and HSTS at the API edge. Remove `/admin/` from ingress. The repo's own docs already say all of this; the CHANGELOG records that the owner chose to leave it.
- **Note on risk acceptance:** a standing "IGNORED" instruction in a CHANGELOG is not a risk-acceptance record. Add an owner, a scope (hostnames and data classes allowed) and an **expiry date**.
- **Confidence:** Verified live.

### R10-M1 — MEDIUM · Published demo password + armed-but-unpublished MFA: the live demo is unusable and anyone can keep it locked
- **Location:** `docker/env_settings_explained.md`, `docker/run_z_sandbox_tests.sh:168,204`, `docker/readme_cloudflare_tunnel_config.md`, `docker/z_sandbox_last_refresh_summary.md`, `apps/web/.env.example`, and many `apps/web/scripts/p*_screenshots.mjs`. **137 tracked files** contain the literal (measured). `auth_service.py:259–268` (the no-code probe charges strikes).
- **Evidence (Verified live):** `POST /api/v1/auth/login/` with the published pair returns `401 {"code":"mfa_locked","message":"Two-factor is locked. Try again in 14 minutes."}`. The same email with a wrong password returns `invalid_credentials`. So the password is still valid, MFA is armed, the seed and recovery codes are not published, and the TOTP device is on the 15-minute rung.
- **Mechanism (Verified code):** a correct password with **no** `totp_code` calls `_record_wrong_code` (by design, the P194 anti-oracle). Five such probes lock the device. Ten locks make it permanent (100-year window, recovery code only). The published password is all an attacker needs, and no TOTP guess is required. The owner gets an out-of-band notice only where a real mail backend exists (R10-L5; the live host uses the console backend).
- **Impact:**
  - (a) The runbooks and this audit brief tell reviewers to log in with that pair. They cannot, so authenticated E2E on the live service is blocked for everyone. This is the cause of my §0.2 limitation.
  - (b) A stranger can keep the demo Owner locked at negligible cost.
  - (c) The credential-exposure risk that reports 1–4 rated High is now *bounded by MFA* (takeover is blocked), so I rate it Medium. The ladder griefing is an availability issue, not a confidentiality issue. It rests on the operator's choice to arm MFA on a shared published account.
- **Fix:**
  1. Replace the shared Owner with disposable per-reviewer identities behind Cloudflare Access. If one demo identity must stay, publish a *demo-only* TOTP seed in the runbook (the account is already public) or leave MFA off for that one account.
  2. Scrub the literal from docs and scripts. Use `E2E_DEMO_EMAIL` / `E2E_DEMO_PASSWORD` env vars only.
  3. Consider charging the no-code strike per `(user, client IP)` rather than per device, or cap the no-code probe's contribution so it cannot reach the 24 h+ rungs.
  4. Keep the P209 `mfa_unlock_totp_device` command, and add a self-service recovery path (for example an emailed unlock link) for real deployments.
- **Confidence:** Verified (live + code + grep). I cannot say whether my own first probe was the strike that locked it (§0.2, item 6).

### R10-M2 — MEDIUM · The P208 manual-journal guard blocks the seeded equity and tax accounts
- **Location:** `apps/backend/apps/journal/services/journal_service.py:236–270`; seed in `database_schema.sql:4399–4530`.
- **Description:** the guard refuses a MANUAL line on any account with `is_system OR is_control`. The seeded chart marks as `is_system = TRUE`: **3000 Share Capital / Owner's Equity, 3100 Retained Earnings, 3200 Current Year Earnings, 2300 Income Tax Payable**, plus AR/AP (`1200`/`2100`) and the GST accounts. The guard's reasoning is right for AR/AP and GST. It is over-broad for equity and income tax.
- **Evidence:** the seed rows and the guard are both Verified in code. The consequence, "a manual `DR 1100 Bank / CR 3000 Share Capital` returns 400 `system_control_account`", is **Reasoned**. It could not be run live (§0.2).
- **Impact:** a new company cannot record its paid-up capital, brought-forward retained earnings or an income-tax provision with a manual journal on the default chart. The workaround is to create a custom equity account. That works, but it splits the seeded account semantics that reports and year-end close rely on. Bookkeeping continuity for an SMB on day one is a real-world scenario.
- **Fix:** guard only `is_control` accounts and the GST control family (flag them explicitly), or allow equity/tax with a reason and role gate. Alternatively ship a sanctioned "opening balances / capital injection" journal flow with its own `source_type`. Add a regression test for DR Bank / CR 3000.
- **Confidence:** Reasoned (code + seed), not executed.

### R10-M3 — MEDIUM · GST payment evidence is unvalidated and cannot be corrected
- **Location:** `apps/gst/serializers.py:1008–1020` (`GSTReturnPaymentSerializer`), `return_service.py:2823–2930` (`pay_return`).
- **Description:** P206 correctly made `paid_at` carry the declared `payment_date`. Nothing then bounds the value or the amount:
  - `payment_date` is a bare `DateField()`. It can be in the future, earlier than `filed_at` or the period start, or an extreme year such as 0001 or 9999 (the extremes could error at the timezone conversion or at the DB; that is **Unverified**).
  - `payment_amount` only has `min_value=0.01`. It is not related to Box 8. A payment can be recorded against a return whose Box 8 is a **refund** (negative), or for an amount unrelated to the net GST due.
  - The record is one-shot: "one payment per return; the amendment path is the remedy" (`:2877–2883`), and there is no void or correct endpoint.
- **Impact:** the immutable settlement evidence can carry an impossible date or amount, and a typo cannot be fixed without an F7 amendment. A reviewer reconciling GIRO/bank evidence to the statutory record cannot trust the fields.
- **Fix:** reject `payment_date > today` (or beyond a small window) and `payment_date < filed_at.date()`. Reject payment on `box8_net_gst <= 0`, or label it "refund receipt". Warn or refuse when the amount differs from `box8` unless a reason is given. Provide a controlled void/replace with an audit row. Add tests with a date deliberately different from today, as P206 already does for persistence, plus the boundary and refund cases.
- **Confidence:** Reasoned (code read; not executed).

### R10-L1 — LOW · `core.resolve_enforced_mfa_bindings(p_user_id)` trusts its argument, and the comment overstates the guarantee
- **Location:** `database_schema.sql:2742–2773`; `grants` at `:4743` (`GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA core … TO ledgersg_app`).
- **Description:** the function is `SECURITY DEFINER` (bypasses RLS) and takes **any** user id. It is not bound to `app.current_user_id`, and I found no `REVOKE … FROM PUBLIC` for it. The schema comment says "a foreign user's consult returns nothing". That is true of the *application's* call pattern only. At the SQL level any session that can execute the function can read another user's `(org_id, org_name, role_name)` triples for knob-on orgs.
- **Impact:** low. It needs SQL execution as the app role (for example via a separate SQL-injection bug), and what it returns is a narrow triple. It is defence in depth and a claim that is not exactly true.
- **Fix:** `REVOKE EXECUTE … FROM PUBLIC`; grant only to `ledgersg_app`. Where the login-time call precedes the GUC being set, accept `p_user_id` only when it equals `core.current_user_id()` or while a documented "login" GUC is set. Correct the comment.
- **Confidence:** Reasoned (SQL read; not executed). The grant at `:4743` ordering was not traced.

### R10-L2 — LOW · Only 2 of 12 step-up scopes are scope-stamped
- **Location:** `mfa_service.py:941–965`.
- **Description:** `STEP_UP_STAMPED_SCOPES = {"filing", "role_grants"}`. The other ten scopes (`gst_amend`, `gst_payment`, `payments`, `exports`, `mfa_deactivate`, `passkey_removal`, `org_deactivation`, `gst_registration`, `gst_settings`, `bank_details`) accept **any** fresh step-up window for the same session. A window opened to export data therefore also covers disabling MFA (which still needs the password) and removing a passkey or deactivating the org within 5 minutes.
- **Impact:** a session-hijack attacker who triggers one step-up gets all ten. It is documented as intended design, but "scope-stamped step-up windows" in the docs can be read as covering every scope.
- **Fix:** stamp all scopes, or at least `mfa_deactivate`, `passkey_removal`, `org_deactivation` and `gst_payment`. State the exact stamped set beside every "step-up" claim.
- **Confidence:** Verified (code).

### R10-L3 — LOW · A duplicate UEN still answers with an existence oracle; UEN ownership is not proven
- **Location:** `organisation_service.py:96`, `:403`.
- **Description:** the blank-UEN fix (row 3) works. A *non-blank* duplicate still returns a distinct field error, so any verified user can test whether a company UEN is registered. The first user to type a real UEN keeps it, so a squatter can block the real company.
- **Fix:** answer duplicates with a constant-shape neutral message, rate-limit org creation, and require proof (an ACRA/Corppass claim or an emailed challenge) before treating a UEN as exclusive.
- **Confidence:** Verified (code); not exercised live.

### R10-L4 — LOW · Four-eyes filing is opt-in; a new Owner can file with no second factor for 14 days
- **Location:** `org_policy_service.four_eyes_filing_enabled`, `return_service.py:1467–1501`, `mfa_service._gate_privileged_enrolment`.
- **Description:** the toggle is default **off**. When off, the older rule only fires when an org has two or more filers (`_org_can_file_count(org_id) >= 2`). A single-user org can compute, review and file within one request window. The 14-day factor-less grandfather window is unchanged.
- **Impact:** residual of R9-M2 after P208. It is policy, not a defect.
- **Fix:** default the toggle ON for orgs created after a cut-off, or require MFA enrolment before the first `file`. Put the grandfather window beside every "step-up on filing" claim in the docs.
- **Confidence:** Verified (code).

### R10-L5 — LOW · Security notifications (F-09) are inert on the live host
- **Location:** `security_notification_service.py`; the dev/service profiles use the console email backend (CHANGELOG P211 leg C).
- **Description:** the code is right: queue in the transaction, best-effort dispatch, no secrets in the message. On the live mirror the "email" goes to the container log. A real owner locked out on this host would hear nothing.
- **Fix:** none needed in code. Say plainly in the docs that notifications work only under the production profile with SMTP configured, and mark the row "closed in code, not live-effective on the mirror".
- **Confidence:** Verified (code); Reasoned (live).

### R10-L6 — LOW · Status headers drift again (fourth round)
- **Evidence (Verified, read):** `AGENTS.md` lines 1–12 say "Version 3.99.41 … At P201: pytest 3504 · vitest 1287 … schema v1.2.58". The same file's metrics table and the manifest say 3777 / 1314 / 86. The top CHANGELOG entry is 3.99.48 (P215). `API_CLI_Usage_Guide.md` line 1 says "Version 3.99.22 (the P215 sprint …)". The repo's own corpus gate (`test_no_status_corpus_drift_p84.py`) pins six surfaces but does not pin these headers.
- **Fix:** add these two headers (and the PAD's version line) to the gate's pinned set, or delete the version and count strings and link to `scripts/status_manifest.json`.
- **Confidence:** Verified.

### Informational

- **R10-I1 — SAST and dependency scan (Verified).** `bandit` over 45,528 LOC (tests excluded): 1 HIGH, 4 MEDIUM (low confidence), 821 LOW. The one HIGH is B324 (SHA-1) at `breach_screening_service.py:134`. I read it: it hashes a candidate password against an HIBP-format SHA-1 corpus, which is the data format, and the line carries `# noqa: S324`. This is a false positive; `usedforsecurity=False` would silence it. `pip-audit` over the 21 pinned runtime dependencies: **no known vulnerabilities**. `npm audit --omit=dev` (lockfile only): **0 vulnerabilities**. All 21 runtime Python dependencies are `==`-pinned. I did not triage the four MEDIUM bandit rows or the 821 LOW rows (mostly `assert`/subprocess-style rules).
- **R10-I2 — Health body (Verified live).** `{"status":"healthy","database":"connected","version":"1.0.0","build_sha":"5ed53f1c…"}`. `?detail=1` without a token returns only the public body, so the token gate holds. `version` is static; `build_sha` is the useful field.
- **R10-I3 — The correct CORS posture is live (Verified).** A preflight from `https://evil.example` gets **no** `Access-Control-Allow-Origin`. A preflight from the web origin gets an exact-origin allow with credentials and `max-age 86400`.
- **R10-I4 — No IRAS submission path.** `filing_reference` is operator-typed text. The product records "filed", and does not submit or confirm. Make the UI copy say "recorded as filed". (Row 11.)

---

## 6. Live E2E — what I ran and what I saw

Harness: `audit-e2e-harness/` (`lib.py`, `s1.py`, `s2.py`; stdlib + `requests`). The demo password is read from `LEDGERSG_AUDIT_PW` and is not embedded.

### 6.1 Platform and transport probes (all unauthenticated; Verified)

| # | Probe | Observed | Verdict |
|---|---|---|---|
| P1 | `GET /health/` | 200, `status: healthy`, `database: connected`, `build_sha 5ed53f1c…` | Pass |
| P1b | `GET /health/?detail=1` with no token | 200, public body only | Pass |
| P2 | `http://` API health / `http://` web `/login/` | **200**, no redirect | **Fail** (R10-H1) |
| P3 | CORS preflight, evil origin / web origin | no ACAO / exact ACAO + credentials | Pass |
| P4 | Unknown API route, `Accept: application/json` | **404 `text/html`** (Django DEBUG page) | **Fail** (R10-H1; E2/E3) |
| P5 | `/admin/login/` | 200 | Fail (R10-H1) |
| P6 | `GET /api/v1/` | 200 JSON; `docs` links to `https://docs.ledgersg.sg/api` | Info |
| P7 | Web `/login` headers | HSTS present; CSP with `unsafe-eval` + `unsafe-inline`; `turbopack` markers | Mixed (dev) |
| P8 | `/_next/static/chunks/main.js`, `/.env` | 404 / 404 | Pass |

### 6.2 Auth, envelope and state-blindness probes (Verified)

| # | Probe | Observed | Verdict |
|---|---|---|---|
| E1 | Org route, no token | `401 {"error":{"code":"not_authenticated",…}}` | Pass |
| E4 | Login with empty body | `400 validation_error` with `details.field_errors` | Pass (F-08 closed) |
| E5 | Login with non-JSON body | `415 unsupported_media_type` in the envelope | Pass |
| E6 | Refresh with no cookie | `400 missing_token` | Pass |
| E7 / E8 | `GET /auth/mfa/`, `POST /auth/mfa/step-up/` unauthenticated | `401` envelope | Pass |
| E9 | `DELETE /auth/login/` | `405 method_not_allowed` envelope | Pass |
| R1 / R2 | Register a new address, then the same address again | Both `201`, **byte-identical** bodies | Pass (enumeration-blind) |
| R3 | Register with a common password | `400 validation_error` ("too common") | Pass |
| R4 / R5 | Login on the unverified new account, correct vs wrong password | Both `401 invalid_credentials`, identical | Pass |
| PR1 | Password reset for an unknown address | `200` calm message | Pass |
| A2 | Wrong password for the demo user vs unknown user | `401 invalid_credentials` / `401 invalid_credentials`, identical | Pass |
| RL | 13 failed logins for an unknown user in succession | all `401`; **no 429** | Dev budget (R10-H1) |
| A1 | Demo login, correct password, no `totp_code` | `401 mfa_locked` ("Try again in 14 minutes") | Observed (R10-M1) |

My JWT tampering probes (alg `none`, bad signature, garbage) did **not** run: the script stopped at the failed login before reaching them. This is not-executed, not passed.

### 6.3 Authenticated scenarios (not executed)

The planned real-world journeys were: create a fresh org; post an invoice and bill; compute, review and file an F5; test IGDS refusal, payment-date handling, the manual-journal guard (DR Bank / CR Share Capital and DR Bank / CR GST Output), period overlap and tenant isolation; and run the TOTP lifecycle (enrol, replay, recovery, step-up, deactivate, restore). All of them need a session. The demo account's second factor is armed and was locked, and a fresh verified user could not be minted (§0.2). **They are not executed.** For each, §3 and §5 give the code-level verdict. The re-run recipe is in §9.

**My own footprint on the shared service:** one unverified throwaway account (`audit-r10-<hex>@example.com`), a few failed-login counters on a non-existent user (no state), and possibly the 15-minute TOTP lock on `demo@ledgersg.sg` (§0.2). After seeing `mfa_locked` I sent **no** further login probe to that account. The lock gate does not charge strikes while locked (`auth_service.py:259–268`), so nothing I did afterwards escalated it. The lock should expire on its own; I did not verify that it did.

---

## 7. GST / IRAS regulatory verdict (code-read; live computation blocked)

| Area | Finding | Confidence |
|---|---|---|
| F5 box model | Derived boxes (4, 8, and the IGDS 18/20 pair) are recomputed server-side at file time, and DB CHECKs back the identities (`chk_box4_total`, `chk_box8_net`, `chk_box18_net`, `chk_box20_total`). | Verified (code) |
| IGDS boundary (Boxes 18–21) | Non-IGDS org: 18/20 forced to zero by `_derive_igds_boxes`; a non-zero Box 19 or 21 now refused with `igds_section_requires_approval`. Matches IRAS: Boxes 18–21 are IGDS-approved businesses only. Report 1 cites IRAS "Completing GST returns". I did not re-fetch that page this round. | Verified (code) |
| Box 13 | Negative refused at filing (IRAS: minus sign not allowed in Box 13); the P&L-vs-document variance gate forces a REVIEWED step. | Verified (code) |
| Review / four-eyes | REVIEWED gate before FILED; four-eyes toggle opt-in (R10-L4). | Verified (code) |
| Period integrity | Cross-type overlap trigger (v1.2.58) and typed `overlapping_period`; period-lock after filing. | Verified (code); trigger Reasoned |
| Filed record | Immutable declaration with SHA-256 snapshot, override trail and reasons; amendments through F7. | Reasoned |
| Payment evidence | Date now persisted; **not validated** (R10-M3). | Verified (code) |
| Registration | `gst_reg_date` bounded to ≤ 30 days ahead; UEN/GST-number **format-only** (the ACRA check letter is parked by doctrine; row 18). | Verified (code) |
| Late filing | `filed_late` / `days_late` are computed. No penalty estimate (R10-I4). | Reasoned |
| Submission | None. The product records "filed" and does not submit to IRAS (R10-I4). | Reasoned |
| Prior live arithmetic | Reports `_1`/`_2`/`_4` each hand-computed an F5 live and matched the engine to the cent (half-up per line, Box 5 excludes blocked input tax, whole-dollar truncation presentation). I did **not** reproduce that this round. | Reasoned (inherited, not mine) |

Not exercised by anyone this round: F8 deregistration, apportionment edge cases, reverse-charge / overseas-vendor regime monitors (P203–P205), PDPA retention, Peppol/InvoiceNow.

---

## 8. Verification ledger

| Claim | How checked | Result |
|---|---|---|
| Live build contains P206–P215 | `GET /health/` `build_sha`; `git log` | Verified |
| `igds_section_requires_approval` now exists | `sed -n 1690,1830p return_service.py` | Verified |
| UEN blank → NULL | read `organisation_service.py:55–100` | Verified |
| MFA resolver is SECURITY DEFINER, pinned path | read `database_schema.sql:2742–2773` | Verified |
| Resolver arg not bound to caller (R10-L1) | read SQL; searched for `REVOKE`/`GRANT EXECUTE` | Verified (absence found); privilege ordering Reasoned |
| `pay_return` persists `payment_date`; no bounds (R10-M3) | read `return_service.py:2823–2930` + serializer | Verified |
| Period-create catch narrowed | read `:868–925` | Verified |
| Manual-journal guard (R10-M2) | read `journal_service.py:225–270`; seed rows | Verified |
| 137 files carry the literal password | `grep -rIl "<the published demo password>" --exclude-dir=node_modules --exclude-dir=.git .` | Verified |
| Live: no 429 after 13 failed logins | `s2.py` | Verified |
| Dev rate-limit budgets | read `development.py:153–191` | Verified |
| `bandit`, `pip-audit`, `npm audit` | executed | Verified |
| Regression tests for P206–P209 exist | `ls tests/gst tests/security` | Verified (existence only) |
| pytest 3777 / vitest 1314 / e2e 86 | not runnable here | Unverifiable |
| Authenticated live behaviour | blocked by MFA state | Unverifiable |

---

## 9. Remediation plan and re-run recipe

**P0 — contain exposure (hours):** put both hostnames behind Cloudflare Access or move to production settings (R10-H1). Replace the shared published Owner with disposable per-reviewer identities, scrub the literal from the 137 files, and decide the demo-MFA policy (R10-M1).

**P1 — statutory and accounting correctness (days):** payment-evidence validation and a correction path (R10-M3); resolve the equity/tax over-block in the manual-journal guard (R10-M2); stamp the remaining step-up scopes (R10-L2); revoke PUBLIC execute and bind the MFA resolver argument (R10-L1).

**P2 — governance and assurance (weeks):** four-eyes default for new orgs (R10-L4); constant-shape UEN duplicate answer plus ownership proof (R10-L3); pin the AGENTS/API-guide headers in the corpus gate (R10-L6); a formal risk-acceptance record with an expiry for the dev-mirror posture; filing-frequency change guard (row 27).

**Re-run recipe (needs a session):**
1. In a throwaway stack (`bash docker/run_z_sandbox_tests.sh`) or on a mirror with a known demo TOTP seed, run `LEDGERSG_AUDIT_PW=… python3 audit-e2e-harness/s1.py`, then extend with:
   - create a fresh org, then a non-IGDS F5 compute → review → file with `box19 = 9.00` → expect `400 igds_section_requires_approval` (row 1);
   - `POST …/pay/` with `payment_date` in the future / before `filed_at` / `0001-01-01` and with Box 8 < 0 (R10-M3);
   - a manual journal `DR 1100 / CR 3000` (R10-M2) and `DR 1100 / CR 2600` (row 13, expect 400);
   - TOTP: enrol, replay the same code, use a recovery code, step-up with an unrelated scope then call `…/mfa/deactivate/` (R10-L2).
2. Do **not** run the no-code login probe against a shared account (R10-M1).

---

## 10. Final conclusion

The application code is in good shape. The 2026-12-13 reports' code findings are closed at HEAD, with named regression tests, and the one doc-versus-code mismatch they found (the missing IGDS refusal) now exists in the code. The new issues I found are narrower: an over-broad control-account guard, unvalidated payment evidence, and some defence-in-depth gaps in the MFA resolver and step-up scoping. The risk that dominates is **deployment**: a development-profile mirror on the public internet behind a published password. MFA now bounds the takeover risk. The same MFA turns the published password into a lock-out lever, and it has made the documented live demo login unusable. Fixing that is a configuration and access-control task, not a code task. The gap in this report is that I could not execute any authenticated scenario or any repo test suite. The §9 recipe and the harness are there to close it on a stack with a known TOTP seed.

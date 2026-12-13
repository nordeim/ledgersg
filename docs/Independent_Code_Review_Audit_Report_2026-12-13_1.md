# LedgerSG — Independent Code Review, Regulatory Audit, Prior-Report Validation & Live E2E Report

| | |
|---|---|
| **Target repo** | `github.com/nordeim/ledgersg`, `main` @ `be96e51b` (cloned fresh into `/tmp/ledgersg`). Last application commit is P205 (`2e3c1a2d`); the 7 later commits are deployment notes only. |
| **Live targets** | `https://ledgersg.jesspete.shop/` (web), `https://ledgersg-api.jesspete.shop/health/` (API). Live `build_sha` = `93038159…` — **verified to be an ancestor of `main`** (`git merge-base --is-ancestor`), so the live service is the repo code and not older. |
| **Mode** | C (audit) + remediation-status validation of audit reports `_3`, `_4`, `_5` + live black-box E2E. **No application code in the target repo was modified.** |
| **Focus** | MFA/TOTP, GST F5 return (and F8/IGDS edges), IRAS alignment, resolution status of reports 3/4/5 |
| **Live window** | 2026-12-13 ≈ 16:04 → 16:30 UTC (Cloudflare edge `SEA`) |
| **Release verdict** | **NO-GO for real credentials, customer data or statutory books on the public tunnel** (operator posture, unchanged from rounds 1–5). The application layer is substantially better than the earlier rounds and every prior *code* finding in reports 3/4/5 is closed (with one narrower residual, F-01). I found one new statutory-record defect, one claim-vs-code mismatch and one multi-tenant onboarding defect (§5). |

---

## 0. Honesty ledger — read before relying on this report

Confidence vocabulary: **Verified** (executed/read and observed directly this session) · **Reasoned** (inferred from code read, not executed) · **Assumed** · **Unverifiable**.

**What I did**

1. Cloned the repo and read the code paths in scope **in full** where it mattered: `mfa_service.py` (verify/lock/recovery/step-up/deactivate, lines 233–840), `mfa_crypto.py`, the MFA views, `return_service.py` (IGDS helper, overlap gate, period creation, `file_return` tail), `serializers.get_filing_amounts`, `calculation_service` negative-rate guard, `safe-redirect.ts`, `organisation_service.create_organisation`, `_refresh_cookie.py`.
2. Ran **real-world scenario E2E against the live public services** (§7): 9 scripted stages, ~120 requests, including a full TOTP lifecycle and a full F5 create→compute→file→lock cycle. The stdlib-only harness is delivered in `audit-e2e-harness/`.
3. Confirmed the one IRAS-rule question that drove a finding (Box 9 vs Boxes 18–21) against IRAS's own page (§5 F-01).

**What I did NOT do (limits you should weigh)**

- **I did not read in full the six named docs** (`AGENTS.md` 1,048 lines, `CLAUDE.md` 2,294, `README.md` 2,232, `Project_Architecture_Document.md` 1,011, `docs/DEPLOYMENT.md` 5,666, `API_CLI_Usage_Guide.md` 6,123 — plus the docker docs and start log). They are 22,730 lines in total and mostly historical sprint narrative. I read the head of `AGENTS.md`/PAD, the audit-report bodies for rounds 3/4/5 (+ headers of 6/7), the `CHANGELOG.md` head, `docker/env_settings_explained.md` (first lines), grep-extracted parts of `docker/README.md`, the API guide's outline, and `status_manifest.json`. Architecture statements in §2 rest on those plus code, not on a full read.
- **Skills:** I consulted `skills/skills-catalog.md` and selected `code-review-and-audit`, `security-and-hardening`, `code-review-checklist`, `e2e-testing-lessons`, `webapp-testing-journey`. **I read only their catalog descriptions, not the SKILL.md bodies**; the methodology below follows the system brief (Mode C, severity taxonomy, evidence ledger), not those skill files' scripts.
- **I did not run the repo's own suites** (pytest 3594 / vitest 1312 / Playwright 86). There is no Docker daemon, the repo's Postgres+Redis substrate was not provisioned, and `pip`/venv installs (needed for `bandit`) failed in this sandbox. All test-count claims are **Unverifiable here**. **SAST (bandit) was attempted and did not run.**
- **Email verification is a hard login gate** and the console email backend is not readable from outside, so I could not mint new verified users. All authenticated live work used the **published demo Owner account** (`docker/env_settings_explained.md`), which is itself finding F-05.
- **Not exercised live:** TOTP lock-ladder firing (I deliberately did not lock a shared account), passkeys/WebAuthn (no authenticator), password reset, invitations, F7 amendment filing, F8, Peppol, split-host reload bounce (needs a browser; my client also collapsed duplicate `Set-Cookie` headers, so the `session_hint` cookie was not observed).

---

## 1. Executive summary

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **2** (carried, operator posture) | F-04 dev stack on the public internet · F-05 published Owner credentials live |
| **Medium** | **3** (new) | F-01 documented IGDS refusal does not exist → non-IGDS org files Box 19/20 · F-02 IGDS unreachable (no write surface for `igds_approved`) · F-03 blank-UEN collision + UEN squat/oracle |
| **Low** | **4** (new) | F-06 Box-13 variance warning non-gating / BCRS deposit on revenue · F-07 unbounded `gst_reg_date`, frequency not in org payload · F-08 error-envelope inconsistency · F-09 no out-of-band MFA/security notifications |
| **Informational** | **3** | F-10 doc/status drift (N-3 recurrence) · F-11 filing record is self-attestation, no myTax submission, no late-penalty estimate · F-12 step-up ergonomics |

**Prior rounds 3/4/5:** every code-level finding is **resolved** (verified in code; the ones marked "live" in §3 were also re-probed on the public service). The three posture rows (H-2/H-3/H-04) remain **open and re-verified live**. One earlier "NEW" row (R5-M1, seeded org 404) is **not reproducible** (the live DB was re-seeded; the org-scoped routes answer 200). Details in §3.

**What is genuinely good (Verified live unless marked):** F5 box arithmetic matched my independent hand calculation to the cent (before and after a credit note); per-line half-up GST rounding; IRAS-style whole-dollar *truncation* presentation; GST-lock on filed periods; filed-return immutability (405/400 on edit/recompute/refile); refusal to file a still-open period; Box-13 negative refusal; derived-box override refusal; override-reason and review gates; full-tax-invoice address gate above S$1,000; "cannot charge GST before registration date"; frequency-mixing refusal; state-blind registration/login; CORS reflects only the configured origin; TOTP anti-replay, recovery-code single-use, scoped step-up windows, password re-auth on enrol/disable.

**Top actions:** (1) F-05/F-04 — rotate/remove the demo pair and put the tunnel behind Cloudflare Access or switch to the production profile; (2) F-01 — either implement the documented `igds_section_requires_approval` refusal or correct the docs, and stop non-IGDS filers writing Boxes 19/20; (3) F-03 — make UEN uniqueness a partial index over non-blank values and answer duplicates neutrally.

---

## 2. Project understanding (code + the docs I read)

- **Stack:** Django 6 / DRF / simplejwt, PostgreSQL with hand-written SQL schema as the sole authority (Django migrations off; unmanaged models), RLS via session GUCs, `NUMERIC(19,4)` money with `ROUND_HALF_UP`, Redis/Celery, WeasyPrint, `pyotp` + Fernet-sealed TOTP secrets, `webauthn`; Next.js 16 / React 19 front end. Schema rung v1.2.61, census 42 objects / 141 policies (per repo claims).
- **Live topology (docker docs + observed):** the z-dev-sandbox compose mirror (`config.settings.development`, Next **dev** server) exposed through a Cloudflare Tunnel as `ledgersg.jesspete.shop` (:3000) and `ledgersg-api.jesspete.shop` (:8000). Observed live: Django DEBUG pages, `turbopack` dev markers, `/__nextjs_*` and HMR paths present, so §4's posture findings are by-design for a sandbox mirror but wrong for an internet host holding credentials.
- **Process:** heavy red-first remediation (P-waves), corpus gates pinning status docs to `scripts/status_manifest.json`. That discipline is why most prior findings were closed — and also why **claim-vs-code drift (F-01) is the new risk class**: the docs are so detailed that a stated control can be believed without being present.

---

## 3. Resolution status of the previous audit rounds (reports `_3`, `_4`, `_5`)

Method: for each finding I re-read the cited code at `main`, and where possible re-probed live. These three reports themselves could not clone or reach the live site (`_3`, `_4`) or only partly (`_5`); several of their verdicts were "Reasoned". This round upgrades most of them to Verified.

### 3.1 Report `_3` (round 3) — new findings N-1…N-6

| ID | Finding | Status now | Evidence | Confidence |
|---|---|---|---|---|
| N-1 | Login redirect guard backslash-blind | **Resolved** | `apps/web/src/lib/safe-redirect.ts`: rejects any `\`, requires leading `/`, `new URL()` origin equality, returns `pathname+search+hash`; all 3 login sites call it (`login/page.tsx:69,201,262`) | Verified (code); browser behaviour Reasoned |
| N-2 | Negative GST rate silently → 0 | **Resolved** | `calculation_service.py:81-88`: `rate < 0` → typed `gst_rate_negative` before the `rate > 0` branch | Verified (code) |
| N-3 | Doc-headline drift | **Partially resolved / recurring** | Header now points at CHANGELOG + manifest (good) but still states "At P201: pytest 3504 · vitest 1287 · badge 4877" vs manifest P205 **3594 / 1312 / 4992**. See F-10 | Verified |
| N-4 | Range-pinned deps | **Resolved** | `pyproject.toml:51,64`: `django-ratelimit==4.1.0`, `requests==2.34.2` | Verified |
| N-5 | F5-vs-FILED-F8 overlap relies on invariant | **Resolved** | `_refuse_overlapping_filed_p193` now includes `Q(return_type="F8") & status∈(FILED,AMENDED)`; creation-side predicate mirrors it; DB trigger rung v1.2.58 (claimed) | Verified (code); trigger Reasoned |
| N-6 | Live E2E unverifiable | **Superseded** | This report §7 | Verified |
| (carried) H-2 / H-3 / M-03 / H-04 | dev stack public · published Owner creds · split-host reload bounce · refresh cookie `Secure` | **H-2, H-3, H-04 OPEN (live)**; M-03 mitigation shipped (P202 `SESSION_HINT_COOKIE_DOMAIN` knob), live effect **Unverified** | see F-04/F-05 | Verified / Unverifiable |

### 3.2 Report `_4` (round 3b) — N-1…N-5

| ID | Finding | Status now | Evidence | Confidence |
|---|---|---|---|---|
| N-1 (High) | `file_return` re-populates IGDS Boxes 18/20 for non-IGDS orgs | **Resolved for the no-override case; residual remains → F-01** | `_derive_igds_boxes()` (`return_service.py:100-136`) called at compute-initial (`:988`), compute-final (`:1123`) and file (`:1615`). **Live proof (the probe earlier reports lacked):** non-IGDS org, Box 8 = 54.00 ≠ 0, FILED → Box 18 = 0, Box 20 = 0, `igds_section: not_applicable` | **Verified live + code** |
| N-2 | Frequency binding skipped when org frequency unset | **Resolved** | `return_service.py:660-692`: unset/unknown → typed `filing_frequency_conflict`. Live: MONTHLY request on a QUARTERLY org → 400 with the org's own value; mid-month start → same | Verified live |
| N-3 | Duplicate-window pre-check ignores `return_type` | **Resolved** | `:790-796` filters `return_type="F5"` | Verified (code) |
| N-4 | TOTP lock "cap" changes copy only | **Resolved** | `DEVICE_LOCK_CAP_WINDOW` (100 yrs) applied inside the single atomic `UPDATE … Case()` (`_record_wrong_code`) | Verified (code); not fired live |
| N-5 | Email verification is now a hard login gate | **Confirmed** | live: unverified correct-pw and wrong-pw both → identical `401 invalid_credentials`; register new vs duplicate → byte-identical `201` | Verified live |

### 3.3 Report `_5` (round 4) — R5-H1…R5-L4 + informationals

| ID | Finding | Status now | Evidence | Confidence |
|---|---|---|---|---|
| R5-H1 | IGDS 18/20 leak at filing | **Resolved** (see N-1 above; **new residual F-01**) | as above | Verified live |
| R5-H2 | Published Owner creds live | **OPEN** | `POST /auth/login/` with the published pair → 200 today; literals still in `docker/run_z_sandbox_tests.sh:168,204` | Verified live |
| R5-H3 | Dev stack over plaintext | **OPEN** | see F-04 | Verified live |
| R5-M1 | Seeded demo org 404s for its Owner | **Not reproducible** | the demo org's `/gst/returns/` → 200 JSON; the live DB has been re-seeded (single org, created 2026-12-13 13:54 +08). The 404 I saw on `/organisations/{id}/` is simply a non-existent route (org detail is `/api/v1/{org}/`) | Verified live |
| R5-M2 | DEBUG-HTML errors on JSON routes | **OPEN** | unknown `/api/v1/…` route with `Accept: application/json` → 404 **HTML** with the URLconf | Verified live |
| R5-L1 | Redirect guard | **Resolved** | see N-1 | Verified (code) |
| R5-L2 | Negative rates | **Resolved** | see N-2 | Verified (code) |
| R5-L3 | Frequency binding | **Resolved** | see N-2 | Verified live |
| R5-L4 | Duplicate-window `return_type` | **Resolved** | see N-3 | Verified (code) |
| R5-I1 | Pagination `next` leaks `http://localhost` | **Resolved** | live `next` is now relative: `/api/v1/{org}/gst/returns/?limit=1&offset=1` | Verified live |
| R5-I4 | Static `version` in health | **Resolved/improved** | `version:"1.0.0"` is still static but `build_sha` now added | Verified live |

**Reports `_6` and `_7`** exist in `docs/` (other auditors' rounds on `4c3301b` and `32b26fbe`); they were outside the requested scope and I only read their headers/ID lists. Their H-03/IGDS and posture findings coincide with the ones above.

---

## 4. MFA / TOTP deep-dive (current code + live)

**Design as implemented (Verified by code read):**

| Control | Implementation | Assessment |
|---|---|---|
| Secret at rest | Fernet envelope `enc:` under `MFA_ENCRYPTION_KEY`, decrypt-only previous key for rotation; plaintext at rest is a hard refusal (`mfa_crypto.unseal`) | Good |
| Code check | RFC-6238 SHA-1/6-digit/30 s, ±1 step, `hmac.compare_digest` on encoded bytes (non-ASCII safe) | Good |
| Anti-replay | `last_used_counter` pinned in the **UPDATE's WHERE** (`_record_success`), so concurrent same-code verifies lose; strictly-increasing counter | Good |
| Brute force | per-device 5-strike lock, cumulative ladder 15 min → 1 h → 24 h, 10th lock never self-clears; increment and rung pick are one atomic `UPDATE` (`F()` + `Case()`); verify runs under `SELECT … FOR UPDATE` on the device row | Good; closes the TOCTOU burst I would otherwise have raised |
| Recovery codes | 8 × 128-bit (32 hex), sha256 stored, conditional single-use consume, normalised (case/dash/space), usable while TOTP is locked | Good |
| Enrol / disable | password re-auth; disable also needs a fresh step-up; disable revokes device, recovery set and all tokens inside one atomic block with an audit row | Good |
| Step-up | 5-min window bound to **session lineage (sid)** and **scope-stamped**; `filing` and `role_grants` require their own stamp; unknown scope → typed 400 | Good |
| Privileged roles | factor-less privileged users get a 14-day enrolment countdown, then `MfaEnrolmentRequired` | Good (observed indirectly: a day-old Owner could file without MFA) |
| Rate limits | `user_or_ip` decorators on every MFA route | Effective IP identity depends on `TRUSTED_PROXIES`/`CF-Connecting-IP` config behind the tunnel — Unverifiable |

**Live MFA scenarios (demo account; restored afterwards — final `GET /auth/mfa/` → `{"enabled":false,"pending":false}`):**

| # | Scenario | Result |
|---|---|---|
| M1 | Enrol with wrong password | 400 `invalid_credentials` |
| M2/M2b | Begin enrolment | 200, 32-char base32 secret + `otpauth://` URI shown once; status `pending:true` |
| M3/M4 | Confirm with wrong / right code | 400 `invalid_totp` / 200 + **8 recovery codes (32 hex)** |
| M4b | Re-enrol while enabled | 400 `mfa_already_enabled` |
| M5 | Login without code | 401 `mfa_required` (accepted-risk password oracle, documented posture) |
| M5b/c | Malformed / wrong code | 401 `invalid_totp` (both count as strikes) |
| M5d | **Wrong password + valid current code** | 401 `invalid_credentials` — no factor oracle without the password |
| M6/M7 | Valid code, then **replay same code** | 200 / 401 `invalid_totp` ✔ anti-replay |
| M8/M8b/M8c | Recovery code, reuse, upper-cased variant of a second code | 200 / 401 / 200 ✔ single-use + normalisation |
| M9 | Deactivate without step-up | 403 `mfa_step_up_required` (scope `mfa_deactivate`, ttl 300) |
| M11/M12/M13 | File a return with MFA on: no step-up → 403; unscoped step-up → 200; file again → **403** | As designed: `filing` needs a `scope:"filing"` stamp (finding F-12 is the ergonomics of this) |
| K3 | Step-up with bogus scope | 400 `invalid_step_up_scope` |
| K4/K5 | Step-up `scope:"filing"` then file | 200 / **FILED** ✔ |
| K6/M15 | Deactivate within window | 200; account restored |

**MFA verdict:** no exploitable weakness found in the TOTP path. Gaps are operational — **F-09** (no out-of-band notice on disable/lock/recovery-code use; the code itself says the e-mail dispatch is a "standing forward row"), **F-12** (ergonomics), and the unverified items in §0 (lock ladder live, passkeys, IP identity behind the tunnel).

---

## 5. Findings (new this round + carried)

### F-01 — MEDIUM · A documented IGDS refusal does not exist; a non-IGDS organisation can still file Boxes 19/20 (claim-vs-code mismatch; statutory record)

- **Location:** `apps/backend/apps/gst/services/return_service.py::file_return`, lines ≈1615–1634.
- **Description:** After `_derive_igds_boxes` zeroes 18/20 for a non-IGDS org, an "escape hatch" re-applies `box18 = box8` and `box20 = box18 + box19` whenever a filed `box19_deferred_import_gst` is non-zero. The code comment justifies it as "MES-deferred import GST". But IRAS's own completion guidance states Box 9 is the MES/Approved-3PL box and **Boxes 18–21 are "only available… for businesses approved under IGDS"** (https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns). Separately, the P201 `status_manifest.json` note, `README.md`, `docs/DEPLOYMENT.md` and `docs/REMEDIATION_PLAN_2026-12-13_P201.md` state that "the REVIEWED box19 override meets the typed `igds_section_requires_approval` refusal, never a 500". **That error code appears nowhere in application code or tests** (`grep -rln igds_section_requires_approval` → only `worklog.md`, `README.md`, `docs/…`, `scripts/status_manifest.json`, `scripts/bump_status_corpus_p201.py`).
- **Evidence (Verified live):** non-IGDS org (`igds_section:"not_applicable"`), Q2 return REVIEWED, then filed with `boxes:{box19_deferred_import_gst:"25.00"}` + reason → **HTTP 200, FILED**, with `box19=25.00, box20=25.0000, box18=0, igds_section=not_applicable`. The declaration snapshot/SHA-256 receipt is written after this block, so the mixed-section values are baked into the immutable record.
- **Impact:** the exact "form-inconsistent return" hazard R5-H1 described, now reachable only via an explicit override — narrower, but the docs tell auditors it is refused. A claim in the corpus that a control exists when it does not is the more serious part.
- **Fix:** delete the escape hatch; for `not igds_approved` and `box19 != 0` raise the typed `igds_section_requires_approval` `ValidationError` (what the docs already promise). If MES-type amounts must be captured, route them to Box 9 (value) and never to 18–21. **Regression tests:** (a) non-IGDS REVIEWED + box19 override → 400 `igds_section_requires_approval`; (b) IGDS + box19 → 20 = 18 + 19; (c) a corpus test that every error `code` named in `status_manifest.json`/CHANGELOG exists in `apps/` (would have caught this).
- **Confidence:** Verified (live + code + grep); IRAS rule cited from the IRAS page.

### F-02 — MEDIUM · IGDS is unreachable through the product (no write surface for `igds_approved`)

- **Location:** `core.organisation.igds_approved` (schema line 202; model `organisation.py:127`).
- **Evidence (Verified by grep):** `igds_approved` is read in `return_service.py` and `gst/serializers.py:464` only; **no serializer, service, view or UI writes it**. So the whole 18–21 section, the monthly-filing obligation IGDS carries (IRAS: IGDS businesses file monthly), and the Python/SQL parity tests exercise a state that no customer can reach except by direct SQL.
- **Impact:** an IGDS-approved customer cannot be onboarded correctly; the only way to get Box 19 values through the API is the F-01 hatch. Functional gap, regulatory relevance for importers.
- **Fix:** add `igds_approved` to the org settings PATCH under the existing `gst_settings` step-up scope (audit-logged, requires `gst_registered`), force `filing_frequency=MONTHLY` when set (and refuse unset→quarterly creation for IGDS orgs), expose it in the org payload.
- **Confidence:** Verified (grep); live not exercised.

### F-03 — MEDIUM · Blank UEN collides platform-wide; UEN squatting and existence oracle

- **Location:** `database_schema.sql:175` (`uen VARCHAR(20) UNIQUE`), `organisation_service.create_organisation` (`uen=uen`, default `""`, `IntegrityError` → "An organisation with this UEN already exists").
- **Evidence (Verified live):** creating a second organisation **without any UEN** after one UEN-less org exists → `400 {"uen":"An organisation with this UEN already exists."}`. Re-posting my own org's real UEN gives the same message (the shape differs: string vs list). Empty string is a value for a plain `UNIQUE`, so the first UEN-less tenant consumes the only blank slot across **all** tenants.
- **Impact:** (a) tenant onboarding failure for any later UEN-less entity with a misleading message; (b) any verified user can register someone else's UEN first (format-only validation, disclosed in L-7) and block the real company — squatting; (c) authenticated enumeration of which UENs are on the platform.
- **Fix:** store blank as `NULL` (serializer `allow_blank` → `None`) or replace the constraint with `CREATE UNIQUE INDEX … ON core.organisation(uen) WHERE uen <> ''`; return a neutral, constant-shape message; rate-limit org creation; require a claim proof (ACRA/Corppass or an emailed challenge) before a UEN is treated as exclusive. **Regression test:** two UEN-less orgs by two users both succeed; a duplicate non-blank UEN returns the same shape for own/foreign.
- **Confidence:** Verified (live + schema).

### F-04 — HIGH (carried: R5-H3 / H-2 / H-04 / R5-M2) · Public host runs the development stack over plaintext

- **Evidence (Verified live today):**
  - Unknown API route returns Django **DEBUG HTML 404 with the URLconf even for `Accept: application/json`**; `/admin/login/` → 200; `/__debug__/` → 404.
  - **Plain HTTP is served**: `http://ledgersg-api…/health/` → 200 (no redirect), `http://ledgersg…/login/` → 200.
  - Refresh cookie: `HttpOnly; Path=/api/v1/auth/; SameSite=Lax; Max-Age=2592000` — **no `Secure`** (`secure = not settings.DEBUG`, `_refresh_cookie.py:64`); 30-day lifetime = dev profile.
  - API CSP is **Report-Only**; web CSP carries `script-src 'unsafe-eval' 'unsafe-inline'` (Next dev); served HTML contains `turbopack` dev markers; `GET /` embeds a Next dev error template with `data-next-error-stack` naming `/app/.next/dev/server/…` and `/app/node_modules/…`.
  - `/health/` is unauthenticated and discloses `build_sha` (harmless alone; useful for version targeting). `?detail=1` without the token returned only the public body — the token gate holds.
- **Impact:** information disclosure and wrong transport posture for an internet host with a working Owner login; bearer-token + SameSite design bounds the blast radius.
- **Fix:** production settings + `next build && next start` behind the tunnel (or Cloudflare Access in front until then); Cloudflare "Always Use HTTPS"; force JSON 404/500 for `/api/*` regardless of `DEBUG`; drop `/admin/` at ingress.
- **Confidence:** Verified live.

### F-05 — HIGH (carried: R5-H2 / H-3) · Published Owner credentials work on the public host

- **Evidence (Verified live; used for this audit):** `demo@ledgersg.sg` with the pair printed in `docker/env_settings_explained.md` → `200`, Owner of `Ledger Demo Pte Ltd`; the same session can create organisations, post invoices, and **file GST returns**. Literals remain in `docker/run_z_sandbox_tests.sh:168,204` and several docs.
- **Impact:** anyone who reads the public repo has full Owner access; open registration is state-blind but org creation is possible from this session; the service is a free multi-tenant write sink.
- **Fix:** rotate now; remove literals (env-only seeding); Cloudflare Access gate on both hostnames until a production profile is deployed.

### F-06 — LOW · Box-13 variance warning does not gate filing; a BCRS deposit can be posted to a revenue account

- **Evidence (Verified live):** a BCRS deposit line (S$200, GST-exempt as designed) was posted to account 4000 (Sales Revenue). Compute raised: *"Box 13 (1900.09) is the P&L revenue basis and diverges from the document-sum basis (1700.09) by 200.00 — … pass the REVIEWED transition to attest the figures."* I then **filed straight from COMPUTED** (no review) and the FILED record carries Box 13 = 1800.09 against a document basis of 1600.09.
- **Impact:** user-driven, and the warning is surfaced, but a returnable statutory figure is overstated by a pass-through deposit and the system's own advice ("review first") is not enforced when there are no overrides. BCRS deposits are not revenue.
- **Fix:** refuse (or force a liability-account default for) `is_bcrs_deposit` lines posted to REVENUE-type accounts; require REVIEWED when `box13_gl_variance != 0`.
- **Confidence:** Verified live.

### F-07 — LOW · `gst_reg_date` is unbounded; filing frequency not visible in the org payload

- **Evidence:** org create with `gst_reg_date: "2099-01-01"` → 201 (Verified live). Separately the org settings payload returned no `gst_filing_frequency` while period creation enforces the org's value (`QUARTERLY` default; found only via the 400 text). **Reasoned** for the missing key (I read `.get()` → null).
- **Fix:** reject registration dates more than a small tolerance in the future; expose/allow-set the frequency in settings (step-up `gst_settings`).

### F-08 — LOW · Inconsistent error envelopes

- **Evidence (Verified live):** `{"error":{"code","message"}}` (domain errors, all MFA routes) · `{"field":["…"]}` (DRF validation) · `{"detail":"…"}` (401, 405) · `{"uen":"string"}` vs `{"uen":["list"]}` for the same condition · HTML on 404.
- **Impact:** clients (and the web client keyed on `code`) need four parsers; `mfa_view` docstring says `invalid_totp_code` while the code returns `invalid_totp`.
- **Fix:** one `custom_exception_handler` envelope for all `/api/*` including 401/404/405.

### F-09 — LOW · No out-of-band notification for security events

- **Evidence (Reasoned, code comment in `_record_wrong_code`):** every device lock "lands the notify-the-user evidence row (the e-mail dispatch stays the standing forward row it already is)". MFA disable, recovery-code consumption and device lock write audit rows only.
- **Impact:** an attacker who has the password and a token cannot disable MFA without a code (good), but a legitimate user is never told about repeated TOTP failures, a lock, or a recovery code being burned.
- **Fix:** transactional email on `MFA_DEVICE_LOCKED`, `MFA_DISABLED`, recovery-code use (and "N codes left").

### F-10 — INFORMATIONAL · Documentation/status drift (the repo's own N-3/L-6 class)

- `AGENTS.md`'s first line is titled as the PAD (I did not diff the two files, so duplication is Reasoned); its header still reads "At P201: pytest 3504 · vitest 1287 · badge 4877 · schema v1.2.58" while the manifest and top changelog entry are P205 (3594 · 1312 · 4992 · v1.2.61). Per the PAD's P85 note the `pyproject` classifier is *Production/Stable* (not re-read this session) while the only live deployment is the dev profile. Together with F-01 this argues for a corpus gate on **named error codes** and on **deployment posture** statements.

### F-11 — INFORMATIONAL · "FILED" is a self-attestation; no myTax submission; no late-penalty estimate

- `filing_reference` is free text (≤50 chars, I filed `R6-REF-1`); ADR-P154 explicitly defers myTax submission. The app correctly computes `filed_late`/`days_late` (live: Q1 due 2026-04-30, filed 2026-12-14 → 228 days, which I verified by hand) but does not estimate IRAS late-filing/payment penalties. UI copy should make clear that FILED here means "recorded as filed", not "accepted by IRAS".

### F-12 — INFORMATIONAL · Step-up ergonomics

- A code consumed at login/step-up cannot be reused (counter pin) so a user must wait for the next 30 s window between login and step-up; a step-up without `scope` silently covers only non-stamped seams and the subsequent `filing` call returns the same `mfa_step_up_required` text. (The 403 `details.scope` does name the scope; the client must thread it. Web client behaviour not tested.)

---

## 6. GST / IRAS regulatory verdict

**Hand-computed vs live engine (org registered 2026-01-01, quarterly, Q1 2026):**

| Input (all dated Jan 2026 unless noted) | Expected | Live Box |
|---|---|---|
| SR 9%: S$1,000.00 + S$100.09 (33.33×3 + 2×0.05; per-line half-up → GST 9.00) | Box 1 = 1,100.09 | **1,100.09** |
| ZR S$500 · ES S$100 | Box 2 = 500 · Box 3 = 100 → Box 4 = 1,700.09 | **500 · 100 · 1,700.09** |
| TX 9% purchase S$400 (GST 36) · BL purchase S$100 (input tax blocked) | Box 5 = 400 · Box 7 = 36 | **400 · 36** (BL excluded, consistent with IRAS: Box 5 = purchases "for which you can claim GST") |
| Output tax 90 + 9 | Box 6 = 99.00 → Box 8 = 63.00 | **99.00 · 63.00** |
| SR credit note S$100 dated 10 Feb (in same quarter) | Box 1 = 1,000.09 · Box 4 = 1,600.09 · Box 6 = 90.00 · Box 8 = 54.00 | **exact match** |
| BCRS deposit S$200 (flag set) | GST 0; excluded from supplies | GST **0.00**; excluded from Box 1/4 (but in Box 13 — F-06) |
| Whole-dollar presentation | cents dropped toward zero; Box 4 = Σ truncated 1–3 | `filing_amounts`: 1000 / 500 / 100 / 1600 ✔ |

**Compliance controls confirmed live:** due date = month-end after period (Q1 → 30 Apr, Q4 → 31 Jan 2027); 9 % current rate with 7/8 % history flagged `is_current`; registration-date guard ("Cannot charge GST before the GST registration date"); full-tax-invoice customer-address gate above S$1,000 incl. GST; refusal to file an open period (`first fileable day is 2027-01-01`); GST period lock once filed (approval of an in-period invoice refused → amendment flow); filed record immutable (recompute 400, PATCH/DELETE 405, re-file `return_already_filed`); derived box override refused; override needs ≥10-char reason and the REVIEWED gate; Box 13 negative refused with the IRAS wording; ghost return 404, foreign org 403, garbage token 401, bad pagination 400.

**Regulatory gaps:** F-01/F-02 (IGDS); F-06 (Box 13 basis); F-11 (no submission / penalty estimate). Not exercised: F8 deregistration flow, F7 amendment filing, reverse-charge/OVR regime monitors (P203–P205), apportionment edge cases, non-GST-registered org behaviour (blocked by F-03; the O6/O7 probes did not run).

---

## 7. Live E2E scenario log (executed 2026-12-13, harness in `audit-e2e-harness/`)

| Stage | Scenario (real-world journey) | Observed | Verdict |
|---|---|---|---|
| S1 | `GET /health/`, `/api/v1/health/` | 200 `healthy`, `database:connected`, `version:1.0.0`, `build_sha` | Pass |
| S2 | CORS preflight `evil.example` / own origin | no ACAO / exact ACAO + `ACAC:true` | Pass |
| S3 | Unknown route (HTML and JSON Accept), `/admin/login/` | DEBUG HTML both; admin 200 | **Fail → F-04** |
| S4 | Plain HTTP to API and web | 200, no redirect | **Fail → F-04** |
| S5 | Unauthenticated orgs/me | 401 | Pass |
| S6 | Register new vs duplicate; login unverified (right/wrong pw); weak password | `201` identical bodies; `401` identical; `400` min-12 | Pass |
| S7/S8 | Demo login; token envelope; orgs | 200; body `{access, access_expires}` (no refresh in body); cookie HttpOnly, no `Secure` | Pass / F-04, F-05 |
| G1–G4 | Create GST-registered org; CoA (65 accts), tax codes (SR/ZR/ES/TX/BL/… 7/8/9 %), fiscal year | 201; seeded | Pass |
| D0–D | Contacts; SR/ZR/ES/TX/BL/BCRS documents; GST > S$1,000 invoice | totals correct; address gate blocked the S$1,090 invoice until the address was added | Pass |
| N1–N6 | Negative price, zero qty, impossible date, XSS text, overflow, bad `tax_code_id` | typed 400s; XSS stored as inert text (not rendered by API); no 500s | Pass |
| E2/F1–F4 | Credit note (requires `related_document_id`), create periods, frequency conflict, compute | arithmetic exact (§6) | Pass |
| F5–F15 | File, immutability, period lock, amend contract, pagination | all as §6 (note: filing from COMPUTED without overrides is allowed → F-06) | Pass / F-06 |
| H1–H5 | Review gate, override reason, negative Box 13, **non-IGDS Box 19 override** | gates hold; **Box 19 override FILED** | **Fail → F-01** |
| X1–X5 | Foreign org, ghost id, garbage token, bad/huge `limit` | 403 / 404 / 401 / 400 / 400 | Pass |
| P1–P3 | Create + compute + **file** a not-yet-ended period | compute 200; file 400 "period still open" | Pass |
| O1–O4, O8–O9 | GST-registered w/o number, junk number, junk UEN, pre-registration SR invoice, ghost tax code | typed 400/404 | Pass |
| O3 | `gst_reg_date: 2099-01-01` | 201 | **F-07** |
| O5 | Second UEN-less org | 400 "UEN already exists" | **Fail → F-03** |
| M/K | TOTP lifecycle (§4) | all controls behaved | Pass |

**Test artefacts left on the live service (please clean up):** unverified user `r6audit<4-digit>@example.com`; org **"R6 Audit Trading 818"** (`10415e8b-de9c-40fa-bcbe-e53aea7c9626`) with 3 **FILED** F5s (Q1–Q3 2026), ~10 documents (incl. drafts) and 1 credit note; org **"R6 NoGST"** (`69da352d-81a9-4255-a616-84cecba1f87a`, `gst_reg_date` 2099-01-01). The demo user's MFA was restored to *disabled* and verified twice (M16b, K8b). Org deactivation is step-up-gated so I did not attempt it.

---

## 8. Verification ledger

| Check | Method | Result |
|---|---|---|
| Live build ⊂ repo | `git merge-base --is-ancestor 93038159 HEAD` | yes (Verified) |
| IGDS gate at 3 seams | code read `return_service.py:100-136, 988, 1123, 1615` | present (Verified) |
| `igds_section_requires_approval` implemented | `grep -rln` over repo | **absent from code and tests** (Verified) |
| `igds_approved` writable | `grep` over `apps/` | **no write surface** (Verified) |
| Blank UEN collision | live POST ×2 + schema line 175 | reproduced (Verified) |
| F5 arithmetic | hand calc vs live JSON, twice | exact |
| TOTP lifecycle, replay, recovery, step-up, scopes | live | §4 |
| Prior rows N-1…R5-L4 | code read (+ live where noted) | §3 |
| pytest / vitest / Playwright / tsc / ruff / mypy | **not run** | Unverifiable here |
| bandit SAST | attempted; venv/pip unavailable | **not run** |
| Passkeys, lock-ladder firing, split-host reload, F8/F7 | not exercised | Unverifiable here |
| IRAS Box 9 vs 18–21 rule | IRAS "Completing GST returns" page (web) | consistent with F-01 |

---

## 9. Remediation order and regression plan

1. **F-05 → F-04** (hours, no code): rotate/remove the demo pair; Cloudflare Access + Always-HTTPS; then production profile + `next start`. Add a post-deploy smoke that asserts: no `turbopack` in HTML, `/api/*` 404 is JSON, refresh cookie has `Secure`, HTTP → HTTPS.
2. **F-01** (RED-first): the four tests listed in F-01; delete the escape hatch; add a corpus gate asserting each `code` named in changelog/manifest exists in `apps/`.
3. **F-03**: partial unique index / NULL-on-blank migration rung + neutral duplicate response + tests (two blank orgs; duplicate non-blank own/foreign identical shape).
4. **F-02**: `igds_approved` settings write path under `gst_settings` step-up + monthly enforcement + parity tests.
5. **F-06 / F-07 / F-08 / F-09**: BCRS account-type guard and variance gate; registration-date bound and org payload frequency; single error envelope; security-event emails.
6. **F-10**: refresh `AGENTS.md`/PAD header (or replace with a pointer), de-duplicate AGENTS vs PAD, add the deployment-posture gate.

## 10. Hand-off

- **Fixed:** nothing in the target repo (audit mode). **Delivered:** this report and `audit-e2e-harness/` (a path-sanitised, env-credentialed copy of the scripts that ran from `/tmp/e2e`; the copy itself was not re-run).
- **Still broken / deferred:** F-01…F-09 above; the three posture rows.
- **Runtime checks still needed:** run the repo's own suites in a provisioned stack (`bash docker/run_z_sandbox_tests.sh`); fire the TOTP lock ladder on a disposable account; passkey ceremony with a virtual authenticator; browser check of the split-host reload bounce; F8/F7 journeys.
- **Commit grouping advice for the owner:** (i) deployment-posture change, (ii) F-01 + corpus gate, (iii) F-03 schema rung, (iv) F-02, (v) Lows + doc refresh.


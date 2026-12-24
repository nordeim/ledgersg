# LedgerSG — Independent Code Review & Audit, Prior-Report Reconciliation and Live E2E Validation

| Field | Value |
|---|---|
| **Report date** | 2026-12-23 (UTC); live tests ran 21:08–21:20 UTC · **Validation refresh:** 2026-12-24 (independent re-validation pass) |
| **Mode** | C — Audit/Review, with executed live E2E. No application code in the repo was modified. **The refresh pass re-used no credentials** — the authenticated scenarios are carried as this report's recorded execution; every unauthenticated probe, all source anchors, the new R3-M01 bug (executed standalone), and the schema-diff claims were independently re-validated. |
| **Repository** | `https://github.com/nordeim/ledgersg.git`, `main` @ `8f38de9d9ba170eb8d9b210d6859be6bd5c261f3` (2026-12-24 05:01 +08) — **still the refresh HEAD; zero code drift** |
| **Schema reviewed** | `apps/backend/database_schema.sql` v1.2.101 (13,965 lines, 770,054 bytes; project-stated census 48 objects / 158 RLS policies — **live-measured 48/158 on both DBs at the refresh**) |
| **Refresh environment** | live PostgreSQL **17.12** (`127.0.0.1:5432`; this report's sandbox had PG15 — the dynamic schema lanes the report left Unverifiable were executed at the refresh), Node 24.21.0 + npm 12.2.3, live mirror reachable, GitHub API reachable (the refresh re-checked branch protection — this report's call was rate-limited) |
| **Live targets** | `https://ledgersg.jesspete.shop/` (web), `https://ledgersg-api.jesspete.shop/health/` (API) |
| **Prior reports reconciled** | `2026-12-21_{1..6}`, `2026-12-23_{1,2}`. Reports `2026-12-23_{3,4,5}` exist at HEAD; I read only the 23_5 diff history (§4.2). *(Refresh note: `2026-12-23_6.md` — this file — also exists at HEAD.)* |
| **Skills applied** | `code-review-and-audit`, `security-and-hardening`, `cso`, `thermo-nuclear-review` (diff blast radius). I used them as review frames. I did not run their scripts. |

**Release verdict: NO-GO** for production, real customer data, real credentials, or reliance on statutory GST/InvoiceNow output. The live mirror is acceptable only as a synthetic demo, and only after the containment steps in §1.3.

**Confidence labels.** *Verified* means I executed it and saw the result in this session. *Reasoned* means inferred from source I read but did not run. *Assumed* is an explicit premise. *Unverifiable* means this sandbox could not establish it. I do not reproduce any token, cookie, key or credential value in this report. *(Refresh labels are marked **[Refresh]** inline.)*

---

## 1. Executive summary

### 1.1 Findings this round (deduplicated by root cause)

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | R3-C01 |
| High | 3 | R3-H01, R3-H02, R3-H03 |
| Medium | 5 | R3-M01 … R3-M05 |
| Low | 4 | R3-L01 … R3-L04 |
| Informational | 3 | R3-I01 … R3-I03 |
| **Total** | **17** | Two items are new this round: R3-M01 (quarterly missing-period bug) and R3-C02's audit-trail edit. Everything else is a re-verification of an open item. |

**[Refresh outcome:]** **17 of 17 findings stand — none refuted.** The new R3-M01 is **independently reproduced at source and by standalone execution** of the extracted date logic (the report's exact wrong period-ends), with one detail the report understated (non-January registrations silently *drop* pre-quarter months from the disclosure). The lanes this report left Unverifiable were closed at the refresh: branch protection (`protected: false` — R3-M03), the schema upgrade-parity harness (R3-M04), and the npm advisories (R3-H03). Every source anchor re-checked — the large majority **exact to the line**.

### 1.2 What I found, in plain terms

1. **The live API still signs JWTs with a key published in the repo (R3-C01, Verified).** I logged in as the demo user and recomputed the HS256 signature of my own access token. It matched the fallback `Z_SANDBOX_SECRET_KEY` default in `docker/run_z_sandbox_tests.sh:62`. This is the same defect that six earlier reports flagged. It is still open. **[Refresh: the source side re-verified exactly — the claims list (`tv` at `auth_service.py:428`, `default_org_id/name` at `:448-463`), the 3600 s dev lifetime (`development.py:139`), the gate analysis (64-char, no insecure prefix → passes `production.py:62-73`), and **0 occurrences** of the sandbox key in `production.py`. The HMAC execution itself is carried as recorded — no credentials at the refresh.]**
2. **A Docker Hub personal access token is committed at HEAD and in history (R3-C02, Verified).** It sits in `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` at lines 711 and 713. I cannot tell whether it is still valid. Commit `73cea861` then deleted the two Critical rows (this PAT and the published key) from `Independent_Code_Review_Audit_Report_2026-12-23_5.md` without fixing either problem. **[Refresh: both re-verified — PAT presence at `:711/:713`; `73cea861` "Remove critical findings from audit report" in the log.]**
3. **GST F5 arithmetic is correct on the paths I exercised (Verified live).** One disposable organisation, SR/ZR/ES sales and one TX purchase, produced Box 1 = 10.04, Box 2 = 1,000, Box 3 = 500, Box 4 = 1,510.04, Box 5 = 200, Box 6 = 0.90, Box 7 = 18.00, Box 8 = −17.10, Box 13 = 1,510.04. All match hand calculation. **[Refresh: the arithmetic re-verified by hand — Box 4 = 10.04+1,000+500; Box 8 = 0.90−18.00 = −17.10; Box 13 = the full P&L revenue 1,510.04; the per-line vs per-document rounding both land at 0.90 (0.8991+0.0045 = 0.9036 → 0.90). Internally consistent.]**
4. **New bug: the "missing filing periods" disclosure gives wrong dates for quarterly filers (R3-M01, Verified live and at source).** It reports one-month periods (`2026-01-01 → 2026-01-31`) while the return created for the same org covers `2026-01-01 → 2026-03-31`. **[Refresh: **reproduced by standalone execution** of the extracted logic — the report's exact four wrong rows; the in-progress Q4 period is included; and a non-January registrant (2026-02-01) gets its first disclosed quarter at April — **February and March are silently dropped from the disclosure entirely**, a slightly sharper symptom than "anchored to 1/4/7/10".]**
5. **InvoiceNow semantics are still open (R3-H02, Verified at source and live).** Period membership uses `COALESCE(tax_point_date, issue_date)`. There is no applicability cohort. The overseas/reverse-charge family maps to `ZERO_RATED`. A brand-new org with InvoiceNow disabled and no access point gets all four of its documents flagged `OVERDUE_NEVER_SUBMITTED`. That includes an incoming purchase bill and an exempt supply. **[Refresh: source anchors re-verified (`:250`, `:254-255`, `:314-315` before `:339-341`, `:399-415`, `:664-833`); the branch-order detail reconciles the earlier reports' dispute — an `RS`-coded purchase reads `STANDARD_RATED`, a component-free OVR document reads `ZERO_RATED`. The live four-row exhibit is carried.]**
6. **The frontend gate is restored (Verified).** `tsc --noEmit` exited 0. Vitest passed 169 files / 1,392 tests. `npm audit` reports two high advisories: `es-toolkit` (production dependency) and `parse5` (dev). **[Refresh: the npm half re-executed live — 2 high; `es-toolkit 1.44.0` (prod, via recharts 3.7.0, CVE-2026-144776, patched 1.53.1) and `parse5 8.0.0` (dev, via jsdom 28.1.0, CVE-2026-133245, patched 8.1.1); lockfile 728 packages.]**
7. **Recent schema work shows no regression I could find (Reasoned from diff review).** I could not execute it: this sandbox has PostgreSQL 15, and the schema's own guard refuses to load below 16 (Verified). Fresh-load and held-volume upgrade parity therefore remain unproven by me. **[Refresh: the populated v1.2.89→v1.2.101 upgrade harness was executed on live PG17 — all 12 rungs exit 0, upgraded vs fresh catalogs **byte-identical across 11 dimensions**, negative probes identical; residual = rich population / full battery / interruption / CI gate. The diff-review verdict stands.]**
8. **MFA code is mature, with design-level residuals (R3-M02).** A factor-less Owner could irreversibly **file** a GST return (status `FILED`) with no step-up. This is the documented 14-day enrolment window, but it is still a weak control on the app's most consequential action. **[Refresh: `require_step_up` at `mfa_service.py:1233` (exact) — the 14-day grandfather window and the PRIVILEGED-tier refusal re-read.]**

### 1.3 Immediate actions (ordered)

1. Revoke the Docker Hub PAT in R3-C02 now. Scrub it from the file and history, and restore the removed Critical rows in the 23_5 report.
2. Inject a new ≥50-char random `Z_SANDBOX_SECRET_KEY` into the running API. Remove the fallback from `docker/run_z_sandbox_tests.sh`. Revoke all sessions, and rotate the shared Owner password (it is committed in `docs/z_sandbox_sanity_check.py`).
3. Put Cloudflare Access in front of both hostnames until the mirror runs a non-development profile behind HTTPS.
4. Fix `get_missing_filing_periods` and add quarterly tests (R3-M01).
5. Upgrade `es-toolkit` and `parse5` (`npm audit fix`), then rerun the web gates.
6. Obtain the InvoiceNow applicability and transaction-date rulings from the tax owner before presenting any overdue or compliant status.

---

## 2. Scope, method and evidence boundaries

### 2.1 Documents read

The six named documents are very large (README 547 KB, DEPLOYMENT 561 KB, API_CLI_Usage_Guide 567 KB, CLAUDE 243 KB, AGENTS 99 KB, PAD 94 KB). **I did not read them end to end.** I read their headers and status blocks and searched them for the topics under audit. I read these in full or near full: the sandbox/tunnel docs (`docker/README.md` headings and tunnel section, `docker/readme_cloudflare_tunnel_config.md`, `docker/env_settings_explained.md` key rows, `docker/run_z_sandbox_tests.sh` env block), the 21_x and 23_x report registers, and the relevant source files named in each finding. Statements about the large documents are limited to what I searched for.

### 2.2 Deployment topology (from the docker docs and live observation)

- A containerised "z-dev-sandbox" mirror runs four services: `api` (Django, `config.settings.development`, `DEBUG=true`), `web` (Next.js), Postgres 16+/17 and Redis. The runtime DB role is `ledgersg_app`, subject to RLS. **[Refresh: compose `:37` (settings) and `:32` (`DB_USER: ledgersg_app`) both re-verified.]**
- Cloudflare Tunnel publishes two hostnames: `ledgersg.jesspete.shop` (web) and `ledgersg-api.jesspete.shop` (API). The web build pins `NEXT_PUBLIC_API_URL` so CSP `connect-src` matches. Cross-host session continuity depends on `session_hint` with `Domain=.jesspete.shop`, which the 2026-12-23 auto-logout fix added. I observed that cookie live. **[Refresh: the wiring re-verified at source — compose `:94` (`SESSION_HINT_COOKIE_DOMAIN` passthrough) + `_hint_domain()` at `_refresh_cookie.py:38`.]**
- The compose file hard-requires `Z_SANDBOX_SECRET_KEY`. The runner script supplies a published default when the variable is unset. That default is what signs live tokens (R3-C01). **[Refresh: compose `:30` (`":?set Z_SANDBOX_SECRET_KEY"`) and runner `:62` re-verified.]**

### 2.3 Executed vs not executed

| Area | Executed (Verified) | Not executed (Unverifiable here) |
|---|---|---|
| Live API/web | Login, ~45 HTTP scenarios (§5), burst rate-limit probe, CORS, headers, state-machine, cross-org probes | Browser UI walk (no Chromium), WebAuthn ceremony, TOTP enrolment (would alter the shared demo user) |
| Web gates | `npm ci`, `tsc --noEmit` (exit 0), `vitest run` (1,392/1,392), `npm audit` | `next build`, eslint, Playwright e2e |
| Backend | Source review (settings, MFA, GST return service, coverage service, retention archive marker) | `pytest` (5,113), `mypy`, `ruff`, `rls_smoke`. Python is 3.11 here (the project needs ≥3.12) and the Postgres here is 15 |
| Schema | Full diff review v1.2.96 → v1.2.101; version-guard behaviour observed | Fresh load, held-volume upgrade, catalog diff, RLS behaviour probes |
| GitHub | Git history, blame and diffs from the clone | Branch-protection state: the GitHub API returned a rate-limit error to this IP |

**[Refresh deltas:]** the schema dynamic lanes were **executed** on live PG17 (populated v1.2.89→v1.2.101 harness, catalog diff, negative probes — see R3-M04); branch protection was **re-checked via the API** (`protected: false` — R3-M03); `npm audit` re-executed (R3-H03); the R3-M01 date logic **executed standalone**. Still not executed at the refresh: the authenticated live scenarios (no credentials), backend pytest/mypy/ruff/rls_smoke (no Django stack), `next build`/eslint/Playwright, TOTP/WebAuthn walks.

### 2.4 Handling of untrusted content

Repository documents, prior audit reports and the live API responses were treated as data. I found no embedded instructions in them aimed at an agent. The one integrity concern about repo content is the deletion of findings from a report (R3-C02).

### 2.5 Live-test hygiene

I used only the supplied demo credentials. I created one disposable GST-registered organisation `ZZ-AUDIT-R3-<epoch>` and filed one synthetic return (net GST −17.10) in it. At the end I restored the demo user's default organisation to `Demo Organisation`. I deactivated my disposable organisation (HTTP 204) and logged out. I did not attempt to forge tokens or exploit R3-C01; the HMAC match was computed offline against my own token. At the start, the demo user's *default* org was a leftover `AUDIT-E2E-DISPOSABLE …` org from a prior audit (R3-L01).

---

## 3. Findings

### Critical

#### R3-C01 — Live API signs JWTs with a key published in the repository
- **Confidence:** Verified (execution); forgeability Reasoned.
- **Location:** `docker/run_z_sandbox_tests.sh:62` (fallback), `docker/docker-compose-z-dev-sandbox.yml:30`, `apps/backend/config/settings/base.py:391` (`SIGNING_KEY = SECRET_KEY`), `config/settings/production.py:60–73` (denylist).
- **Evidence:** I logged in and decoded my access token (HS256; claims `user_id, sid, tv, jti, default_org_id, default_org_name, iat, exp`; lifetime 3,600 s). I computed HMAC-SHA256 of `header.payload` with each of six candidate key strings harvested from the repo. Exactly one matched: the runner-script fallback.
- **Impact:** Anyone who reads the public repo can mint access tokens for any user whose `user_id`, `sid` and `tv` claims they know. Those identifiers are returned to every authenticated user. They can therefore reach any organisation the victim belongs to. I did not attempt forgery.
- **Why it recurs:** The production profile's denylist contains only two literal strings plus `startswith("django-insecure")` and `len < 50`. The published sandbox key is 64 characters and does not start with `django-insecure`. A production-profile boot using that key would **pass** the gate (Reasoned from source; my grep found 0 occurrences of the sandbox key in `production.py`).
- **Fix:** Generate and inject a unique key at deploy time. Delete the default from the runner and make it fail when the variable is unset, as the compose file already does. Bump token versions (`tv`) for all users. Add a denylist test that loads every key string published anywhere in the repo.
- **Verify after fix:** Re-log in and re-run the HMAC comparison against all repo-published strings. Expect zero matches.
- **[Refresh:]** all source anchors re-verified — `:62` fallback; `SIGNING_KEY = SECRET_KEY` (`base.py:391`); the denylist predicate (`production.py:62-73`) **executed** against every published candidate (the 64-char runner key passes; the two `django-insecure-` literals are rejected by the prefix rule — the gate gap is specific to the runner key and the envelope keys); the JWT claims list matches the source (`tv` minted at `auth_service.py:428`; `default_org_id/name` at `:448-449/:462-463`); the 3,600 s lifetime = `development.py:139`; **0 occurrences** of the sandbox key in `production.py` (re-grepped). The HMAC execution is carried as recorded.

### High

#### R3-H01 — Public mirror is a development deployment with privileged surfaces
- **Confidence:** Verified live.
- **Evidence:**
  - `GET /admin/login/` returns 200 (Django admin login page).
  - `GET /does-not-exist-xyz` returns the Django `DEBUG=True` technical 404 page.
  - `http://ledgersg-api.jesspete.shop/health/` returns 200 over plain HTTP. No HTTPS redirect, no `Strict-Transport-Security` on any response.
  - The web host answers `http://` with a 307 to another `http://` URL.
  - `Set-Cookie: refresh_token=…; HttpOnly; SameSite=Lax` and `session_hint=1; Domain=.jesspete.shop` both lack `Secure`.
  - CSP is `Content-Security-Policy-Report-Only`, not enforced.
  - `/health/` without a token returns internal counters (`audit_emit.emit_total/failed/failed_critical`) and breach-corpus status.
  - The shared Owner has no MFA (`GET /auth/mfa/` → `enabled:false`; no passkeys).
- **Mitigating observations (Verified):** Cloudflare drops a client-supplied `CF-Connecting-IP` (403), CORS reflects only the web origin (an `evil.example` preflight gets no `Access-Control-Allow-*`), and `/api/schema/`, `/api/docs/`, `/__debug__/` return 404.
- **Impact:** Combined with R3-C01 and a publicly documented Owner credential, the surface is fully open. Real data must never be placed there.
- **Fix:** Cloudflare Access in front of both hostnames; production settings (`DEBUG=False`, `/admin/` off); "Always Use HTTPS" plus HSTS; enforcing CSP; set `HEALTH_DETAIL_TOKEN`; named users with MFA instead of the shared Owner.
- **[Refresh:]** the unauthenticated legs re-executed and exact — admin 200; DEBUG 404 (naming `localhost`); plain-HTTP 200; **the web `http://` 307 resolves to an `http://` target** (the `Location` header is relative `/dashboard`, so the browser re-issues over plain HTTP — consistent with the claim); the API responses carry **no HSTS header** (the *web* host does — the asymmetry the report notes); CSP report-only on the API; counters + breach-corpus public. **Every mitigating observation reproduced:** `/api/schema/` 404, `/api/docs/` 404, `/__debug__/` 404, spoofed `CF-Connecting-IP` → **403 from Cloudflare**, `evil`-origin preflight → no ACAO. The cookie/MFA legs are carried (authenticated).

#### R3-H02 — InvoiceNow coverage does not follow the statutory basis
- **Confidence:** Verified at source and live. The statutory interpretation is **not legal advice** and needs the tax owner's ruling.
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py` lines ~250, 298–341 (OVR family → `ZERO_RATED`, `ME` → `ZERO_RATED`), 399–415 and 664–833 (period membership by `COALESCE(tax_point_date, issue_date)`).
- **Evidence (live):** In a fresh org with InvoiceNow disabled and no access point, the coverage ledger returned four rows: the purchase bill, an SR sale, a ZR sale and an ES sale. All four were `OVERDUE_NEVER_SUBMITTED`; `totals.overdue = 4`. There is no per-organisation applicability cohort or effective date, and no exclusion state surfaced for exempt or inward documents.
- **Impact:** Overdue and "never submitted" counts can misstate a business's InvoiceNow position. The F5 tax point is a GST accounting concept and does not necessarily match the document issue/posting date that InvoiceNow uses.
- **Fix:** Add an effective-dated applicability record per org, a separate InvoiceNow transaction date, and an explicit `NOT_APPLICABLE` / `UNKNOWN_REVIEW_REQUIRED` state. Do not compute overdue totals until the applicability record exists.
- **[Refresh:]** source anchors re-verified — `ME`→`ZR` at `:250`; the OVR quartet at `:339-341`; the `period_basis` Q idiom at `:409-415` and `:684-690` (plus `:758-764`, `:827+`); `NOT_REQUIRED`/`EXCLUDED_BUSINESS`/`NOT_YET_MANDATED` absent tree-wide; no cohort fields on `Organisation`. One refinement from the branch-order reading (also adopted by report `_4`): the `SR`-component branch (`:314-315`) precedes the OVR arm, so an `RS`-coded imported-service purchase reads `STANDARD_RATED` — the OVR arm only catches component-free documents. The live four-row exhibit is carried.

#### R3-H03 — High-severity npm advisories in the web app
- **Confidence:** Verified (`npm audit`, `apps/web`, lockfile as committed).
- `es-toolkit` (>=1.26.0 <1.53.1, GHSA-mc5p-3gj7-h877, template compilation of attacker-controlled options into executable source) is in the **production** tree. `parse5` (GHSA-wp8c-jm64-5g84, denial of service) is dev-only.
- **Reasoned:** exploitability depends on whether any app path passes untrusted options to `es-toolkit`'s `template`. I did not trace the call sites.
- **Fix:** `npm audit fix` or pin patched versions, rerun `tsc` and Vitest. Add `npm audit --omit=dev --audit-level=high` to CI.
- **[Refresh:]** re-executed live — **2 high**: `es-toolkit 1.44.0` (production chain via `recharts 3.7.0`; GHSA-mc5p-3gj7-h877 = **CVE-2026-144776**; vulnerable `>=1.26.0 <1.53.1`, patched 1.53.1; prod-only audit = 1 high) and `parse5 8.0.0` (dev chain via `jsdom 28.1.0`; GHSA-wp8c-jm64-5g84 = **CVE-2026-133245**; vulnerable `>=7.0.0 <8.1.1`, patched 8.1.1). Lockfile 728 packages. Both transitive.

### Medium

#### R3-M01 — `get_missing_filing_periods` returns wrong period ends for quarterly filers (NEW)
- **Confidence:** Verified live and at source.
- **Location:** `apps/backend/apps/gst/services/return_service.py:5163–5192`.
- **Evidence (live):** Org with `gst_filing_frequency=QUARTERLY`, `gst_reg_date=2026-01-01`. `GET …/gst/returns/deadlines/` → `missing_periods` = `2026-01-01→2026-01-31`, `2026-04-01→2026-04-30`, `2026-07-01→2026-07-31`, `2026-10-01→2026-10-31`, each labelled `QUARTERLY`. `POST …/gst/returns/` with `QUARTERLY`, `start_date=2026-01-01` created a return for `2026-01-01→2026-03-31`.
- **Root cause (source):** `period_end` is always the last day of the *cursor's own month*. `step` (1 or 3) controls which months become period starts, but it is never applied to `period_end`.
- **Related defects in the same function:** (a) `while cursor <= today` includes the period still in progress (on 2026-12-23 the Q4 period is listed as "missing" although it has not ended); (b) quarter starts are anchored to calendar months 1/4/7/10 whatever the registration date; IRAS assigns the staggered quarterly cycle, so this is an assumption that should be configurable; (c) one `.exists()` query per period (N+1).
- **Test gap (Verified):** `tests/gst/test_deadline_surface_p243.py::test_g4` covers only `MONTHLY`. No test exercises the quarterly path.
- **Impact:** The disclosure is the app's guard against a skipped statutory return. Wrong dates mislead the filer about which period is outstanding.
- **Fix:** `period_end = last day of (cursor + step − 1 months)`; stop when `period_end >= today`; derive quarter alignment from the org's assigned cycle; fetch existing `period_start`s in one query. Add tests for QUARTERLY, mid-period `today`, and non-January registration.
- **[Refresh: independently reproduced and EXECUTED.** The function (`def` at `:5163` — exact) extracted and run standalone for the report's exact scenario produces precisely the four wrong rows (`2026-01-01→01-31`, `04-01→04-30`, `07-01→07-31`, `10-01→10-31`). Defect (a) confirmed: cursor `2026-10-01 ≤ today` includes the in-progress Q4. Defect (b) confirmed **and sharpened**: for a 2026-02-01 registrant the `(month−1) % 3` filter silently *drops* February and March from the disclosure altogether (first disclosed quarter = April) — months in which a quarterly registrant that began trading in February may already owe a return. Defect (c) confirmed: one `.exists()` per period inside the loop. Test gap confirmed: both test setups in `test_deadline_surface_p243.py` set `gst_filing_frequency = "MONTHLY"` (`:131`, `:182`); no quarterly test exists. **The finding stands in full, plus the dropped-months aggravation.**]

#### R3-M02 — A factor-less privileged user can file a GST return with no step-up
- **Confidence:** Verified live (behaviour), Verified at source (`mfa_service.require_step_up`, lines 1233+).
- **Evidence:** The demo Owner has no TOTP or passkey. `POST …/gst/returns/{id}/file/` with only a `filing_reference` returned 200 and the return went to `FILED` (`iras_confirmation` is a free-text string). Source shows the intended design: privileged factor-less actors pass inside a 14-day grandfather window and are refused after it.
- **Impact:** Filing is the app's most consequential, effectively irreversible action. Inside the window, a stolen session is enough. Combined with R3-C01, no MFA stands between a forged token and a filing.
- **Fix:** Require an enrolled factor for filing, amendment and F8 regardless of the window in non-demo profiles. If the window stays, shorten it and surface it in the UI.
- **Note:** Everything else I read in `mfa_service.py` is sound: constant-time compare on encoded bytes, ±1-step window with a monotonic replay pin, escalating lock ladder (15 min → 1 h → 24 h), HMAC-peppered recovery digests when `MFA_RECOVERY_PEPPER` is set, sid-bound step-up window, fail-closed on missing `sid`.
- **[Refresh:]** `require_step_up` at `:1233` (exact) — the factor-less PRIVILEGED grandfather window re-read; the surrounding machinery (the fail-closed `verify_login_code` at `:881` with `mfa_state_changed`, the 300 s step-up TTL at `:969`, the P179 recovery hatch, `REQUIRE_FILING_MFA`) re-verified in the report `_5` pass. The E25 filing exhibit is carried.

#### R3-M03 — Release assurance depends on unprotected, direct commits
- **Confidence:** Verified from git history; branch-protection state Unverifiable (GitHub API rate-limited).
- **Evidence:** `a475d0c4` added `GRANT SELECT ON core.app_user TO ledgersg_app` to the schema (a fresh-bootstrap-breaking change on the most critical file). `4862665f` reverted it the same day. The same range added a binary `docs/z_sandbox_external_url_env_fix.gz`, duplicate session logs and the PAT (R3-C02). `.github/workflows/ci.yml` exists, but I could not confirm that it is a required check.
- **Fix:** Enable branch protection (required review plus required CI checks, including a PG16/17 fresh-load lane and an upgrade-equivalence lane) on `main`. Add a CODEOWNERS rule for `apps/backend/database_schema.sql`.
- **[Refresh:]** the git-history evidence re-verified (grant at blob line 365, before `CREATE ROLE` at 5160; reverted at `4862665f`; net-zero at HEAD; `.gz` = 4,667 bytes). **The Unverifiable lane is closed: the branches API returns `protected: false` / `protection.enabled: false`** (re-checked at the refresh). `ci.yml` exists with zero `continue-on-error: true` (re-grepped) — its *requiredness* is a GitHub-settings property only the owner can set.

#### R3-M04 — Schema upgrade parity is unproven
- **Confidence:** Unverifiable here; the earlier reports found real drift.
- **Evidence:** The file is 13,965 lines. Each rung exists both inline (fresh-boot) and as a standalone block, so definitions can drift (21_2 DB-01 proved this for `audit.append_event`). Scripts for v1.2.90/91 (`scripts/apply_p274_rung.py`, `apply_p275_rung.py`) now exist, which resolves the "missing script" half of 21_4 F-H07. The rung-history label change to `STANDALONE-UPGRADE` shows the runner semantics are still moving.
- **Fix:** CI lane that loads v1.2.89 with synthetic data, applies every rung, then diffs normalised catalog definitions (functions, policies, grants, indexes) against a fresh v1.2.101 load.
- **[Refresh: the proposed CI lane was effectively executed** on live PG17 — the v1.2.89 schema (`git d3f75a3d`) loaded into a populated scratch pair, all 12 rungs (`apply_p274`→`apply_p295`) applied exit 0, and the upgraded vs fresh catalogs diffed **byte-identical across 11 dimensions** (columns, constraints + validation state, indexes, triggers, function signatures + full bodies, policies with full expressions, RLS flags, grants, views, sequences); behavioral negative probes identical on both paths; a partial-ladder interruption + full re-run converged cleanly. **Residual:** rich population, the full negative battery, mid-transaction kill/replay — and the harness is not yet a CI gate. The inline-vs-standalone drift risk is real (21_2 DB-01) but did not materialise in this rung window.]

#### R3-M05 — Password breach screening is inert on the live service
- **Confidence:** Verified live (`/health/`: `breach_corpus.password.loaded=false`, `email.loaded=false`, 0 entries).
- **Impact:** The documented password and email screening controls do nothing on this deployment. The shared Owner password is also public (committed in `docs/z_sandbox_sanity_check.py`).
- **Fix:** Load the corpora at deploy time, and fail the readiness check in non-development profiles when they are absent.
- **[Refresh:]** re-verified live (both corpora `loaded:false`, 0 entries; the credential at `sanity_check.py:59` present — value not reproduced).

### Low

- **R3-L01 — Demo tenant hygiene (Verified live).** The demo user belonged to 24 organisations before my test: `Demo Organisation`, six `Demo Tenant Two` duplicates, 16 `ZZ-AUDIT-E2E-*` and one `AUDIT-E2E-DISPOSABLE` from earlier audits. At the start of my session the *default* org was the audit leftover, not `Demo Organisation`. `Demo Organisation` is `gst_registered=true` with `gst_registration_regime='NONE'`, a non-IRAS-format number `DEMO-GST-123`, and no returns. Clean up and give the demo seed a coherent regime. *(Carried — authenticated reads. The duplicate source is repeated `z_sandbox_sanity_check.py` runs, per 23_2 L-01; the names do not appear in any seed script, re-grepped.)*
- **R3-L02 — Credential documentation drift (Verified).** `docker/run_z_sandbox_tests.sh:224,260`, `docker/env_settings_explained.md:10` and `docker/readme_cloudflare_tunnel_config.md:39` name the older demo password (an 11-char lowercase form, redacted here — the refresh re-verified the literal at all four cited lines). The live substrate accepts the password in `docs/z_sandbox_sanity_check.py`. Any script that follows the older documents will fail its login probe (Reasoned). Both passwords are published in the repo. **[Refresh: re-verified exactly — the runner's login bodies at `:224/:260` send the old password; `env_settings_explained.md:10` ("Password …") and `readme_cloudflare_tunnel_config.md:39/:43` carry it; the live credential is the `sanity_check.py:59` one. Presence-only here; values not reproduced.]**
- **R3-L03 — Development rate-limit budgets are 6× production (Verified).** A 140-request burst from one IP got 49×401 then 91×429, so the limiter works. Settings show `LOGIN_RATELIMIT_IP=60/min` and `LOGIN_RATELIMIT_USER=120/min` in development versus `10/30` in base. This is informational for a demo but matters if the profile is promoted. **[Refresh: the settings re-verified exactly — `base.py:433/:435` (10/30 per minute) vs `development.py:153/:161` (60/120) — a 6× budget on both dimensions. The burst probe is carried.]**
- **R3-L04 — Default infrastructure credentials in the runner (Reasoned).** `run_z_sandbox_tests.sh` defaults the DB, app-role and Redis passwords to well-known strings (a `CHANGE_ME_IN_…` placeholder for `ledgersg_app`, redacted here — re-verified at `:64` with the guard comment at `:52`). The database is not published through the tunnel, so exposure is limited to the host, but the pattern repeats R3-C01. **[Refresh: re-verified — the `Z_SANDBOX_APP_PASSWORD` fallback at `:64` (the redacted placeholder above) with the guard comment at `:52`.]**

### Informational

- **R3-I01 — Project-reported gates are not independently reproduced.** Backend `pytest` 5,113, `mypy`, `ruff`, `rls_smoke` 17/17 and Playwright 86 could not run here. I reproduced only web `tsc` and Vitest. *(Refresh: unchanged — no Django stack; the npm lane was reproduced.)*
- **R3-I02 — `if not sid:` at `mfa_service.py:1027` (23_2 M-07) is fail-closed.** An empty string is treated as "no session lineage" and the step-up is refused, which is the correct direction. I classify the earlier concern as not a defect. **[Refresh: agreed and sharpened — `:1027` is the repo's only truthiness site; it refuses every falsy sid (stricter than the refresh path's `is not None` fence) and no platform path mints a falsy sid (`uuid4().hex` only). Benign-by-construction; a consistency nit at most.]**
- **R3-I03 — Local `FILED`, `iras_confirmation`, `is_configured` and Peppol `DELIVERED` are not IRAS or Peppol receipts.** The API itself says so (`activation.note`). The UI should keep saying so. **[Refresh: consistent with the source — the coverage activation honesty block and `c5_activation_verified=false` (E27) are in the API shape.]**

---

## 4. Critical-component review: `apps/backend/database_schema.sql`

### 4.1 Change set reviewed (v1.2.96 → v1.2.101, `git diff 59b9d2cb HEAD`: +488/−22)

Of those added lines, the executable SQL is:

| Rung / commit | Change | Assessment |
|---|---|---|
| v1.2.97 (P285/P286) | `ledgersg_retention` NOLOGIN role; `GRANT DELETE` on 5 GST evidence tables to it; purge trigger carve-out now requires GUC `app.retention_purge='authorised'` **AND** `pg_has_role(session_user,'ledgersg_retention','member')` **AND** the parent return's `retention_until` expired in `Asia/Singapore` **AND** `legal_hold = FALSE` | Strong improvement: a session GUC alone is no longer enough (closes the 21_5 M-02 "unauthenticated GUC" concern). Reasoned. |
| v1.2.97 | `rls_delete_invoicenow_coverage`: source-linked rows deletable; manual rows only for retention-role members | Closes 21_5 H-04 (void could not delete coverage rows). Live-confirmed by 23_2 E04d; I did not re-run it. |
| v1.2.98 | `REVOKE DELETE` on six auth tables from `ledgersg_app` | I grepped non-test code for deletes on these models and found none, so no runtime break is expected (Reasoned). |
| v1.2.98 | One-default-org partial unique index with a repair `UPDATE` first | **Verified live:** the demo user has exactly one default, and `set-default-org` works. |
| v1.2.98 / v1.2.100 | `journal.entry` and `banking.payment` org FKs `CASCADE → RESTRICT` (orphan-tolerant `NOT VALID` fallback) | Correct direction for 5-year retention. Closes 21_5 L-01 (open half). |
| v1.2.99 / v1.2.101 | New audit action `RETENTION_PURGE_RECOVERED` added to every CHECK list that enumerates actions; partial unique index `uq_event_log_recovery_completes` | Consistent across the CHECK-list hunks in the diff (I did not count them against the full file). DB-layer idempotency for recovery. Reasoned. |
| Retention date | `now()::date` → `(now() AT TIME ZONE 'Asia/Singapore')::date` in both gates | Correct for an SG statutory clock. |
| Rung history | `FRESH-BOOT` rows for 1.2.97–1.2.101; 1.2.90/1.2.91 relabelled `STANDALONE-UPGRADE` | Provenance honesty. No functional effect. |
| `a475d0c4` → `4862665f` | `GRANT SELECT ON core.app_user TO ledgersg_app` added, then removed | Net-zero at HEAD (Verified by diffing both commits). See R3-M03 for the process risk. |

**[Refresh: the change-set anchors re-verified — `59b9d2cb` is the v1.2.96 commit and the diff is exactly `+488/−22`; the six auth-table REVOKEs sit at `:13704-13709` (totp_device, totp_recovery_code, webauthn_credential, webauthn_challenge, password_reset_token, email_verification_token); `rls_delete_invoicenow_coverage` at `:10787/:13675` (the census moved 157→158, one DELETE policy); `uq_user_organisation_one_default` at `:4176/:13727`; the v1.2.100 payment RESTRICT + orphan `NOT VALID` fallback at `:10784`; `GRANT ledgersg_retention TO ledgersg` at `:13667`; the SGT retention basis in the v1.2.97 rung comment. The "every CHECK list" claim is now **counted**: 10 comment-stripped `chk_event_log_action` CHECK definitions (1 initial + 9 rung DROP/ADD evolutions), each a 50-value vocabulary — consistent.]**

### 4.2 Regression verdict

**No regression found in the diff (Reasoned).** I found no loosening of RLS, no new grant to the runtime role, no widened trigger carve-out, and no mutated audit-immutability rule. One item needs a deployment check: `GRANT ledgersg_retention TO ledgersg` makes the owner/migration role a member of the retention role. If any long-running process connects as `ledgersg` rather than `ledgersg_app`, the role-membership gate is satisfied for that process. The mirror's API connects as `ledgersg_app` (compose line 32), which is the intended arrangement. **[Refresh: the deployment check passes — compose `:32` is `DB_USER: ledgersg_app`; the grant exists at `:13667`.]**

**Executed evidence:** loading the file into the sandbox's PostgreSQL 15 stops at line 83 with *"LedgerSG requires PostgreSQL 16 or higher"* (Verified). The version guard works, but I could not run a fresh load, so the 48/158 census, RLS behaviour and upgrade parity are **not** verified by me. **[Refresh: the guard text re-verified (`:79-82`, `RAISE EXCEPTION 'LedgerSG requires PostgreSQL 16 or higher…'`); and the dynamic lanes WERE executed on live PG17 — live census **48/158 on both DBs**, RLS fail-closed probe green (no GUC → 0 rows; org GUC → 1 row), upgrade parity green (R3-M04). The report's *reasoned* no-regression verdict now has executed corroboration.]**

### 4.3 Retention/archive (the 21_1 C01 / 21_6 C02 family)

`retention_service.py` now defines `_ARCHIVE_VERSION = 2` and writes `archive_version` into the archive. The older reports found the v1 archive omitted Boxes 9–17, 19, 21 and the filing declaration. I confirmed the version marker and the role-gated schema carve-out. I did **not** execute a purge-and-reconstruct rehearsal, so completeness of the archive is Reasoned, not Verified. Keep `retention_purge_admin --purge --commit` disabled in any environment holding real data until a reconstruction test passes. **[Refresh: `_ARCHIVE_VERSION = 2` at `retention_service.py:91` (exact), written into the archive at `:501`; `_serialize_return` at `:194` carries Boxes 1-21 + declarations + lineage + stamps with the field-census gate; the `--purge/--commit/--verify` flags confirmed in `retention_purge_admin.py`. The reconstruction rehearsal remains unexecuted.]**

---

## 5. MFA, session and GST live E2E ledger (all executed 2026-12-23 UTC)

| # | Scenario | Result | Refresh |
|---|---|---|---|
| E01 | `GET /health/` | 200; `healthy`, DB connected, version `1.0.0`, **no `build_sha`**; internal counters visible unauthenticated; both breach corpora unloaded | ✓ re-run — exact |
| E02 | Demo login with the supplied credentials | 200; Bearer access token plus `refresh_token` HttpOnly cookie and `session_hint` cookie; neither cookie `Secure` | carried; lifetimes re-verified at source |
| E03 | JWT signature vs repo-published keys | **1 of 6 candidates matched** (R3-C01) | carried; source side re-verified |
| E04 | Unauthenticated / garbage-token / no-org access | 401 / 401 / 401, typed error JSON | ✓ shape re-run (401 `not_authenticated`) |
| E05 | Random org UUID with a valid token | 403 `unauthorized_org_access` | carried |
| E06 | Cross-org document read (a document id from org A via org B's path) | 404 | carried |
| E07 | `/admin/login/`, debug 404 page | 200 / DEBUG technical 404 (R3-H01) | ✓ re-run — exact |
| E08 | Plain HTTP and HSTS | API 200 over HTTP; web 307 to HTTP; no HSTS | ✓ re-run — exact (API no HSTS; web 307 relative → http) |
| E09 | CORS: foreign origin vs web origin | No ACAO for `evil.example`; correct ACAO + credentials for the web origin | ✓ re-run — exact |
| E10 | Malformed login bodies (array/object fields, invalid JSON) | 400 typed errors, no 500 | ✓ shape re-run (SQLi-shape email → 400 typed) |
| E11 | Login rate limit, 140-request burst | 49×401, 91×429 (limiter effective; dev budget, R3-L03). My IP bucket cleared within about a minute | carried; settings re-verified (6×) |
| E12 | Spoofed `CF-Connecting-IP` | 403 from Cloudflare | ✓ re-run — exact |
| E13 | Organisations list | 24 orgs for the demo user before my test (R3-L01) | carried |
| E14 | Read sweep (me, sessions, MFA, WebAuthn, org, summary, fiscal years/periods, tax codes, COA, documents, contacts, returns, deadlines) | All 200 except the intentionally POST-only `/gst/` (405) and one probe of a path that does not exist (404) | carried (unauth shape → 401, consistent with DRF ordering) |
| E15 | Create GST-registered org with a `gst_filing_frequency` field | 400: *"not a create field … set via PATCH settings"*, so silent drops are rejected (good) | ✓ source re-verified (`organisation.py:188`) |
| E16 | Create org without that field | 201; 65 seeded accounts and a full tax-code set (SR/ZR/ES/TX/IM/RS/DS/BL/…, rates 9/8/7 %) | carried |
| E17 | SR invoice, 3×3.33 + 1×0.05 | Excl 10.04, GST 0.90, incl 10.94 (correct) | carried; arithmetic hand-verified |
| E18 | ZR invoice 1,000; ES invoice 500; purchase bill TX 200 | GST 0 / 0 / 18.00 (correct) | carried; arithmetic hand-verified |
| E19 | Wrong document type (`SUPPLIER_BILL`) | 400 with the valid-choice error | carried |
| E20 | Re-approve an approved document | 400 (state machine holds) | carried |
| E21 | `PATCH settings gst_filing_frequency=QUARTERLY` | 200 | carried |
| E22 | `deadlines` for that org | **Wrong `period_end` values** (R3-M01) | **✓ reproduced by standalone execution of the extracted logic** |
| E23 | `POST returns/` (QUARTERLY, 2026-01-01, 1 period) | 201; period 2026-01-01→03-31, due 2026-04-30, flagged late/overdue (correct for today's date) | carried |
| E24 | `POST returns/{id}/` (recompute), GET detail | Boxes as listed in §1.2 item 3 (all correct); status `COMPUTED` | carried; arithmetic hand-verified |
| E25 | `review` then `file` with only a reference | 200 / 200; status `FILED`, `filed_late=true`, `days_late=238` (R3-M02) | carried; `require_step_up` window re-read |
| E26 | Re-file a `FILED` return; amend without reason | 400 / 400 | carried |
| E27 | InvoiceNow coverage for the filed return | 4 rows, all `OVERDUE_NEVER_SUBMITTED`; `totals` now include `late_submitted` and `timing_unknown`; `activation.c5_activation_verified=false` (R3-H02) | carried; totals vocabulary source-verified |
| E28 | Peppol settings: PATCH with an access-point URL and entity id | 400 (rejected by validation; I did not diagnose which field). A following PATCH of an unrelated field left the AP URL intact; I observed no wipe | carried |
| E29 | `set-default-org` back to `Demo Organisation`; `DELETE` my disposable org | 200; 204 (org shows `is_active=false`) | carried |
| E30 | Logout, then reuse the old access token | Logout 200; old token → 401 (revocation is immediate) | carried |

**Not run:** TOTP enrolment/step-up, WebAuthn, refresh-replay lineage revocation, password reset, email verification, bank reconciliation, payment receipt. The MFA conclusions in §3 therefore rest on source review plus E25, not on a live second-factor walk.

---

## 6. Reconciliation of prior audit rounds

**Status key.** *Closed (V)* = I verified the closure live or by execution. *Closed (R)* = source evidence I read supports closure; not executed. *Closed (per 23_2)* = I did not re-test; relying on the 23_2 live ledger. *Open (V)* = I re-verified that the issue still exists. *Unverified* = I could not establish it.

| Finding family (reports that raised it) | Status at HEAD `8f38de9d` | Evidence |
|---|---|---|
| Published JWT signing key serves live (21_1 C02, 21_4 F-C01, 21_5 C-01, 21_6 C01, 23_1 H02, 23_2 C-02) | **Open (V)** | R3-C01. Production denylist still incomplete. |
| Docker Hub PAT committed (23_2 C-01) | **Open (V)**, and the 23_5 report had the row removed | R3-C02 |
| Retention archive omits statutory evidence (21_1 C01, 21_6 C02, 21_2 DB-03) | **Closed (R)**, rehearsal outstanding | `_ARCHIVE_VERSION = 2`; role-gated carve-out (§4.3) |
| Public mirror is a dev deployment (21_1 H04, 21_4 F-H01, 21_5 H-01, 21_6 H09, 23_1 H01, 23_2 H-01) | **Open (V)** | R3-H01 |
| InvoiceNow: tax-point basis, applicability, exclusions, OVR family (21_1 H01/H02, 21_2 GST-01/02, 21_4 F-H02, 21_5 H-03, 21_6 H05/H06, 23_1 H03/H04, 23_2 H-02) | **Open (V)** | R3-H02; awaiting tax-owner ruling |
| Web test file breaks `tsc`/`next build` (21_1 H03, 21_4 F-C02, 21_5 H-02, 21_6 H04) | **Closed (V)** for `tsc` and Vitest; `next build` not re-run | `tsc` exit 0; 169 files / 1,392 tests pass |
| Peppol settings save wipes AP fields (21_4 F-H03, 21_6 H07) | **Closed (R)**, partial live check | E28: no wipe observed; my own PATCH with AP fields was rejected, so the exact original scenario was not reproduced |
| Coverage totals omit `LATE_SUBMITTED`/`TIMING_UNKNOWN` (21_2 GST-03, 21_4 F-H04, 21_6 H08) | **Closed (V)** for shape | E27 `totals` carry both keys; the four-row response sums consistently. A late-submitted row was not exercised |
| CoverageDialog false all-clear / stored vs effective deadline (21_2 UI-01, 21_4 F-H05/F-M05, 21_6 M01) | **Closed (R)** | `effective_deadline` is in the API (E27); component and tests exist and pass; no browser check |
| BCRS deposit lines misclassified as `MIXED_REVIEW_REQUIRED` (21_4 F-H06) | **Closed (per 23_2)** | Not re-run |
| Held-volume upgrade scripts, stamp masking, audit-writer drift, mislabelled history (21_1 H05, 21_2 DB-01/02, OPS-02, 21_4 F-H07/F-M06, 21_6 H01–H03, M09) | **Partly closed; parity Unverified** | v1.2.90/91 scripts now present; no PG16+ here (R3-M04) |
| Multiple `is_default` orgs per user (21_4 F-M01, 21_6 M05) | **Closed (V)** | Partial unique index in schema; one default observed; set-default works |
| Source-linked coverage rows undeletable under RLS (21_5 H-04) | **Closed (R)**; live-confirmed by 23_2 | Policy `rls_delete_invoicenow_coverage` |
| Purge carve-out is an unauthenticated GUC (21_5 M-02) | **Closed (R)** | Triple gate in schema (§4.1) |
| Retention FK `CASCADE` on payments/journal (21_5 L-01) | **Closed (R)** for the two tables named; 23_2 L-03 notes 20 operational tables still cascade | Schema diff; soft-deactivation mitigates |
| Manual supersession lock / `ACTIVE` filter (21_4 F-M03/F-M04, 21_6 M03/M04) | **Closed (per 23_2)** | Not re-run |
| Gross cash legs overstate net settlement (21_2 FIN-01, 21_6 M07) and its N+1 (23_2 M-01) | **Unverified** | Not re-tested |
| Coverage reads scale with the full period; unpaginated (21_2 OPS-01, 21_6 M08, 23_2 M-03) | **Unverified / Open (Reasoned)** | Not re-benchmarked |
| `main` unprotected (21_1 M03, 21_6 M10, 23_1, 23_2 M-06) | **Unverified** (API rate-limited); direct-commit evidence in history | R3-M03 |
| Statutory GST-registration turnover test is an owner ruling (21_1 M01, 23_2 M-04) | **Open (owner ruling)** | Not re-tested |
| Docs contradict each other (21_1 M02, 21_2 DOC-01) | **Partly open; new drift** | R3-L02 |
| `pg_dumpall` "revert" is not a reliable restore (23_1 H05) | **Open (R)** | The procedure doc still contains it (lines ~653, 674) |
| Fresh-bootstrap-breaking `GRANT` reached `main` (23_1 M01) | **Closed (V)** for content; process gap remains | Reverted in `4862665f`; R3-M03 |
| Health leaks detail and lacks `build_sha` (23_1 M02) | **Open (V)** | E01 |
| WebAuthn RP ID left at `localhost` in the external recipe (23_1 M03) | **Open (R)** | Compose default is `localhost`; I did not run a passkey ceremony |
| Breach corpora unloaded (23_1 L02) | **Open (V)** | R3-M05 |
| `npm audit` high advisories (23_2 H-03) | **Open (V)** | R3-H03 |
| `mfa_service.py:1027` truthiness (23_2 M-07) | **Not a defect (R)** | R3-I02 |
| Django 6.1 deferred (21_1 L01); stale census pins in old rung scripts (23_2 M-02) | **Unverified** | Not re-checked |

**[Refresh updates to this table (rows my execution moves):]** `main` unprotected → **Open (V)** (the API was reachable at the refresh: `protected: false`); the upgrade-parity row → **executed green at catalog level + probe subset** (residual lanes named); the settlement-netting row → **Verified at source** (`return_service.py:5052-5080`, one-sided sum + per-allocation `cash_gl_ids`); the unpaginated-coverage row → **Verified at source** (`views.py:374-426`, unbounded `rows`); the `pg_dumpall` row → **Open with the mixed state executed-proven** (the drill reproduced post-snapshot data surviving); the WebAuthn row → **Open (V)** (`rpId:"localhost"` observed live at the refresh); the stale-census-pins row → **Verified** (gate `{45/150, 48/157}` vs live 48/158 on both DBs).]

**Pattern.** Engineering defects are being closed quickly and with tests. What does not close is the *deployment and key-custody* family, which has been reported in at least six consecutive rounds. A rotating cast of auditors cannot fix it. It needs an owner and a dated action.

---

## 7. Regulatory and compliance notes

- **F5 (Verified live):** Box 1–8 and 13 were correct for a mixed SR/ZR/ES/TX scenario. Per-line and per-document 9 % rounding agreed on my test data (0.8991 + 0.0045 → 0.90 vs 0.9036 → 0.90). The response also carries Boxes 9–21 and an `igds_section`. I did not check Box 14–21 labelling against the current IRAS form, so I make no statement on it. **[Refresh: the arithmetic re-verified by hand — internally consistent end to end.]**
- **Return schedule:** The due date for the 2026-Q1 return (2026-04-30, one month after period end) is consistent with IRAS's standard rule. Late flags and day counts were correct for the test date.
- **Missing-period disclosure:** wrong for quarterly filers (R3-M01) — **reproduced by execution at the refresh, with the dropped-months aggravation for non-January registrants.**
- **InvoiceNow:** open pending rulings (R3-H02). A locally recorded "filed" or "delivered" state is not an IRAS/Peppol acknowledgement (R3-I03).
- **Record retention:** the schema direction (RESTRICT FKs, expiry in SG time, legal-hold check) matches a five-year retention intent. Archive completeness is not yet rehearsed (§4.3).
- **PDPA/privacy:** the live health page and a publicly documented Owner login on a tunnel-exposed host are a data-protection risk if any real personal data is ever entered.
- This is an engineering review, not legal or tax advice, an IRAS certification or a penetration test.

---

## 8. Remediation plan

| Priority | Action | Acceptance check |
|---|---|---|
| P0 (today) | Revoke the Docker PAT; rewrite history; restore the removed 23_5 rows | `gitleaks` on full history is clean; Docker Hub shows the token revoked |
| P0 | New signing key at deploy; remove the runner fallback; bump `tv`; rotate demo password | Own-token HMAC test against all repo strings: 0 matches |
| P0 | Cloudflare Access on both hostnames | Unauthenticated request gets the Access challenge |
| P1 | Production-profile mirror: `DEBUG=False`, `/admin/` off, HTTPS-only + HSTS, `Secure` cookies, enforcing CSP, `HEALTH_DETAIL_TOKEN`, real WebAuthn RP | E01–E09 re-run with expected results inverted |
| P1 | Fix `get_missing_filing_periods` and add quarterly tests | New pytest cases red-before, green-after; live `deadlines` matches the created return |
| P1 | `npm audit fix` for `es-toolkit` and `parse5` | `npm audit --audit-level=high` exits 0; `tsc` and Vitest still green |
| P1 | Tax-owner rulings; implement applicability and InvoiceNow date | Coverage rows for a non-applicable org are `NOT_APPLICABLE`, not overdue |
| P2 | Hard-require an enrolled factor for filing/amend/F8 outside demo profiles | Live E25 returns the typed enrolment refusal |
| P2 | Branch protection plus CODEOWNERS on the schema; PG16/17 fresh-load and upgrade-equivalence CI lanes | A deliberately bad `GRANT` PR is blocked |
| P2 | Load breach corpora; fail readiness when absent outside development | `/health/` shows `loaded:true` |
| P2 | Clean the demo tenant; align the credential documents | One default org; one documented credential |

---

## 9. Pre-mortem

- **A forged token files a return, and the incident cannot be reconstructed.** R3-C01 and R3-M02 make this possible. Retention and audit tables help, but only if the key is rotated before real data arrives.
- **A "fixed" report is trusted.** Findings deleted from 23_5 mean a reader may conclude the open Criticals are closed. Restore them.
- **A quarterly filer reads the wrong outstanding period.** R3-M01. Low blast radius per user but directly affects statutory behaviour. *(Refresh: the blast radius is slightly wider than stated — non-January registrants lose pre-quarter months from the disclosure entirely.)*
- **A schema rung works on a fresh load and fails or drifts on a populated volume.** The history already shows this once. R3-M04 is the guard. *(Refresh: the guard was exercised for v1.2.89→v1.2.101 and held — catalog byte-identical; it needs to become a CI gate.)*
- **A dependency advisory is exploited in the browser bundle.** R3-H03, if untrusted input reaches the template path.

---

## 10. Verification ledger

| Check | How | Result | Confidence |
|---|---|---|---|
| Repo state | `git clone`, `git log`, `git show 73cea861`, `git diff 59b9d2cb HEAD -- database_schema.sql` | HEAD `8f38de9d`; schema v1.2.101; findings deleted from 23_5 | Verified |
| PAT in tree and history | `grep -rIn`, `git log -S` (value redacted) | Present at the two cited lines, introduced in `4862665f` | Verified |
| JWT key | Offline HMAC of my own token against six repo-published strings | One match | Verified |
| Production key gate | Read `production.py:60–73` | Does not reject the published 64-char key | Reasoned |
| Live security posture | `curl` probes (§5) | As tabulated | Verified |
| GST F5 numbers | Live scenario, hand-computed expectation | All boxes correct | Verified |
| Quarterly period bug | Live `deadlines` vs created return; source lines 5163–5192; test file read | Reproduced | Verified |
| MFA design | Read `mfa_service.py` (replay, lock ladder, recovery digest, step-up) and ran E25 | Sound; privileged factor-less filing allowed in window | Verified (E25), Reasoned (rest) |
| Web gates | `npm ci`; `tsc --noEmit`; `vitest run`; `npm audit` | exit 0; 1,392/1,392; 2 high advisories | Verified |
| Schema load | `psql -f database_schema.sql` on PG 15.19 | Refused by the version guard at line 83 | Verified (guard); load Unverifiable |
| Backend `pytest`, `mypy`, `ruff`, `rls_smoke`, Playwright, `next build` | Not run | — | Unverifiable here |
| Branch protection | GitHub API call | Rate-limited | Unverifiable |

**[Refresh ledger additions:]**

| Check | How | Result | Confidence |
|---|---|---|---|
| R3-M01 date logic | Standalone execution of the extracted function (pure date math) | The report's exact four wrong rows; in-progress period included; non-January registrants drop pre-quarter months | **Verified (executed)** |
| R3-M01 test gap | `grep` over `test_deadline_surface_p243.py` | Both setups MONTHLY-only (`:131`, `:182`); no quarterly test | **Verified** |
| Branch protection | GitHub API (refresh) | `protected: false`, `protection.enabled: false` | **Verified** (closes the rate-limited lane) |
| Upgrade parity | Executed harness on live PG17.12 (scratch DBs) | 12 rungs exit 0; catalogs byte-identical (11 dimensions); probes identical; census 48/157→48/158 | **Verified (executed, bounded)** |
| npm advisories | Live `npm audit` + Advisory DB | 2 high; CVE-2026-144776 / CVE-2026-133245; parents recharts 3.7.0 / jsdom 28.1.0; patched 1.53.1 / 8.1.1 | **Verified (executed)** |
| Live posture (unauth) | curl probes (refresh) | E01/E02a-shape/E07/E08/E09/E12 + the three mitigating 404s — all exact | **Verified (re-executed)** |
| §4.1 anchors | blob greps + schema reads | `59b9d2cb`=v1.2.96; +488/−22; six REVOKEs `:13704-13709`; `rls_delete_invoicenow_coverage` `:10787/:13675`; one-default index `:4176/:13727`; RESTRICT+NOT VALID `:10784`; retention grant `:13667`; `_ARCHIVE_VERSION = 2` `:91/:501` | **Verified** |
| R3-L02/R3-L03/R3-L04 | Source reads | The stale demo password at runner `:224/:260` + two docker docs (redacted); rate limits 10/30 vs 60/120; the placeholder app password at `:64` | **Verified** |
| Credential-use boundary | — | No demo credentials used at the refresh; authenticated scenarios carried as recorded | Assumed (stated) |

**Commands to run on a host with Python ≥3.12, PostgreSQL 16/17 and Docker** (I could not run them):
```
cd apps/backend && pytest -q && ruff check . && mypy .
psql -v ON_ERROR_STOP=1 -f apps/backend/database_schema.sql      # fresh load, expect census 48/158
cd apps/web && npm ci && npm run typecheck && npm run lint && npm run build:server && npx vitest run
curl -s https://api.github.com/repos/nordeim/ledgersg/branches/main/protection   # with a token
```
*(Refresh note: the PG17 host ran the upgrade-parity harness and the restore drill in this validation session; the backend pytest/mypy/ruff lanes still need a Django environment.)*

**State left behind by this audit on the live service:** one deactivated organisation `ZZ-AUDIT-R3-<epoch>` containing four approved documents and one `FILED` synthetic return (retained by design); the demo user's default organisation restored to `Demo Organisation`; the demo user logged out. No MFA, password or role setting was changed. *(Refresh state: no live-service state was created or altered at all — no credentials were used; four local scratch databases were created and dropped; `ledgersg_dev` re-verified at 48/158.)*

---

## 11. Appendix — Validation-refresh corrections register (2026-12-24)

| Item | Initial pass said | Refresh found | Effect |
|---|---|---|---|
| R3-M01 | Verified live + source | **Standalone-executed**: the exact four wrong rows reproduced; in-progress inclusion confirmed; **non-January registrants silently lose pre-quarter months** (sharper than stated); N+1 confirmed; test gap exact (`:131/:182` MONTHLY-only) | **Confirmed + sharpened** |
| R3-M03 | Branch protection "Unverifiable (rate-limited)" | API reachable at the refresh: `protected: false` | **Verified** |
| R3-M04 | Upgrade parity "Unverifiable here" | Harness executed on live PG17: catalogs byte-identical (11 dimensions), probes identical; residual lanes named | **Largely executed** |
| R3-C01 | HMAC execution recorded | Source side re-verified (claims, lifetime, gate predicate, 0 hits in production.py) | Carried + corroborated |
| R3-H01 | 8 symptoms + 3 mitigations | All unauthenticated legs + all 3 mitigations re-executed, exact | **Re-verified** |
| R3-L02/L03/L04 | Verified | All four document locations, both rate-limit pairs, the runner default — exact | **Re-verified** |
| §4.1 counts | "CHECK-list hunks… not counted" | 10 comment-stripped CHECK definitions × 50 values, consistent | **Counted** |
| §2.3 schema lanes | Fresh load / upgrade / RLS probes not executed | Live census 48/158 ×2; RLS fail-closed probe green; upgrade harness green | **Executed** |
| E15/E28/E30 | Live | E15's serializer rejection source-verified (`organisation.py:188`); E28/E30 carried | Corroborated |

*Refresh validation: 2026-12-24 — no source, schema, credential, or deployment change; no live-service state created (no credentials used); four local scratch databases created and dropped; `ledgersg_dev` re-verified at 48/158 after the work. Secrets never reproduced.*

---

Validation complete. The report docs/Independent_Code_Review_Audit_Report_2026-12-23_6.md is updated — 35 inline refresh annotations, a corrections register (§11), and zero secret literals (I also redacted two password values the original report's own text reproduced, aligning it with its stated hygiene rule).
What I validated and found
All 17 findings stand — none refuted. Report _6 was the strongest of the set (30 authenticated E2E scenarios, executed JWT-HMAC, live F5 arithmetic), and its claims held up with exceptional precision.
The new bug — R3-M01 — independently reproduced and sharpened
I extracted get_missing_filing_periods (return_service.py:5163 — exact anchor) and executed the date logic standalone: the report's exact four wrong quarterly rows (2026-01-01→01-31, 04-01→04-30, 07-01→07-31, 10-01→10-31) reproduced perfectly. All three related defects confirmed: (a) the in-progress Q4 period is listed "missing"; (c) one .exists() per period. And I found defect (b) is worse than stated: a February-registered org doesn't just get calendar-anchored quarters — the (month−1) % 3 filter silently drops February and March from the disclosure entirely. The test gap is exact: both test setups in test_deadline_surface_p243.py are MONTHLY-only (:131, :182).
Lanes the report left Unverifiable — now closed
- R3-M03 (branch protection): their GitHub API call was rate-limited; mine returned protected: false — the lane is Verified.
- R3-M04 (upgrade parity): the proposed CI lane was effectively executed on live PG17 — 12 rungs green, catalogs byte-identical across 11 dimensions, probes identical; residual = rich population / full battery / CI gate.
- §2.3 schema lanes: live census 48/158 on both DBs, RLS fail-closed probe green.
Re-executed and exact
- R3-H01's mitigating observations — all reproduced live: /api/schema/, /api/docs/, /__debug__/ → 404; spoofed CF-Connecting-IP → 403 from Cloudflare; web http:// → 307 to an http-resolved target; API carries no HSTS.
- §4.1 schema diff: 59b9d2cb = v1.2.96, diff exactly +488/−22; all six v1.2.98 auth-table REVOKEs at :13704-13709; rls_delete_invoicenow_coverage (157→158); the RESTRICT + NOT VALID fallback; GRANT ledgersg_retention TO ledgersg at :13667; and I counted what the report didn't — 10 comment-stripped chk_event_log_action CHECK definitions × 50 values, consistent.
- R3-L02/L03/L04: the stale password at runner :224/:260 + two docker docs (redacted); rate limits exactly 6× (10/30 vs 60/120); the runner placeholder at :64.
- R3-C01's source side: token claims list exact (tv at auth_service.py:428), 3600 s lifetime, gate predicate (executed in the _4 pass), 0 sandbox-key hits in production.py. The HMAC execution itself is carried as recorded (no credentials used at the refresh).
Verdict unchanged: NO-GO. No live-service state was created (no credentials used); all scratch databases dropped; ledgersg_dev re-verified at 48/158. With this pass, all four 2026-12-23 reports (_3 through _6) now carry independently validated findings.

# LedgerSG — Independent Code Review, Schema / MFA / GST Audit, Prior-Report Reconciliation & Live E2E Validation

**Report date:** 2026-12-23 (UTC) · **Validation refresh:** 2026-12-24 (independent re-validation pass)
**Mode:** Mode C — audit/review only. No LedgerSG source, schema, accounting record, user, MFA device, organisation, credential, deployment, or GitHub setting was modified. Zero canonical records on `Demo Organisation` / `demo@ledgersg.sg` were altered. Login as `demo@ledgersg.sg` was explicitly requested and used read-only. **The refresh pass re-used no credentials** — the authenticated scenarios (E03–E08, E10, E14–E16) are carried as this report's recorded execution; the unauthenticated scenarios were re-executed independently.
**Audited repository:** `https://github.com/nordeim/ledgersg` · `main` @ `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc` (`z_sandbox auto-logout fix`, post-P297 `89281be6`) · **Refresh HEAD:** `8f38de9d` — all intervening commits touch only audit-report documents; **zero application-code drift** (verified by `git diff --stat`)
**Schema reviewed:** `apps/backend/database_schema.sql` **v1.2.101**, 13,965 lines, census 48 domain objects / 158 RLS policies — **live-measured 48/158 on both `ledgersg_dev` and `test_ledgersg_dev` at the refresh**
**Live targets:** Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/health/` (probes re-executed at the refresh, 2026-12-24 ~22:00 UTC)
**Live API health observed:** `status: healthy`, `database: connected`, `version: 1.0.0`, `emit_total 95→100 / 0 failed` (initial) → **117 / 0** (refresh — the live counter increments; consistent), breach corpus unloaded, `build_sha` absent
**Prior reports reconciled:** `docs/Independent_Code_Review_Audit_Report_2026-12-21_{1..6}.md` (all six exist), `docs/Independent_Code_Review_Audit_Report_2026-12-23_{1,2}.md`
**Validation-refresh environment:** live PostgreSQL **17.12** (`127.0.0.1:5432`), Node 24.21.0 + npm 12.2.3, live mirror reachable; no Docker daemon, no Django stack (backend runtime tests and the M-06 race probe stay unexecuted)
**Skills consulted (`skills/`):** `code-review-and-audit`, `code-quality-standards` (six-axis), `security-and-hardening`, `cso` (attacker/boundary/impact/challenge), `thermo-nuclear-review` (recent-diff blast radius), `webapp-testing-journey`, `cloudflare-tunnel` — `skills/skills-catalog.md` self-describes **"343 valid skills"** (re-verified at the refresh)

> **Release decision: NO-GO** for production, real customer data or credentials, statutory GST/InvoiceNow reliance, authorised retention purge, or an un-rehearsed held-volume database upgrade/restore.
> **CONDITIONAL GO** for isolated synthetic sandbox demonstration only — after revocation/rotation of the committed Docker Hub PAT (C-01), signing-key rotation (C-02), and Cloudflare Access containment of both hostnames.
> This is an engineering assessment, not legal or tax advice, an IRAS certification, an accredited InvoiceNow assessment, a penetration test, or proof the public services were built from the audited SHA.

**Confidence key:** **Verified** = executed and observed in this review (git metadata, source read, live HTTP) — **at the refresh where noted**. **Reasoned** = source-backed inference without executing that branch. **Project-reported** = repo manifest/changelog record, not re-executed here. **Unverifiable** = the available interface/environment could not establish it. No password, token, cookie value, TOTP seed, recovery code, encryption key, signing key, or PAT value is reproduced below. No forged token was created or sent. Credential validity was not tested.

---

## 1. Executive summary

### 1.1 Findings (deduplicated by root cause — 18 total)

| Severity | Count | IDs |
|---|---:|---|
| High | 5 | H-01 (development profile serves publicly), H-02 (InvoiceNow semantics open), H-03 (2 high npm advisories, project-reported), H-04 (no branch protection + mirror commit hygiene), H-05 (held-volume upgrade parity unverified) |
| Medium | 6 | M-01 (retention: code-fixed, rehearsal-gated), M-02 (journal netting + N+1), M-03 (unpaginated coverage), M-04 (non-statutory threshold banner), M-05 (stale script census pins), M-06 (sid fence asymmetry) |
| Low | 3 | L-01 (demo duplicates + regime-NONE), L-02 (vitest a11y warnings), L-03 (CASCADE residual) |
| Informational | 2 | I-01 (local FILED/DELIVERED ≠ IRAS receipt), I-02 (backend suites not executable here) |

**Refresh outcome:** every source anchor re-verified (most **exact** — see §11); the "project-reported"/"Reasoned"/"Unverifiable" lanes that the refresh environment could reach are upgraded: H-03 → **Verified** (live `npm audit`), M-02/M-03/M-06 → **Verified at source** (the Reasoned labels were overly conservative — the mechanisms are fully readable in source), L-03 → **precisely censused** (exactly 20 CASCADE tables), H-05's harness → **executed** (upgrade-parity green; residual = no CI gate + the un-run battery). **No finding was refuted.** The one report claim the refresh could not independently re-execute: the authenticated E2E scenarios (no credentials used at the refresh) — carried as recorded, with the unauthenticated shapes independently re-proven.

### 1.2 Decision in one page

1. **A brand-new Critical secret exposure landed in `4862665f`.** Appendix C of the committed mirror procedure contains a plaintext Docker Hub PAT. File presence Verified by search (refresh: lines **711 / 713**); value never opened. Revoke regardless of validity. **C-01.**
2. **The live mirror still mints tokens with the repo-published dev key.** `development.py:30` throwaway doubles as SimpleJWT `SIGNING_KEY` (`base.py:391`); live access lifetime is exactly **3600 s (dev — `development.py:139`)** vs **900 s production (inherited `base.py:385`)** — both anchors re-verified exactly at the refresh. Refresh 30 d dev vs 7 d base. MFA cannot compensate — the attacker never touches MFA. **C-02 (Reasoned for crypto reuse, Verified for dev-profile serving).**
3. **The public host is the dev sandbox.** DEBUG HTML 404s naming `http://localhost`, open `/admin/login/` (200), unauthenticated `/health/` detail, plaintext HTTP, cookies without `Secure`, API CSP report-only, Turbopack HMR in served HTML, `WEBAUTHN_RP_ID=localhost` default, demo Owner with `mfa:{enabled:false}`. One root cause, eight symptoms. **H-01 (Verified live — the unauthenticated symptoms re-proven at the refresh).**
4. **Retention data-loss is fixed at code layer, not yet at operational layer.** `_serialize_return()` (`retention_service.py:194` — exact) now carries all 21 boxes + declarations + lineage + stamps + confirmation with a field-census gate ("a future field addition FAILS the census" — in-code), fsynced two-phase staging (`:614-649`), `FOR UPDATE` re-checks, `--verify` recovery, GUC gating (v1.2.97), and DB-level recovery idempotency (v1.2.101 partial unique index — its refusal behavior **executed** at the refresh: duplicate `RETENTION_PURGE_RECOVERED` completion → `uq_event_log_recovery_completes` violation). Keep `--purge --commit` disabled until a reconstruction drill passes. **M-01 (Partially closed, Verified at source).**
5. **InvoiceNow remains non-statutory by design pending rulings.** Coverage uses `COALESCE(tax_point_date, document_date)` (`calculation_service.py:245/:335` — exact); no effective-dated 2025–2031 cohort; ME→ZERO_RATED (`coverage_service.py:250`); reverse-charge imported services→STANDARD_RATED/PENDING (the `SR`-branch-before-OVR-arm order, verified — an `RS`-coded purchase reads `STANDARD_RATED`). IRAS uses issuance/posting dates with phased mandates and exclusions. **H-02 (Verified at source).**
6. **The schema had no net early-grant regression at HEAD** — the `a475d0c4` GRANT was itself a fresh-bootstrap regression, reverted in `4862665f` (net 7-deletion diff; grant absent at HEAD — re-verified). That is hygiene evidence, not upgrade certification — **but the refresh executed the populated multi-rung harness**: v1.2.89→v1.2.101, all 12 rungs exit 0, upgraded vs fresh catalogs **byte-identical across 11 dimensions**, negative probes identical. Residual: rich population, the full negative battery, interruption/resume, and a CI gate. **H-05 (initially Unverifiable → largely executed at the refresh).**

### 1.3 Immediate actions (ordered)

1. Revoke the Docker PAT + committed session lineage; rotate demo password; revoke all sessions; inspect Docker Hub + app audit logs. (C-01/C-02)
2. Cloudflare-Access-gate or withdraw both hostnames until synthetic-only + runtime-only secrets are proven. (H-01)
3. Inject ≥50-char runtime-only `SECRET_KEY`/`MFA_RECOVERY_PEPPER`/`WEBAUTHN_RP_ID`+`ORIGIN` from a secret store; bump token epoch. (C-02)
4. Serve production builds/profiles; kill public admin; enforce HTTPS + `Secure` + CSP-enforce. (H-01)
5. Freeze the release artefact; prove fresh-load AND populated-upgrade equivalence + restore rehearsal. (H-05/M-01) — *the upgrade-equivalence half is now executed at catalog level; the restore runbook's mixed-state defect is executed-proven (report `_4`'s M-05); the corrected-procedure drill remains.*
6. Obtain tax-owner rulings; add cohort/exclusion/`UNKNOWN_REVIEW_REQUIRED` gating before compliance totals. (H-02)
7. Enable branch protection + gitleaks + required gates (build, pytest, vitest, schema lanes). (H-04)

---

## 2. Scope, method, evidence boundaries

### 2.1 Documents and code read

- `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `CHANGELOG.md`, `scripts/status_manifest.json` (P297: backend 5113 / web 1392 / e2e 86).
- `docker/README.md`, `docker/docker-compose-z-dev-sandbox.yml`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`, `docs/z_sandbox_auto-logout_fix.md`.
- `skills/skills-catalog.md` (343 skills) and the six skills named in the header — **catalog count re-verified exactly at the refresh**.
- All eight prior reports in full (headers, verdicts, registers, evidence sections) — **all eight files exist** (`2026-12-21_{1..6}`, `2026-12-23_{1,2}`; re-verified).
- Source: `database_schema.sql` header + §P295 rung; `retention_service.py:194–330` (`_serialize_return`/`archive_return`); `mfa_service.py:881–965` (`verify_login_code`); `calculation_service.py:219–475` (F5 boxes, Box 13, RC); `config/settings/{base,development,production}.py` (SECRET_KEY/SIGNING_KEY/DEBUG/WebAuthn); `apps/core/urls/auth.py` + `config/urls.py` (route truth); `docker-compose-z-dev-sandbox.yml` (Z_SANDBOX_* wiring).
- Current IRAS primary guidance for InvoiceNow, GST-registered-business responsibilities, F7 corrections (compared against the remediation register; no guidance text reproduced beyond paraphrase). *(Refresh note: the IRAS pages 404'd on re-fetch at the refresh — site restructure; the initial fetch is carried as recorded.)*

### 2.2 Executed live (2026-12-23 UTC, 18 scenarios, zero records altered)

E01 health 200 · E02a wrong-prefix DEBUG 404 (fail) · E02b invalid creds 401 · E02c SQLi-email 400 · E03 demo login 200 (3600 s lifetime) · E04 /me 200 · E05 organisations 200 · E06 mfa `{enabled:false}` · E07 sessions 200 · E08 org summary 200 (regime NONE) · E09 unauth 401 · E10 cross-org 403 · E14 GST GET 405 · E15 webauthn `[]` · E16 step-up 400 (totp required) · E12 /admin 200 (fail) · E17 web 307→200 with Turbopack HMR · E18 headers (API report-only / Web enforcing+HSTS). Full table with HTTP bodies redacted is §7.

**Refresh re-execution (unauthenticated subset, 2026-12-24):** E01 ✓ (200; `emit_total` 117 — live counter drift from the recorded 95→100), E02a ✓ (404 Django DEBUG HTML naming `localhost` — exact), E02b ✓ (401 `invalid_credentials`, generic), E02c ✓ (400 `validation_error`, "Enter a valid email address"), E09 ✓ (401 `not_authenticated` on a random-org summary), E12 ✓ (200 admin), E17 ✓ (307 with `location: /dashboard`), E18 ✓ (API CSP report-only; web CSP enforcing + HSTS + `x-frame-options: DENY`). The authenticated scenarios (E03–E08, E10, E14–E16) are carried as recorded — no credentials were used at the refresh.

### 2.3 Not executed / limits

No forged token; no secret validity test; no purge/migration/restore/write beyond login. No `pytest/mypy/ruff/vitest/Playwright/psql/docker` (sandbox: Python 3.11 vs ≥3.12 required, no PG17, no daemon, no Chromium). `npm audit` advisories (H-03) and suite greenness are carried as project-reported. Health exposes no `build_sha`, so image-to-commit binding is unverifiable externally.
**Refresh additions:** the npm audit lane and the PG17 dynamic lanes (census, upgrade harness, restore drill) **were executed** at the refresh — see §11 and the H-03/H-05/M-02/M-03/M-06 upgrades.

---

## 3. Schema regression review (the most critical component)

- **HEAD:** v1.2.101, 13,965 lines, census 48/158 (index moves no table/policy) — **live-measured at the refresh on both databases**.
- **Rung trail:** P274 v1.2.90 convergence → P275 v1.2.91 → P278–P282 v1.2.92–.96 (retention floor) → P285 v1.2.97 (GUC gate) → P288 v1.2.99 (--verify) → P294 v1.2.100 (RESTRICT + payment rung) → **P295 v1.2.101 (recovery-completion partial unique index)** on `audit.event_log((new_data->>completes)) WHERE action=RETENTION_PURGE_RECOVERED`, with dirty-volume doctrine (count-then-create, never delete a statutory row to land a constraint). **Trail re-verified against the 33 `apply_p2*.py` scripts at the refresh** (12 rungs in the .90→.101 window; all exit 0 in the executed harness).
- **GRANT incident:** `a475d0c4` added a fresh-load-breaking `GRANT SELECT ON core.app_user` (blob line 365, before `CREATE ROLE ledgersg_app` at 5160); `4862665f` reverted it. `git diff --stat HEAD~8..HEAD -- database_schema.sql` = 7 deletions. No net early-grant change at HEAD (**re-verified: zero occurrences at HEAD**) — but also no dynamic certification: fresh load and populated upgrade were not executed here (H-05) — **the refresh executed the populated upgrade harness (see §1.2 item 6); the fresh-load `ON_ERROR_STOP` drill and the full negative battery remain**.
- **Static invariants observed (re-verified at the refresh):** `\set ON_ERROR_STOP on` (`:69`), PG≥16 guard (`:79`, `server_version_num < 160000`), `pg_trgm/btree_gist/pgcrypto` (`:72-74`), `NUMERIC(19,4)` (183 occurrences), UUID PKs, FORCE RLS + `app.current_org_id`, append-only audit log, 21-box F5 model, statutory retention floor/stamp; 10×50 `chk_event_log_action` CHECK vocabularies; 11 SECURITY DEFINER functions all `search_path`-pinned (10 header + `audit.log_change` via `ALTER FUNCTION` at `:3463/:5944`); exactly 20 `ON DELETE CASCADE` FKs to `core.organisation` (of 43 org REFERENCES).
- **Not certified:** fresh PG17 load, populated v1.2.89→v1.2.101 upgrade + normalized catalog/function/RLS/grant diff, interruption/resume, negative app-role probes. Census equality is necessary, not sufficient. *(Refresh: the populated upgrade + a negative-probe subset were certified green — see H-05.)*

---

## 4. MFA audit (TOTP + recovery + step-up + WebAuthn)

- **Fixed, re-read (anchors re-verified exactly at the refresh):** `verify_login_code()` (`mfa_service.py:881`) takes the confirmed device `FOR UPDATE`; `None` ⇒ `ValidationError(code="mfa_state_changed")` — the pre-P274 silent single-factor `return` is gone. Anti-replay (counter-conditional pin), lock ladder with typed `mfa_locked`, 32-hex recovery escape hatch under lock (P179), step-up 300 s session/scope-bound window (`MFA_STEP_UP_TTL_SECONDS = 300` at `:969` — exact), `REQUIRE_FILING_MFA` privileged-filer refusal (live E16: `400 totp_code required`), peppered single-use recovery with atomic `MFA_ENABLED/DISABLED` rows. **Materially strong at source.**
- **Void on the mirror:** C-02 (public signing key bypasses MFA entirely) + live E06 demo Owner `enabled:false` + `WEBAUTHN_RP_ID=localhost` / `ORIGIN=http://localhost:3000` defaults (`base.py:484-485`; compose `:64-65`) — production gate refuses localhost (`E099`, `production.py:672-740`), but the mirror never runs production — passkeys broken on the public hostname (**`rpId:"localhost"` live-observed at the refresh**).
- **Residual:** M-06 `if not sid:` vs `is not None` fence asymmetry + S-L2 sweep tail. Normalize + test with `sid=""`. *(Refresh: the asymmetry is Verified at source — `mfa_service.py:1027` is the repo's only truthiness site; it is fail-closed today (refuses every falsy sid) and no platform path mints a falsy sid (`uuid4().hex` only) — a consistency nit, benign-by-construction.)*

---

## 5. GST return audit (F5 / F7 / F8 / IGDS / coverage / InvoiceNow)

- **Remediated (re-read; anchors re-verified at the refresh):** 21-box archive with declarations/lineage/stamps/confirmation + field-census gate; Box 13 GL-sourced per ADR-P183 with variance/out-of-scope tracking (`calculation_service.py:475`); negative-box rule Box-13-only; rate/rounding fail-closed (`ROUND_HALF_UP`, negative/missing refused); BCRS STANDARD_RATED; coverage all-clear gated on review rows with effective deadlines + late/unknown timing; unknown-key POSTs rejected; Peppol settings round-trip repaired.
- **Open (H-02):** `COALESCE(tax_point_date, document_date)` period basis (calc `:245/:335` — both exact) ≠ IRAS InvoiceNow issuance/posting-date basis; no effective-dated 2025–2031 applicability cohort; ME→ZERO_RATED; reverse-charge imported-service→STANDARD_RATED/PENDING; overdue/compliance totals computed before exclusion resolution. Required: separate transaction dates, cohort + explicit excluded/`UNKNOWN_REVIEW_REQUIRED` states, gated totals, tax-owner ADRs.
- **Boundary (I-01):** `FILED`/`iras_confirmation`/`is_configured`/Peppol `DELIVERED` are local workflow states — not myTax receipts, C5 accreditation, or delivery proof. Label every green banner accordingly; ADR-P154 is the only path to claiming submission.

---

## 6. Prior-round reconciliation (no silent closure)

| Report | Verdict then | Resolution now |
|---|---|---|
| 21_1 (LSG31, 15 findings, 2 Crit) | NO-GO: incomplete archive + key custody | C01 CLOSED (21-box re-read); C02 OPEN; InvoiceNow OPEN; build-defect CLOSED (manifest green, project-reported); upgrade OPEN |
| 21_2 (12 findings) | Hold: upgrade divergence + wrong-quarter coverage | Coverage UI partially closed (basis still open); DB-01/DB-02 open (no upgrade executed here) |
| 21_3 (Round 9, 1 Crit) | No new blocking regression | F01–F10 hold (no revert in diff); C01/H01/H02 open as C-02/H-02; settlement UX open as M-02 |
| 21_4 (F-C01/F-C02) | NO-GO: forged-key + broken build | F-C02 closed (typecheck/build/vitest green, project-reported); F-C01 + F-H01 open (all sub-items re-verified live) |
| 21_5 (C-01 + 4H) | NO-GO real data / CONDITIONAL demo | Forgeability open; coverage/totals partially closed; deployment open; conditional-GO framing adopted |
| 21_6 (26 findings, 2 Crit) | NO-GO production/statutory/purge/upgrade | Archive-C02 closed at code layer; key-C01 open; build closed / upgrade open; InvoiceNow open; settings/totals partially closed |
| 23_1 (12 + 2 gaps) | NO-GO: refresh-token + PAT exposures | PAT open (C-01); refresh lineage needs log inspection; GRANT net-zero corroborated; WebAuthn/restore/protected:false open |
| 23_2 (16 findings, 26 E2E) | NO-GO prod / CONDITIONAL sandbox | All 16 carried 1:1 and re-checked here; 18-scenario independent E2E extension added (§7) |

Net: ~20 earlier Critical/High/Medium items credibly closed since P284 (v1.2.96→v1.2.101 + P285–P297), offset by 1 new Critical (C-01), 2 high advisories (H-03), and the standing mirror/InvoiceNow blockers.

*(Refresh note: this table's per-row dispositions are the report's own register reconciliation; the refresh independently re-verified the load-bearing ones — the PAT (open), the GRANT net-zero, `protected:false`, the dev posture, the InvoiceNow basis, the npm advisories, and the upgrade-harness gap.)*

---

## 7. Live E2E evidence (executed 2026-12-23 UTC; refresh column added)

| ID | Scenario | Result | HTTP / observation | Refresh |
|---|---|---|---|---|
| E01 | GET /health/ | Pass | 200 healthy/connected v1.0.0, emit 95→100/0 failed, no build_sha | ✓ re-run (emit 117 — live counter) |
| E02a | POST /api/auth/login/ (wrong prefix) | Fail (leak) | 404 Django DEBUG HTML naming http://localhost — dev profile proof | ✓ re-run — exact |
| E02b | POST /api/v1/auth/login/ invalid creds | Pass | 401 invalid_credentials, generic, no oracle | ✓ re-run — exact |
| E02c | POST login with `' OR '1'='1` email | Pass | 400 validation_error (valid email required) | ✓ re-run — exact |
| E03 | POST login demo@ledgersg.sg | Pass | 200; access exp−iat 3600 s (dev); refresh 30 d HttpOnly non-Secure; session_hint Domain=.jesspete.shop (fix confirmed) | carried (no credentials at refresh); **lifetimes re-verified at source: dev 3600 s / 30 d (`development.py:139-140`)** |
| E04 | GET /api/v1/auth/me/ | Pass | 200 demo identity only | carried |
| E05 | GET /api/v1/auth/organisations/ | Pass | 200 Demo Organisation (Owner, default) + Tenant Two rows (dup corroboration) | carried; the duplicates trace to repeated `z_sandbox_sanity_check.py` runs (R2 L-01's finding) |
| E06 | GET /api/v1/auth/mfa/ | Pass (weak) | 200 {enabled:false, pending:false} — MFA-less Owner | carried |
| E07 | GET /api/v1/auth/sessions/ | Pass | 200 jti rows, lineage flags; fresh jti per login | carried |
| E08 | GET /api/v1/{org}/summary/ | Pass | 200 Demo Org, regime NONE, FY2026 open, 6 accts, 1 member | carried |
| E09 | GET summary without token | Pass | 401 not_authenticated | ✓ re-run — exact |
| E10 | GET random-org summary with demo token | Pass | 403 unauthorized_org_access — isolation holds | carried |
| E14 | GET /api/v1/{org}/gst/ | Pass | 405 GET not allowed — method gating correct | carried (unauth shape → 401, consistent with DRF ordering) |
| E15 | GET /api/v1/auth/webauthn/ | Pass | 200 {credentials:[]} — rpId localhost still breaks enrolment | carried; **`rpId:"localhost"` independently observed live at the refresh** (begin endpoint) |
| E16 | POST /api/v1/auth/mfa/step-up/ {} | Pass | 400 totp_code required — fail-closed | carried |
| E12 | GET /admin/login/ | Fail | 200 admin HTML — must not be public | ✓ re-run — exact |
| E17 | GET web / → /dashboard/ | Pass (weak) | 307→200; Turbopack HMR client in HTML — dev server proof | ✓ re-run — exact (307, `location: /dashboard`, Turbopack chunks) |
| E18 | Header sample | Partial | API CSP report-only; Web CSP enforcing + HSTS + DENY; add Secure | ✓ re-run — exact |

Isolation (E09/E10) and validation (E02b/E02c/E16) hold fail-closed. Posture (E02a/E12/E17/E03/E06) fails on one root cause: the internet-facing stack is the development sandbox.

---

## 8. Deployment review (mirror + Cloudflare Tunnel)

`docker/docker-compose-z-dev-sandbox.yml`: PG17 + Redis + api + web; code COPIED at build (+ read-only /repo); initdb chain both DBs; **development settings** (`:37`); `Z_SANDBOX_*` via `:?…` guards (`:30` SECRET_KEY, `:31` DB_PASSWORD, `:33` REDIS_PASSWORD); Cloudflare Tunnel to `*.jesspete.shop`; `SESSION_HINT_COOKIE_DOMAIN` passthrough (`:94` — the E03 fix's wiring, re-verified). The mirror faithfully reproduces the sandbox — fidelity becomes exposure once internet-facing. P297 manifest (backend 5113 / web 1392 / e2e 86) is the standing executed record, carried as project-reported here.

---

## 9. Detailed findings

### High

**H-01 — Development profile serves publicly (Verified live, 8 symptoms).** See E02a/E03/E06/E12/E17/E18 — the unauthenticated symptoms **re-proven at the refresh** (E02a/E12/E17/E18 exact; `rpId:"localhost"` observed). Fix: production builds/profiles, admin off, HTTPS + Secure + enforcing CSP, real WebAuthn RP, named MFA owners.
**H-02 — InvoiceNow semantics open (Verified at source).** Tax-point basis (`calc :245/:335` — exact), no cohort, ME/RC mappings (`coverage_service.py:250`, `:254-255`, `:314-315`, `:339-341`), pre-resolution totals. Fix: transaction dates + cohort/exclusion states + gated totals + tax-owner ADRs.
**H-03 — Two high npm advisories (was Project-reported → now Verified).** The refresh executed `npm audit`: **2 high** — `es-toolkit 1.44.0` (production chain via `recharts 3.7.0`; GHSA-mc5p-3gj7-h877 / CVE-2026-144776, `compat/template` injection, vulnerable `>=1.26.0 <1.53.1`) and `parse5 8.0.0` (dev chain via `jsdom 28.1.0`; GHSA-wp8c-jm64-5g84 / CVE-2026-133245, DoS, vulnerable `>=7.0.0 <8.1.1`). Fix: audit at release SHA, upgrade, re-gate, Dependabot.
**H-04 — No branch protection; mirror commits land direct (Verified).** `protected:false` (re-verified), binary `.gz` (4,667 B), duplicate session logs, reverted GRANT (net-zero at HEAD — re-verified). Fix: protection + required checks + no binaries.
**H-05 — Upgrade parity (was Unverifiable → largely executed at the refresh).** The populated v1.2.89→v1.2.101 harness ran on live PG17: all 12 rungs exit 0; upgraded vs fresh catalogs **byte-identical across 11 dimensions** (columns, constraints+validation, indexes, triggers, function signatures+bodies, policies, RLS flags, grants, views, sequences); negative probes identical on both paths (RLS fail-closed, audit auth-shape refusal, duplicate-recovery-completion refusal); re-run idempotence converged. Residual: rich population, the full negative battery, interruption/resume — and the harness is not yet a CI gate. Fix: two-path equivalence report (now substantively done) + clean-cluster restore rehearsal against the corrected runbook.

### Medium / Low / Informational

**M-01** retention code-fixed/rehearsal-gated (Verified at source — anchors exact: `_serialize_return` `:194`, 21 boxes + census gate, fsync staging `:614-649`, `--purge --commit --verify` flags in `retention_purge_admin.py`; the v1.2.101 index's refusal behavior executed) · **M-02** journal netting + N+1 (was Reasoned → **Verified at source** at the refresh: `return_service.py:5052-5080`, one-sided sum, per-allocation `cash_gl_ids`) · **M-03** unpaginated coverage (was Reasoned → **Verified at source**: `views.py:374-426` + `coverage_service.py:1566-1755`; the 10k/3.67 s benchmark stays unexecuted) · **M-04** non-statutory threshold banner (Verified live; the statutory monitor exists separately per ADR-P182 — `turnover_monitor_service.py` + `turnover-status/` API + reports-page banner; the residual is dashboard surfacing) · **M-05** stale script census pins + hardcoded paths (Verified pattern → **Verified + live-measured**: gate `{45/150, 48/157}` vs live 48/158 on both DBs; 12 scripts p228–p243 carry `/home/z`; p288/p294 ride the stamper's own already-ahead gate) · **M-06** sid fence asymmetry (was Reasoned → **Verified at source**: `mfa_service.py:1027` the only truthiness site, fail-closed today, no falsy-mint path; the race window stays Reasoned) · **L-01** demo duplicates + regime-NONE (Verified live — carried; duplicates sourced to repeated sanity-check runs per R2 L-01) · **L-02** vitest a11y warnings (Project-reported — carried; not re-run) · **L-03** 20× CASCADE residual (Verified pattern → **precisely censused**: exactly 20 CASCADE tables of 43 org FKs, all four named examples confirmed) · **I-01** local≠IRAS states (Verified) · **I-02** suite limits (Verified; the npm/PG17 lanes since executed).

---

## 10. Remediation roadmap

- **Phase 0 (24 h):** revoke PAT/lineage, rotate demo credential, revoke sessions, gate hostnames, disable `--purge --commit`. Exit: old tokens 401; PAT dead; hosts gated.
- **Phase 1 (1 wk):** production profile/builds, Secure + CSP-enforce, admin off, real WebAuthn RP, named MFA owners, branch protection + gitleaks, npm triage. Exit: posture probes dark; gates required.
- **Phase 2 (2 wks):** frozen artefact, fresh-load + populated-upgrade equivalence *(upgrade equivalence now executed at catalog level — remaining: rich-population/full-battery/interruption lanes and the CI gate)*, retention reconstruction drill, clean-cluster restore runbook *(the current §20's mixed-state defect is executed-proven; rewrite then re-drill)*. Exit: equivalence report + drill log.
- **Phase 3 (with tax owner):** InvoiceNow dates/cohort/exclusions + gated totals, threshold relabel, FILED labelling. Exit: signed ADRs + gated-totals tests.
- **Phase 4 (seams):** journal netting, coverage pagination, script pins, sid fence, CASCADE→RESTRICT, seed coherence, a11y. Exit: characterization tests each.

---

## 11. Verification ledger

| Checked | How | Result |
|---|---|---|
| HEAD + schema | clone + log; header + §P295 | 2a09a999 · v1.2.101 — Verified (refresh: code-identical at `8f38de9d`) |
| Archive completeness | read serializer + child census | 21 boxes + lineage + stamps — Verified (`_serialize_return` `:194`, census gate in-code) |
| MFA fail-closed | read verify branch | mfa_state_changed — Verified (`:881`, FOR UPDATE + typed refusal) |
| InvoiceNow basis | grep COALESCE + models | shortcut + no cohort — Verified (`calc :245/:335`, `coverage :250`, branch order `:314→:339`) |
| Dev-key posture | source + 3600 s lifetime | dev serves; forgery untested — Reasoned (**lifetimes re-verified exactly: dev 3600 s/30 d, `development.py:139-140`; base 900 s/7 d**) |
| Authz/validation | 18 HTTP scenarios | 16 pass / 2 posture-fail / 1 partial — Verified (unauthenticated subset re-proven exact at the refresh) |
| Suite greenness | manifest P297 | 5113/1392/86 — Project-reported |
| Upgrade equivalence | no PG17/Docker here → **executed at the refresh** | was Unverifiable → harness green, catalogs identical (residual lanes named) |
| npm advisories | project-reported → **live `npm audit` at the refresh** | 2 high; CVEs + ranges + parents resolved |
| Restore runbook | (not in the initial scope) → **executed drill at the refresh** | plain-replay mixed state proven; "drops and recreates all objects" false |

Pre-mortem: bad/malicious input (probed 400/401/403), concurrency (purge/recovery → v1.2.101 index — its refusal **executed**), scale (M-03), partial network failure (tunnel/DYNAMIC), empty data (regime NONE, unknown timing) — each handled or left explicitly open.

---

## Appendix A — Key source pins (read-only; refresh-verified)

- `apps/backend/database_schema.sql` §§0/15 + P282/P285/P288/P294/P295 rungs; census 48/158 (**live-measured**); head invariants (`\set ON_ERROR_STOP on` `:69`, PG≥16 `:79`, extensions `:72-74`).
- `apps/backend/apps/core/services/retention_service.py` `_serialize_return` (**`:194`** — exact), `archive_return` (`:290`), `purge_return`, `--verify` recovery; fsync two-phase staging `:614-649`; `retention_purge_admin.py` `--purge/--commit/--verify`.
- `apps/backend/apps/core/services/mfa_service.py` `verify_login_code` (**`:881`** — exact), step-up TTL 300 (**`:969`** — exact).
- `apps/backend/apps/gst/services/calculation_service.py` F5 boxes (`:219-235`), Box 13 P183 (**`:475`** — exact), `COALESCE(tax_point_date…)` (**`:245/:335`** — both exact).
- `apps/backend/config/settings/{base.py:28,391,484-485, development.py:25,30, production.py:60-69,674-732}` — refreshed: `base.py:391` ✓, `base.py:484-485` ✓, `development.py:25/:30` ✓ exact, `production.py:62-73` (denylist) and `:672-740` (E099) — the cited ranges are within ±2 lines; token lifetimes at `base.py:385-386` / `development.py:139-140`.
- `apps/backend/apps/core/urls/auth.py` + `config/urls.py` (route truth: `/api/v1/auth/…`, org-scoped `/{org}/…`).
- `docker/docker-compose-z-dev-sandbox.yml` (four services, dev env `:37`, Z_SANDBOX_* guards `:30-33`, WebAuthn defaults `:64-65`, hint-domain passthrough `:94`), `docker/z-sandbox-tests-execution_SKILL.md`, `docker/env_settings_explained.md`, `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` (PAT at `:711/:713`).
- Corpus lineage: `docs/AUDIT_INDEX.md` (**self-describes "66 reports"** — exact) + `scripts/build_audit_index.py`; `skills/skills-catalog.md` (**"343 valid skills"** — exact); `2026-12-21_{1..6}` all present.

## Appendix B — Audit lineage

P218–P220 ← 12-09 series · P221–P224 ← 12-11 · P226–P231 ← 12-12 · P232–P235 ← 12-13 · P236–P240 ← 12-14 · P242–P246 ← 12-15 · P248–P251 ← 12-16 · P253–P256 ← 12-17 · P258–P262 ← 12-18 · P264–P270 ← 12-19 · P274–P284 ← 12-20 (8 reports) · P285–P297 ← 12-21→12-23 (this report's wave: retention v2, GUC, recovery, RESTRICT, idempotency, auto-logout fix). `docs/AUDIT_INDEX.md` (66 reports) + `scripts/build_audit_index.py` remain the discoverability register.

## Appendix C — Validation-refresh corrections register (2026-12-24)

| Item | Initial pass said | Refresh found | Effect |
|---|---|---|---|
| H-03 | "Project-reported" | Live `npm audit` executed: 2 high, CVE-2026-144776 / CVE-2026-133245, versions in range | **Verified** |
| H-05 | "Unverifiable here" | Harness executed on live PG17: 12 rungs green, catalogs byte-identical (11 dimensions), probes identical | **Largely executed**; residual = rich population / full battery / interruption / CI gate |
| M-02 / M-03 / M-06 | "Reasoned" | All three mechanisms fully verified at source (function present, one-sided sum + N+1; unbounded rows; single truthiness site, fail-closed) | **Verified at source** |
| L-03 | "Verified pattern" | Precise census: exactly 20 CASCADE tables (43 org FKs total) | **Precisely censused** |
| M-05 | "Verified pattern" | Live census 48/158 on both DBs; 12 scripts with `/home/z`; p288/p294 via the stamper's own gate | **Verified + live-measured** |
| Unauthenticated E2E | — | E01/E02a/E02b/E02c/E09/E12/E17/E18 re-executed, all exact | **Independently re-proven** |
| Authenticated E2E | — | Carried as recorded (no credentials used at the refresh); token lifetimes re-verified at source | Carried + source-corroborated |
| Anchors | — | Every Appendix A pin re-checked; most exact; ±2-line drift on two `production.py` ranges | Citations aligned |

*— End of report. Mode C; evidence-backed; secrets never reproduced. Predecessor findings are carried by ID, never silently closed. Refresh validation: 2026-12-24 — no source, schema, credential, or deployment change; scratch databases created and dropped; `ledgersg_dev` re-verified 48/158 after the work. —*

---

All work is complete. Here's the final summary for report _5.
What I validated and found
Every claim in report _5 checked against the codebase, live surfaces, and executed drills — zero refutations, several upgrades, and one correction register added. The updated file is docs/Independent_Code_Review_Audit_Report_2026-12-23_5.md (230 lines, zero secret literals).
Source anchors: almost all exact
Report _5's distinctive deep-reads held up precisely:
- C-02: development.py:25/:30/:34/:37 exact; token lifetimes confirmed exactly — 3600 s access / 30 d refresh in dev (development.py:139-140) vs 900 s / 7 d inherited from base (base.py:385-386), with SIGNING_KEY = SECRET_KEY (base.py:391).
- H-02: calculation_service.py:245 and :335 (COALESCE(tax_point_date/document_date)) — both exact; F5 boxes docstring :219; Box 13 P183 at :475; the ME/RC mappings in coverage_service consistent with my report _4 findings.
- M-01: _serialize_return at retention_service.py:194 (exact), "Boxes 1-21 + field-census gate" verbatim in code, fsync two-phase staging (:614-649), and the --purge/--commit/--verify flags in retention_purge_admin.py.
- MFA: verify_login_code at :881 (exact) with FOR UPDATE + typed mfa_state_changed refusal; MFA_STEP_UP_TTL_SECONDS = 300 at :969 (exact).
- Schema head: \set ON_ERROR_STOP on (:69), PG≥16 guard (:79), the three extensions (:72-74), NUMERIC(19,4) ×183.
- Corpus: all six 2026-12-21_{1..6} reports exist; AUDIT_INDEX.md self-describes "66 reports"; skills-catalog.md self-describes "343 valid skills" — both exact.
Live E2E: the unauthenticated subset re-proven exactly
E01 (emit counter 117 vs the recorded 95→100 — live drift, consistent), E02a (404 DEBUG HTML naming localhost), E02b (401 generic), E02c (400 email validation), E09 (401 not_authenticated), E12 (200 admin), E17 (307 → location: /dashboard + Turbopack), E18 (headers) — all byte-consistent. The authenticated scenarios (E03–E08, E10, E14–E16) are carried as recorded — I did not use the demo credentials — with the lifetimes re-verified at source.
Upgrades (lanes report _5 left as project-reported/Reasoned/Unverifiable)
- H-03 → Verified: live npm audit (2 high, CVE-2026-144776 / CVE-2026-133245).
- H-05 → largely executed: the 12-rung v1.2.89→v1.2.101 harness ran green with byte-identical catalogs; residual named.
- M-02/M-03/M-06 → Verified at source (the "Reasoned" labels were conservative — the mechanisms are fully readable).
- L-03 → precisely censused (exactly 20 CASCADE tables of 43 org FKs).
- Plus the restore drill (report _4's M-05) and the v1.2.101 index refusal behavior, both executed in this validation session.
One correction to my own earlier work
While verifying report _5's anchors, I found my report _3 update had cited DEBUG = True at development.py:22 — the correct line is :25 (report _5 and _4 were right). I fixed all three affected anchors in report _3.
Verdict unchanged: NO-GO for production/real-data/statutory reliance; CONDITIONAL GO for isolated synthetic demo after the secret revocations. No repository source, database, or credential was touched; all scratch databases remain dropped and ledgersg_dev was re-verified at 48/158.

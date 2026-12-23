# LedgerSG — Independent Code Review, Schema / MFA / GST Audit, Prior-Report Reconciliation & Live E2E Validation

**Report date:** 2026-12-23 (UTC)
**Mode:** Mode C — audit/review only. No LedgerSG source, schema, accounting record, user, MFA device, organisation, credential, deployment, or GitHub setting was modified. Zero canonical records on `Demo Organisation` / `demo@ledgersg.sg` were altered. Login as `demo@ledgersg.sg` was explicitly requested and used read-only.
**Audited repository:** `https://github.com/nordeim/ledgersg` · `main` @ `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc` (`z_sandbox auto-logout fix`, post-P297 `89281be6`)
**Schema reviewed:** `apps/backend/database_schema.sql` **v1.2.101**, 13,965 lines, documented census 48 domain objects / 158 RLS policies
**Live targets:** Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/health/`
**Live API health observed:** `status: healthy`, `database: connected`, `version: 1.0.0`, `emit_total 95→100 / 0 failed`, breach corpus unloaded, `build_sha` absent
**Prior reports reconciled:** `docs/Independent_Code_Review_Audit_Report_2026-12-21_{1..6}.md`, `docs/Independent_Code_Review_Audit_Report_2026-12-23_{1,2}.md`
**Skills consulted (`skills/`):** `code-review-and-audit`, `code-quality-standards` (six-axis), `security-and-hardening`, `cso` (attacker/boundary/impact/challenge), `thermo-nuclear-review` (recent-diff blast radius), `webapp-testing-journey`, `cloudflare-tunnel`

> **Release decision: NO-GO** for production, real customer data or credentials, statutory GST/InvoiceNow reliance, authorised retention purge, or an un-rehearsed held-volume database upgrade/restore.
> **CONDITIONAL GO** for isolated synthetic sandbox demonstration only — after revocation/rotation of the committed Docker Hub PAT (C-01), signing-key rotation (C-02), and Cloudflare Access containment of both hostnames.
> This is an engineering assessment, not legal or tax advice, an IRAS certification, an accredited InvoiceNow assessment, a penetration test, or proof the public services were built from the audited SHA.

**Confidence key:** **Verified** = executed and observed in this review (git metadata, source read, live HTTP). **Reasoned** = source-backed inference without executing that branch. **Project-reported** = repo manifest/changelog record, not re-executed here. **Unverifiable** = the available interface/environment could not establish it. No password, token, cookie value, TOTP seed, recovery code, encryption key, signing key, or PAT value is reproduced below. No forged token was created or sent. Credential validity was not tested.

---

## 1. Executive summary

### 1.1 Findings (deduplicated by root cause — 18 total)

| Severity | Count | IDs |
|---|---:|---|
| Critical | 2 | C-01 (committed Docker Hub PAT), C-02 (repo-published JWT signing key serves live) |
| High | 5 | H-01 (development profile serves publicly), H-02 (InvoiceNow semantics open), H-03 (2 high npm advisories, project-reported), H-04 (no branch protection + mirror commit hygiene), H-05 (held-volume upgrade parity unverified) |
| Medium | 6 | M-01 (retention: code-fixed, rehearsal-gated), M-02 (journal netting + N+1), M-03 (unpaginated coverage), M-04 (non-statutory threshold banner), M-05 (stale script census pins), M-06 (sid fence asymmetry) |
| Low | 3 | L-01 (demo duplicates + regime-NONE), L-02 (vitest a11y warnings), L-03 (CASCADE residual) |
| Informational | 2 | I-01 (local FILED/DELIVERED ≠ IRAS receipt), I-02 (backend suites not executable here) |

### 1.2 Decision in one page

1. **A brand-new Critical secret exposure landed in `4862665f`.** Appendix C of the committed mirror procedure contains a plaintext Docker Hub PAT. File presence Verified by search; value never opened. Revoke regardless of validity. **C-01.**
2. **The live mirror still mints tokens with the repo-published dev key.** `development.py:30` throwaway doubles as SimpleJWT `SIGNING_KEY` (`base.py:391`); live access lifetime is exactly 3600 s (dev) vs 900 s production. MFA cannot compensate — the attacker never touches MFA. **C-02 (Reasoned for crypto reuse, Verified for dev-profile serving).**
3. **The public host is the dev sandbox.** DEBUG HTML 404s naming `http://localhost`, open `/admin/login/` (200), unauthenticated `/health/` detail, plaintext HTTP, cookies without `Secure`, API CSP report-only, Turbopack HMR in served HTML, `WEBAUTHN_RP_ID=localhost` default, demo Owner with `mfa:{enabled:false}`. One root cause, eight symptoms. **H-01 (Verified live).**
4. **Retention data-loss is fixed at code layer, not yet at operational layer.** `_serialize_return()` now carries all 21 boxes + declarations + lineage + stamps + confirmation with a field-census gate, fsynced two-phase staging, `FOR UPDATE` re-checks, `--verify` recovery, GUC gating (v1.2.97), and DB-level recovery idempotency (v1.2.101 partial unique index). Keep `--purge --commit` disabled until a reconstruction drill passes. **M-01 (Partially closed, Verified at source).**
5. **InvoiceNow remains non-statutory by design pending rulings.** Coverage uses `COALESCE(tax_point_date, document_date)`; no effective-dated 2025–2031 cohort; ME→ZERO_RATED; reverse-charge imported services→STANDARD_RATED/PENDING. IRAS uses issuance/posting dates with phased mandates and exclusions. **H-02 (Verified at source).**
6. **The schema had no net early-grant regression at HEAD** — the `a475d0c4` GRANT was itself a fresh-bootstrap regression, reverted in `4862665f` (net 7-deletion diff). That is hygiene evidence, not upgrade certification: no populated multi-rung upgrade was demonstrated here. **H-05 (Unverifiable here).**

### 1.3 Immediate actions (ordered)

1. Revoke the Docker PAT + committed session lineage; rotate demo password; revoke all sessions; inspect Docker Hub + app audit logs. (C-01/C-02)
2. Cloudflare-Access-gate or withdraw both hostnames until synthetic-only + runtime-only secrets are proven. (H-01)
3. Inject ≥50-char runtime-only `SECRET_KEY`/`MFA_RECOVERY_PEPPER`/`WEBAUTHN_RP_ID`+`ORIGIN` from a secret store; bump token epoch. (C-02)
4. Serve production builds/profiles; kill public admin; enforce HTTPS + `Secure` + CSP-enforce. (H-01)
5. Freeze the release artefact; prove fresh-load AND populated-upgrade equivalence + restore rehearsal. (H-05/M-01)
6. Obtain tax-owner rulings; add cohort/exclusion/`UNKNOWN_REVIEW_REQUIRED` gating before compliance totals. (H-02)
7. Enable branch protection + gitleaks + required gates (build, pytest, vitest, schema lanes). (H-04)

---

## 2. Scope, method, evidence boundaries

### 2.1 Documents and code read

- `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `CHANGELOG.md`, `scripts/status_manifest.json` (P297: backend 5113 / web 1392 / e2e 86).
- `docker/README.md`, `docker/docker-compose-z-dev-sandbox.yml`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`, `docs/z_sandbox_auto-logout_fix.md`.
- `skills/skills-catalog.md` (343 skills) and the six skills named in the header.
- All eight prior reports in full (headers, verdicts, registers, evidence sections).
- Source: `database_schema.sql` header + §P295 rung; `retention_service.py:194–330` (`_serialize_return`/`archive_return`); `mfa_service.py:881–965` (`verify_login_code`); `calculation_service.py:219–475` (F5 boxes, Box 13, RC); `config/settings/{base,development,production}.py` (SECRET_KEY/SIGNING_KEY/DEBUG/WebAuthn); `apps/core/urls/auth.py` + `config/urls.py` (route truth); `docker-compose-z-dev-sandbox.yml` (Z_SANDBOX_* wiring).
- Current IRAS primary guidance for InvoiceNow, GST-registered-business responsibilities, F7 corrections (compared against the remediation register; no guidance text reproduced beyond paraphrase).

### 2.2 Executed live (2026-12-23 UTC, 18 scenarios, zero records altered)

E01 health 200 · E02a wrong-prefix DEBUG 404 (fail) · E02b invalid creds 401 · E02c SQLi-email 400 · E03 demo login 200 (3600 s lifetime) · E04 /me 200 · E05 organisations 200 · E06 mfa `{enabled:false}` · E07 sessions 200 · E08 org summary 200 (regime NONE) · E09 unauth 401 · E10 cross-org 403 · E14 GST GET 405 · E15 webauthn `[]` · E16 step-up 400 (totp required) · E12 /admin 200 (fail) · E17 web 307→200 with Turbopack HMR · E18 headers (API report-only / Web enforcing+HSTS). Full table with HTTP bodies redacted is §7.

### 2.3 Not executed / limits

No forged token; no secret validity test; no purge/migration/restore/write beyond login. No `pytest/mypy/ruff/vitest/Playwright/psql/docker` (sandbox: Python 3.11 vs ≥3.12 required, no PG17, no daemon, no Chromium). `npm audit` advisories (H-03) and suite greenness are carried as project-reported. Health exposes no `build_sha`, so image-to-commit binding is unverifiable externally.

---

## 3. Schema regression review (the most critical component)

- **HEAD:** v1.2.101, 13,965 lines, census 48/158 (index moves no table/policy).
- **Rung trail:** P274 v1.2.90 convergence → P275 v1.2.91 → P278–P282 v1.2.92–.96 (retention floor) → P285 v1.2.97 (GUC gate) → P288 v1.2.99 (--verify) → P294 v1.2.100 (RESTRICT + payment rung) → **P295 v1.2.101 (recovery-completion partial unique index)** on `audit.event_log((new_data->>completes)) WHERE action=RETENTION_PURGE_RECOVERED`, with dirty-volume doctrine (count-then-create, never delete a statutory row to land a constraint).
- **GRANT incident:** `a475d0c4` added a fresh-load-breaking `GRANT SELECT ON core.app_user`; `4862665f` reverted it. `git diff --stat HEAD~8..HEAD -- database_schema.sql` = 7 deletions. No net early-grant change at HEAD — but also no dynamic certification: fresh load and populated upgrade were not executed here (H-05).
- **Static invariants observed:** `\set ON_ERROR_STOP on`, PG≥16 guard, `pg_trgm/btree_gist/pgcrypto`, `NUMERIC(19,4)`, UUID PKs, FORCE RLS + `app.current_org_id`, append-only audit log, 21-box F5 model, statutory retention floor/stamp.
- **Not certified:** fresh PG17 load, populated v1.2.89→v1.2.101 upgrade + normalized catalog/function/RLS/grant diff, interruption/resume, negative app-role probes. Census equality is necessary, not sufficient.

---

## 4. MFA audit (TOTP + recovery + step-up + WebAuthn)

- **Fixed, re-read:** `verify_login_code()` takes the confirmed device `FOR UPDATE`; `None` ⇒ `ValidationError(code="mfa_state_changed")` — the pre-P274 silent single-factor `return` is gone. Anti-replay (counter-conditional pin), lock ladder with typed `mfa_locked`, 32-hex recovery escape hatch under lock (P179), step-up 300 s session/scope-bound window, `REQUIRE_FILING_MFA` privileged-filer refusal (live E16: `400 totp_code required`), peppered single-use recovery with atomic `MFA_ENABLED/DISABLED` rows. **Materially strong at source.**
- **Void on the mirror:** C-02 (public signing key bypasses MFA entirely) + live E06 demo Owner `enabled:false` + `WEBAUTHN_RP_ID=localhost` / `ORIGIN=http://localhost:3000` defaults (production gate refuses localhost, but the mirror never runs production — passkeys broken on the public hostname).
- **Residual:** M-06 `if not sid:` vs `is not None` fence asymmetry + S-L2 sweep tail. Normalize + test with `sid=""`.

---

## 5. GST return audit (F5 / F7 / F8 / IGDS / coverage / InvoiceNow)

- **Remediated (re-read):** 21-box archive with declarations/lineage/stamps/confirmation + field-census gate; Box 13 GL-sourced per ADR-P183 with variance/out-of-scope tracking; negative-box rule Box-13-only; rate/rounding fail-closed (`ROUND_HALF_UP`, negative/missing refused); BCRS STANDARD_RATED; coverage all-clear gated on review rows with effective deadlines + late/unknown timing; unknown-key POSTs rejected; Peppol settings round-trip repaired.
- **Open (H-02):** `COALESCE(tax_point_date, document_date)` period basis (calc :245/:335) ≠ IRAS InvoiceNow issuance/posting-date basis; no effective-dated 2025–2031 applicability cohort; ME→ZERO_RATED; reverse-charge imported-service→STANDARD_RATED/PENDING; overdue/compliance totals computed before exclusion resolution. Required: separate transaction dates, cohort + explicit excluded/`UNKNOWN_REVIEW_REQUIRED` states, gated totals, tax-owner ADRs.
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

---

## 7. Live E2E evidence (executed 2026-12-23 UTC)

| ID | Scenario | Result | HTTP / observation |
|---|---|---|---|
| E01 | GET /health/ | Pass | 200 healthy/connected v1.0.0, emit 95→100/0 failed, no build_sha |
| E02a | POST /api/auth/login/ (wrong prefix) | Fail (leak) | 404 Django DEBUG HTML naming http://localhost — dev profile proof |
| E02b | POST /api/v1/auth/login/ invalid creds | Pass | 401 invalid_credentials, generic, no oracle |
| E02c | POST login with `' OR '1'='1` email | Pass | 400 validation_error (valid email required) |
| E03 | POST login demo@ledgersg.sg | Pass | 200; access exp−iat 3600 s (dev); refresh 30 d HttpOnly non-Secure; session_hint Domain=.jesspete.shop (fix confirmed) |
| E04 | GET /api/v1/auth/me/ | Pass | 200 demo identity only |
| E05 | GET /api/v1/auth/organisations/ | Pass | 200 Demo Organisation (Owner, default) + Tenant Two rows (dup corroboration) |
| E06 | GET /api/v1/auth/mfa/ | Pass (weak) | 200 {enabled:false, pending:false} — MFA-less Owner |
| E07 | GET /api/v1/auth/sessions/ | Pass | 200 jti rows, lineage flags; fresh jti per login |
| E08 | GET /api/v1/{org}/summary/ | Pass | 200 Demo Org, regime NONE, FY2026 open, 6 accts, 1 member |
| E09 | GET summary without token | Pass | 401 not_authenticated |
| E10 | GET random-org summary with demo token | Pass | 403 unauthorized_org_access — isolation holds |
| E14 | GET /api/v1/{org}/gst/ | Pass | 405 GET not allowed — method gating correct |
| E15 | GET /api/v1/auth/webauthn/ | Pass | 200 {credentials:[]} — rpId localhost still breaks enrolment |
| E16 | POST /api/v1/auth/mfa/step-up/ {} | Pass | 400 totp_code required — fail-closed |
| E12 | GET /admin/login/ | Fail | 200 admin HTML — must not be public |
| E17 | GET web / → /dashboard/ | Pass (weak) | 307→200; Turbopack HMR client in HTML — dev server proof |
| E18 | Header sample | Partial | API CSP report-only; Web CSP enforcing + HSTS + DENY; add Secure |

Isolation (E09/E10) and validation (E02b/E02c/E16) hold fail-closed. Posture (E02a/E12/E17/E03/E06) fails on one root cause: the internet-facing stack is the development sandbox.

---

## 8. Deployment review (mirror + Cloudflare Tunnel)

`docker/docker-compose-z-dev-sandbox.yml`: PG17 + Redis + api + web; code COPIED at build (+ read-only /repo); initdb chain both DBs; **development settings**; `Z_SANDBOX_*` via `:?…` guards; Cloudflare Tunnel to `*.jesspete.shop`. The mirror faithfully reproduces the sandbox — fidelity becomes exposure once internet-facing. P297 manifest (backend 5113 / web 1392 / e2e 86) is the standing executed record, carried as project-reported here.

---

## 9. Detailed findings

### Critical

**C-01 — Docker Hub PAT in public notes (Verified file presence, value untouched, validity unknown).** Appendix C of `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` (commit `4862665f`) holds a `dckr_pat_…` token. Impact: registry impersonation, image poisoning. Fix: revoke + log inspection + history scrub + gitleaks gate. (Carried from 23_1/23_2; re-confirmed by filename search.)

**C-02 — Published development key signs live JWTs (Reasoned reuse, Verified profile).** `development.py:30` throwaway = `SIGNING_KEY`; live 3600 s lifetime confirms the profile. Impact: universal forgery. Fix: containment + runtime-only ≥50-char key + epoch bump + re-proof. (All six 21-series C-findings converge here.)

### High

**H-01 — Development profile serves publicly (Verified live, 8 symptoms).** See E02a/E03/E06/E12/E17/E18. Fix: production builds/profiles, admin off, HTTPS + Secure + enforcing CSP, real WebAuthn RP, named MFA owners.
**H-02 — InvoiceNow semantics open (Verified at source).** Tax-point basis, no cohort, ME/RC mappings, pre-resolution totals. Fix: transaction dates + cohort/exclusion states + gated totals + tax-owner ADRs.
**H-03 — Two high npm advisories (Project-reported).** es-toolkit (prod) + parse5 (dev) per 23_2 local `npm audit`. Fix: audit at release SHA, upgrade, re-gate, Dependabot.
**H-04 — No branch protection; mirror commits land direct (Verified).** `protected:false`, binary `.gz`, duplicate session logs, reverted GRANT. Fix: protection + required checks + no binaries.
**H-05 — Upgrade parity unproven here (Unverifiable).** Fresh loads project-reported green; no populated multi-rung upgrade + diffs + resume + app-role probes. Fix: two-path equivalence report + clean-cluster restore rehearsal.

### Medium / Low / Informational

**M-01** retention code-fixed/rehearsal-gated (Verified) · **M-02** journal netting + N+1 (Reasoned) · **M-03** unpaginated coverage 10k/3.67 s (Reasoned) · **M-04** non-statutory threshold banner (Verified live) · **M-05** stale script census pins + hardcoded paths (Verified pattern) · **M-06** sid fence asymmetry (Reasoned) · **L-01** demo duplicates + regime-NONE (Verified live) · **L-02** vitest a11y warnings (Project-reported) · **L-03** 20× CASCADE residual (Verified pattern) · **I-01** local≠IRAS states (Verified) · **I-02** suite limits (Verified).

---

## 10. Remediation roadmap

- **Phase 0 (24 h):** revoke PAT/lineage, rotate demo credential, revoke sessions, gate hostnames, disable `--purge --commit`. Exit: old tokens 401; PAT dead; hosts gated.
- **Phase 1 (1 wk):** production profile/builds, Secure + CSP-enforce, admin off, real WebAuthn RP, named MFA owners, branch protection + gitleaks, npm triage. Exit: posture probes dark; gates required.
- **Phase 2 (2 wks):** frozen artefact, fresh-load + populated-upgrade equivalence, retention reconstruction drill, clean-cluster restore runbook. Exit: equivalence report + drill log.
- **Phase 3 (with tax owner):** InvoiceNow dates/cohort/exclusions + gated totals, threshold relabel, FILED labelling. Exit: signed ADRs + gated-totals tests.
- **Phase 4 (seams):** journal netting, coverage pagination, script pins, sid fence, CASCADE→RESTRICT, seed coherence, a11y. Exit: characterization tests each.

---

## 11. Verification ledger

| Checked | How | Result |
|---|---|---|
| HEAD + schema | clone + log; header + §P295 | 2a09a999 · v1.2.101 — Verified |
| Archive completeness | read serializer + child census | 21 boxes + lineage + stamps — Verified |
| MFA fail-closed | read verify branch | mfa_state_changed — Verified |
| InvoiceNow basis | grep COALESCE + models | shortcut + no cohort — Verified |
| Dev-key posture | source + 3600 s lifetime | dev serves; forgery untested — Reasoned |
| Authz/validation | 18 HTTP scenarios | 16 pass / 2 posture-fail / 1 partial — Verified |
| Suite greenness | manifest P297 | 5113/1392/86 — Project-reported |
| Upgrade equivalence | no PG17/Docker here | Unverifiable — not claimed |

Pre-mortem: bad/malicious input (probed 400/401/403), concurrency (purge/recovery → v1.2.101 index), scale (M-03), partial network failure (tunnel/DYNAMIC), empty data (regime NONE, unknown timing) — each handled or left explicitly open.

---

## Appendix A — Key source pins (read-only)

- `apps/backend/database_schema.sql` §§0/15 + P282/P285/P288/P294/P295 rungs; census 48/158.
- `apps/backend/apps/core/services/retention_service.py` `_serialize_return` (~:194), `archive_return`, `purge_return`, `--verify` recovery.
- `apps/backend/apps/core/services/mfa_service.py` `verify_login_code` (~:881), step-up TTL 300 (~:969).
- `apps/backend/apps/gst/services/calculation_service.py` F5 boxes (:219–235), Box 13 P183 (:475), `COALESCE(tax_point_date…)` (:245/:335).
- `apps/backend/config/settings/{base.py:28,391,484–485, development.py:25,30, production.py:60–69,674–732}`.
- `apps/backend/apps/core/urls/auth.py` + `config/urls.py` (route truth: `/api/v1/auth/…`, org-scoped `/{org}/…`).
- `docker/docker-compose-z-dev-sandbox.yml` (four services, dev env, Z_SANDBOX_* guards), `docker/z-sandbox-tests-execution_SKILL.md`, `docker/env_settings_explained.md`, `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`.

## Appendix B — Audit lineage

P218–P220 ← 12-09 series · P221–P224 ← 12-11 · P226–P231 ← 12-12 · P232–P235 ← 12-13 · P236–P240 ← 12-14 · P242–P246 ← 12-15 · P248–P251 ← 12-16 · P253–P256 ← 12-17 · P258–P262 ← 12-18 · P264–P270 ← 12-19 · P274–P284 ← 12-20 (8 reports) · P285–P297 ← 12-21→12-23 (this report's wave: retention v2, GUC, recovery, RESTRICT, idempotency, auto-logout fix). `docs/AUDIT_INDEX.md` (66 reports) + `scripts/build_audit_index.py` remain the discoverability register.

*— End of report. Mode C; evidence-backed; secrets never reproduced. Predecessor findings are carried by ID, never silently closed. —*

# LedgerSG — Independent Code Review, Regulatory Audit & Validation Report

**Mode:** Mode C — audit/review only; no LedgerSG source, deployment, user, accounting record, MFA device, organisation, credential or GitHub setting was changed.  
**Audited repository:** `https://github.com/nordeim/ledgersg`  
**Source baseline:** `main` @ **`2a09a9997f4d08798a26baa44d7386b4ebbbf3dc`** (`z_sandbox auto-logout fix`, 2026-12-23)  
**Schema baseline:** `apps/backend/database_schema.sql` **v1.2.101**, 13,965 lines / 752 KB as reported by GitHub  
**Live targets:** `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/`  
**Requested prior reports reconciled:** `docs/Independent_Code_Review_Audit_Report_2026-12-21_{1..6}.md`

> **Release decision: NO-GO** for production, real customer data or credentials, statutory GST/InvoiceNow reliance, a production cutover of the public mirror, or an un-rehearsed held-volume database upgrade/restore.
>
> The two newest deployment commits introduce direct credential exposures: a complete refresh token and a Docker Hub access token are present in publicly committed operational notes. Their current validity was not tested and is unknown; revocation is required regardless. The public mirror still serves development infrastructure, and current source keeps a public development JWT signing key. InvoiceNow period, applicability and exclusion semantics remain open against current IRAS primary guidance.
>
> **Schema decision:** the latest early `GRANT` was itself a fresh-bootstrap regression and was subsequently reverted, so there is no net early-grant change at the audited HEAD. That is not a dynamic certification of v1.2.101. No fresh PostgreSQL load, populated upgrade, normalized catalog comparison or app-role behavioral suite was executed in this environment. The live health body does not expose a schema version or build SHA.
>
> **MFA decision:** the previously reported mid-login factor-disappearance fail-open is fixed at source; anti-replay updates, lock ladders, recovery-code controls and scope/session-bound step-up are materially strong. These controls cannot compensate for disclosed signing/encryption keys if those keys are active on the public mirror. The external deployment recipe also leaves WebAuthn RP settings at localhost defaults unless separately overridden.
>
> **GST decision:** substantial remediation is real. The retention archive now carries the statutory fields, AP settings round-trip is repaired, coverage totals/UI were corrected, and F5 calculation code has explicit rate and rounding controls. InvoiceNow statutory reliance remains blocked by the transaction-date and applicability/exclusions models.

This is an engineering assessment, not legal or tax advice, an IRAS certification, an accredited InvoiceNow assessment, a penetration test, or proof that the public services are built from the audited SHA.

## Confidence and evidence rules

- **Verified** — directly observed in immutable source, GitHub metadata, current primary guidance, or a public response during this review.
- **Reasoned** — follows from named current code/configuration but the exact runtime branch was not executed.
- **Assumed** — an explicit test premise, not an observed fact.
- **Unverifiable** — the available interface could not establish the claim.
- **Project-reported** — read from the repository's own manifest/changelog and not independently re-executed here.

No password, access token, refresh token, cookie value, TOTP seed, recovery code, encryption key, Docker token, tenant UUID or session UUID is reproduced in this report. Credential validity was not tested. No forged token was created or sent.

---

## 1. Executive summary

### 1.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | **2** | LSG-C01, LSG-C02 |
| High | **5** | LSG-H01 … LSG-H05 |
| Medium | **3** | LSG-M01 … LSG-M03 |
| Low | **2** | LSG-L01, LSG-L02 |
| Informational assurance gaps | **2** | LSG-I01, LSG-I02 |
| **Product/process findings** | **12** | Deduplicated by root cause |

The two informational rows are verification limitations, not inflated product defects. Findings are ordered by severity below, not by filename.

### 1.2 Immediate actions

1. **Revoke before editing history.** Revoke the exposed demo session lineage/all demo sessions, rotate the demo password, revoke the Docker Hub PAT, and inspect Docker Hub and application audit logs for misuse. Rotate any other credential present in the same operational transcripts. Current validity must not be a prerequisite for response.
2. **Contain the public hostnames.** Use Cloudflare Access or withdraw them until the mirror contains only synthetic data and uses runtime-only secrets. Replace the shared Owner with named MFA-backed identities.
3. **Remove secrets from source and artifacts.** Redact current files and scrub git history and published container images after revocation. Add server-side secret scanning and a required pre-merge gate; deletion without rotation is incomplete.
4. **Stop serving the development profile publicly.** Build and serve production Next.js assets and the Django production profile; disable public admin, enforce HTTPS and `Secure` cookies, enforce CSP, restrict CORS, and set a reduced health body plus accurate build provenance.
5. **Freeze the schema artifact and prove both paths.** Run a fresh PG17 load and a populated v1.2.100→v1.2.101 upgrade, including interruption/replay, normalized catalog/function/RLS/grant comparisons and negative app-role probes. Do not infer equivalence from the 48/158 census alone.
6. **Obtain tax-owner rulings and complete InvoiceNow semantics.** Separate InvoiceNow transaction dates from F5 tax points; add effective-dated organisation applicability and explicit excluded-transaction states before computing overdue/compliance totals.
7. **Replace the restore runbook.** Restore into a clean cluster or explicitly recreate databases with a fail-closed, rehearsed procedure. A plain `pg_dumpall` replay into a populated cluster is not a reliable point-in-time revert.
8. **Require branch protection and clean release gates.** `main` currently reports `protected: false`. Require review, secret scanning, production builds, backend/frontend tests, schema fresh-load and held-volume equivalence checks.

### 1.3 What is materially improved

- `retention_service._serialize_return()` now includes all 21 boxes, filing and retained-asset declarations, amendment lineage, review/file/pay stamps and IRAS confirmation; coverage and allocation child maps include the previously omitted evidence. A field-census gate is described and the current serializer is consistent with that remedy.
- `PeppolSettingsView.get()` now returns the non-secret access-point URL and legal-entity ID while retaining write-only API credentials.
- The coverage dialog now gates the green all-clear on unresolved review rows, renders effective deadlines and discloses late/unknown timing. P285 also records the late/timing totals and BCRS component fixes.
- `verify_login_code()` raises typed `mfa_state_changed` when the confirmed factor disappears, rather than silently completing a one-factor login.
- Current GST arithmetic rejects missing/negative rates and applies explicit `ROUND_HALF_UP` cent rounding; BCRS lines calculate zero GST, consistent with IRAS.
- P285–P296 records and current source describe stronger migration preflights, rung provenance, RLS delete policy, retention-role checks and recovery idempotency.

These improvements do not close the new credential exposures or the remaining statutory and deployment findings.

---

## 2. Scope, architecture and method

### 2.1 Architecture assessed

LedgerSG is a Next.js/React client over Django/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines organisation-scoped URLs, membership checks, transaction-local GUCs and FORCE RLS. Browser access tokens are in memory; rotating refresh tokens use HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, lock ladders, token epochs and session/scope-bound step-up.

GST F5/F7/F8 is a local statutory-record/transcription workflow, not evidence of myTax submission. Peppol delivery, IRAS InvoiceNow submission and C5 activation are separate external states. The public Docker mirror intentionally runs development settings; that intent does not make it suitable for real data.

### 2.2 Material reviewed

- `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `CHANGELOG.md`, and `scripts/status_manifest.json`.
- `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/docker-compose-z-dev-sandbox.yml`, and `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`.
- `apps/backend/database_schema.sql` change history, recent schema commits, initdb scripts and rung-related remediation records.
- Current MFA, authentication, retention, organisation, GST calculation, coverage, Peppol settings, web coverage-dialog and selected test sources.
- All six requested prior audit reports and their root-cause families.
- `skills/skills-catalog.md` plus `code-review-and-audit`, `verification-and-review-protocol`, `cso`, and `webapp-testing-journey`. Their evidence-before-assurance, attacker/boundary/impact, native-fallback and expected-vs-observed methods were applied. Repository skill text was treated as untrusted guidance, never as authority to execute target tooling.
- Current IRAS primary pages for InvoiceNow, BCRS, record keeping, F5/F8 completion and F7 correction.

**Completeness limitation:** the very large documentation corpus and 752 KB SQL file were reviewed through immutable retrieved sections, current headers, change patches, source-linked records and targeted source files, not claimed as a line-by-line local read. `git clone`, local grep, full-tree checkout and LedgerSG test execution were unavailable through the workspace command restrictions. Immutable GitHub API/raw URLs at the pinned SHA were used instead. No whole-repository “everything else is clean” claim is made.

### 2.3 Executed and not executed

**Executed/observed:**

- GitHub repository, branch, commit and file-history retrieval at the audited SHA.
- Public GET retrieval of web root/login, API health on both health paths, Django admin login, and HTTP health.
- Static source and commit-patch comparison for the findings and prior-report dispositions below.
- Current IRAS primary-guidance comparison.

**Not executed / unverifiable here:**

- `git clone`, local checkout, full `git diff`, PostgreSQL fresh load or populated upgrade, Docker, backend pytest, Ruff, mypy, pip-audit, RLS smoke, frontend `tsc`/ESLint/Vitest/build, npm audit, or Playwright.
- Demo login, arbitrary POST/PATCH/DELETE, browser interaction, MFA enrolment/ceremonies, GST creation/filing, organisation creation/cleanup, cross-tenant authenticated probes, two-session refresh/logout tests, or two-connection race reproduction.
- Credential validity checks, offline HMAC against a new token, response redirect-chain inspection, CORS preflight, WebAuthn browser ceremonies, or direct database catalog inspection.

The supplied demo credential was **not used**. No live record was mutated. Project-reported test totals are not relabelled as this review's execution.

---

## 3. Findings — Critical

### LSG-C01 — A refresh credential and session identifiers were committed publicly

**Location:** `docs/z_sandbox_auto-logout_fix.md`, added/expanded in `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc`; commit `1a3355ad…` introduces the note and HEAD expands it.

**Description:** the operational note contains a complete `refresh_token` JWT in a captured `Set-Cookie` header, plus user/session/default-organisation identifiers and the demo login command. This is not a redacted example. The note also records a 30-day cookie lifetime and lacks `Secure` on the refresh cookie.

**Evidence:** the current commit patch contains the full credential. It is deliberately not reproduced here. Current token validity or whether rotation has already invalidated it was not tested.

**Impact:** anyone with repository access may replay a still-valid refresh credential and inherit the corresponding account/session authority. The demo account has historically held Owner privileges. Rotation, revocation state and current account privileges are unknown; none is assumed safe. Publishing the token also defeats the intended HttpOnly custody boundary.

**Severity:** Critical — direct session credential disclosure with potential account takeover. Blocks release and requires incident handling even if the token proves expired.

**Recommended fix:** revoke the token's session lineage and all other demo sessions, rotate the demo credential, inspect authentication/audit logs, remove the token and identifiers from the file and history, and invalidate any artifacts/images containing them. Capture future header evidence through an automatic redactor that fails the commit on JWT/cookie/API-key shapes.

**Confidence:** **Verified** exposure in current source; **Unverifiable** present credential validity and any actual misuse.

### LSG-C02 — A Docker Hub personal access token is present in the deployment runbook

**Location:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`, Appendix C, introduced in `4862665f1528d9c573362148a4a127bf3eb7171d`; later edits do not remove that appendix.

**Description:** the runbook includes a plaintext Docker Hub PAT and a base64-decoded credential instruction for `docker login`. It also describes committing running containers and publishing images, which can preserve accidentally embedded `.env` files or credentials in image layers.

**Evidence:** the commit patch contains the PAT and login command. No value is repeated or tested here. The file remains in the current history with only later additive/small edits observed.

**Impact:** potential unauthorized Docker Hub repository reads/writes, supply-chain poisoning, image replacement and downstream credential exposure. Actual scope and validity are unknown.

**Severity:** Critical — live-service credential and software-supply-chain exposure.

**Recommended fix:** revoke the PAT immediately, inspect Docker Hub audit/repository history and image tags, rotate to a short-lived least-privilege credential stored only in a secret manager, scrub current files/history/images, and require automated secret scanning on pushes and CI. Do not use `docker commit` of mutable runtime containers as a release mechanism; build from a clean, reviewed Dockerfile with a secret scan.

**Confidence:** **Verified** committed credential and risky release instructions; **Unverifiable** token validity/scope and misuse.

---

## 4. Findings — High

### LSG-H01 — The public mirror remains a development deployment with exposed administrative and session surface

**Location:** `docker/docker-compose-z-dev-sandbox.yml`, `config/settings/development.py`, public web/API, and `docs/z_sandbox_auto-logout_fix.md`.

**Description:** the compose file explicitly selects development settings and a Next.js development server. The current public web root serves Turbopack/HMR development chunks and development paths. Django admin login is publicly reachable. The latest committed login capture shows `content-security-policy-report-only` and a refresh cookie without `Secure`. Public health currently exposes audit/corpus telemetry rather than the documented reduced body.

**Evidence:** directly observed public HTML/JSON and current source/commit capture. Plain-HTTP health content was also retrievable; the reader does not expose redirect history, so no claim is made about whether an edge redirect occurred first.

**Impact:** expanded information disclosure and brute-force surface, development-only behavior in an internet-facing service, cookie exposure on any cleartext path, and configuration drift from the documented hardened tunnel posture. This is a production blocker, even if accepted for a synthetic demo.

**Recommended fix:** gate the mirror now. For any public deployment use `config.settings.production`, a production Next build/server, unique runtime secrets, disabled public admin, HTTPS-only redirects/HSTS, `Secure` refresh cookies, enforcing CSP, exact CORS, named MFA-backed accounts and synthetic-only data. Re-run negative production-profile checks after cutover.

**Confidence:** **Verified** current public development/admin/health surface and committed cookie/CSP posture; **Reasoned** complete end-to-end exploit impact.

### LSG-H02 — Public development keys and an incomplete production denylist leave JWT/MFA key custody unsafe

**Location:** `apps/backend/config/settings/development.py`, `base.py`, `production.py`, and `docker/run_z_sandbox_tests.sh`.

**Description:** development settings override the environment and hardcode a public `SECRET_KEY`, AP encryption key and MFA encryption key. SimpleJWT uses Django's signing key. Consequently, setting `Z_SANDBOX_SECRET_KEY` in compose does not rotate the key used by this development settings module. The runner also publishes another long fallback key. Production's `_KNOWN_DEFAULT_KEYS` contains only two older defaults and does not include these repository-published development/mirror values, so reusing one in production would pass the shown denylist/length check.

**Evidence:** direct current source. Prior reports verified live HMAC reuse on an older deployment; no fresh token or HMAC test was performed in this review, so present live key reuse is not asserted as newly verified.

**Impact:** if a published signing key is active, forged access tokens bypass password, TOTP, WebAuthn and lockout gates subject to any additional session-state checks. Public AP/MFA encryption keys defeat confidentiality of sealed credentials/secrets on that profile. A misleading rotation runbook can leave operators believing rotation succeeded.

**Recommended fix:** make every environment read secrets only from the runtime secret store; never hardcode profile keys. Include every previously published candidate in a boot-time denylist outside an explicitly loopback-only profile, rotate all signing/encryption/recovery keys, revoke sessions, and re-seal affected secrets after custody is restored. Add a test proving compose/env rotation changes effective signing behavior and that published candidates fail boot.

**Confidence:** **Verified** source behavior and incomplete denylist; **Reasoned** current live exploitability, not re-executed.

### LSG-H03 — InvoiceNow period membership still needs an issuance/posting basis separate from the F5 tax point

**Location:** `apps/backend/apps/peppol/services/coverage_service.py`; current P297 registered items and prior findings across reports 1–6.

**Description:** the reviewed coverage implementation uses `COALESCE(tax_point_date, issue_date)` for period membership. Current P297 records still hold the tax-owner ruling family open. IRAS currently determines supplies with an invoice by document issuance date, other supplies by accounting posting date, and permits documented issuance/posting treatment for purchases. F5 time-of-supply and InvoiceNow transaction-period assignment are not interchangeable.

**Evidence:** current source history and open project register plus current IRAS “GST InvoiceNow Requirement.” The latest coverage-service feature commit is P285; it fixes totals/settings/BCRS behavior, not this statutory selector. No new cross-period live document was created here.

**Impact:** early-payment/tax-point scenarios can put an invoice in the wrong InvoiceNow return, omit or duplicate it across periods, or produce an incorrect overdue state. Builder and staleness queries can agree on the same wrong premise.

**Recommended fix:** add a dedicated `coverage_transaction_date` decision by direction/document availability, persist the supported purchase election and evidence, keep F5 tax-point computation separate, and test adjacent quarters/year boundaries, early payment before issue, credit/debit notes and missing posting dates. Obtain tax-owner approval rather than silently changing filed evidence.

**Confidence:** **Verified** source/open-register mismatch with primary guidance; runtime misassignment **Reasoned**.

### LSG-H04 — InvoiceNow applicability and excluded transactions are not first-class statutory decisions

**Location:** coverage classifier/position model, `apps/core/models/organisation.py`, current P297 registered items, IRAS primary guidance.

**Description:** the organisation model carries GST registration regimes and Peppol configuration, but no effective-dated mandate cohort/applicability decision or transaction-level statutory exclusion taxonomy. Current supply classes do not constitute `NOT_YET_MANDATED`, `EXCLUDED_BUSINESS` or `NOT_REQUIRED` states. IRAS phases obligations through 2031, excludes overseas and wholly-reverse-charge registration entities, and says reverse-charge transactions, deemed supplies, specified exempt financial/digital-payment-token transactions and import permits need not be submitted.

**Evidence:** current organisation/coverage model and open register compared with current IRAS guidance. Prior live evidence in reports 4–6 found a reverse-charge purchase classified as standard-rated/pending; that old runtime result is not represented as rerun here.

**Impact:** not-yet-mandated or excluded businesses/transactions can be shown as overdue or included in compliance denominators. Voluntary transmission and statutory obligation become conflated.

**Recommended fix:** persist registration basis, application/incorporation/effective dates, annual-supply-band evidence, group/division/overseas/RC-only status, and per-transaction exclusion reasons with `UNKNOWN_REVIEW_REQUIRED` fallback. Exclude non-required rows from overdue/compliance denominators while retaining optional monitoring. Test pre/post mandate transitions and genuine zero-rated controls.

**Confidence:** **Verified** model/guidance gap; runtime effects **Reasoned**.

### LSG-H05 — The documented `pg_dumpall` “revert” is not a reliable restore and can leave mixed state

**Location:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`, §20 UAT Backup/Restore and Appendix C.

**Description:** the runbook says replaying a plain `pg_dumpall` file “drops and recreates all objects” and reverts UAT data. A normal plain-text dump does not inherently drop every existing object/database before recreating it. Replaying into a populated cluster can produce duplicate-object/role errors, retain objects created after the snapshot, and continue after errors unless fail-closed options are used. The documented backup also relies on container-local `/backup` and host `/tmp`, neither of which is a durable off-host backup strategy.

**Evidence:** direct runbook source and PostgreSQL utility behavior. No destructive restore was executed; the mixed-state consequence is therefore reasoned, not observed here.

**Impact:** an operator can believe UAT or ransomware/migration damage was reverted while new records/objects remain or the restore stopped partially. This is a data-integrity and recovery-risk path.

**Recommended fix:** use an off-host, versioned, encrypted backup with restore drills. Restore into a newly created cluster, or stop writers and explicitly drop/recreate target databases/roles under a controlled runbook with `ON_ERROR_STOP=1`, logged errors, post-restore catalog/census checks and application reconciliation. Never declare success from `psql` exit/output alone; verify actual database state.

**Confidence:** **Verified** inaccurate instruction; **Reasoned** partial/mixed restore consequence.

---

## 5. Findings — Medium

### LSG-M01 — A fresh-bootstrap-breaking schema grant reached unprotected `main` before reversion

**Location:** schema commits `a475d0c4…` and `4862665f…`; `apps/backend/database_schema.sql`; GitHub branch metadata.

**Description:** `a475d0c4` inserted `GRANT SELECT ON core.app_user TO ledgersg_app` immediately after creating `core.app_user`, before the role exists during the schema load. `4862665f` removed it because it broke fresh deployment. Current HEAD therefore has no net early-grant regression. However, the breaking change reached `main`, and `main` currently reports `protected: false` with no required checks visible through the public API.

**Evidence:** exact add/revert patches and current branch API. The schema's later blanket grants and initdb role/password steps explain why re-adding the early grant is unnecessary.

**Impact:** a fresh initdb at the intermediate commit fails. Direct, unprotected schema changes can repeat this class. The current revert avoids the defect but does not prove the rest of v1.2.101.

**Recommended fix:** protect `main`; require fresh-load and populated-upgrade CI for every schema edit. Keep role creation before dependent grants and validate privileges after full initdb, not by assumptions about default privileges. Add a regression test that loads the schema with `ON_ERROR_STOP=1` from an empty cluster and probes login as `ledgersg_app`.

**Confidence:** **Verified** history and branch posture; current full schema behavior **Unverifiable** without a database run.

### LSG-M02 — Live deployment provenance and public health detail have regressed from the documented posture

**Location:** public `/health/` and `/api/v1/health/`; `config/urls.py` contract described in `base.py`; compose `LEDGERSG_BUILD_SHA` / `HEALTH_DETAIL_TOKEN` knobs.

**Description:** both live health paths currently return detailed `audit_emit` and `breach_corpus` blocks and omit `build_sha`. Earlier runbooks describe a reduced public body plus build SHA. Health says database connected, but it does not establish deployed source SHA, schema rung, DDL equivalence or readiness of every worker.

**Evidence:** direct current public JSON on both paths.

**Impact:** reviewers and operators cannot bind live behavior to an immutable release or detect which schema/remediation is active. Public operational telemetry supplies unnecessary information and indicates the detail token is unset or ineffective.

**Recommended fix:** inject accurate build SHA and image digest at deployment, expose schema-rung/version only through authenticated readiness detail, set the health-detail token, alert on provenance absence, and record the deployed artifact identity in release evidence. Do not use health alone as a compliance claim.

**Confidence:** **Verified** current response; underlying cause **Reasoned**.

### LSG-M03 — The external recipe leaves WebAuthn at localhost defaults unless separately hardened

**Location:** `docker/docker-compose-z-dev-sandbox.yml` (`WEBAUTHN_RP_ID` / `WEBAUTHN_ORIGIN` defaults) and the latest external restart commands in the auto-logout/procedure documents.

**Description:** the external recipe sets the API URL, CORS and session-hint domain, but does not carry the WebAuthn RP ID/origin overrides in the same required list. Compose defaults remain `localhost` and `http://localhost:3000`. It also omits build SHA and health-detail token from that minimal restart example.

**Evidence:** direct current compose and runbook source. No public browser WebAuthn ceremony was executed.

**Impact:** passkey registration/login ceremonies on the public hostname fail their relying-party/origin binding, undermining the MFA feature on the exact external deployment being documented.

**Recommended fix:** make all externally required values one validated deployment profile, failing startup when a public hostname is combined with localhost WebAuthn settings. Add a real browser passkey registration/login E2E check to the external release gate.

**Confidence:** **Verified** source configuration gap; current live ceremony failure **Reasoned**.

---

## 6. Findings — Low

### LSG-L01 — Repository metadata makes an unsupported absolute security claim

**Location:** GitHub repository description; package/status marketing surfaces.

**Description:** the public repository description includes “100% secure.” The audited tree contains direct credential exposures, an unprotected main branch and unresolved statutory gaps. Separately, the code retains a Production/Stable classifier and extensive production-ready language.

**Evidence:** current GitHub repository API metadata and the findings above.

**Impact:** absolute assurance language can mislead operators into unsafe real-data use and conflicts with the project's otherwise careful evidence-labeling doctrine.

**Recommended fix:** replace absolute security/compliance claims with bounded statements naming what is tested and what remains external/unverified. Keep the public mirror clearly labelled synthetic/development only.

**Confidence:** **Verified**.

### LSG-L02 — Public health confirms both breach-screening corpora are unloaded

**Location:** live health JSON; `config/settings/base.py` and `production.py` corpus doctrine.

**Description:** both password and email corpus entries are zero/`loaded:false`. Screening is intentionally fail-open for availability, so this is not represented as a hidden implementation bug. The concern is operational: an internet-facing shared demo makes the disabled protection visible while offering a public login.

**Evidence:** direct current health response and current settings comments.

**Impact:** compromised-password/email detection and forced-reset controls are not active on this deployment. Combined with public demo credentials and development posture, this increases avoidable account risk.

**Recommended fix:** keep the mirror contained and synthetic. For a real deployment load bounded, maintained corpora, monitor corpus freshness/load state privately, and preserve the documented availability tradeoff without presenting disabled screening as active protection.

**Confidence:** **Verified** current state; security consequence **Reasoned**.

---

## 7. Informational assurance gaps

### LSG-I01 — Project test totals are not independently reproduced

`status_manifest.json` reports 5,113 backend, 1,392 web unit and 86 E2E tests (6,591 total) with additional static gates. Those figures are **Project-reported**, not this audit's observed results. The P297 compile-engine guard can produce named environment skips, so environment and skip counts must accompany any release evidence. The current public host provides no build SHA to bind those totals to the running artifact.

### LSG-I02 — Dynamic schema, credential, MFA and GST scenarios remain unexecuted here

No fresh/upgrade PostgreSQL run, app-role negative probe, authenticated browser journey, MFA ceremony, GST filing, retention purge or backup restore was executed. This limits confidence in runtime equivalence and is why the release decision remains NO-GO despite strong source remediations.

---

## 8. Recent `database_schema.sql` regression review

### 8.1 Change sequence reviewed

| Change | Source evidence | Assessment at audited HEAD |
|---|---|---|
| v1.2.96→v1.2.97 (P285) | RLS source-linked coverage DELETE policy; retention-role membership/floor/hold checks; migration machinery; archive field census | **Substantive source remediation.** Dynamic app-role and purge-reconstruction runs not performed. |
| v1.2.98 (P286) | Journal organisation FK RESTRICT, one-default index and auth-table privilege narrowing | **Source-positive.** No new regression established; catalog/behavior not replayed here. |
| v1.2.99 (P288) | Retention recovery audit vocabulary | **Source-positive.** Later P295/P296 adds/races harden the completion path. |
| v1.2.100 (P294) | `banking.payment` organisation FK CASCADE→RESTRICT | **Correct retention direction.** First-boot probe added; current live FK not queried. |
| v1.2.101 (P295) | Partial unique `uq_event_log_recovery_completes` plus dirty-volume/race handling | **Source-positive.** P296 narrows handling to the named 23505 constraint; dynamic two-connection proof not rerun. |
| `a475d0c4` early app-user grant | Adds grant before role availability | **Fresh-bootstrap regression at that commit.** |
| `4862665f` grant removal | Removes the same seven-line addition | **Regression reverted; no net early-grant change at HEAD.** |

### 8.2 What the current evidence does and does not establish

The latest add/revert pair does **not** leave the premature grant in current HEAD. The file remains v1.2.101 and the project reports 48 domain objects / 158 RLS policies. The initdb chain includes additional writer, privilege, journal and payment-retention probes, which is better than a count-only gate.

A count pair cannot prove equality of columns, CHECK/FK definitions, index predicates, trigger/function bodies, RLS expressions, grants or SECURITY DEFINER execution rights. It also cannot prove that an existing volume followed the same path as a fresh load. The public health endpoint supplies no schema rung or build SHA. Therefore this report makes **no “no regression certified” claim**.

### 8.3 Required migration oracle

For both fresh and upgraded PG17 databases capture and diff:

- schemas/tables/views/columns/defaults/generated expressions;
- CHECK/FK/UNIQUE definitions and validation state;
- indexes, uniqueness and predicates;
- trigger definitions/timing and complete function bodies;
- RLS enabled/forced flags and complete policy expressions;
- app/retention-role table, sequence and function privileges;
- SECURITY DEFINER owners, `search_path` and EXECUTE privileges;
- schema rung version, checksum and truthful applied-by provenance.

Then run negative behavior as the actual runtime roles: cross-tenant reads/writes, journal imbalance, posting lineage forgery, immutable return mutation, linked-attribution rewrite, source-row delete versus manual-evidence delete, unauthorised purge GUC, duplicate recovery completion and organisation deletion with payments. Include interrupted apply/replay and a genuinely already-ahead pair.

---

## 9. MFA and session assessment

### 9.1 Source-backed strengths

- **Mid-flight factor disappearance:** `verify_login_code()` now raises `mfa_state_changed` instead of returning single-factor success. Prior reports 1–6 consistently identify this as the key fail-open; the current source closes it.
- **TOTP anti-replay:** conditional high-water-mark updates prevent two concurrent uses of one matched counter; the skipped-window mechanism is one-shot.
- **Lockout:** failed-attempt increments and lock transitions use database expressions; the lock ladder escalates and the cap is explicit.
- **Recovery:** current design supports 128-bit codes, normalized input and peppered HMAC digests in production, with legacy migration handling.
- **Step-up:** windows require a fresh factor, are bound to session lineage and scope, and the scope registry fails loudly on drift.
- **Revocation:** access tokens carry security epoch/session lineage checks; P285 records replay-family revocation, and P295 adds a cross-user refresh ownership gate before blacklist/fence writes.
- **Production policy:** `REQUIRE_FILING_MFA` defaults on in production and WebAuthn/production key checks exist.

### 9.2 Residual risk

The public mirror's development profile and public keys dominate assurance. Strong MFA at login cannot compensate if bearer-token signing is not secret. The demo account must not be treated as a production MFA reference. WebAuthn's external RP configuration needs an executed browser ceremony. Two-connection races, refresh replay and device deactivation still require fresh runtime proof on the frozen release artifact.

---

## 10. GST, BCRS and InvoiceNow regulatory assessment

### 10.1 F5/F7/F8 and arithmetic

Current code and records support meaningful controls: 21-box statutory records, explicit rates and decimal rounding, filing declarations and immutable filed evidence, retained-asset handling, local filing status and F7/F8 workflows. Box 13 is sourced from P&L/GL in the current architecture record; another current PAD copy still describes approved-document summation, which should be reconciled to avoid two statutory sourcing doctrines.

IRAS currently requires SGD values, cents only in Boxes 6 and 7, and permits negative amounts where applicable except Box 13. Current AGENTS/PAD language follows the Box-13-only non-negative rule. An older API-guide addendum still describes a broader negative-value refusal and should be reviewed/rewritten so an operator does not apply an obsolete filing rule.

IRAS correction guidance currently uses the administrative-concession pair of net GST error ≤ S$3,000 and non-GST error ≤5% for eligible next-F5 adjustments, with F7 required otherwise. These thresholds and the 14-day F7 request window belong in executable boundary tests, not just prose.

### 10.2 BCRS

IRAS says the refundable BCRS deposit is not subject to GST and is not declared in the GST return, while GST continues on the beverage itself. The current calculation returns zero GST for deposit lines and P285 excludes deposit lines from coverage component mixing, which is directionally correct. E2E must still assert that deposit values stay out of Boxes 1–8 and InvoiceNow statutory populations while the beverage line remains standard-rated.

### 10.3 InvoiceNow

The two High findings are confirmed by current IRAS primary guidance:

- transaction date uses issuance/posting rules, not an F5 tax-point shortcut;
- obligations phase from 2025–2031 with entity exclusions;
- reverse-charge transactions, deemed supplies, specified exempt financial/DPT flows and import permits need not be submitted;
- submission is due by the earlier of actual filing and filing due date;
- local `FILED`, AP `DELIVERED`, `is_configured` and C5/IRAS activation are different facts.

The existing UI correctly discloses that AP configuration is not C5/IRAS activation. Preserve that distinction while implementing the missing applicability/date model.

---

## 11. Prior six-report reconciliation

### 11.1 Root-cause disposition matrix

| Finding family from reports `_1`–`_6` | Current verdict | Current evidence / residual |
|---|---|---|
| Incomplete retention archive before purge | **Resolved at source** | Current serializer includes all 21 boxes/declarations/lineage/stamps and complete child evidence; archive reconstruction/purge not executed. |
| Coverage rows cannot delete under RLS; purge GUC/role weaknesses | **Resolved at source** | P285 adds policy 158 and retention-role/floor/hold controls. Runtime app/retention-role proof outstanding. |
| Migration extraction, false-success stamps, replay clobber, missing rungs | **Substantially resolved at source** | P285–P296 adds missing rungs, typed preflights, already-ahead no-op and error narrowing. Full populated normalized parity remains unverified. |
| Fresh audit writer differs after upgrade | **Source remediation present** | P274/P285 ordering and migration repairs recorded. Current live function body not compared. |
| Broken web typecheck/production build | **Resolved at source; project-reported gate green** | Current review test uses real `orgId`/`onClose`; P297 reports tsc 0. No independent build run. |
| Peppol settings save wipes AP URL/legal entity ID | **Resolved at source** | Current GET returns both non-secret fields; secret fields remain write-only. Round-trip E2E outstanding. |
| Late/timing evidence omitted from totals | **Resolved at source** | P285 adds counts and current UI disclosure. API totals not re-queried. |
| False all-clear, stale deadline, badge layout | **Resolved at source** | Current dialog gates review, uses effective deadline and corrected grid. |
| BCRS line causes mixed-review classification | **Resolved at source** | P285 skips deposit lines in component composition. Live fixture outstanding. |
| MFA device disappearance fail-open | **Resolved at source** | Current typed `mfa_state_changed`; concurrent reproduction outstanding. |
| Refresh replay does not revoke family | **Resolved at source** | P285 lineage sweep and critical audit; P286 decouples audit-outage availability; dynamic replay outstanding. |
| Inactive organisations remain writable/default | **Resolved at source** | P285 middleware/default-claim fixes and P286 active-default endpoint guard. Live write test outstanding. |
| Multiple default organisations | **Resolved at source** | P285 demotion plus P286 partial unique index and GUC restore. |
| OS/OP F5 crash, NA/ME/amount bounds | **Resolved at source** | P274 explicit exclusion/classification/bounds; no fresh live OS/OP compute here. |
| UTC filing date and pre-filing deadlines | **Resolved at source** | Singapore local date and earlier-of projection retained. |
| REFUND sign and non-cash settlement evidence | **Resolved at source** | P274 signed/measured eligible cash evidence; broader FIN-01 owner ruling remains registered. |
| Public signing key/dev server/admin/cookies | **Open; new direct leaks** | LSG-C01/C02/H01/H02. Current health lacks build SHA; admin and development assets remain public. |
| InvoiceNow transaction period, cohorts, exclusions | **Open** | LSG-H03/H04. P297 still holds tax-owner ruling family. |
| Statutory turnover/InvoiceNow scale and bounded batch | **Open/owner or measurement gated** | No independent benchmark or statutory-owner ruling obtained. |
| Branch protection | **Open** | Current API reports `protected:false`. |
| Live build provenance | **Open/regressed** | Current health omits `build_sha` and exposes detail. |

### 11.2 Per-report conclusion

| Prior report | Net conclusion at audited HEAD |
|---|---|
| `2026-12-21_1` | Archive, migration, settings and most engineering rows have substantive source fixes. Deployment and InvoiceNow findings remain open; new committed credentials worsen the release posture. |
| `2026-12-21_2` | Upgrade machinery and stamp failure handling were substantially remediated. Transaction date/applicability and totals evidence received source fixes; dynamic catalog equivalence remains outstanding. |
| `2026-12-21_3` | MFA, GST, retention and coverage remediations are real. Its development-mirror and InvoiceNow reservations remain valid; its more optimistic schema conclusion must not replace current dynamic proof. |
| `2026-12-21_4` | Its critical archive/build findings and settings/totals/BCRS/default-org defects have concrete P285+ source fixes. Published key and statutory concerns remain. |
| `2026-12-21_5` | RLS delete/purge, build and session-family issues were addressed at source. Restore safety and new secret leakage are additional current concerns. |
| `2026-12-21_6` | Archive completeness, migration replay and coverage presentation have later fixes. Its NO-GO conditions are not all cleared; public credential exposure is now more direct. |

**No prior report should be described as fully cleared.** Equally, it would be inaccurate to deny the extensive source remediation.

---

## 12. Public endpoint observations

| Probe | Observed result | Confidence / limitation |
|---|---|---|
| `GET https://ledgersg-api.jesspete.shop/health/` | `status=healthy`, `database=connected`, `version=1.0.0`; audit counters and unloaded corpora; no `build_sha` | **Verified body only.** Not schema/release proof. |
| `GET https://ledgersg-api.jesspete.shop/api/v1/health/` | Same detailed body | **Verified.** Detail gate not evident publicly. |
| `GET http://ledgersg-api.jesspete.shop/health/` | Health content retrieved | **Verified retrieval.** Redirect chain unavailable, so no HTTPS-enforcement verdict. |
| `GET https://ledgersg-api.jesspete.shop/admin/login/` | Django administration login page | **Verified public route.** No authentication attempt. |
| `GET https://ledgersg.jesspete.shop/` | Next development/Turbopack/HMR chunks and `/app/.next/dev` paths | **Verified development-serving posture.** |
| `GET https://ledgersg.jesspete.shop/login` | Public email/password form and register/forgot-password links | **Verified.** No submission. |
| Authenticated workflows | Not run | **Unverifiable** with the retrieval-only interface. |

---

## 13. Real-world E2E and migration plan

**Status: planned, not executed.** Run only after credential containment. Use synthetic records in newly created organisations and named test users. Never mutate canonical demo books, file a real return, transmit to an authority/AP, purge live evidence or test credentials against third parties. Keep credentials in an interactive secret vault, redact HAR/logs by default, serialise browser tests, and verify cleanup by both active-list and direct test-org queries.

| ID | Scenario and setup | Required observable evidence | Status |
|---|---|---|---|
| E01 | Demo read-only login → me → orgs → refresh → full reload → logout; two distinct sessions | Correct envelope; reload survives; only target lineage revoked; refresh `Secure`, HttpOnly, SameSite and narrow Domain/Path correct; no tokens in logs | Not run |
| E02 | Wrong password/unknown email, malformed payload, cross-user refresh presentation and `alg=none` | Neutral typed failures, no 500/user enumeration; foreign refresh produces `refresh_not_owned` before side effects | Not run |
| E03 | New synthetic user: TOTP enrol/confirm → login → recovery → scoped step-up → disable | Secret/recovery shown once, replay refused, lock ladder correct, scope A never opens B, factor changes revoke sessions | Not run |
| E04 | Pause password-verified login; deactivate factor on second connection; resume | Typed `mfa_state_changed`; no single-factor JWT; no partial accounting | Not run |
| E05 | Public-host WebAuthn registration/passwordless/assertion/removal | RP ID/origin match public web origin; challenge single-use/type-bound; sign-count rules and revocation work | Not run |
| E06 | Owner and Viewer across two synthetic organisations | Viewer cannot mutate; foreign org consistent 403/404; no cross-tenant contact/document/coverage/audit data | Not run |
| E07 | SR, ZR, ES, OS, OP, NA, ME, mixed/unknown, credit notes, BCRS and rounding boundaries | F5 boxes reconcile to independent Decimal oracle; BCRS deposit excluded from GST return while beverage GST remains; unknowns require review | Not run |
| E08 | F5 compute → review → local file at 00:30 SGT; amendment/F7 and final F8 | SGT earlier-of deadline; immutable filed declaration; F7 $3,000/5% boundaries and 14-day request; F8 asset/$10,000 and going-concern rules | Not run |
| E09 | Invoice issued in period A with early tax point/payment in B; purchase posting election | InvoiceNow uses issuance/posting independently of F5; exactly one period receives the row | Not run |
| E10 | Not-yet-mandated, new voluntary, overseas, wholly-RC, ordinary RC and excluded transaction portfolio | Correct cohort/exclusion state; reverse charge/deemed/exempt-DPT/import-permit rows excluded; genuine ZR control remains in scope | Not run |
| E11 | AP settings PATCH → reload → unrelated save; late/unknown evidence and BCRS coverage | URL/LEI preserved, API secrets never rendered; totals reconcile to rows; no false all-clear | Not run |
| E12 | Settlement PAYMENT/REFUND, partial/excess/reversal, non-cash journal and idempotency mismatch | Exact outstanding/credit/cash figures; ineligible evidence refused; altered replay 409; immutable attribution | Not run |
| E13 | Maximally populated F5/F7/F8 → archive → purge in disposable DB | Every required field reconstructs/interprets; digest verifies; only retention role succeeds; app-role GUC cannot bypass | Not run; never on public mirror |
| E14 | Fresh PG17 v1.2.101 and populated v1.2.100→v1.2.101; interruption/replay | Normalized catalog equality plus negative app/retention-role behavior; one truthful history row; no early-grant failure | Not run |
| E15 | Off-host backup → UAT mutations → restore → application reconciliation | Clean-cluster restore succeeds fail-closed; no post-snapshot residue; exact catalog/data counts and app smoke pass | Not run |
| E16 | Two rotated refresh sessions and replay of predecessor; sibling-domain hint manipulation | Whole affected lineage revoked, unrelated session survives, critical audit lands or operation fails safely | Not run |
| E17 | Production-profile negative tests | No DEBUG/HMR/admin; HTTPS/HSTS; restricted CORS; enforcing CSP; reduced health; non-public keys; production assets | Not run |
| E18 | Exact frozen SHA release gates | `bash docker/run_z_sandbox_tests.sh`, web typecheck/build/lint/audit, backend lint/type/audit all exit 0 with full logs and zero unexpected skips | Not run |

### 13.1 Evidence package required per run

Record SHA, image digests, environment profile, schema rung/checksum, command, UTC/SGT timestamps, exit code and complete log paths. Redact secrets at capture time and verify redaction before persistence. A HTTP 200, object count, version label or test badge alone is not acceptance.

---

## 14. Pre-mortem

| Failure mode | Current assessment |
|---|---|
| Malformed/malicious input | Typed validation and error envelopes are substantially improved; authenticated malformed-input replay not run. |
| Credential theft / repository consumers | **Highest immediate risk.** Two direct credential classes are publicly committed; revoke and inspect before further public testing. |
| Concurrency | MFA, allocation and recovery races have source remedies. Two-connection release proof remains outstanding. |
| Scale | Project benchmarks are not independently reproduced. Coverage/pagination/bounded-batch work remains owner/measurement-gated. |
| Partial network/AP failure | Delivery and activation states are distinguished in design. Timeout/retry/partial-ack failure injection not run. |
| Empty/NULL/mixed data | Review markers and component evidence improved. Statutory unknown/cohort states remain incomplete. |
| Migration interruption | Typed preflights improved. Populated interruption/resume and normalized parity unproven. |
| Retention/deletion | Archive completeness is fixed at source; actual archive→purge→reconstruction and role enforcement remain unexecuted. |
| Backup/restore | Current runbook can create false confidence and mixed state; replace and rehearse. |
| Public exposure | Development server, admin, health detail and public keys make synthetic-only containment mandatory. |
| Build reproducibility | Prior build defect has a source fix and project-reported green gate; no current independent frozen-SHA build or live provenance. |

---

## 15. Verification ledger

| Check | Method | Result | Confidence |
|---|---|---|---|
| Source identity | GitHub branch/commit API | HEAD `2a09a999…`; schema history pinned | Verified |
| Branch protection | GitHub branch API | `protected:false`, no required checks shown | Verified |
| Credential exposure | Current commit patches/history | Refresh credential and Docker PAT present; values withheld | Verified exposure; validity unverified |
| Public API health | HTTPS GET on both paths | Healthy/connected, detailed telemetry, no build SHA | Verified body only |
| Public web/admin | HTML retrieval | Next development assets; public Django admin login | Verified |
| Recent schema grant | Exact add/revert patches | Early grant broke fresh bootstrap and was removed; no net early-grant change at HEAD | Verified history; full DDL unexecuted |
| MFA fail-open | Current service source | Typed fail-closed `mfa_state_changed` present | Verified source; race unexecuted |
| Retention archive | Current serializer/model comparison | Previously omitted statutory/child fields now present | Verified source; purge/reconstruction unexecuted |
| Settings/coverage UI | Current view/component and P285 patch | AP fields returned; review/deadline/timing fixes present | Verified source; live round-trip unexecuted |
| InvoiceNow rules | Current model/open register + IRAS primary guidance | Period/cohort/exclusion gaps remain | Verified rule gap; runtime effect reasoned |
| Project test/fresh-load claims | Manifest/changelog | 5,113 / 1,392 / 86 and 48/158 are project-reported | Not independently verified |
| Dependency vulnerabilities | Not run | No “zero vulnerabilities” claim | Unverifiable |
| Authenticated E2E | Retrieval-only interface | Demo credentials unused; no mutations | Unverifiable |
| Backup restore | Runbook inspection | Plain dump replay is not a reliable full revert | Verified instruction gap; consequence reasoned |

---

## 16. Source references

### 16.1 Immutable repository baseline

- Audited tree: <https://github.com/nordeim/ledgersg/tree/2a09a9997f4d08798a26baa44d7386b4ebbbf3dc>
- Latest auto-logout note commit: <https://github.com/nordeim/ledgersg/commit/2a09a9997f4d08798a26baa44d7386b4ebbbf3dc>
- Schema grant addition: <https://github.com/nordeim/ledgersg/commit/a475d0c4a4f862d79eaa8fd50d8c348b488a314c>
- Schema grant revert/runbook credential exposure: <https://github.com/nordeim/ledgersg/commit/4862665f1528d9c573362148a4a127bf3eb7171d>
- P285 remediation: <https://github.com/nordeim/ledgersg/commit/53aa2e4190f702a43dc8dc1df29bafd0bc129191>
- Retention service: <https://github.com/nordeim/ledgersg/blob/2a09a9997f4d08798a26baa44d7386b4ebbbf3dc/apps/backend/apps/core/services/retention_service.py>
- MFA service: <https://github.com/nordeim/ledgersg/blob/2a09a9997f4d08798a26baa44d7386b4ebbbf3dc/apps/backend/apps/core/services/mfa_service.py>
- Development/production settings: <https://github.com/nordeim/ledgersg/tree/2a09a9997f4d08798a26baa44d7386b4ebbbf3dc/apps/backend/config/settings>
- Coverage service: <https://github.com/nordeim/ledgersg/blob/2a09a9997f4d08798a26baa44d7386b4ebbbf3dc/apps/backend/apps/peppol/services/coverage_service.py>
- Public health: <https://ledgersg-api.jesspete.shop/health/>

### 16.2 Regulatory primary sources

- IRAS, **GST InvoiceNow Requirement**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement>
- IRAS, **GST and BCRS Deposit**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/basics-of-gst/gst-and-bcrs-deposit>
- IRAS, **Keeping records**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/basics-of-gst/invoicing-price-display-and-record-keeping/keeping-records>
- IRAS, **Completing GST returns (F5/F8)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>
- IRAS, **Correcting Errors Made in GST Return (Filing GST F7)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>
- IRAS, **Responsibilities of GST-registered businesses**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/basics-of-gst/responsibilities-of-a-gst-registered-business>

---

## 17. Final decision

**NO-GO** for production, real customer PII, real credentials, statutory books, production GST/InvoiceNow reliance, public deployment in the current form, or un-rehearsed database upgrade/restore.

**Conditional synthetic-demo use only** after immediate session/PAT revocation, external access containment, runtime-only secrets, synthetic records, redacted operational capture, and explicit non-production labeling.

A production reconsideration requires LSG-C01/C02 and LSG-H01–H05 to be remediated, followed by E01–E18 on one immutable, clean release artifact with verifiable build provenance. Medium and Low findings require named owner disposition; informational gaps must not be converted into implied passes.

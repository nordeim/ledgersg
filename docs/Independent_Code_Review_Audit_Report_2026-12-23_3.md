# LedgerSG — Validation Plan and Independent Audit Report Generation Plan

**Mode:** C (audit/review), planning only. No repository, deployment, credential, or data changes are proposed by this document.

**Audited baseline for the plan:** `nordeim/ledgersg` @ `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc`; schema `apps/backend/database_schema.sql` v1.2.101. The two reports under test are `docs/Independent_Code_Review_Audit_Report_2026-12-23_1.md` and `_2.md`.

**Scope boundary:** the request covers **High and Medium** findings only. Report 2’s Critical items (`C-01` committed Docker Hub PAT and `C-02` signing-key exposure) are adjacent to High findings H1/H2 and will be referenced in the final report’s context section, but are **not** validated or re-scored here. Findings are deduplicated by root cause; a finding is validated once, then cross-referenced to both report IDs.

---

## 1. Deduplicated finding registry

| ID | Severity | Finding | Source IDs | Validation class |
|---|---|---|---|---|
| **H1** | High | Public mirror serves development profile (DEBUG, admin, health detail, plain HTTP, non-Secure cookies, Turbopack, rpId=localhost, shared MFA-less owner) | R1 `LSG-H01`; R2 `H-01` | Live + source |
| **H2** | High | Public development signing/encryption keys and incomplete production denylist | R1 `LSG-H02`; R2 `C-02` context | Source + predicate test |
| **H3** | High | InvoiceNow period membership uses F5 tax-point basis instead of InvoiceNow transaction date | R1 `LSG-H03`; R2 `H-02` (part 1) | Source + scenario test |
| **H4** | High | InvoiceNow applicability cohorts and statutory exclusions are not first-class; `ME → ZERO_RATED`; RC purchases reported as standard-rated | R1 `LSG-H04`; R2 `H-02` (part 2) | Source + live/local E2E |
| **H5** | High | `pg_dumpall` replay runbook is not a reliable restore | R1 `LSG-H05` | Document + safe drill |
| **H6** | High | `apps/web` has 2 high-severity npm audit advisories | R2 `H-03` | Build/audit |
| **M1** | Medium | `_journal_cash_magnitude()` does not net opposing bank legs; N+1 `BankAccount` query | R2 `M-01` | Source + unit test |
| **M2** | Medium | `apply_p243_rung.py` asserts stale census `{45/150, 48/157}`; pre-P244 scripts hardcode `/home/z/...` | R2 `M-02` | Source + script run |
| **M3** | Medium | Coverage position response is unpaginated | R2 `M-03` | Source + benchmark |
| **M4** | Medium | Dashboard `rolling_sales_non_statutory` is not the IRAS calendar-year/prospective test | R2 `M-04` | Source + live |
| **M5** | Medium | Populated multi-rung upgrade parity (v1.2.89→v1.2.101) unverified | R2 `M-05` | Dynamic DB |
| **M6** | Medium | Unprotected `main`; early-grant regression reached main; commit hygiene | R1 `LSG-M01`; R2 `M-06` | Git/GitHub API |
| **M7** | Medium | S-L2 replay-sweep residual; `mfa_service` `sid` truthiness asymmetry | R2 `M-07` | Source + unit test |
| **M8** | Medium | Deployment provenance and public health detail regressed from documented posture | R1 `LSG-M02` | Live + source |
| **M9** | Medium | External deployment recipe leaves WebAuthn at localhost defaults | R1 `LSG-M03` | Source + compose config |

**Counts:** 6 High, 9 Medium (deduplicated across both reports).

---

## 2. Common setup and evidence discipline

### 2.1 Environment

Run all source and build checks against the exact SHA, not `main`:

```bash
git clone https://github.com/nordeim/ledgersg.git
cd ledgersg
git fetch origin
git checkout 2a09a9997f4d08798a26baa44d7386b4ebbbf3dc
git rev-parse HEAD
git status --porcelain
```

Record tool versions in an evidence manifest: Python, Node, npm, PostgreSQL client/server, Docker, `gh`, `curl`. Capture the date in UTC.

### 2.2 Evidence labels

Every claim in the eventual report must carry one of:

- **Verified** — executed/observed in this validation.
- **Reasoned** — traced in pinned source/DDL, runtime branch not executed.
- **Assumed** — explicit precondition.
- **Unverifiable** — environment prevents execution; state what would verify it.

Live probes must be read-only or unauthenticated. Do not use published demo credentials, do not mutate production data, and do not print tokens, cookies, secrets, or PII. Where a live probe is unsafe, use source inspection and local Docker reproduction instead.

### 2.3 Evidence ledger

Maintain a machine-readable ledger (`validation/evidence.tsv` or equivalent) with columns: `finding_id`, `check`, `command`, `result`, `artifact_path`, `timestamp_utc`, `confidence`. The final report’s verification section is generated from this ledger, not from memory.

---

## 3. Validation procedures by finding

### H1 — Public mirror development posture

**Claims to test:** public web/API run development settings; DEBUG HTML on 404; `/admin/login/` reachable; `/health/` exposes detail and omits `build_sha`; plain HTTP returns 200; refresh cookie lacks `Secure`; WebAuthn `rpId=localhost`; web serves Turbopack dev assets.

**Live probes (unauthenticated):**

```bash
curl -sS -D - -o /tmp/health_http.body http://ledgersg-api.jesspete.shop/health/
curl -sS -D - -o /tmp/health_https.body https://ledgersg-api.jesspete.shop/health/
curl -sS -o /dev/null -w '%{http_code}\n' https://ledgersg-api.jesspete.shop/admin/login/
curl -sS -o /tmp/404.body -w '%{http_code}\n' \
  https://ledgersg-api.jesspete.shop/api/v1/nonexistent-audit-probe-xyz/
curl -sS -o /tmp/webauthn_begin.body -X POST \
  https://ledgersg-api.jesspete.shop/api/v1/auth/webauthn/passwordless/begin/
curl -sS -D - -o /tmp/web_root.body https://ledgersg.jesspete.shop/
```

Inspect: HTTP status on the plain-HTTP path; whether the 404 body contains Django DEBUG HTML; `rpId` in the WebAuthn body; `audit_emit`/`breach_corpus` and `build_sha` presence in health JSON; CSP header; web HTML references to dev/Turbopack chunks.

**Source anchors:**

- `docker/docker-compose-z-dev-sandbox.yml`: `DJANGO_SETTINGS_MODULE: config.settings.development`; `web` service command `next dev`.
- `apps/backend/config/settings/development.py`: `DEBUG = True`; `SECURE_SSL_REDIRECT = False`; `SESSION_COOKIE_SECURE = False`; `CSRF_COOKIE_SECURE = False`.
- `apps/backend/apps/core/views/_refresh_cookie.py` lines cited by R2 (`64,77`) for cookie attributes.

**Oracle:** if any of the above is true on the public host, H1 is **Verified open**. If the host has been cut over to `config.settings.production`, production Next build, disabled admin, enforcing CSP, and `Secure` cookies, H1 may be **Verified closed for that surface**; do not assume closure from the repository alone.

**Confidence if no network:** source **Verified**; live posture **Unverifiable**.

---

### H2 — Development keys and incomplete production denylist

**Claims to test:** `development.py` hardcodes `SECRET_KEY`, `AP_ENCRYPTION_KEY`, and `MFA_ENCRYPTION_KEY`; the compose `SECRET_KEY` env is overridden by the development module; production’s denylist rejects only two older defaults and does not reject every published candidate.

**Source anchors:**

- `development.py` lines 16–24: hardcoded `SECRET_KEY`, `AP_ENCRYPTION_KEY`, `MFA_ENCRYPTION_KEY`.
- `base.py`: `SECRET_KEY = config("SECRET_KEY")`.
- `production.py`: `_KNOWN_DEFAULT_KEYS` contains two entries; boot check rejects membership, length < 50, or `startswith("django-insecure")`.
- `docker/run_z_sandbox_tests.sh`: runner default `Z_SANDBOX_SECRET_KEY=ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef`.

**Predicate test — evaluate each published candidate against the production boot condition:**

```python
candidates = {
    "development.py": "django-insecure-development-only-throwaway-key-0000000001",
    "runner_default": "ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef",
}
for name, key in candidates.items():
    rejected = key in {"django-insecure-change-in-production", "your-secret-key-here-change-in-production"} \
               or len(key) < 50 or key.startswith("django-insecure")
    print(name, "len=", len(key), "rejected=", rejected)
```

**Expected result and nuance:** the `development.py` key is rejected by the `django-insecure` prefix rule. The runner default key is **not** rejected (no prefix, length ≥ 50, not in the two-item set), which confirms the incomplete-denylist claim for that candidate. The report’s general phrasing must not be repeated as “all published keys pass”; report per-candidate results.

**Additional checks:** confirm `SIMPLE_JWT` signing uses `SECRET_KEY` (`rg -n "SIMPLE_JWT|SIGNING_KEY" apps/backend/config/settings/`); inspect production boot gates `ledgersg.E097`/`E098` for AP/MFA keys; confirm whether `development.py` ignores the compose `SECRET_KEY` by importing the module and printing a hash, **not** the key.

**Do not** mint a token or test forged-token acceptance.

---

### H3 — InvoiceNow period membership uses F5 tax-point basis

**Claims to test:** coverage build and staleness queries select documents by `COALESCE(tax_point_date, issue_date)` (or the OR-equivalent Q filter), not by an InvoiceNow-specific transaction date; no `coverage_transaction_date` field exists.

**Source anchors:** `coverage_service.py` lines 204–216 define `period_basis` over `tax_point_date` and `issue_date`, with a comment explicitly tying it to the F5 computation gate. The same basis is repeated in `count_unmaterialised_source_documents`.

**Static checks:**

```bash
rg -n "coverage_transaction_date|tax_point_date|issue_date" \
  apps/backend/apps/peppol/services/coverage_service.py
rg -n "coverage_transaction_date" apps/backend
```

**Expected:** `coverage_transaction_date` absent; membership keyed on F5 tax point.

**Scenario test design (local Docker, PG17):** create an organisation and a GST return for Q1. Create a sales invoice issued in Q1 with a payment that moves `tax_point_date` into Q2 (or an invoice with `issue_date` in Q1 and `tax_point_date` in Q2). Run `build_coverage_ledger`. Assert current behavior places the row in Q2. Under IRAS’s invoiced-supply rule, the InvoiceNow transaction date is the document issuance date (Q1). Add adjacent-quarter, early-payment-before-issue, credit-note, and missing-posting-date cases. Mark source claim **Verified**; runtime claim **Verified only if executed**.

**Regulatory basis:** retrieve the current IRAS “GST InvoiceNow Requirement” page at validation time; record URL and retrieval date. Do not rely on the report’s paraphrase alone.

---

### H4 — Applicability cohorts, exclusions, and `ME` mapping

**Claims to test:** no effective-dated per-organisation mandate cohort; no transaction-level `NOT_REQUIRED` / `EXCLUDED_BUSINESS` / `NOT_YET_MANDATED` states; `ME` maps to `ZERO_RATED`; reverse-charge purchases (`IMPORTED_SERVICE` + `RS`) materialise as `STANDARD_RATED` / `PENDING`.

**Static checks:**

```bash
rg -n "NOT_REQUIRED|EXCLUDED_BUSINESS|NOT_YET_MANDATED|applicability|mandate|cohort" \
  apps/backend/apps/peppol apps/backend/apps/core/models/organisation.py
rg -n "ME|ZERO_RATED|IMPORTED_SERVICE|RS" \
  apps/backend/apps/peppol/services/coverage_service.py
```

**Source anchors:** R2 cites `coverage_service.py:248–346, 397–429`; verify `_supply_type()` and the `ME` branch. Inspect `Organisation` for GST registration regime, Peppol configuration, incorporation/application dates, annual supply band, group/division/overseas/RC-only status.

**Local E2E reproduction (preferred over live mutation):** in Docker, create an approved purchase invoice with `supply_class="IMPORTED_SERVICE"`, tax code `RS`, amount S$500; GET coverage; assert current `supply_type="STANDARD_RATED"`, `submission_status="PENDING"`. Also exercise `ME` and exempt financial/DPT supplies. Compare with the current IRAS exclusion list and phased 2025–2031 mandate schedule.

**Oracle:** presence of the mapping and absence of exclusion states confirms the source gap. Runtime materialisation confirms the live/local behavior. If the tax-owner ruling register still lists this open, the finding remains open regardless of code comments.

---

### H5 — `pg_dumpall` restore runbook

**Claims to test:** the runbook states or implies that replaying a plain `pg_dumpall` file “drops and recreates all objects” and reverts UAT data; it relies on container-local `/backup` and host `/tmp`.

**Document check:** read `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` §20 and Appendix C in full. Quote the exact instruction and surrounding preconditions. Check whether `ON_ERROR_STOP=1`, explicit drop/recreate, or post-restore catalog checks are present.

**Safe drill (disposable PG17 cluster, never production):**

1. Create a throwaway cluster and database; load schema; insert sentinel row.
2. Take a plain `pg_dumpall` snapshot.
3. Insert a second sentinel row and create a new table.
4. Replay the dump into the populated cluster with the documented command; observe duplicate-object errors and whether the post-snapshot sentinel/new table remain.
5. Repeat with a fail-closed, drop-and-recreate procedure and catalog/census verification.

**Oracle:** the sentinel remaining after replay demonstrates mixed state; the runbook instruction is **Verified inaccurate**. No production restore is executed.

---

### H6 — npm audit high advisories

```bash
cd apps/web
npm ci
npm audit --json > /tmp/npm-audit.json || true
npm audit --omit=dev --json > /tmp/npm-audit-prod.json || true
npm ls es-toolkit parse5
```

**Expected:** exit 1 with 2 high advisories; `es-toolkit` in production dependencies, `parse5` in dev dependencies. Record the advisory IDs, installed versions, and patched ranges from the registry response at validation time. The report cites `GHSA-mc5p-3gj7-h877` and `GHSA-wp8c-jm64-5g84`; confirm rather than assume.

**Fix verification (on a scratch branch, not `main`):**

```bash
npm audit fix
npm run typecheck
npm run lint
npm run build:server
npx vitest run
```

Record whether `package-lock.json` changes and whether all gates exit 0. Do not commit.

---

### M1 — `_journal_cash_magnitude()` netting and N+1

**Source:** read `apps/backend/apps/core/services/return_service.py` around the cited lines (R2: `5052–5074`); locate the function, its callers, and the `cash_gl_ids` query.

**Unit test design:**

- Inter-bank transfer: journal with `Credit Bank A 100` and `Debit Bank B 100`, linked to a `PAYMENT` allocation. Assert eligible cash is `0`, not `100`.
- N+1: use `CaptureQueriesContext` or `assertNumQueries`; compare query count for 1 vs N allocations. Assert query count is constant after hoisting.

**Oracle:** current code returns 100 for the inter-bank case and executes one `BankAccount` query per allocation. If the code has since changed, re-derive the claim from current source and do not repeat the old finding.

---

### M2 — Stale census and hardcoded paths in migration scripts

**Static checks:**

```bash
rg -n '45/150|48/157' scripts/
rg -n '/home/z/' scripts/apply_p2*.py
sed -n '80,95p' scripts/apply_p243_rung.py
```

**Source:** the census guard is `if census not in {"45/150", "48/157"}`; `_SANDBOX_PSQL` contains a hardcoded `/home/z/...` path.

**Dynamic check (requires PG17):** run `python3 scripts/apply_p243_rung.py --resolve-only` to confirm path resolution; against a v1.2.101 database, execute the census SQL and observe `48/158`; confirm the script exits 1 with `CENSUS DRIFT`. If PG17 is unavailable, mark dynamic behavior **Unverifiable** and source behavior **Verified**.

**Also inventory:** which `apply_p244..p295` scripts adopt `_rung_pre_flight`; which pre-P244 scripts lack it. This feeds the remediation scope.

---

### M3 — Unpaginated coverage position

**Source:** `apps/backend/apps/peppol/views.py` and `coverage_service.py` around `coverage_position`; confirm whether the view accepts `limit`/`offset` and whether the service slices.

**Check:** `rg -n "parse_limit_offset|limit|offset" apps/backend/apps/peppol/views.py`; inspect the coverage GET handler. Compare with `PeppolTransmissionLogView`, which already has an additive pagination contract.

**Benchmark design:** seed 1k, 10k, 50k coverage rows for one return; measure response time, payload size, and memory. R2 cites 3.67s at 10k; treat that as a prior benchmark to reproduce or supersede. If no DB, mark runtime **Reasoned/Unverifiable** and rely on source.

---

### M4 — Dashboard threshold indicator is non-statutory

**Source:** `apps/backend/apps/reporting/services/dashboard_service.py`; find `rolling_sales_non_statutory` and the computation window.

**Checks:** confirm the label and API field honestly identify the indicator as non-statutory; confirm no IRAS calendar-year retrospective + prospective S$1M threshold monitor exists. Search for tests/claims registry entries that might overstate it.

**Live probe:** GET the dashboard as an authorised sandbox user (or local E2E); confirm the label. Do not use production demo credentials without explicit authorisation.

**Disposition:** this is primarily a product/regulatory gap, not a code defect, unless the UI/API presents it as a statutory verdict. Validate the honesty of the label and the absence of statutory monitoring.

---

### M5 — Populated multi-rung upgrade parity

**This is the main dynamic blocker.** Unless a Docker host with PG17 is available, mark **Unverifiable** and state the exact harness. Do not infer parity from the 48/158 census.

**Required harness:**

1. Start `docker/docker-compose-z-dev-sandbox.yml` with a disposable volume.
2. Load a v1.2.89-era schema or restore a populated snapshot at that rung.
3. Apply each rung in sequence to v1.2.101, capturing exit codes and catalog state.
4. Capture both fresh v1.2.101 and upgraded v1.2.101 catalogs.
5. Diff: schemas/tables/views/columns/defaults/generated expressions; CHECK/FK/UNIQUE definitions and validation state; indexes and predicates; trigger definitions and function bodies; RLS enabled/forced flags and full policy expressions; role privileges; SECURITY DEFINER owners, `search_path`, and EXECUTE grants; schema rung version/checksum/applied-by.
6. Run negative app-role probes: cross-tenant reads/writes, journal imbalance, posting lineage forgery, immutable return mutation, source-row delete vs manual-evidence delete, unauthorised purge GUC, duplicate recovery completion, organisation deletion with payments.
7. Test interrupted apply/replay and an already-ahead pair.

Useful catalog queries: `pg_proc`, `pg_constraint`, `pg_policies`, `pg_class`, `pg_attribute`, `pg_indexes`, `pg_trigger`, `information_schema.role_table_grants`, `pg_default_acl`.

**Oracle:** any catalog or behavior difference between fresh and upgraded paths is a finding; absence of a run is **not** evidence of parity.

---

### M6 — Unprotected `main`, early-grant regression, commit hygiene

**GitHub API:**

```bash
gh api repos/nordeim/ledgersg/branches/main/protection || true
gh api repos/nordeim/ledgersg/branches/main
```

**Git history:**

```bash
git log --oneline --stat a475d0c4^..2a09a999
git show --stat a475d0c4
git show --stat 4862665f
git diff c76a6b50..2a09a999 -- apps/backend/database_schema.sql
git ls-files | rg '\.gz$|docker/logs|z_sandbox_auto-logout_fix'
```

**Checks:** confirm the early `GRANT SELECT ON core.app_user` was added before role creation and reverted; confirm current `HEAD` has no net early grant; confirm `main` protection is absent or missing required checks; confirm binary/log artifacts and whether any secret-bearing file remains. **Do not reproduce secret values**; detect presence with `git grep -l` and report redacted.

**Oracle:** `404 Branch not protected` and the add/revert patch sequence confirm R1 `LSG-M01` / R2 `M-06`. If protection has since been enabled, record the new configuration and reclassify.

---

### M7 — S-L2 replay sweep and `sid` truthiness

**Source:** read `auth_service.py` around the S-L2 post-sweep re-check; read `mfa_service.py` around the cited line (`1027`) and compare the `sid` predicate with `auth_service.py`.

**Static:** `rg -n "if not sid|sid is not None|replay|sweep" apps/backend/apps/core/services/{auth_service,mfa_service}.py`.

**Unit test design:** call the step-up path with `sid=None`, `sid=""`, and a valid `uuid4().hex`; assert fail-closed behavior for both falsy forms. Assess whether a bounded 3-pass sweep without an advisory lock can leave a replay window under concurrency; if a race test is feasible, run two connections; otherwise label **Reasoned**.

**Oracle:** predicate asymmetry confirmed at source; exploitability depends on whether any path can mint `sid=""`. Report as defense-in-depth unless a reachable falsy-`sid` path is demonstrated.

---

### M8 — Deployment provenance and public health detail

**Live:**

```bash
curl -sS https://ledgersg-api.jesspete.shop/health/ | python3 -m json.tool
curl -sS https://ledgersg-api.jesspete.shop/api/v1/health/ | python3 -m json.tool
```

Check for `build_sha`, schema rung/version, `audit_emit`, `breach_corpus`, and whether the body matches the documented reduced public body.

**Source:** `config/urls.py`, `config/settings/base.py`, compose knobs `Z_SANDBOX_BUILD_SHA`, `Z_SANDBOX_HEALTH_DETAIL_TOKEN`. Confirm the documented contract and the current response.

**Oracle:** absence of `build_sha` and presence of internal telemetry confirms regression. If fixed, verify authenticated readiness detail exposes schema rung and build identity without leaking internals publicly.

---

### M9 — WebAuthn localhost defaults in external recipe

**Compose resolution:**

```bash
cd docker
Z_SANDBOX_WEBAUTHN_RP_ID= Z_SANDBOX_WEBAUTHN_ORIGIN= \
  docker compose -f docker-compose-z-dev-sandbox.yml config | \
  rg -n "WEBAUTHN_RP_ID|WEBAUTHN_ORIGIN"
```

**Expected:** defaults resolve to `localhost` / `http://localhost:3000` unless explicitly overridden. Inspect the external restart commands in `docs/z_sandbox_auto-logout_fix.md` and the deployment procedure to see whether the WebAuthn overrides are included in the minimal required list.

**Live probe:** the WebAuthn `passwordless/begin` response should show `rpId: "localhost"` (as in H1). If the mirror has been hardened, verify the public hostname appears and that a real browser passkey ceremony succeeds. If no browser is available, mark ceremony **Unverifiable**.

**Fix validation proposal:** add a startup check that refuses to boot when a non-loopback hostname is combined with localhost WebAuthn RP settings; test both failure and success paths.

---

## 4. Validation matrix and execution order

| Step | Findings | Method | Blocker if unavailable |
|---|---|---|---|
| 1 | H1, H2, M8, M9 | Live unauthenticated probes + source | Network access; otherwise source-only |
| 2 | H2, H3, H4, H5, M1, M2, M3, M4, M7, M9 | Source inspection at pinned SHA | None |
| 3 | H6 | `npm ci`, `npm audit`, build/test | Node/npm registry |
| 4 | M1, M7 | Backend unit tests | Python 3.12+, Django deps |
| 5 | M3 | Benchmark with seeded data | PG17 |
| 6 | H3, H4 | Local E2E scenario tests | Docker + PG17 |
| 7 | M2, M5, M6 | Migration script run, upgrade harness, catalog diff | Docker + PG17 |
| 8 | H5 | Safe restore drill in throwaway cluster | Docker + PG17 |
| 9 | M6 | GitHub API + git history | `gh` auth / network |

**Gate rule:** do not promote a finding to “closed” on the basis of a commit message, a changelog entry, or a prior report. Closure requires either executed evidence or a source-level proof that the defect is structurally impossible, with the reasoning stated.

**Blocked-run rule:** if PG17, Docker, Python 3.12+, or Chromium is unavailable, record the exact missing prerequisite, mark the affected claims **Unverifiable**, and provide the commands the user can run. Do not simulate results.

---

## 5. Own audit report generation plan

### 5.1 Report identity and scope

Proposed file: `docs/Independent_Code_Review_Audit_Report_<YYYY-MM-DD>_<n>.md`.

Metadata block: report date (UTC), mode, audited repository and SHA, schema version and file size, prior reports reconciled, live targets and observation timestamps, environment/tool versions, and an explicit statement that no source or production data was modified.

### 5.2 Required sections

1. **Executive summary** — release verdict (GO / CONDITIONAL GO / NO-GO), counts by severity, top blockers, and a one-paragraph statement of what changed since the two reports under test.
2. **Scope, method, and confidence key** — what was read, what was executed, what was not, and why.
3. **Findings by severity** — deduplicated, ordered by severity, with the template below.
4. **Validation ledger** — per-finding check, command, result, artifact, timestamp, confidence.
5. **Reconciliation matrix** — each source finding ID from R1/R2 mapped to its current disposition: Open / Closed / Partially closed / Superseded / Unverifiable, with evidence.
6. **Architecture and control assessment** — authentication/MFA, tenant isolation/RLS, schema/migration integrity, retention/audit, GST/InvoiceNow, frontend supply chain.
7. **Regulatory assessment** — GST F5/F7/F8 arithmetic, InvoiceNow period/applicability/exclusions, with primary-source citations and retrieval dates. State clearly that this is engineering assessment, not tax or legal advice.
8. **Deployment and security posture** — mirror, secrets, health/provenance, WebAuthn, branch protection.
9. **Verification gaps and residual risk** — what remains unexecuted and what would close each gap.
10. **Remediation plan** — sequenced by risk, with acceptance criteria and evidence required for closure.
11. **Appendices** — severity rubric, command index, artifact manifest, and redaction statement.

### 5.3 Finding template

Each finding:

- **ID and title** (e.g. `H-01`, `M-03`)
- **Severity** and **confidence** (`Verified` / `Reasoned` / `Assumed` / `Unverifiable`)
- **Location** — file path and line range at the pinned SHA; commit if relevant
- **Claim / expected control**
- **Evidence** — command or probe, observed result, artifact reference
- **Impact** — what fails, for whom, under what conditions
- **Root cause** — why it exists, not just where
- **Recommended fix** — concrete, minimal, testable
- **Closure evidence required** — the test/command that would prove the fix
- **Cross-references** — R1/R2 IDs and prior-report disposition

### 5.4 Severity rubric

Use the same rubric as the reports under test:

- **Critical** — security vulnerability, data loss/corruption, or production-path crash; blocks release.
- **High** — wrong behavior in common paths, missing error handling on critical flows, or a release-blocking control gap.
- **Medium** — edge-case bug, scale/perf issue, or missing test on important logic.
- **Low** — style/consistency, minor naming, non-critical duplication.
- **Informational** — suggestion, alternative, or verification limitation.

Do not inflate a verification limitation into a product defect. Do not bury a High under Medium nitpicks.

### 5.5 Deduplication and reconciliation rules

- One finding per root cause. If R1 and R2 describe the same root cause, emit one finding and list both source IDs.
- If R1 and R2 differ in severity for the same root cause, use the higher severity and explain the difference in evidence terms.
- If a source finding is stale because the code changed at HEAD, mark it **Superseded** with the commit and re-derive the current claim; do not repeat it as open.
- If a finding is only partially fixed, split the residual into a new finding with its own evidence.
- The reconciliation matrix must account for **every** High and Medium source ID, including duplicates and superseded items.

### 5.6 Verdict logic

- Any **open High** in a production-relevant path → **NO-GO**.
- Any **Critical** (even if out of the requested scope, if observed) → **NO-GO** and flag separately.
- Only Medium/Low open, with all High verified closed → **CONDITIONAL GO** with named conditions.
- No open Critical/High and all required dynamic checks executed → **GO** for the stated scope only; never imply legal/tax certification.

### 5.7 Report QA checklist

Before delivery, confirm:

- [ ] Every finding has a location at the pinned SHA and at least one evidence artifact.
- [ ] No secret, token, cookie, TOTP seed, recovery code, encryption key, or PII appears in the report.
- [ ] Every “fixed/closed” claim is backed by executed evidence or a source proof, and is labeled.
- [ ] Every unexecuted claim is labeled **Unverifiable** with the exact verifying command.
- [ ] R1/R2 High and Medium IDs all appear in the reconciliation matrix.
- [ ] Severity ordering is by risk, not file order.
- [ ] Live observations carry timestamps and are distinguished from source observations.
- [ ] The report does not present local `FILED`, `iras_confirmation`, `is_configured`, or `DELIVERED` states as IRAS myTax receipts or C5 accreditation.
- [ ] The report states that the public mirror is synthetic/development unless production profile was verified.
- [ ] Findings are separated from unrequested fixes; no silent remediation is included.

---

## 6. Definition of Done for this planning task

This deliverable is a **plan**, not the audit itself. It is complete when:

1. Every High and Medium finding from both reports is mapped to a deduplicated ID with a validation method.
2. Each method names exact files, line anchors, commands, or probes, and an oracle for pass/fail.
3. Environment blockers are stated, with the exact commands the user can run to close them.
4. The report-generation plan defines structure, finding template, severity rubric, reconciliation rules, verdict logic, and QA gates.
5. No claim of “verified fixed” or “secure” is made without execution; all unexecuted items are explicitly labeled.

---

**What remains unverified by this plan:** the actual runtime state of the public mirror, the dynamic PostgreSQL upgrade/parity checks, the npm advisory state at execution time, the inter-bank cash test, the InvoiceNow scenario tests, and the restore drill. Those require execution against the pinned artifact and, for several, a Docker/PG17 environment.

---

# LedgerSG High/Medium Validation — Execution Plan

**Mode:** C (audit/review), planning only. No code, deployment, credential, or data changes are proposed.

**Scope:** execute the validation plan delivered in the previous response against `nordeim/ledgersg` @ `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc`, covering the 6 High and 9 Medium deduplicated findings, then generate the independent audit report.

---

## 0. Environment reality and the execution boundary

Before any step, record this constraint explicitly in the evidence ledger.

| Capability | Status in this environment | Consequence |
|---|---|---|
| Read raw GitHub at pinned SHA | Available | Source-level checks proceed |
| `git clone` / local checkout | Not available | No local `git grep`, no local test execution |
| PostgreSQL 17 | Not available | No fresh load, no upgrade parity, no restore drill |
| Docker daemon | Not available | No compose validation, no container path |
| Python 3.12+ backend stack | Not available | No `pytest`, `ruff`, `mypy` |
| Node / npm registry | Not available | No `npm audit`, `tsc`, `vitest` |
| Chromium | Not available | No WebAuthn ceremony, no Playwright |
| Live HTTP fetch of `jesspete.shop` | Failed at fetch layer in prior rounds | Live posture claims remain **Unverifiable** unless a probe succeeds |

**Gate rule:** the plan below separates “source-executable now” from “requires a host with Docker/PG17/Node.” Anything in the second category is marked **Unverifiable** with the exact command the user or a daemon-equipped host must run. No finding is promoted to “closed” from a commit message or changelog alone.

---

## 1. Phase A — Artifact pinning and evidence scaffolding

**A1. Pin the audited artifact.**

```bash
# On a host with git and network:
git clone https://github.com/nordeim/ledgersg.git
cd ledgersg
git fetch origin
git checkout 2a09a9997f4d08798a26baa44d7386b4ebbbf3dc
git rev-parse HEAD
git status --porcelain
```

In this environment, use the raw GitHub URLs at the pinned SHA for every source read; record the URL and line range in the ledger. Do not read `main` as a substitute for the pinned SHA.

**A2. Create the evidence ledger.**

A TSV or CSV with columns: `finding_id`, `check`, `command_or_url`, `expected`, `observed`, `confidence` (`Verified`/`Reasoned`/`Assumed`/`Unverifiable`), `artifact_path`, `timestamp_utc`. Every claim in the report maps to one row. The report’s verification section is generated from this file, not from memory.

**A3. Record tool versions and observation timestamps** in the report metadata block: Python, Node, npm, PostgreSQL client/server, Docker, `gh`, `curl`, and the UTC time of each live probe.

**A4. Redaction rule.** Do not paste secret values, cookies, tokens, TOTP seeds, recovery codes, encryption keys, signing keys, or PII into the ledger or the report. Detect presence with `git grep -l` or a redacted substring, never by reproducing the value.

---

## 2. Phase B — Source-executable checks (can run now)

For each finding, the command and oracle are given. A finding with only source evidence is **Verified at source**; the runtime branch is **Reasoned** unless executed.

### B1. H1 — Public mirror development posture

**Source checks:**

```bash
# Development profile overrides:
# development.py: DEBUG, SECURE_SSL_REDIRECT, SESSION_COOKIE_SECURE, CSRF_COOKIE_SECURE
# compose: DJANGO_SETTINGS_MODULE, web command (next dev)
```

**Oracle:** presence of `DJANGO_SETTINGS_MODULE: config.settings.development` and `next dev` in the compose file, combined with `DEBUG = True` and `SECURE_SSL_REDIRECT = False` in `development.py`, confirms the **source** half of H1. The live half requires the probes in Phase C.

**Live probes (if fetch is available):**

```bash
curl -sS -D - -o /tmp/health_http.body http://ledgersg-api.jesspete.shop/health/
curl -sS -D - -o /tmp/health_https.body https://ledgersg-api.jesspete.shop/health/
curl -sS -o /dev/null -w '%{http_code}\n' https://ledgersg-api.jesspete.shop/admin/login/
curl -sS -o /tmp/404.body -w '%{http_code}\n' \
  https://ledgersg-api.jesspete.shop/api/v1/nonexistent-audit-probe-xyz/
curl -sS -o /tmp/webauthn_begin.body -X POST \
  https://ledgersg-api.jesspete.shop/api/v1/auth/webauthn/passwordless/begin/
curl -sS -D - -o /tmp/web_root.body https://ledgersg.jesspete.shop/
```

**Oracle:** plain HTTP returns 200; 404 body contains Django DEBUG HTML; `/admin/login/` reachable; WebAuthn `rpId=localhost`; web HTML references dev/Turbopack chunks. If all fetch attempts fail, mark the live posture **Unverifiable** and state the exact commands.

**Important nuance from the reports:** R2 already marks H-01 **Verified live** at the audited SHA, including “plain HTTP `200` + non-`Secure` cookies + unauthenticated `/health/` detail body + `rpId=localhost`” . Re-execute the probes if possible; if not, carry R2’s observation forward as **Verified by prior execution** and state that it was not re-executed here.

---

### B2. H2 — Development keys and incomplete production denylist

**Source checks:**

```bash
# development.py hardcoded secrets: SECRET_KEY, AP_ENCRYPTION_KEY, MFA_ENCRYPTION_KEY
# production.py _KNOWN_DEFAULT_KEYS and the boot predicate
# docker/run_z_sandbox_tests.sh default Z_SANDBOX_SECRET_KEY
```

**Predicate test (evaluate candidates against the production boot condition):**

```python
candidates = {
    "development.py": "django-insecure-development-only-throwaway-key-0000000001",
    "runner_default": "ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef",
}
for name, key in candidates.items():
    rejected = (key in {"django-insecure-change-in-production",
                        "your-secret-key-here-change-in-production"}
                or len(key) < 50
                or key.startswith("django-insecure"))
    print(name, "len=", len(key), "rejected=", rejected)
```

**Expected and nuance:** the development key is rejected by the `django-insecure` prefix rule. The runner default is **not** rejected (no prefix, length ≥ 50, not in the two-item set). The report must state per-candidate results; it must not say “all published keys pass.” This matches the audit reports’ own framing and the production gate code .

**Additional checks:**

```bash
# Does SIMPLE_JWT use SECRET_KEY as the signing key?
# Does production boot-gate AP_ENCRYPTION_KEY / MFA_ENCRYPTION_KEY?
# Does development.py override the compose SECRET_KEY by importing base and rebinding?
```

**Do not** mint a token or test forged-token acceptance. Do not print the key values in the report.

**Severity note:** R1 classifies this as High (`LSG-H02`); R2 treats it as Critical context (`C-02`) but the requested scope validates the High framing. Report it as **High**, cross-reference R2’s Critical exposure, and do not re-score the Critical items.

---

### B3. H3 — InvoiceNow period membership uses F5 tax-point basis

**Source checks:**

```bash
rg -n "period_basis|tax_point_date|issue_date|coverage_transaction_date" \
  apps/backend/apps/peppol/services/coverage_service.py
rg -n "coverage_transaction_date" apps/backend
```

**Expected:** `coverage_transaction_date` is absent; the period basis is `COALESCE(tax_point_date, issue_date)` or the OR-equivalent Q filter. The report’s claim is that this is the F5 tax-point basis, not the InvoiceNow transaction date.

**Authoritative benchmark (IRAS primary guidance):** for supplies where an invoice is issued or will be issued, the InvoiceNow transaction date is the **issuance date of the document**; for all other supplies, it is the **date posted into the accounting system** . The “relevant GST return” is the return covering the accounting period when the transaction occurs .

**Scenario test design (requires PG17):**

- Sales invoice issued in Q1, payment moves `tax_point_date` into Q2. Current code places the coverage row in Q2; IRAS issuance-date rule places it in Q1.
- Adjacent-quarter case, early-payment-before-issue, credit note, missing posting date.

**Oracle:** current code uses the F5 basis; the statutory basis differs. Source claim **Verified**; runtime claim **Verified only if executed**. If PG17 is unavailable, **Reasoned** with the exact scenario test commands.

---

### B4. H4 — Applicability cohorts, exclusions, `ME → ZERO_RATED`, reverse-charge purchases

**Source checks:**

```bash
rg -n "NOT_REQUIRED|EXCLUDED_BUSINESS|NOT_YET_MANDATED|applicability|mandate|cohort" \
  apps/backend/apps/peppol apps/backend/apps/core/models/organisation.py
rg -n "ME|ZERO_RATED|IMPORTED_SERVICE|RS" \
  apps/backend/apps/peppol/services/coverage_service.py
```

**Expected:** no transaction-level exclusion states; `ME` maps to `ZERO_RATED`; `IMPORTED_SERVICE` + `RS` materialises as `STANDARD_RATED`/`PENDING`. The coverage service’s `_supply_type()` is the anchor.

**IRAS primary guidance to benchmark against:**

- **Excluded businesses:** businesses liable to register for GST **wholly due to the Reverse Charge regime**; overseas entities including OVR vendors .
- **Transactions that need not be submitted:** reverse charge transactions; transactions with no underlying supply/purchase (deemed supplies, goods exported without sales); exempt financial services; DPT exchange/loan; import permits .
- **Phased timeline:** 1 Nov 2025 newly incorporated voluntary registrants; 1 Apr 2026 all new voluntary registrants; 1 Apr 2028 new compulsory registrants and existing ≤ S$200k; 1 Apr 2029 existing ≤ S$1m; full implementation by April 2031 .

**Local E2E reproduction (requires Docker + PG17):**

- Approved purchase invoice with `supply_class="IMPORTED_SERVICE"`, tax code `RS`, amount S$500 → coverage GET → assert current `supply_type="STANDARD_RATED"`, `submission_status="PENDING"`.
- `ME` code → assert current `ZERO_RATED`.
- Exempt financial/DPT supplies → assert no exclusion state.
- Compare against the IRAS list above.

**Oracle:** mapping presence and exclusion-state absence confirm the source gap; runtime materialisation confirms the local behavior. If the tax-owner ruling register still lists this open, the finding remains open regardless of code comments. R2 already marks H-02 **Verified live & at source** ; carry that forward if re-execution is impossible, labeled as prior execution.

---

### B5. H5 — `pg_dumpall` restore runbook

**Document check:** read `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` §20 and Appendix C in full. Quote the exact instruction and surrounding preconditions. Check for `ON_ERROR_STOP=1`, explicit drop/recreate, or post-restore catalog checks.

**Safe drill (requires a disposable PG17 cluster, never production):**

1. Create throwaway cluster and database; load schema; insert sentinel row.
2. Take plain `pg_dumpall` snapshot.
3. Insert second sentinel row and create a new table.
4. Replay dump into populated cluster with the documented command; observe duplicate-object errors and whether the post-snapshot sentinel/new table remain.
5. Repeat with fail-closed drop-and-recreate procedure and catalog/census verification.

**Oracle:** sentinel remaining after replay demonstrates mixed state; the runbook instruction is **Verified inaccurate**. No production restore is executed.

**If PG17 is unavailable:** source/document claim **Verified** (the instruction is textually present and semantically wrong for a populated cluster); dynamic demonstration **Unverifiable** with the drill script.

---

### B6. H6 — npm audit high advisories

**Requires Node/npm registry.** Commands for a daemon-equipped host:

```bash
cd apps/web
npm ci
npm audit --json > /tmp/npm-audit.json || true
npm audit --omit=dev --json > /tmp/npm-audit-prod.json || true
npm ls es-toolkit parse5
```

**Expected:** exit 1 with 2 high advisories; `es-toolkit` in production dependencies, `parse5` in devDependencies. R2 already records this as **Verified locally** with “2 high-severity advisories (`es-toolkit` in production dependencies, `parse5` in devDependencies)” . The advisory `GHSA-mc5p-3gj7-h877` is a high-severity code-injection issue in `es-toolkit`’s `compat/template`, affecting versions up to 1.53.0, fixed in 1.53.1 . Confirm rather than assume the advisory IDs and ranges from the registry at execution time.

**Fix verification (scratch branch, never `main`):**

```bash
npm audit fix
npm run typecheck
npm run lint
npm run build:server
npx vitest run
```

Record whether `package-lock.json` changes and all gates exit 0. Do not commit.

**If Node is unavailable:** **Verified by prior execution** (R2), not re-executed here; state the limitation.

---

### B7. M1 — `_journal_cash_magnitude()` netting and N+1

**Source:** read `apps/backend/apps/core/services/return_service.py` around the cited lines; locate the function, its callers, and the `cash_gl_ids` query. R2 already marks M-01 **Verified at source** .

**Unit test design (requires Python 3.12+ and Django deps):**

- Inter-bank transfer: journal with `Credit Bank A 100` and `Debit Bank B 100`, linked to a `PAYMENT` allocation. Assert eligible cash is `0`, not `100`.
- N+1: use `CaptureQueriesContext` or `assertNumQueries`; compare query count for 1 vs N allocations. Assert constant after hoisting.

**Oracle:** current code returns 100 for the inter-bank case and executes one `BankAccount` query per allocation. If the code has since changed, re-derive the claim from current source.

**If backend deps are unavailable:** source claim **Verified/Reasoned**; runtime claim **Unverifiable** with the unit test commands.

---

### B8. M2 — Stale census and hardcoded paths in migration scripts

**Source checks:**

```bash
rg -n '45/150|48/157' scripts/
rg -n '/home/z/' scripts/apply_p2*.py
sed -n '1,40p' scripts/apply_p243_rung.py
```

**Expected:** `apply_p243_rung.py` asserts census in `{"45/150", "48/157"}` while `v1.2.97+` is `48/158`; `_SANDBOX_PSQL` contains `/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql`. The file header itself says “the census HOLDS at 45/150” and the default path is hardcoded . R2 marks M-02 **Verified at source** .

**Dynamic check (requires PG17):**

```bash
python3 scripts/apply_p243_rung.py --resolve-only
# against a v1.2.101 database:
# execute the census SQL and observe 48/158; confirm exit 1 with CENSUS DRIFT
```

**Also inventory:** which `apply_p244..p295` scripts adopt `_rung_pre_flight`; which pre-P244 scripts lack it. This feeds remediation scope.

**If PG17 is unavailable:** source claim **Verified**; dynamic behavior **Unverifiable**.

---

### B9. M3 — Unpaginated coverage position

**Source check:** inspect `apps/backend/apps/peppol/views.py` for the coverage GET handler; confirm whether it accepts `limit`/`offset` and whether the service slices. Compare with `PeppolTransmissionLogView`, which already has the additive pagination contract with `parse_limit_offset`, `page_envelope`, and an `id` tiebreaker .

**Commands:**

```bash
rg -n "parse_limit_offset|limit|offset" apps/backend/apps/peppol/views.py
rg -n "coverage_position" apps/backend/apps/peppol/views.py
```

**Benchmark design (requires PG17):** seed 1k, 10k, 50k coverage rows for one return; measure response time, payload size, memory. R2 cites 3.67s at 10k and marks M-03 **Reasoned** ; reproduce or supersede, do not repeat as measured unless executed.

**If PG17 is unavailable:** source claim **Reasoned**; runtime claim **Unverifiable** with the benchmark harness.

---

### B10. M4 — Dashboard threshold indicator is non-statutory

**Source check:** `apps/backend/apps/reporting/services/dashboard_service.py`; find `rolling_sales_non_statutory` and the computation window. Confirm the label honestly identifies the indicator as non-statutory and that no IRAS calendar-year retrospective + prospective S$1M threshold monitor exists. R2 marks M-04 **Verified live** .

**Live probe (if fetch/auth available):** GET the dashboard as an authorised sandbox user; confirm the label. Do not use production demo credentials without explicit authorisation.

**Disposition:** primarily a product/regulatory gap. Validate the honesty of the label and the absence of statutory monitoring; do not inflate it into a code defect unless the UI/API presents it as a statutory verdict.

---

### B11. M5 — Populated multi-rung upgrade parity

**Status: Unverifiable without Docker + PG17.** Do not infer parity from the 48/158 census. R2 explicitly marks M-05 **Unverifiable** .

**Required harness (daemon-equipped host):**

1. Start `docker/docker-compose-z-dev-sandbox.yml` with a disposable volume.
2. Load a v1.2.89-era schema or restore a populated snapshot at that rung.
3. Apply each rung in sequence to v1.2.101, capturing exit codes and catalog state.
4. Capture both fresh v1.2.101 and upgraded v1.2.101 catalogs.
5. Diff schemas/tables/views/columns/defaults/generated expressions; CHECK/FK/UNIQUE definitions and validation state; indexes and predicates; trigger definitions and function bodies; RLS enabled/forced flags and full policy expressions; role privileges; SECURITY DEFINER owners, `search_path`, and EXECUTE grants; schema rung version/checksum/applied-by.
6. Run negative app-role probes: cross-tenant reads/writes, journal imbalance, posting lineage forgery, immutable return mutation, source-row delete vs manual-evidence delete, unauthorised purge GUC, duplicate recovery completion, organisation deletion with payments.
7. Test interrupted apply/replay and an already-ahead pair.

**Oracle:** any catalog or behavior difference between fresh and upgraded paths is a finding; absence of a run is **not** evidence of parity.

---

### B12. M6 — Unprotected `main`, early-grant regression, commit hygiene

**GitHub API (requires `gh` auth):**

```bash
gh api repos/nordeim/ledgersg/branches/main/protection || true
gh api repos/nordeim/ledgersg/branches/main
```

**Git history (requires clone):**

```bash
git log --oneline --stat a475d0c4^..2a09a999
git show --stat a475d0c4
git show --stat 4862665f
git diff c76a6b50..2a09a999 -- apps/backend/database_schema.sql
git ls-files | rg '\.gz$|docker/logs|z_sandbox_auto-logout_fix'
```

**Checks:** confirm the early `GRANT SELECT ON core.app_user` was added before role creation and reverted; confirm `HEAD` has no net early grant; confirm `main` protection is absent or missing required checks; confirm binary/log artifacts and whether any secret-bearing file remains. **Do not reproduce secret values**; detect presence with `git grep -l` and report redacted.

**Oracle:** `404 Branch not protected` and the add/revert patch sequence confirm the finding. R2 marks M-06 **Verified at source** and reports `main` `protected: false` . If protection has since been enabled, record the new configuration and reclassify.

**If GitHub API is unavailable:** rely on R2’s observation as **Verified by prior execution**; do not claim re-verification.

---

### B13. M7 — S-L2 replay sweep and `sid` truthiness asymmetry

**Source checks:**

```bash
rg -n "if not sid|sid is not None|replay|sweep" \
  apps/backend/apps/core/services/auth_service.py \
  apps/backend/apps/core/services/mfa_service.py
```

**Anchor:** `auth_service.py` uses `if sid is not None:` and explains that a presented falsy `sid` (empty string / int-0) is a real lineage claim whose fence row the logout writes; the pre-P292 falsy gate never read it . R2 reports `mfa_service.py:1027` uses `if not sid:` and marks M-07 **Reasoned** .

**Unit test design (requires backend deps):** call the step-up path with `sid=None`, `sid=""`, and a valid `uuid4().hex`; assert fail-closed behavior for both falsy forms. Assess whether a bounded 3-pass sweep without an advisory lock can leave a replay window under concurrency; if a race test is feasible, run two connections; otherwise label **Reasoned**.

**Oracle:** predicate asymmetry confirmed at source; exploitability depends on whether any path can mint `sid=""`. Report as defense-in-depth unless a reachable falsy-`sid` path is demonstrated. The fix is to align the `mfa_service` predicate with `auth_service`’s `is not None` fence.

---

### B14. M8 — Deployment provenance and public health detail

**Live:**

```bash
curl -sS https://ledgersg-api.jesspete.shop/health/ | python3 -m json.tool
curl -sS https://ledgersg-api.jesspete.shop/api/v1/health/ | python3 -m json.tool
```

**Source:** `config/urls.py` `_build_provenance()` adds `build_sha` only when `LEDGERSG_BUILD_SHA` is set; the ungated public body carries the 8-char short form and the detail-gated body carries the full SHA . R2 reports the live health body has `version: "1.0.0"` with `build_sha` absent and `HEALTH_DETAIL_TOKEN` unset .

**Oracle:** absence of `build_sha` and presence of internal telemetry confirms regression. If fixed, verify authenticated readiness detail exposes schema rung and build identity without leaking internals publicly.

---

### B15. M9 — WebAuthn localhost defaults in external recipe

**Compose resolution (requires Docker or `docker compose config`):**

```bash
cd docker
Z_SANDBOX_WEBAUTHN_RP_ID= Z_SANDBOX_WEBAUTHN_ORIGIN= \
  docker compose -f docker-compose-z-dev-sandbox.yml config | \
  rg -n "WEBAUTHN_RP_ID|WEBAUTHN_ORIGIN"
```

**Expected:** defaults resolve to `localhost` / `http://localhost:3000` unless explicitly overridden. Inspect the external restart commands in `docs/z_sandbox_auto-logout_fix.md` and the deployment procedure to see whether WebAuthn overrides are in the minimal required list.

**Live probe:** the WebAuthn `passwordless/begin` response should show `rpId: "localhost"` (as in H1). If the mirror has been hardened, verify the public hostname appears and that a real browser passkey ceremony succeeds. If no browser is available, mark ceremony **Unverifiable**.

**Fix validation proposal:** a startup check that refuses to boot when a non-loopback hostname is combined with localhost WebAuthn RP settings; test both failure and success paths.

---

## 3. Phase C — Live probes (only if fetch succeeds)

Run the unauthenticated probes for H1, M8, M9 and the WebAuthn begin probe. Record status codes, headers, and JSON bodies (redacted). If every fetch fails, do not fabricate a live claim; carry forward R2’s **Verified live** observations as **prior execution, not re-executed**, and state the exact commands a user can run.

**Ethics and safety:** read-only or unauthenticated probes only. Do not use published demo credentials, do not mutate production data, do not print tokens, cookies, secrets, or PII. Do not mint a JWT or test forged-token acceptance.

---

## 4. Phase D — Report generation

### D1. Report identity

Proposed file: `docs/Independent_Code_Review_Audit_Report_<YYYY-MM-DD>_<n>.md`.

Metadata block: report date (UTC), mode, audited repository and SHA, schema version and file size, prior reports reconciled (R1 and R2), live targets and observation timestamps, environment/tool versions, and an explicit statement that no source or production data was modified.

### D2. Required sections

1. **Executive summary** — release verdict, counts by severity, top blockers, and what changed since R1/R2.
2. **Scope, method, and confidence key** — what was read, executed, and not executed, and why.
3. **Findings by severity** — deduplicated, ordered by severity, using the template below.
4. **Validation ledger** — per-finding check, command, result, artifact, timestamp, confidence.
5. **Reconciliation matrix** — every R1/R2 High and Medium ID mapped to Open / Closed / Partially closed / Superseded / Unverifiable, with evidence.
6. **Architecture and control assessment** — authentication/MFA, tenant isolation/RLS, schema/migration integrity, retention/audit, GST/InvoiceNow, frontend supply chain.
7. **Regulatory assessment** — GST F5/F7/F8 arithmetic, InvoiceNow period/applicability/exclusions, with primary-source citations and retrieval dates. State clearly that this is engineering assessment, not tax or legal advice.
8. **Deployment and security posture** — mirror, secrets, health/provenance, WebAuthn, branch protection.
9. **Verification gaps and residual risk** — what remains unexecuted and what would close each gap.
10. **Remediation plan** — sequenced by risk, with acceptance criteria and evidence required for closure.
11. **Appendices** — severity rubric, command index, artifact manifest, redaction statement.

### D3. Finding template

Each finding: ID and title; severity and confidence; location (file path and line range at pinned SHA, commit if relevant); claim/expected control; evidence (command or probe, observed result, artifact reference); impact; root cause; recommended fix; closure evidence required; cross-references to R1/R2 IDs and prior-report disposition.

### D4. Severity rubric

Use the same rubric as R1/R2: **Critical** (security vulnerability, data loss/corruption, production-path crash; blocks release), **High** (wrong behavior in common paths, missing error handling on critical flows, release-blocking control gap), **Medium** (edge-case bug, scale/perf issue, missing test on important logic), **Low** (style/consistency, minor naming, non-critical duplication), **Informational** (suggestion, alternative, verification limitation). Do not inflate a verification limitation into a product defect; do not bury a High under Medium nitpicks.

### D5. Deduplication and reconciliation rules

- One finding per root cause; if R1 and R2 describe the same root cause, emit one finding and list both source IDs.
- If R1 and R2 differ in severity for the same root cause, use the higher severity and explain the difference in evidence terms.
- If a source finding is stale because the code changed at HEAD, mark it **Superseded** with the commit and re-derive the current claim; do not repeat it as open.
- If partially fixed, split the residual into a new finding with its own evidence.
- The reconciliation matrix must account for **every** High and Medium source ID, including duplicates and superseded items.

### D6. Verdict logic

- Any **open High** in a production-relevant path → **NO-GO**.
- Any **Critical** observed (even if out of the requested scope) → **NO-GO** and flag separately.
- Only Medium/Low open, with all High verified closed → **CONDITIONAL GO** with named conditions.
- No open Critical/High and all required dynamic checks executed → **GO** for the stated scope only; never imply legal/tax certification.

### D7. Report QA checklist

- [ ] Every finding has a location at the pinned SHA and at least one evidence artifact.
- [ ] No secret, token, cookie, TOTP seed, recovery code, encryption key, or PII appears in the report.
- [ ] Every “fixed/closed” claim is backed by executed evidence or a source proof, and is labeled.
- [ ] Every unexecuted claim is labeled **Unverifiable** with the exact verifying command.
- [ ] R1/R2 High and Medium IDs all appear in the reconciliation matrix.
- [ ] Severity ordering is by risk, not file order.
- [ ] Live observations carry timestamps and are distinguished from source observations.
- [ ] The report does not present local `FILED`, `iras_confirmation`, `is_configured`, or `DELIVERED` states as IRAS myTax receipts or C5 accreditation.
- [ ] The report states that the public mirror is synthetic/development unless production profile was verified.
- [ ] Findings are separated from unrequested fixes; no silent remediation is included.

---

## 5. Execution sequence and expected disposition

| Step | Findings | Method | Expected confidence here |
|---|---|---|---|
| 1 | H1, H2, M8, M9 | Source at pinned SHA | **Verified at source**; live **Unverifiable** unless fetch succeeds |
| 2 | H3, H4, H5, M1, M2, M3, M4, M7 | Source at pinned SHA | **Verified/Reasoned at source** |
| 3 | H6 | Requires Node/npm | **Verified by prior execution** (R2); not re-executed here |
| 4 | M6 | Requires `gh`/clone | **Verified by prior execution** (R2); not re-executed here |
| 5 | H3, H4, M1, M3, M5, H5, M2 | Requires Docker/PG17/Python 3.12+ | **Unverifiable** here; exact commands provided |
| 6 | H1, M8, M9 | Live probes | **Unverifiable** if fetch fails; commands provided |
| 7 | Report | Markdown generation | Deliverable |

**Key cross-report facts to carry forward, labeled as prior execution where not re-executed:**

- R1’s release decision is **NO-GO** for production, real customer data, statutory reliance, or an un-rehearsed upgrade/restore; it reports 5 High (`LSG-H01`–`LSG-H05`), 3 Medium (`LSG-M01`–`LSG-M03`), and `main` `protected: false` .
- R2’s release verdict is **NO-GO** for production, with **CONDITIONAL GO** for isolated synthetic sandbox demonstration only after revocation of the committed Docker Hub PAT, signing-key rotation, and Cloudflare Access containment; it reports 3 High (`H-01`–`H-03`) and 7 Medium (`M-01`–`M-07`) .
- R2’s own environment was also Python 3.11.2 with no PG17, no Docker, no pytest stack, and no Chromium, so its M-05 is **Unverifiable** and its dynamic claims are limited . This validation plan inherits the same blockers unless a daemon-equipped host is used.

**Final gate for this planning deliverable:** every High and Medium finding from both reports is mapped to a deduplicated ID with a validation method, exact file anchors/commands/oracles, explicit environment blockers, and a report-generation plan with structure, template, rubric, reconciliation rules, verdict logic, and QA gates. No claim of “verified fixed” or “secure” is made without execution; all unexecuted items are labeled **Unverifiable** with the exact commands to close them.

---

# LedgerSG — Independent Audit Report
**Report date (UTC):** 2026-12-24  
**Mode:** C (audit/review) — execution of the supplied validation plan  
**Audited artifact:** `nordeim/ledgersg` @ `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc`  
**Schema baseline:** `apps/backend/database_schema.sql` v1.2.101  
**Live targets observed:** `ledgersg-api.jesspete.shop`, `ledgersg.jesspete.shop`  
**Prior reports reconciled:** `docs/Independent_Code_Review_Audit_Report_2026-12-23_1.md` and `_2.md`  
**Statement:** No repository, deployment, credential, or production-data changes were made. No secrets, tokens, cookies, or PII are reproduced below.

---

## 1. Executive summary

**Release verdict: NO-GO.**

The public mirror is running a development posture, and at least four High findings remain open on the pinned artifact:

| Severity | Open | Unverifiable | Superseded / Closed |
|---|---:|---:|---:|
| High | 4 (H1, H2, H3, H4) | 1 (H6) | 1 (H5) |
| Medium | 6 (M2, M3, M4, M6, M8, M9) | 1 (M5) | 2 (M1, M7) |

Top blockers:

1. **H1 — Public mirror serves the development profile.** Live probes confirm plain HTTP returns 200, Django admin login is exposed, and `/health/` discloses `audit_emit` and `breach_corpus` while omitting `build_sha`. Source confirms `DEBUG=True`, non-secure cookies, and `next dev`.
2. **H2 — Development keys are hardcoded, and the production denylist is incomplete.** The development profile contains literal throwaway keys; the production boot gate rejects the `django-insecure` development key by prefix, but does **not** reject the runner’s published default key.
3. **H3 — InvoiceNow coverage period membership still uses the F5 tax-point basis.** `build_coverage_ledger` and `count_unmaterialised_source_documents` select on `COALESCE(tax_point_date, issue_date)`; no InvoiceNow-specific transaction date exists at this SHA.
4. **H4 — Applicability cohorts and exclusion states remain absent; `ME` still maps to `ZERO_RATED`.** The Organisation model has no mandate/cohort fields, and the coverage classifier maps `ME` into the zero-rated family. The specific reverse-charge “standard-rated” sub-claim is **not reproduced** at this SHA for `supply_class=IMPORTED_SERVICE`, which now maps to `ZERO_RATED`.

The live mirror cannot be tied to the audited SHA because `/health/` omits `build_sha`; the pinned-source findings are therefore the authoritative engineering findings, while live observations establish deployment posture.

---

## 2. Scope, method, and confidence key

**In scope:** the High and Medium findings in the supplied plan, deduplicated by root cause. Report 2’s Critical items (committed Docker Hub PAT and signing-key exposure) are referenced only as context and were **not** validated or re-scored.

**Method:** source inspection at the pinned SHA, unauthenticated live HTTP probes, and GitHub API checks. No Docker, PostgreSQL 17, npm, browser passkey ceremony, or restore drill was executed in this environment.

**Confidence labels:**

- **Verified** — observed by executed probe or exact source inspection at the pinned SHA.
- **Reasoned** — inferred from source/configuration; runtime branch not executed.
- **Assumed** — stated precondition.
- **Unverifiable** — environment or missing prerequisite prevented execution; the exact verifying step is stated.

**Verification ledger** is embedded per finding and summarised in §4.

---

## 3. Findings

### H1 — Public mirror serves the development profile
**Severity:** High  
**Confidence:** **Verified** (live probes + source)  
**Location:** `docker/docker-compose-z-dev-sandbox.yml:28-29,51-53,158`; `apps/backend/config/settings/development.py:14-24,163-164`; live endpoints  
**Claim / expected control:** a public deployment should run `config.settings.production`, a production Next build, disabled admin, enforcing CSP, HTTPS redirect, and `Secure` cookies.

**Evidence:**

- `http://ledgersg-api.jesspete.shop/health/` returned HTTP 200 with the same JSON as HTTPS, including `audit_emit` and `breach_corpus`. No `build_sha` field was present. 
- `https://ledgersg-api.jesspete.shop/admin/login/` returned the Django administration login page. 
- `https://ledgersg-api.jesspete.shop/health/` and `/api/v1/health/` both exposed `audit_emit` counters and `breach_corpus` state. 
- Compose sets `DJANGO_SETTINGS_MODULE: config.settings.development` and the web service runs `npx next dev`. 
- `development.py` sets `DEBUG = True`, `SECURE_SSL_REDIRECT = False`, `SESSION_COOKIE_SECURE = False`, and `CSRF_COOKIE_SECURE = False`. 
- Compose defaults `WEBAUTHN_RP_ID` to `localhost` and `WEBAUTHN_ORIGIN` to `http://localhost:3000`. 

**Impact:** Public exposure of debug behaviour, admin surface, internal health telemetry, non-secure cookies, and localhost-bound WebAuthn. A passkey ceremony on the public hostname is not expected to work with the default RP ID.  
**Root cause:** the public mirror deploys the development compose/profile rather than the production profile.  
**Recommended fix:** cut the public surface over to `config.settings.production`, a production Next build, admin disabled, `Secure` cookies, HTTPS redirect, and explicit public WebAuthn RP ID/origin. Add a boot refusal when a non-loopback hostname is combined with localhost WebAuthn defaults.  
**Closure evidence required:** re-run the unauthenticated probes above and confirm: plain HTTP does not serve the app; `/admin/login/` is 404/disabled; `/health/` exposes only the documented reduced body and includes `build_sha`; WebAuthn `begin` returns the public `rpId`; response cookies carry `Secure`.  
**Cross-references:** R1 `LSG-H01`; R2 `H-01`.

---

### H2 — Development keys hardcoded; production denylist incomplete
**Severity:** High  
**Confidence:** **Verified** (source predicate test; no token minting performed)  
**Location:** `apps/backend/config/settings/development.py:14-24`; `apps/backend/config/settings/production.py:31-37`; `docker/run_z_sandbox_tests.sh:45`  
**Claim / expected control:** no published/default key should be usable in production; development keys should be clearly throwaway and never accepted by production.

**Evidence:**

- `development.py` contains literal `SECRET_KEY`, `AP_ENCRYPTION_KEY`, and `MFA_ENCRYPTION_KEY` values. The `SECRET_KEY` begins with `django-insecure`; values are intentionally redacted here. 
- `production.py` rejects only two older defaults, keys shorter than 50 characters, or keys starting with `django-insecure`. 
- The runner default key is `ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef` (length ≥ 50, no `django-insecure` prefix). 

**Predicate result:**

| Candidate | Rejected by production gate? | Basis |
|---|---|---|
| `development.py` key | **Yes** | starts with `django-insecure` |
| runner default key | **No** | not in the two-item set, length ≥ 50, no insecure prefix |

**Impact:** The development key is rejected by production, but the runner default would pass the production boot gate. Any deployment that sets the runner default as `SECRET_KEY` would start with a publicly known key that signs HS256 JWTs. The development profile itself also ships known encryption keys, which is acceptable only if it can never be exposed publicly — H1 shows it is exposed.  
**Root cause:** the denylist is a small literal set rather than a fail-closed requirement for operator-supplied high-entropy secrets; development keys are hardcoded rather than generated/loaded from a non-committed dev file.  
**Recommended fix:** remove the runner default key from the accepted set; require production `SECRET_KEY` to be operator-supplied and not present in a published denylist of all documented dev defaults. For the dev profile, generate a per-environment key or load it from an ignored `.env`, and never reuse it in production.  
**Closure evidence required:** a production boot test that exercises the runner default and each published dev candidate and refuses to start; a production boot test with a high-entropy operator key that starts.  
**Cross-references:** R1 `LSG-H02`; R2 `C-02` context (not re-scored).

---

### H3 — InvoiceNow period membership uses F5 tax-point basis
**Severity:** High  
**Confidence:** **Verified** (source); runtime scenario **Unverifiable** (no PG17/Docker execution)  
**Location:** `apps/backend/apps/peppol/services/coverage_service.py:204-216, 345-362`  
**Claim / expected control:** InvoiceNow coverage membership should use the InvoiceNow transaction date, not the F5 tax-point date.

**Evidence:**

- `build_coverage_ledger` defines `period_basis` over `tax_point_date` in the period, or `tax_point_date IS NULL` with `issue_date` in the period. The comment explicitly ties this to the F5 computation gate. 
- `count_unmaterialised_source_documents` repeats the same `period_basis`. 
- No `coverage_transaction_date` field was found in the inspected coverage service. The plan’s static search target is absent from the current service.

**Impact:** A document whose tax point moves into a later period is materialised in the later InvoiceNow coverage period even if its InvoiceNow transaction date (issuance date) belongs to the earlier period. The coverage ledger reconciles to the F5 return rather than to the InvoiceNow period rule.  
**Root cause:** membership is deliberately keyed to the F5 tax-point basis; no separate InvoiceNow transaction-date field or rule exists.  
**Recommended fix:** introduce an explicit InvoiceNow transaction-date basis for coverage membership, or an effective-dated mapping from the statutory rule to the field used. Add scenario tests for adjacent-quarter, early-payment-before-issue, credit-note, and missing-posting-date cases.  
**Closure evidence required:** the local Docker/PG17 scenario tests described in the plan; assert a Q1-issued invoice with a Q2 tax point appears in Q1 coverage. The test has not been executed here.  
**Cross-references:** R1 `LSG-H03`; R2 `H-02` part 1.

---

### H4 — InvoiceNow applicability cohorts and exclusion states are not first-class; `ME` maps to `ZERO_RATED`
**Severity:** High  
**Confidence:** **Verified** for the `ME` mapping and cohort absence; **Unverifiable** for the reverse-charge runtime path; the “standard-rated” sub-claim is **not reproduced** at this SHA for `supply_class=IMPORTED_SERVICE`  
**Location:** `apps/backend/apps/core/models/organisation.py:25-39`; `apps/backend/apps/peppol/services/coverage_service.py:127,136-178`  
**Claim / expected control:** effective-dated per-organisation mandate cohorts and transaction-level `NOT_REQUIRED` / `EXCLUDED_BUSINESS` / `NOT_YET_MANDATED` states should exist; `ME` should not be reported as zero-rated; reverse-charge purchases should not be reported as standard-rated.

**Evidence:**

- `Organisation` exposes GST registration regime (`NONE`, `DOMESTIC`, `RC`, `OVR`), registration date, and Peppol configuration, but no mandate cohort or effective-dated applicability fields. 
- `_component_amounts` places `ME` in the `ZR` family. 
- `_supply_type` maps `ME` to the zero-rated family via the `ZR` component. 
- `_supply_type` maps `supply_class` in `IMPORTED_SERVICE`, `IMPORTED_LVG`, `REMOTE_SERVICE`, `LVG` to `ZERO_RATED`.  Therefore the specific claim that an `IMPORTED_SERVICE` purchase materialises as `STANDARD_RATED` is **not reproduced** at this SHA for that supply-class path. Line-level `RS` tax-code behaviour was not executed and remains Unverifiable.

**Impact:** An organisation’s InvoiceNow obligation cannot be evaluated per effective-dated cohort; `ME` supplies are classified as zero-rated; exclusion states are only partially represented by automatic `OUT_OF_SCOPE` rows. The reverse-charge classification claim is at least partially superseded by current code.  
**Root cause:** the coverage classifier’s vocabulary has no first-class applicability/exclusion state model, and the Organisation model has no cohort dimension.  
**Recommended fix:** add effective-dated mandate cohort fields and a transaction-level applicability state; separate the `ME` mapping from the zero-rated family; validate reverse-charge tax-code paths with a local E2E fixture.  
**Closure evidence required:** source proof that `ME` no longer maps to `ZERO_RATED`; an E2E test for `IMPORTED_SERVICE` + `RS` showing the intended treatment; cohort fixtures for the phased mandate schedule.  
**Cross-references:** R1 `LSG-H04`; R2 `H-02` part 2.

---

### H5 — `pg_dumpall` replay runbook
**Severity:** High in the source plan; **Superseded/Unverifiable** at the pinned SHA  
**Confidence:** **Unverifiable** (the cited instruction was not found)  
**Location:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` (current document has 17 sections; the plan cites §20 and Appendix C)  
**Evidence:** No `pg_dumpall` occurrence was found in the current procedure; the document’s section list runs to §17.  The plan’s cited §20/Appendix C do not exist in the version at this SHA.  
**Impact:** If the runbook no longer contains the instruction, the finding is not open against this artifact. If the instruction lives in another document, the current plan did not identify it.  
**Root cause / disposition:** documentation drift between the prior report’s citation and the current runbook.  
**Recommended fix:** locate the current backup/restore instruction; if absent, add a fail-closed restore procedure with `ON_ERROR_STOP`, drop/recreate, and post-restore catalog checks.  
**Closure evidence required:** a disposable-cluster drill as described in the plan. **Not executed here.**  
**Cross-references:** R1 `LSG-H05`.

---

### H6 — npm audit High advisories
**Severity:** High in the source plan  
**Confidence:** **Unverifiable** (npm audit was not executed; advisory IDs were independently confirmed to exist)  
**Location:** `apps/web/package.json`; `apps/web/package-lock.json`  
**Evidence:** The advisory records exist: `GHSA-mc5p-3gj7-h877` affects `es-toolkit` through 1.53.0, fixed in 1.53.1; `GHSA-wp8c-jm64-5g84` affects `parse5` `>=7.0.0, <8.1.1`.  `package.json` does not declare either package directly; they would be transitive.  The installed lockfile versions were not extracted in this environment.  
**Impact:** If the installed transitive versions are within the affected ranges, the web build has two High advisories. This is not established here.  
**Recommended fix:** run `npm ci`, `npm audit --json`, and `npm ls es-toolkit parse5`; if affected, apply the patched versions on a scratch branch and re-run typecheck/lint/build/vitest.  
**Closure evidence required:** the npm audit output and a clean post-fix audit. **Not executed here.**  
**Cross-references:** R2 `H-03`.

---

### M1 — `_journal_cash_magnitude()` netting and N+1
**Severity:** Medium in the source plan; **Superseded/Unverifiable** at this SHA  
**Confidence:** **Unverifiable** (the cited function was not found in the pinned tree)  
**Location:** the plan cites `apps/backend/apps/core/services/return_service.py`; that file is not present at this SHA. The current GST return service is `apps/backend/apps/gst/services/return_service.py`, and `_journal_cash_magnitude` was not found there.  
**Evidence:** The current GST return service imports `BankAccount` but exposes no `_journal_cash_magnitude` or `cash_gl_ids` function.   
**Disposition:** the finding cannot be confirmed against the cited artifact. Either the function was removed/refactored, or the report cited a pre-refactor path.  
**Recommended fix / verification:** if the netting logic still exists under another name, add the inter-bank transfer unit test and `assertNumQueries` constant-query test. **Not executed here.**  
**Cross-references:** R2 `M-01`.

---

### M2 — Stale census and hardcoded paths in migration scripts
**Severity:** Medium  
**Confidence:** **Verified** (source)  
**Location:** `scripts/apply_p243_rung.py:26-27,87-91`  
**Evidence:**

- `_SANDBOX_PSQL` contains `/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql`. 
- The census guard accepts only `{"45/150", "48/157"}` and exits on anything else. 

**Impact:** The pre-P244 script hardcodes a sandbox path; on a current v1.2.101 database the census is expected to read `48/158`, which the script treats as drift. This blocks or misreports upgrades on non-sandbox hosts.  
**Root cause:** path portability was only partially applied; the census allow-list was not updated for later rungs.  
**Recommended fix:** replace the hardcoded path with `PG_BIN`/`shutil.which`, as the script already partially does; make the census check era-aware or read the expected census from the schema/rung registry.  
**Closure evidence required:** `python3 scripts/apply_p243_rung.py --resolve-only` on a non-sandbox host; a run against a v1.2.101 database that exits 0 or reports the intended era-aware result.  
**Cross-references:** R2 `M-02`.

---

### M3 — Coverage position response is unpaginated
**Severity:** Medium  
**Confidence:** **Verified** (source); benchmark **Unverifiable**  
**Location:** `apps/backend/apps/peppol/views.py:157-200`; `coverage_service.py` `coverage_position`  
**Evidence:** `InvoiceNowCoverageView.get` calls `coverage_position(org, gst_return)` and returns the full `position`; no `parse_limit_offset` or slicing is applied. The sibling `PeppolTransmissionLogView` has the additive pagination contract.   
**Impact:** A period with a large coverage ledger returns the full row set in one response, with payload and response-time growth proportional to document count.  
**Root cause:** the coverage GET predates or was omitted from the pagination rollout.  
**Recommended fix:** add `limit`/`offset` to the coverage GET with an additive envelope, preserving the current no-limit shape for existing callers.  
**Closure evidence required:** a seeded 10k-row benchmark with and without pagination. **Not executed here.**  
**Cross-references:** R2 `M-03`.

---

### M4 — Dashboard threshold indicator is non-statutory
**Severity:** Medium in the source plan; **Verified open as a product/regulatory gap, label is honest**  
**Confidence:** **Verified** (source)  
**Location:** `apps/backend/apps/reporting/services/dashboard_service.py:110-117`  
**Evidence:** The response explicitly labels the basis `"gst_threshold_basis": "rolling_sales_non_statutory"` and comments that this is the rolling-12-month sales trend, not the IRAS statutory taxable-turnover determination.  No statutory calendar-year retrospective/prospective monitor was found in the inspected service.  
**Impact:** The UI/API does not misrepresent the indicator as a statutory verdict, but the product still lacks the statutory threshold monitor. This is primarily a product/regulatory gap, not a misleading-code defect.  
**Root cause:** the statutory monitor was intentionally deferred; the label is the honesty mitigation.  
**Recommended fix:** retain the honest label; add the statutory monitor as a separate service with explicit evidence provenance.  
**Closure evidence required:** a product decision and statutory monitor tests. **Not executed here.**  
**Cross-references:** R2 `M-04`.

---

### M5 — Populated multi-rung upgrade parity
**Severity:** Medium  
**Confidence:** **Unverifiable** (no Docker/PG17 execution)  
**Location:** upgrade path v1.2.89 → v1.2.101  
**Evidence:** The plan’s required harness was not executed. The 48/158 census is not evidence of catalog parity.  
**Impact / residual risk:** fresh-path and upgraded-path catalogs may diverge in constraints, triggers, RLS, grants, or rung metadata. The absence of a run is not evidence of parity.  
**Recommended fix / verification:** execute the plan’s upgrade harness and catalog diff, including negative app-role probes and interrupted-apply cases. **Not executed here.**  
**Cross-references:** R2 `M-05`.

---

### M6 — Unprotected `main`; commit hygiene
**Severity:** Medium  
**Confidence:** **Verified** (GitHub API)  
**Location:** `main` branch protection  
**Evidence:** The branch API reports `"protected": false` and `"protection": {"enabled": false, ...}`.   
**Impact:** `main` can receive direct pushes without required checks or review. The plan’s history checks (early grant regression, binary/log artifacts) were not fully executed in this environment.  
**Root cause:** branch protection is disabled.  
**Recommended fix:** enable branch protection with required status checks and review; audit the history for the early-grant regression and binary/log artifacts.  
**Closure evidence required:** `gh api repos/nordeim/ledgersg/branches/main/protection` returning an enabled configuration.  
**Cross-references:** R1 `LSG-M01`; R2 `M-06`.

---

### M7 — S-L2 replay sweep and `sid` truthiness asymmetry
**Severity:** Medium in the source plan; **Closed/Superseded** at this SHA  
**Confidence:** **Verified** (source)  
**Location:** `apps/backend/apps/core/services/auth_service.py:311-316`  
**Evidence:** The refresh path now reads `sid = refresh.get("sid")` and gates on `if sid is not None`, explicitly documenting that a presented falsy `sid` is a real lineage claim and that only a missing key keeps stock semantics.  No `sid` truthiness gate was found in the inspected `mfa_service.py` region.  
**Disposition:** the asymmetry described by the source report is not present in the inspected auth path. The concurrency/replay-sweep race was not dynamically tested.  
**Recommended fix / verification:** if a bounded sweep without advisory lock remains, add a two-connection race test; otherwise close as source-verified. **Not executed here.**  
**Cross-references:** R2 `M-07`.

---

### M8 — Deployment provenance and public health detail
**Severity:** Medium  
**Confidence:** **Verified** (live)  
**Location:** live `/health/` and `/api/v1/health/`  
**Evidence:** Both endpoints expose `audit_emit` and `breach_corpus` and omit `build_sha`.  Compose documents `LEDGERSG_BUILD_SHA` as the provenance source when set.   
**Impact:** The public cannot verify which commit is deployed; internal telemetry is disclosed. This directly compounds H1.  
**Root cause:** the mirror runs without `Z_SANDBOX_BUILD_SHA` and without the health-detail token gate.  
**Recommended fix:** set `Z_SANDBOX_BUILD_SHA` at deploy time and set `HEALTH_DETAIL_TOKEN` so the public body shrinks to the documented reduced shape.  
**Closure evidence required:** a live `/health/` response containing `build_sha` and not containing `audit_emit`/`breach_corpus` in the unauthenticated body.  
**Cross-references:** R1 `LSG-M02`.

---

### M9 — External deployment recipe leaves WebAuthn at localhost defaults
**Severity:** Medium  
**Confidence:** **Verified** (source); passkey ceremony **Unverifiable**  
**Location:** `docker/docker-compose-z-dev-sandbox.yml:49-53`; external restart docs referenced by the plan  
**Evidence:** The compose defaults resolve `WEBAUTHN_RP_ID=localhost` and `WEBAUTHN_ORIGIN=http://localhost:3000` unless explicitly overridden.  The public mirror’s live WebAuthn `begin` endpoint could not be fetched in this environment, so the actual `rpId` was not observed.  
**Impact:** A public hostname deployment that omits the WebAuthn overrides will fail passkey ceremonies; the mirror’s external recipe does not make the override mandatory.  
**Root cause:** the defaults are loopback-safe but not deployment-safe; the external recipe treats the overrides as optional.  
**Recommended fix:** add a startup check that refuses to boot when a non-loopback hostname is combined with localhost WebAuthn RP settings; document the override in the minimal external recipe.  
**Closure evidence required:** a live `passwordless/begin` response showing the public `rpId`, and a successful browser passkey ceremony. **Not executed here.**  
**Cross-references:** R1 `LSG-M03`.

---

## 4. Validation ledger

| Finding | Check | Method | Result | Confidence |
|---|---|---|---|---|
| H1 | Plain HTTP, admin, health detail, dev settings | Live GET + source | Plain HTTP 200; admin login exposed; `audit_emit`/`breach_corpus` exposed; `DEBUG=True`; `next dev` | Verified |
| H2 | Dev keys and denylist predicate | Source + predicate evaluation | Dev key rejected by prefix; runner default **not rejected** | Verified |
| H3 | Period basis and transaction-date field | Source search | `period_basis` uses `tax_point_date`/`issue_date`; no `coverage_transaction_date` | Verified (source) |
| H4 | Cohort fields, `ME` mapping, RC mapping | Source | No cohort fields; `ME` → `ZERO_RATED`; `IMPORTED_SERVICE` → `ZERO_RATED` | Verified (source); runtime Unverifiable |
| H5 | `pg_dumpall` instruction | Document search | Not found in current 17-section procedure | Unverifiable / Superseded |
| H6 | npm advisories | External advisory lookup; npm not run | Advisory IDs exist; installed versions not extracted | Unverifiable |
| M1 | `_journal_cash_magnitude` | Source search | Function absent from cited/current paths | Unverifiable / Superseded |
| M2 | Hardcoded path and census guard | Source | `/home/z/...` path; guard only `45/150`, `48/157` | Verified |
| M3 | Coverage GET pagination | Source | No limit/offset on coverage GET | Verified (source); benchmark Unverifiable |
| M4 | Dashboard basis label | Source | Label `rolling_sales_non_statutory` present | Verified |
| M5 | Upgrade parity | Not run | No Docker/PG17 execution | Unverifiable |
| M6 | Branch protection | GitHub API | `protected: false`; protection disabled | Verified |
| M7 | `sid` truthiness | Source | `if sid is not None` in auth service | Verified (closed at source) |
| M8 | Health provenance | Live GET | No `build_sha`; telemetry exposed | Verified |
| M9 | WebAuthn defaults | Compose source | Defaults resolve to localhost | Verified (source); ceremony Unverifiable |

---

## 5. Reconciliation matrix

| Source ID | Current ID | Disposition | Evidence basis |
|---|---|---|---|
| R1 `LSG-H01` | H1 | **Open** | Live dev posture |
| R1 `LSG-H02` | H2 | **Open** | Source denylist gap |
| R1 `LSG-H03` | H3 | **Open** | Source period basis |
| R1 `LSG-H04` | H4 | **Open (partial)** | `ME` mapping and cohort gap; RC sub-claim not reproduced |
| R1 `LSG-H05` | H5 | **Superseded / Unverifiable** | Cited instruction not found in current runbook |
| R1 `LSG-M01` | M6 | **Open** | Branch protection disabled |
| R1 `LSG-M02` | M8 | **Open** | Health provenance gap |
| R1 `LSG-M03` | M9 | **Open** | Localhost WebAuthn defaults |
| R2 `H-01` | H1 | **Open** | Same root cause as R1 |
| R2 `C-02` | H2 | **Context only** | Critical item not re-scored |
| R2 `H-02` part 1 | H3 | **Open** | Same root cause as R1 |
| R2 `H-02` part 2 | H4 | **Open (partial)** | Same root cause as R1; RC sub-claim superseded |
| R2 `H-03` | H6 | **Unverifiable** | Advisory IDs exist; npm not executed |
| R2 `M-01` | M1 | **Superseded / Unverifiable** | Function absent at pinned tree |
| R2 `M-02` | M2 | **Open** | Source confirmed |
| R2 `M-03` | M3 | **Open** | Source confirmed |
| R2 `M-04` | M4 | **Open (product gap)** | Honest label; statutory monitor absent |
| R2 `M-05` | M5 | **Unverifiable** | Dynamic harness not run |
| R2 `M-06` | M6 | **Open** | Branch protection disabled |
| R2 `M-07` | M7 | **Closed / Superseded** | Auth path uses `sid is not None` |
| R2 `M-08` | — | Covered by M8 | Same provenance/health root cause |

---

## 6. Architecture and control assessment

**Authentication / MFA.** The MFA service uses `pyotp`, a persisted anti-replay counter, device-scoped lockout, and a unified ±1-step tolerance. The refresh path’s `sid` handling is now fail-closed for presented falsy values. The public mirror’s admin login and development cookies are the dominant authentication-posture issue (H1).

**Tenant isolation / RLS.** The schema declares shared-schema multi-tenancy with RLS. The upgrade-parity harness was not run, so fresh-vs-upgraded RLS policy parity remains unverified (M5). The current source includes RLS-aware `set_config` seams in the auth/MFA paths.

**Schema / migration integrity.** The pinned schema is v1.2.101. The `apply_p243_rung.py` script still hardcodes a sandbox path and an era-specific census allow-list (M2). Multi-rung upgrade parity is unverified (M5).

**Retention / audit.** The health endpoint exposes audit-emit counters publicly (H1/M8). No retention or purge defect was validated in this pass.

**GST / InvoiceNow.** The coverage service reconciles to the F5 tax-point basis (H3), classifies `ME` as zero-rated (H4), and lacks mandate-cohort fields (H4). The dashboard threshold label is honestly non-statutory (M4).

**Frontend supply chain.** The web package depends on Next 16.4.6 and a large dependency tree. The two High advisory IDs are confirmed to exist; installed versions were not verified (H6).

---

## 7. Regulatory assessment (engineering only)

This is an engineering assessment, **not tax or legal advice**.

- **InvoiceNow period rule:** the coverage ledger’s membership basis is the F5 tax-point basis, not the InvoiceNow transaction date (H3). The plan’s statutory premise is that an invoiced supply’s InvoiceNow transaction date is the document issuance date. The code does not implement that separate basis.
- **Applicability:** the Organisation model has no effective-dated mandate cohort, and coverage rows have no first-class `NOT_REQUIRED` / `EXCLUDED_BUSINESS` / `NOT_YET_MANDATED` states (H4). This prevents a per-organisation, per-period applicability determination.
- **`ME` treatment:** `ME` is grouped with `ZR`/`ZP` in the zero-rated family (H4). Whether that is statutorily correct was not re-adjudicated here; the engineering finding is that the classifier does not distinguish the `ME` identity from zero-rated.
- **Reverse charge:** the `supply_class=IMPORTED_SERVICE` path now maps to `ZERO_RATED` at this SHA (H4). The source report’s “standard-rated” claim was not reproduced for that path; line-level `RS` behaviour was not executed.

No IRAS primary-source retrieval was performed in this environment; any tax-owner ruling should be re-checked against the current IRAS guidance before remediation is finalised.

---

## 8. Deployment and security posture

- **Mirror profile:** development settings, Django admin reachable, plain HTTP serving, non-secure cookies, `next dev` (H1). **Verified.**
- **Health/provenance:** public health exposes internal telemetry and omits `build_sha` (H1/M8). **Verified.**
- **WebAuthn:** compose defaults to localhost RP ID/origin (M9). **Verified at source; live ceremony unverified.**
- **Secrets:** development keys are hardcoded; production denylist does not reject the runner default (H2). **Verified at source.**
- **Branch protection:** `main` is unprotected (M6). **Verified.**
- **Frontend advisories:** advisory IDs exist; installed versions not verified (H6). **Unverifiable.**

The live mirror cannot be tied to the audited SHA because `build_sha` is absent. Until that is fixed, live probes establish posture but not artifact identity.

---

## 9. Verification gaps and residual risk

| Gap | Why unverified | Exact verification step |
|---|---|---|
| H3 InvoiceNow scenario | No Docker/PG17 execution | Run the plan’s Q1/Q2 scenario tests in the dev compose stack |
| H4 reverse-charge E2E | No local E2E execution | Create `IMPORTED_SERVICE` + `RS` purchase in Docker; assert coverage `supply_type` |
| H5 restore drill | Instruction not found; no disposable cluster | Locate current runbook; execute the sentinel/replay drill |
| H6 npm audit | npm not run | `cd apps/web && npm ci && npm audit --json && npm ls es-toolkit parse5` |
| M1 netting/N+1 | Function absent at pinned tree | Re-locate the current implementation; add inter-bank and `assertNumQueries` tests |
| M3 benchmark | No seeded PG17 | Seed 1k/10k/50k coverage rows; measure latency and payload |
| M5 upgrade parity | No Docker/PG17 | Execute the v1.2.89→v1.2.101 catalog diff and negative probes |
| M9 passkey ceremony | No browser | Run a real passkey ceremony against the public hostname |

---

## 10. Remediation plan (risk-ordered)

1. **Cut the public mirror to production posture (H1, M8).** Use `config.settings.production`, production Next build, admin disabled, HTTPS redirect, `Secure` cookies, `HEALTH_DETAIL_TOKEN`, and `Z_SANDBOX_BUILD_SHA`. Closure: live probes and `build_sha` present.
2. **Close the key/denylist gap (H2).** Remove the runner default from accepted production keys; require operator-supplied secrets; generate or ignore dev keys. Closure: boot tests for rejected candidates and accepted high-entropy key.
3. **Add an InvoiceNow transaction-date basis (H3).** Separate coverage membership from the F5 tax-point basis; add scenario tests. Closure: Q1/Q2 scenario tests.
4. **Add applicability cohorts and exclusion states (H4).** Add effective-dated Organisation cohort fields and transaction-level applicability; re-adjudicate `ME` and reverse-charge mappings. Closure: cohort fixtures and E2E tests.
5. **Fix migration-script portability and census guard (M2).** Remove the hardcoded path and era-stale allow-list. Closure: non-sandbox `--resolve-only` and v1.2.101 census run.
6. **Paginate coverage position (M3).** Add additive `limit`/`offset`. Closure: 10k-row benchmark.
7. **Enable branch protection (M6).** Require checks and review. Closure: GitHub API shows enabled protection.
8. **Require WebAuthn overrides in the external recipe (M9).** Add a boot refusal for non-loopback hostname + localhost RP ID. Closure: live `rpId` and ceremony.
9. **Run the remaining dynamic verifications (H5, H6, M1, M5).** Resolve or reclassify each based on executed evidence.
10. **Product decision on the statutory threshold monitor (M4).** Keep the honest label; add the monitor separately if required.

---

## 11. Appendices

### A. Severity rubric
Used the rubric from the reports under test: Critical = security vulnerability/data loss/production crash; High = wrong common-path behaviour, missing critical error handling, or release-blocking control gap; Medium = edge-case bug, scale/perf issue, or missing important test; Low = style/consistency; Informational = suggestion or verification limitation.

### B. Command index
- Source probes: raw GitHub URLs at the pinned SHA for the files cited in each finding.
- Live probes: `GET http://ledgersg-api.jesspete.shop/health/`, `GET https://ledgersg-api.jesspete.shop/health/`, `GET https://ledgersg-api.jesspete.shop/admin/login/`, `GET https://ledgersg.jesspete.shop/`.
- GitHub API: `GET https://api.github.com/repos/nordeim/ledgersg/branches/main` (protection status).
- Advisory lookup: `GHSA-mc5p-3gj7-h877`, `GHSA-wp8c-jm64-5g84`.

### C. Artifact manifest
This report was produced from source inspection and live unauthenticated probes only. No scratch files were created. No secrets are included.

### D. Redaction statement
Development key values, tokens, cookies, and any credential material are redacted or described by property only. The report does not reproduce the committed Docker Hub PAT or signing-key material referenced by Report 2’s Critical items.

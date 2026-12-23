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

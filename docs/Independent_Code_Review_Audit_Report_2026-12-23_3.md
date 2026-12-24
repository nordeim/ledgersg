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

**Report date (UTC):** 2026-12-24 (initial) · **Validation refresh:** 2026-12-24 (execution pass)
**Mode:** C (audit/review) — execution of the supplied validation plan, then an independent re-validation of every finding against the codebase
**Audited artifact:** `nordeim/ledgersg` @ `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc`
**Schema baseline:** `apps/backend/database_schema.sql` v1.2.101
**Live targets observed:** `ledgersg-api.jesspete.shop`, `ledgersg.jesspete.shop` (probes re-executed 2026-12-24; HTTPS health 200 at 22:00 UTC)
**Prior reports reconciled:** `docs/Independent_Code_Review_Audit_Report_2026-12-23_1.md` and `_2.md`
**Validation environment (the refresh pass):** local clone at `8f38de9d` — the 11 commits after the pinned SHA touch only the five audit-report documents, zero production files, so working-tree reads are reads of the pinned SHA (proven: `git diff --stat 2a09a999..HEAD` = the five report docs only); PostgreSQL 17.12 live at `127.0.0.1:5432` (`ledgersg_dev`/`test_ledgersg_dev` at census 48/158); Node 24.21.0 + npm 12.2.3; no Docker daemon; no Django/python stack (runtime unit tests remain unexecuted).
**Statement:** No repository source was modified, no scratch commit was made, the dev databases were not altered (four purpose-built `audit_parity_*`/`audit_h5_drill` scratch databases were created and dropped; `ledgersg_dev` re-verified at 48/158 after the work). No secrets, tokens, cookies, or PII are reproduced below.

---

## 1. Executive summary

**Release verdict: NO-GO.**

Every High finding in the source plan is **open and now verified by execution or exact source inspection** — including H5, which the initial pass of this report had wrongly retired as "not found," and H6, which the initial pass left Unverifiable and which this pass executed. Two Medium dispositions from the initial pass were corrected against the code: M1's target function was never absent, and the statutory threshold monitor M4 called absent **exists as a first-class service, API surface, and frontend banner** (ADR-P182).

| Severity | Open | Substantially executed (residual process gap) | Closed / Superseded |
|---|---:|---:|---:|
| High | 6 (H1–H6) | 0 | 0 |
| Medium | 6 (M1, M2, M3, M6, M8, M9) | 1 (M5 — parity harness executed green) | 2 (M4 superseded; M7 closed) |

Top blockers:

1. **H1 — Public mirror serves the development profile.** Re-verified live on 2026-12-24: plain HTTP serves the API (200), Django DEBUG technical 404 pages render, `/admin/login/` is reachable, the web root serves Turbopack dev chunks, the WebAuthn ceremony binds to `rpId: "localhost"`, and the CSP ships **report-only**. Source anchors unchanged (`config.settings.development`, `next dev`, non-secure cookies).
2. **H2 — Development keys are hardcoded, and the production denylist does not reject the runner default.** Predicate re-executed: the `django-insecure-` dev key is rejected; the 64-char runner default (`docker/run_z_sandbox_tests.sh:62`) passes the production gate that signs HS256 JWTs (`SIMPLE_JWT["SIGNING_KEY"] = SECRET_KEY`, `base.py:391`).
3. **H5 — The `pg_dumpall` "revert" runbook is factually wrong, and this pass executed the drill.** The cited §20/Appendix C **do exist** (`docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md:651, 694`); the initial pass's "not found" verdict was a search artifact. A bounded restore drill on a scratch database reproduced the exact mixed-state oracle: the documented snapshot form contains **zero DROP statements**, the replay raised duplicate-object errors and **continued**, and post-snapshot rows/tables **survived** — a plain `pg_dumpall` replay is not a revert.
4. **H6 — npm audit executed live: 2 High advisories, both installed versions inside the affected ranges.** `es-toolkit` 1.44.0 (production tree, via `recharts`; code-injection advisory `GHSA-mc5p-3gj7-h877`) and `parse5` 8.0.0 (dev tree, via `jsdom`; DoS advisory `GHSA-wp8c-jm64-5g84`). Production-only audit: 1 High.
5. **H3/H4 — InvoiceNow statutory alignment.** Coverage membership still keys on the F5 earlier-of basis (`coverage_service.py:399–419, 684–690`; `coverage_transaction_date` absent tree-wide — now with the P265 in-code doctrine acknowledging the deliberate reconciliation choice); no mandate-cohort fields, no exclusion states, `ME` still in the zero-rated family (`coverage_service.py:250–251`). The reverse-charge "standard-rated" sub-claim remains **not reproduced** (`IMPORTED_SERVICE` → `ZERO_RATED` at `340–341`).

The live mirror cannot be tied to the audited SHA because `/health/` omits `build_sha` (M8); pinned-source findings remain the authoritative engineering record, and the live probes establish deployment posture.

---

## 2. Scope, method, and confidence key

**In scope:** the High and Medium findings of the supplied plan, deduplicated by root cause. Report 2's Critical items (committed Docker Hub PAT, signing-key exposure) are referenced as context only and were not re-scored.

**Method (the refresh pass):** source inspection at the pinned SHA (equivalent working tree, proven doc-only drift), live unauthenticated HTTP probes (all successful this pass), GitHub API checks, npm audit against the live registry, live PostgreSQL 17.12 execution (census probes, a 12-rung upgrade-parity harness on scratch databases with an 11-dimension catalog diff, behavioral negative probes, and a bounded restore drill). Not executed: Django runtime unit tests (no python stack), the npm fix-verification chain (would mutate the lockfile; commands supplied), the full negative-probe battery and rich-population upgrade harness (bounded subset executed and reported per-item).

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
**Confidence:** **Verified** (live probes re-executed 2026-12-24 + source)
**Location:** `docker/docker-compose-z-dev-sandbox.yml:37,64-65,253`; `apps/backend/config/settings/development.py:25,250-252`; `apps/backend/apps/core/views/_refresh_cookie.py:55-63,68-78`; live endpoints
**Claim / expected control:** a public deployment should run `config.settings.production`, a production Next build, disabled admin, enforcing CSP, HTTPS redirect, and `Secure` cookies.

**Evidence (re-executed this pass):**

- `http://ledgersg-api.jesspete.shop/health/` → **200** with the same JSON body as HTTPS (plain HTTP serves the API).
- `https://ledgersg-api.jesspete.shop/admin/login/` → **200** (Django administration login page exposed).
- `GET /api/v1/nonexistent-audit-probe-xyz/` → **404 rendering Django's DEBUG technical page** ("Page not found … Using the URLconf" in the body — DEBUG=True's signature).
- `POST /api/v1/auth/webauthn/passwordless/begin/` → **200 with `"rpId":"localhost"`** (observed live this pass; the initial pass could not fetch this).
- `https://ledgersg.jesspete.shop/` → 307 whose body loads **Turbopack dev chunks** (`react-server-dom-turbopack`, `next-devtools`) — a Next dev build serves the public web root.
- `/health/` and `/api/v1/health/` → `audit_emit` and `breach_corpus` present, `build_sha` absent (see M8).
- **Posture refinement:** the API responses carry `content-security-policy-report-only` — the CSP is present but **not enforcing** on the mirror.
- Source: compose `DJANGO_SETTINGS_MODULE: config.settings.development` (`:37`), `WEBAUTHN_RP_ID/WEBAUTHN_ORIGIN` default to `localhost`/`http://localhost:3000` (`:64-65`), web command `npx next dev -p 3000 -H 0.0.0.0` (`:253`); `development.py` sets `DEBUG = True` (`:25`) and `SECURE_SSL_REDIRECT/SESSION_COOKIE_SECURE/CSRF_COOKIE_SECURE = False` (`:250-252`); both cookies are set `secure=not settings.DEBUG` → non-Secure under the dev profile.

**Impact:** public exposure of debug behavior, the admin surface, internal health telemetry, non-secure cookies, and a localhost-bound WebAuthn ceremony (passkeys cannot succeed on the public hostname with this RP ID).
**Root cause:** the public mirror deploys the development compose/profile rather than the production profile.
**Recommended fix:** cut the public surface over to `config.settings.production`, a production Next build, admin disabled, `Secure` cookies, HTTPS redirect, enforcing CSP, and explicit public WebAuthn RP ID/origin (the E099 boot check then guards the pair — see M9).
**Closure evidence required:** re-run the unauthenticated probes: plain HTTP does not serve the app; `/admin/login/` is 404/disabled; `/health/` exposes only the documented reduced body and includes `build_sha`; WebAuthn `begin` returns the public `rpId`; cookies carry `Secure`; the CSP header is enforcing.
**Cross-references:** R1 `LSG-H01`; R2 `H-01`.

---

### H2 — Development keys hardcoded; production denylist incomplete
**Severity:** High
**Confidence:** **Verified** (source + predicate re-executed; no token minting performed)
**Location:** `apps/backend/config/settings/development.py:30-37`; `apps/backend/config/settings/production.py:62-73`; `apps/backend/config/settings/base.py:384-391`; `docker/run_z_sandbox_tests.sh:62`
**Claim / expected control:** no published/default key should be usable in production; development keys should be clearly throwaway and never accepted by production.

**Evidence (re-executed this pass):**

- `development.py` contains literal `SECRET_KEY`, `AP_ENCRYPTION_KEY`, and `MFA_ENCRYPTION_KEY` values (`:22-28`, each annotated as the intentional dev-only throwaway). The `SECRET_KEY` begins with `django-insecure`; values are not reproduced here.
- `production.py:62-73` — `_KNOWN_DEFAULT_KEYS` holds exactly two legacy defaults, and the boot gate rejects membership, `len < 50`, or the `django-insecure-` prefix, raising `ImproperlyConfigured`.
- The runner default key is `ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef` (`run_z_sandbox_tests.sh:62` — anchor corrected from the initial pass's `:45`).
- Predicate re-executed: dev key (len 57) → **rejected** by the prefix rule; runner default (len 64) → **not rejected** (not in the set, length ≥ 50, no insecure prefix).
- `SIMPLE_JWT["SIGNING_KEY"] = SECRET_KEY` (`base.py:391`) — the accepted key signs HS256 JWTs.
- The AP/MFA envelope keys have their own production boot gates (`ledgersg.E097`/`E098`, `production.py:426+`) — the JWT `SECRET_KEY` gate is the incomplete one.

**Predicate result:**

| Candidate | Rejected by production gate? | Basis |
|---|---|---|
| `development.py` key | **Yes** | starts with `django-insecure` |
| runner default key | **No** | not in the two-item set, length ≥ 50, no insecure prefix |

**Impact:** any deployment that sets the runner default as `SECRET_KEY` boots with a publicly known key signing authentication tokens — a full authentication-bypass primitive. The development profile also ships known envelope keys, acceptable only behind the isolation H1 shows is absent.
**Root cause:** the denylist is a small literal set rather than a fail-closed requirement for operator-supplied high-entropy secrets; development keys are hardcoded rather than generated/loaded from a non-committed dev file.
**Recommended fix:** add the runner default (and every documented dev default) to the production denylist; require production `SECRET_KEY` to be operator-supplied and high-entropy; generate per-environment dev keys from an ignored file.
**Closure evidence required:** a production boot test that exercises the runner default and each published dev candidate and refuses to start; a production boot test with a high-entropy operator key that starts.
**Cross-references:** R1 `LSG-H02`; R2 `C-02` context (not re-scored).

---

### H3 — InvoiceNow period membership uses F5 tax-point basis
**Severity:** High
**Confidence:** **Verified** (source); runtime scenario **Unverifiable** (no Django/PG test harness for the app stack)
**Location:** `apps/backend/apps/peppol/services/coverage_service.py:387-419` (`build_coverage_ledger`), `651-690` (`count_unmaterialised_source_documents`); anchors corrected from the initial pass's `204-216, 345-362`
**Claim / expected control:** InvoiceNow coverage membership should use the InvoiceNow transaction date, not the F5 tax-point date.

**Evidence (re-validated this pass):**

- `build_coverage_ledger` defines `period_basis` as the Q pair: `tax_point_date` within the period OR `tax_point_date IS NULL AND issue_date` within the period (`:409-415`), and `count_unmaterialised_source_documents` repeats the identical idiom (`:684-690`), as do the sibling counters (`:758-764, 827+`).
- `coverage_transaction_date` is absent from the entire backend tree (grep-zero).
- **Deliberate-design nuance the report must carry:** the in-code comment (`:399-405`, the P265 doctrine) states the membership basis is the return's OWN computation gate — `COALESCE(tax_point_date, document_date)`, the IRAS earlier-of rule — because "the ledger must mirror the return it reconciles against, never a second basis." The gap is therefore an acknowledged reconciliation-policy choice, not an unnoticed oversight; the statutory divergence is real regardless: a Q1-issued invoice whose payment moves the tax point into Q2 lands in the Q2 coverage ledger, while the InvoiceNow transaction date for an invoiced supply is the document issuance date (Q1).

**Impact:** the coverage ledger reconciles to the F5 return rather than to the InvoiceNow period rule; a document materialised in a later period than its InvoiceNow obligation produces a clean-looking ledger that misses the statutory window for the earlier period.
**Root cause:** membership is deliberately keyed to the F5 tax-point basis (P265); no separate InvoiceNow transaction-date field or rule exists.
**Recommended fix:** introduce an explicit InvoiceNow transaction-date basis for coverage membership (or an effective-dated mapping from the statutory rule to the field used), and add the scenario tests (adjacent-quarter, early-payment-before-issue, credit-note, missing-posting-date).
**Closure evidence required:** the local Docker/PG17 scenario tests; assert a Q1-issued invoice with a Q2 tax point appears in Q1 coverage. **Not executed here** (no Django stack).
**Cross-references:** R1 `LSG-H03`; R2 `H-02` part 1.

---

### H4 — InvoiceNow applicability cohorts and exclusion states are not first-class; `ME` maps to `ZERO_RATED`
**Severity:** High
**Confidence:** **Verified** (source) for the `ME` mapping, cohort absence, and exclusion-state absence; the reverse-charge "standard-rated" sub-claim is **not reproduced** and stays superseded
**Location:** `apps/backend/apps/core/models/organisation.py:92-205` (GST/Peppol fields); `apps/backend/apps/peppol/services/coverage_service.py:250-251` (`ME` branch), `340-341` (`IMPORTED_SERVICE` family); anchors corrected from the initial pass's `25-39` / `127,136-178`
**Claim / expected control:** effective-dated per-organisation mandate cohorts and transaction-level `NOT_REQUIRED` / `EXCLUDED_BUSINESS` / `NOT_YET_MANDATED` states should exist; `ME` should not be reported as zero-rated.

**Evidence (re-validated this pass):**

- `NOT_REQUIRED|EXCLUDED_BUSINESS|NOT_YET_MANDATED` → **zero hits** across the backend tree.
- `Organisation` carries `gst_registered`, `gst_registration_regime` (`NONE`/`DOMESTIC`/`RC`/`OVR`, `:92-96`), `gst_reg_date`/`gst_dereg_date`, IGDS approval fields, scheme, filing frequency, and the Peppol/Access-Point configuration — **no mandate cohort, no effective-dated applicability, no incorporation/application-date cohort driver, no annual supply band, no group/division/overseas/RC-only flags**.
- `_component_amounts` places `ME` in the `ZR` family (`:250-251`), so `_supply_type` classifies a pure-`ME` document `ZERO_RATED` (`:316-317`).
- `_supply_type` maps the OVR supply-class family `IMPORTED_SERVICE / IMPORTED_LVG / REMOTE_SERVICE / LVG` to `ZERO_RATED` (`:340-341`) — the R2 sub-claim that an `IMPORTED_SERVICE` purchase materialises as `STANDARD_RATED` is **not reproduced** at this SHA for the supply-class path; line-level `RS` tax-code behavior remains unexecuted (no Django harness).

**Impact:** an organisation's InvoiceNow obligation cannot be evaluated per effective-dated cohort; `ME` supplies are classified with the zero-rated family; exclusions are only partially represented by automatic `OUT_OF_SCOPE` rows.
**Root cause:** the coverage classifier's vocabulary has no first-class applicability/exclusion state model, and the Organisation model has no cohort dimension.
**Recommended fix:** add effective-dated mandate cohort fields and a transaction-level applicability state; separate the `ME` mapping from the zero-rated family; validate the reverse-charge tax-code paths with a local E2E fixture.
**Closure evidence required:** source proof that `ME` no longer maps to `ZERO_RATED`; an E2E test for `IMPORTED_SERVICE` + `RS` showing the intended treatment; cohort fixtures for the phased mandate schedule.
**Cross-references:** R1 `LSG-H04`; R2 `H-02` part 2.

---

### H5 — `pg_dumpall` replay runbook is not a reliable restore
**Severity:** High
**Confidence:** **Verified** (document at source + drill executed this pass — the initial pass's "not found / Superseded" verdict is **withdrawn**)
**Location:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md:651-691` (§20 "UAT Backup / Restore — Quick Revert After Each Testing Round"), `:694+` (Appendix C)
**Claim / expected control:** a restore runbook must either perform a fail-closed drop-and-recreate into a clean cluster or state precisely what a plain replay does; "revert" must mean revert.

**Evidence (executed this pass):**

- **The initial pass searched the wrong surface**: §20 and Appendix C exist exactly where R1 cited them (the document runs to §20 + Appendix C, not §17). The instruction is present verbatim: *"The restore drops and recreates all objects — any data created during UAT is discarded"* (`:688`), with the restore command a plain `psql -U ledgersg -f /backup/z_sandbox_pre_uat_dump.sql postgres` (`:665, :669, :682`) and no `ON_ERROR_STOP`, no explicit drop/recreate, and no post-restore catalog checks (only the §18 sanity script afterward).
- The documented snapshot form is `pg_dumpall -U ledgersg > /backup/z_sandbox_pre_uat_dump.sql` (`:678`) — **no `--clean`** — and the backup lives at container-local `/backup` plus host `/tmp` (`:655`, with the runbook's own /tmp-ephemeral warning).
- **Executed drill (scratch database, this pass):** a plain dump without `--clean` contains **zero DROP statements**; replaying it into the populated scratch DB produced **2 duplicate-object errors and continued** (no `ON_ERROR_STOP`); after the replay, the post-snapshot sentinel row **and** the post-snapshot table **both survived** (mixed state — not a revert). A server-wide `pg_dumpall --schema-only` inspection (22,862 lines, replayed nowhere) confirmed **0 `DROP DATABASE` / 0 `DROP TABLE` statements** — the exact form the runbook documents cannot drop-and-recreate.

**Impact:** an operator following §20 believes a replay reverts UAT state; it cannot. Post-snapshot UAT artifacts survive, duplicate-object errors scroll past, and the "clean stack" assertion that follows rests on the §18 sanity script rather than on a restored state. On a populated cluster the replay also attempts `CREATE DATABASE`/role creation against existing objects.
**Root cause:** the runbook's note describes `pg_dumpall --clean` semantics for a snapshot taken without `--clean`; the procedure lacks the fail-closed restore (drop/recreate or a fresh cluster) and the catalog census after restore.
**Recommended fix:** rewrite §20's restore as either (a) `DROP DATABASE` of the two databases followed by replay into a clean state with `ON_ERROR_STOP=1`, or (b) restore into a fresh cluster and swap; add the 48/158 census assertion to the post-restore step; move backups off the container filesystem.
**Closure evidence required:** the sentinel/replay drill re-run against the rewritten procedure showing zero mixed state (this pass's drill is the negative proof; the corrected procedure's positive proof remains to be executed).
**Cross-references:** R1 `LSG-H05`.

---

### H6 — npm audit High advisories
**Severity:** High
**Confidence:** **Verified** (npm audit executed live this pass — flips from Unverifiable)
**Location:** `apps/web/package-lock.json` (`node_modules/es-toolkit` 1.44.0; `node_modules/parse5` 8.0.0); `apps/web/package.json` declares neither directly
**Claim / expected control:** no High advisories in the dependency tree; production dependencies free of known-injectable packages.

**Evidence (executed this pass, `npm audit --json` against the live registry):**

- **2 high, 0 moderate, 0 critical.**
- `es-toolkit` — high, installed **1.44.0**, affected `>=1.26.0 <1.53.1`, advisory **`GHSA-mc5p-3gj7-h877`** (es-toolkit `compat` `template` compiles attacker-controlled options into executable source — three injection sites), transitive via `recharts ^1.39.3`, **in the production tree** (`npm audit --omit=dev` → 1 high).
- `parse5` — high, installed **8.0.0**, affected `7.0.0 - 8.1.0`, advisory **`GHSA-wp8c-jm64-5g84`** (denial of service through incorrect low-surrogate pairing), transitive via `jsdom ^8.0.0`, **dev-only** (`dev: true` in the lockfile).

**Impact:** the production bundle ships a template-injection-affected utility (exploitability depends on whether document-derived input reaches `compat/template` — not established here; presence in the tree is established). The dev advisory affects local builds only.
**Root cause:** transitive semver ranges (`^1.39.3` recharts → es-toolkit; `^8.0.0` jsdom → parse5) resolved into the affected windows; the lockfile pinned them there.
**Recommended fix:** on a scratch branch, `npm audit fix` (or explicit resolutions to `es-toolkit@>=1.53.1` / `parse5@>=8.1.1`), then `npm run typecheck && npm run lint && npm run build:server && npx vitest run`, and commit the lockfile update. **Not executed here** (would mutate the lockfile; commands supplied for the operator).
**Closure evidence required:** a clean `npm audit` (0 high) plus the four gates exiting 0 on the scratch branch.
**Cross-references:** R2 `H-03`.

---

### M1 — `_journal_cash_magnitude()` does not net opposing bank legs; per-allocation N+1
**Severity:** Medium
**Confidence:** **Verified** (source — the initial pass's "function absent" disposition is **withdrawn**)
**Location:** `apps/backend/apps/gst/services/return_service.py:5052-5074` (`_journal_cash_magnitude`), `:5056-5061` (the in-loop `cash_gl_ids` query), `:5078-5080` (the per-allocation call site) — exactly the lines R2 cited; the file lives under `apps/gst/services/`, and the initial pass's grep simply missed it
**Claim / expected control:** eligible cash evidence should measure the entry's net cash movement; the cash-GL account set should be resolved once, not per allocation.

**Evidence (re-validated this pass):**

- **Netting:** the function sums `base_credit` (for a `PAYMENT` allocation) or `base_debit` (for `REFUND`) over **all** lines whose account is any bank GL account of the org — it never checks whether the opposing leg is itself a cash account. An inter-bank transfer journaled as Credit Bank A 100 / Debit Bank B 100 and linked to a `PAYMENT` allocation yields eligible = 100 (the credit leg) where the org's net cash movement is 0; the debit leg into Bank B is invisible to the sum.
- **N+1:** `cash_gl_ids` is computed **inside** the function, which the `linked_rows` loop calls once per allocation (`:5078-5079`) — one `BankAccount` query per allocation for an org-invariant set, trivially hoistable above the loop (plus one `entry.lines.all()` per allocation).

**Impact:** a filed return's `CASH_RECONCILED` state can be reached by counting internal transfers as settlement evidence (the inter-bank case), and every allocation adds queries on the return's reconciliation read.
**Root cause:** the P274 measured-journal doctrine measures the allocation's own arm (credit/debit by allocation type) but does not exclude counter-legs posted to other cash accounts; the hoisting was never done.
**Recommended fix:** compute `cash_gl_ids` once per call site; when summing the allocation's arm, exclude lines whose opposite-direction counterpart is also a bank-GL account (or net debit/credit across the cash set first). Add the inter-bank unit test and an `assertNumQueries` constant-query test. **Runtime tests not executed here** (no Django stack).
**Cross-references:** R2 `M-01`.

---

### M2 — Era-stale census allow-list and sandbox path fallback in the rung scripts
**Severity:** Medium
**Confidence:** **Verified** (source + live-DB census this pass)
**Location:** `scripts/apply_p243_rung.py:44-46` (`_SANDBOX_PSQL`), `:162-175` (the census gate), `:116-123` (`_CENSUS_SQL`); path census: 23 scripts under `scripts/` contain `/home/z/`
**Claim / expected control:** rung scripts should resolve tooling portably and refuse to operate on a wrong-baseline database *before* mutating it.

**Evidence (re-validated this pass):**

- `_SANDBOX_PSQL = "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"` is the middle fallback of `_resolve_psql()` (`PG_BIN` → sandbox path-if-exists → `shutil.which("psql")`) — a portability wart, not a hard dependency.
- The census gate accepts only `{"45/150", "48/157"}` (`:171`) — the comment (`:165-170`) shows the pair is the rung's **deliberate era encoding** (a genuine v1.2.81 baseline reads 45/150 after the riders; a .82→.83-posture re-run reads 48/157).
- **Live measurement this pass:** both `ledgersg_dev` and `test_ledgersg_dev` read **48/158** — so running this script against a current database exits the `CENSUS DRIFT` path; equally, the script has **no FROM-version pre-check**, and the census probe runs **after** the apply (the code's own comment names the "failed the census AFTER the commit" shape), so a wrong-baseline DB receives the DDL before the gate fires.
- **Inventory this pass:** 33 `apply_p*.py` scripts; **18** adopt `_rung_pre_flight`; **15 do not** — the 13 pre-P244 scripts (p227–p243) **plus two stragglers: `apply_p288_rung.py` (v1.2.99) and `apply_p294_rung.py` (v1.2.100)**.

**Impact:** on non-sandbox hosts the path fallback silently degrades to PATH discovery (acceptable) but the census pairing only fits its own era; without a FROM-version gate the failure mode is post-apply (the audit's interrupted-run shape). The two post-P286 stragglers skip the shared ordered-history pre-flight the family otherwise standardises on.
**Root cause:** era-specific expectations hard-coded per script and a pre-flight convention adopted incompletely.
**Recommended fix:** read the expected census pair (and the expected FROM rung) from the schema/rung registry or the script header metadata; move the census probe before any DDL; adopt `_rung_pre_flight` in p288/p294.
**Closure evidence required:** `--resolve-only` on a non-sandbox host plus a wrong-baseline run refusing **before** mutation.
**Cross-references:** R2 `M-02`.

---

### M3 — Coverage position response is unpaginated
**Severity:** Medium
**Confidence:** **Verified** (source); benchmark **Unverifiable**
**Location:** `apps/backend/apps/peppol/views.py:345-418` (`InvoiceNowCoverageView.get`; anchor corrected from the initial pass's `157-200`); `apps/backend/apps/peppol/services/coverage_service.py:1566+` (`coverage_position`)
**Claim / expected control:** list-shaped responses should carry the additive pagination contract the sibling surfaces already have.

**Evidence (re-validated this pass):** the GET calls `coverage_position(org, gst_return)` and returns the full `position` — no `parse_limit_offset`, no slicing. `coverage_position` builds an unbounded `rows` list (append-per-ledger-row, no cap) and returns `{"rows": rows, ...}`. The sibling `PeppolTransmissionLogView` already rides `parse_limit_offset`/`page_envelope` (`views.py:58,82,111`).

**Impact:** payload and latency grow with the period's document count; a large coverage ledger returns in one response.
**Root cause:** the coverage GET predates or was omitted from the pagination rollout.
**Recommended fix:** add `limit`/`offset` with the additive envelope, preserving the current no-limit shape for existing callers; benchmark at 10k rows before/after.
**Closure evidence required:** the seeded benchmark. **Not executed here.**
**Cross-references:** R2 `M-03`.

---

### M4 — Dashboard threshold indicator: honest label verified; the "missing statutory monitor" claim is superseded
**Severity:** ~~Medium~~ → **Closed / Superseded with a Low residual** (re-classified this pass)
**Confidence:** **Verified** (source, both halves)
**Location:** `apps/backend/apps/reporting/services/dashboard_service.py:226-235` (the honest basis label; anchor corrected from the initial pass's `110-117`); `apps/backend/apps/gst/services/turnover_monitor_service.py` (the statutory monitor); `apps/backend/apps/gst/urls.py:152-163`; `apps/web/src/app/(dashboard)/reports/reports-client.tsx:691-704`
**Claim / expected control (R2's framing):** the dashboard presents a threshold indicator that is not the IRAS statutory test, and no statutory monitor exists.

**Evidence (re-validated this pass):**

- **Label honesty — verified:** `dashboard_service.py:234` returns `"gst_threshold_basis": "rolling_sales_non_statutory"` beside the comment "this threshold read is the ROLLING-12-month sales trend, not the IRAS statutory taxable-turnover determination," and the frontend renders the matching callout ("A non-statutory rolling sales view — IRAS uses the …", `dashboard-client.tsx:368-370`, pinned by `rolling-sales-card-p277.test.tsx`).
- **Statutory monitor — exists (the R2/initial-pass claim is disproven at HEAD):** `gst/services/turnover_monitor_service.py` implements the P182/ADR-P182 statutory basis — the **completed calendar year strictly > S$1m** drives `CRITICAL` (with the 30-January application-window deadline), the **operator's evidenced forecast** drives `WARNING`, the rolling run-rate is explicitly "DISCLOSED INFORMATION (never a statutory driver)," and capital-asset sales are excluded with disclosure. It is wired to the API (`turnover-status/`, `turnover-snapshots/` + `record_snapshot` via `GSTTurnoverSnapshotsView`, `gst/views.py:1361-1365`) and surfaced in the web UI (`reports-client.tsx:691-704` renders the `turnover-monitor-banner`, tested by `turnover-banner.test.tsx`), with monthly beat snapshots (`record_all_org_snapshots`).

**Impact / residual (Low):** the dashboard *card* rides the rolling basis while the statutory verdict lives on the Reports page's banner — a product-linkage choice, both honestly labeled. No code defect remains from R2's M-04.
**Disposition:** **Superseded** — the statutory monitor the finding called absent exists end-to-end; the honesty half of the finding is confirmed as already mitigated.
**Cross-references:** R2 `M-04`.

---

### M5 — Populated multi-rung upgrade parity (v1.2.89 → v1.2.101)
**Severity:** Medium (now a process-gap finding — the parity itself was executed green this pass)
**Confidence:** **Verified (executed, bounded scope)** — flips from Unverifiable
**Location:** the upgrade path v1.2.89 (`git d3f75a3d`) → v1.2.101; harness executed on live PostgreSQL 17.12
**Claim / expected control:** the upgraded path must produce the same catalog and behavior as the fresh path.

**Evidence (executed this pass on four scratch databases, since dropped):**

- Loaded the v1.2.89 schema (from `git d3f75a3d`) into `audit_parity_upgrade` (+ test twin), minimally populated (1 org / 1 user / 1 membership); census **48/157**.
- Applied all **12 rung scripts in sequence** (`apply_p274` → `apply_p295`): **every script exit 0**, rung history stamped v1.2.90 … v1.2.101, final census **48/158**.
- **Re-run idempotence exercised:** an earlier partial ladder (p274–p280, first DB only) followed by a schema load into the test twin and a **full re-run** reconciled cleanly — the pre-flight skipped the already-ahead DB and completed the pair, converging to the identical final catalog.
- **Catalog parity — diff exit 0 (byte-identical)** across 11 dimensions between upgraded and fresh: columns (type/nullable/default/precision), constraints (definition **and** `convalidated`), indexes (full `indexdef`), triggers (full `pg_get_triggerdef`), function signatures **and full bodies** (`pg_get_functiondef`, both digest- and text-compared), RLS policies (full `qual`/`with_check`), RLS flags (`relrowsecurity`/`relforcerowsecurity`), role table grants, views (definitions), sequences.
- **Behavioral negative probes — identical results on both paths:** as the app role with no tenant GUC → 0 org rows (fail-closed); with the scratch-org GUC → 1 row; `audit.append_event` auth-shape violation refused with the **same error** on both; duplicate `RETENTION_PURGE_RECOVERED` completion → first emit lands, second refuses on `uq_event_log_recovery_completes` (the v1.2.101 rung's own guard) on both.

**Not covered (the residual):** rich population (large-table backfills under rung DDL), the full negative battery (cross-tenant writes, posting lineage forgery, immutable-return mutation, purge GUC, org deletion with payments), and a mid-transaction kill/replay. Absence of these is **not** evidence of parity for them.
**Disposition:** the core parity question for v1.2.89→v1.2.101 is **executed green** at catalog level plus a behavioral subset; the finding survives as a **process gap** — this harness is manual, not a CI gate, so the next rung re-opens the risk.
**Recommended fix:** land the harness (scratch-DB ladder + catalog diff + probe set) as a CI job or a `make` target so every future rung proves parity mechanically.
**Cross-references:** R2 `M-05`.

---

### M6 — Unprotected `main`; early-grant regression history; binary artifact
**Severity:** Medium
**Confidence:** **Verified** (GitHub API re-executed + git history this pass)
**Location:** remote `main` branch protection; commits `a475d0c4` (add), `4862665f` (revert); `docs/z_sandbox_external_url_env_fix.gz`
**Claim / expected control:** `main` requires review and required checks; no net early grant; no unreviewed binary artifacts.

**Evidence (re-executed this pass):**

- `GET repos/nordeim/ledgersg/branches/main` → **`"protected": false`**, `"protection": {"enabled": false, …}`.
- Git history: `a475d0c4` added `GRANT SELECT ON core.app_user TO ledgersg_app;` (+7 lines to `database_schema.sql`); `4862665f` reverted it (−7); **current HEAD carries no net early grant** — the regression exists in history only.
- Binary artifact: `docs/z_sandbox_external_url_env_fix.gz` (8 KB gzip) is tracked; presence noted, contents not reproduced (redaction discipline).

**Impact:** direct pushes to `main` bypass review and CI gates — the exact channel through which the early grant shipped and was reverted.
**Recommended fix:** enable branch protection (required status checks incl. the CI lanes, review requirement); decide and document the fate of the tracked `.gz`.
**Closure evidence required:** the branch API returning an enabled protection configuration.
**Cross-references:** R1 `LSG-M01`; R2 `M-06`.

---

### M7 — S-L2 replay sweep and `sid` truthiness asymmetry
**Severity:** ~~Medium~~ → **Closed** (defense-in-depth consistency nit remains)
**Confidence:** **Verified** (source; the initial pass's evidence statement corrected)
**Location:** `apps/backend/apps/core/services/auth_service.py:563-570` (the refresh-side fence), `:419,834` (the only sid mint sites), `:1161-1163` (`_SWEEP_RECHECK_PASSES = 3`); `apps/backend/apps/core/services/mfa_service.py:1027`
**Claim / expected control (R2's framing):** the step-up path's `if not sid` gate diverges from the refresh path's `is not None` fence, and the bounded sweep may leave a replay window.

**Evidence (re-validated this pass — correcting the initial pass):**

- The refresh path reads `sid = refresh.get("sid")` and gates `if sid is not None` (`:563-570`, P292/D1: a *presented falsy* sid is a real lineage claim whose fence the logout writes; only a **missing** key keeps stock semantics). The sweep's decoder applies the same `is not None` shape (`_decode_lineage_sid`, P290/D4).
- **The initial pass stated "no `sid` truthiness gate was found in the inspected `mfa_service.py` region" — that is wrong: `mfa_service.py:1027` is exactly `if not sid:`**, the step-up path's requirement. The asymmetry therefore exists — but in the **fail-closed direction**: the step-up refuses every falsy sid (including `""`) with `step_up_sid_missing`, which is *stricter* than the refresh path's semantics, never looser.
- **No reachable falsy-mint path:** the only sid mints are `uuid4().hex` (`:419`) and the lineage carry-forward (`:834`) — a falsy sid cannot be minted by the platform.
- The S-L2 sweep is a bounded 3-pass fixed point (`_SWEEP_RECHECK_PASSES = 3`), and the residue ("a rotation committing after the final pass") is **explicitly REGISTERED by design** (P288/C) with the `SessionRevoke` fence and the access-token TTL named as the standing guarantees — a documented residual, not an unhandled defect.

**Disposition:** **Closed.** The predicate asymmetry is real but benign-by-construction (fail-closed on the mfa side; unreachable falsy-mint); aligning the step-up wording with the refresh fence is an optional consistency polish, not a security fix. The sweep residue stays a registered residual.
**Cross-references:** R2 `M-07`.

---

### M8 — Deployment provenance and public health detail
**Severity:** Medium
**Confidence:** **Verified** (live, re-executed this pass)
**Location:** live `/health/` and `/api/v1/health/`; `apps/backend/config/urls.py:63-83` (`_build_provenance`); `docker/docker-compose-z-dev-sandbox.yml:70,75-80`
**Claim / expected control:** the public health body carries deploy provenance and omits internal telemetry.

**Evidence (re-executed this pass):** both endpoints return `version: "1.0.0"`, `audit_emit` counters, and `breach_corpus` state, with **no `build_sha`**. Source: `build_sha` rides `LEDGERSG_BUILD_SHA` only when set (`urls.py:80-83`), and the compose maps it from `Z_SANDBOX_BUILD_SHA` **defaulting to empty** (`:80`); `HEALTH_DETAIL_TOKEN` likewise defaults empty (`:70`), so the detail-gated reduced body never engages.

**Impact:** the deployed artifact cannot be tied to a commit; internal telemetry is public. Directly compounds H1.
**Recommended fix:** set `Z_SANDBOX_BUILD_SHA` at deploy time; set `HEALTH_DETAIL_TOKEN` so the unauthenticated body shrinks to the documented reduced shape.
**Closure evidence required:** a live `/health/` containing `build_sha` and neither `audit_emit` nor `breach_corpus` unauthenticated.
**Cross-references:** R1 `LSG-M02`.

---

### M9 — External deployment recipe leaves WebAuthn at localhost defaults
**Severity:** Medium
**Confidence:** **Verified** (source + external recipe + **live `rpId` observed this pass** — the live half flips from Unverifiable); the recommended boot check **already exists** (correction)
**Location:** `docker/docker-compose-z-dev-sandbox.yml:64-65`; `docs/z_sandbox_auto-logout_fix.md:80-95`; `apps/backend/config/settings/production.py:672-740` (`check_webauthn_rp_pair`, `ledgersg.E099`)
**Claim / expected control:** a public deployment must bind the passkey ceremony to the public host; the recipe must make the overrides mandatory; a boot guard should refuse the localhost posture.

**Evidence (this pass):**

- Compose defaults: `WEBAUTHN_RP_ID: "${Z_SANDBOX_WEBAUTHN_RP_ID:-localhost}"`, `WEBAUTHN_ORIGIN: "${Z_SANDBOX_WEBAUTHN_ORIGIN:-http://localhost:3000}"`.
- **Live:** `POST /api/v1/auth/webauthn/passwordless/begin/` returned **`"rpId":"localhost"`** on the public hostname — a passkey ceremony cannot succeed there.
- The external recipe's minimal override list (`z_sandbox_auto-logout_fix.md:80-95`: `NEXT_PUBLIC_API_URL`, `Z_SANDBOX_CORS_ORIGINS`, `Z_SANDBOX_SESSION_HINT_DOMAIN` + the two passwords) **omits** both WebAuthn knobs.
- **Correction to the initial pass's recommendation:** the startup guard **already exists** — `check_webauthn_rp_pair` (`ledgersg.E099`) refuses three shapes: a localhost/dot-less RP id, a non-https/localhost origin, and a split-brain pair (origin host ≠ RP id). It is registered **only in the production settings module** ("the dev/test settings files never register this check"), so it cannot fire on the dev-profile mirror — the guard is inert exactly where the mirror lives, by design.

**Impact:** any operator following the external recipe deploys a broken passkey surface; the E099 guard would catch it only after the H1 cutover to the production profile.
**Recommended fix:** add both WebAuthn knobs to the external recipe's minimal required list (the E099 guard then verifies them at boot); after the H1 cutover, confirm the live `rpId` is the public host and a real browser ceremony succeeds.
**Closure evidence required:** a live `passwordless/begin` response showing the public `rpId`, and a successful browser passkey ceremony (**ceremony not executed here** — no browser).
**Cross-references:** R1 `LSG-M03`.

---

## 4. Validation ledger

| Finding | Check | Method | Result | Confidence |
|---|---|---|---|---|
| H1 | Plain HTTP, admin, DEBUG 404, WebAuthn rpId, dev chunks, health detail | Live GET/POST ×6 + source | All live probes re-executed and confirmed; CSP is report-only | **Verified** |
| H2 | Dev keys and denylist predicate | Source + predicate executed | Dev key rejected by prefix; runner default (len 64) **not rejected**; `SIGNING_KEY = SECRET_KEY` | **Verified** |
| H3 | Period basis and transaction-date field | Source (grep + read) | `period_basis` = F5 earlier-of at `:409-415/:684-690`; `coverage_transaction_date` absent; P265 deliberate-design comment present | **Verified** (source); scenario Unverifiable |
| H4 | Cohort fields, `ME` mapping, RC mapping | Source | No cohort/exclusion vocabulary; `ME`→`ZR` `:250-251`; `IMPORTED_SERVICE`→`ZERO_RATED` `:340-341` (RC sub-claim not reproduced) | **Verified** (source) |
| H5 | `pg_dumpall` runbook + restore drill | Document read + **executed drill** | §20/Appendix C exist (`:651/:694`); snapshot form has **0 DROP statements**; replay → duplicate-object errors, continued, post-snapshot data survived | **Verified** (executed) |
| H6 | npm advisories | **`npm audit` executed** | 2 high: `es-toolkit` 1.44.0 (prod, GHSA-mc5p-3gj7-h877), `parse5` 8.0.0 (dev, GHSA-wp8c-jm64-5g84); prod-only audit 1 high | **Verified** (executed) |
| M1 | `_journal_cash_magnitude` | Source read at `gst/services/return_service.py:5052-5074` | Function **exists** (initial pass wrong); one-sided sum, per-allocation `cash_gl_ids` query | **Verified** (source); unit tests Unverifiable |
| M2 | Census guard + paths + pre-flight inventory | Source + **live census** | Guard `{45/150, 48/157}`; live DBs read **48/158**; 15 scripts lack `_rung_pre_flight` (incl. p288/p294) | **Verified** |
| M3 | Coverage GET pagination | Source | No limit/offset on coverage GET (`views.py:345-418`); unbounded `rows` | **Verified** (source); benchmark Unverifiable |
| M4 | Threshold label + statutory monitor | Source (backend + frontend) | Honest label verified; **statutory monitor exists** (service + API + banner) | **Verified** — finding superseded |
| M5 | Upgrade parity v1.2.89→v1.2.101 | **Executed harness** (12 rungs, catalog diff, probes) | All rungs exit 0; catalog **byte-identical** (11 dimensions); probes identical; residuals named | **Verified** (executed, bounded) |
| M6 | Branch protection + grant history + artifacts | GitHub API + git history | `protected: false`; grant added `a475d0c4` / reverted `4862665f`; no net grant; `.gz` tracked | **Verified** |
| M7 | `sid` truthiness + sweep | Source | `mfa_service.py:1027` `if not sid` **exists** (fail-closed); no falsy-mint path; 3-pass sweep residue REGISTERED | **Verified** — closed |
| M8 | Health provenance | Live GET ×2 + source | No `build_sha`; `audit_emit`/`breach_corpus` public; knobs default empty | **Verified** |
| M9 | WebAuthn defaults + recipe + boot check | Compose source + doc + **live begin** | Live `rpId:"localhost"`; overrides absent from the recipe; **E099 guard exists**, dev-profile-exempt | **Verified**; ceremony Unverifiable |

---

## 5. Reconciliation matrix

| Source ID | Current ID | Disposition | Evidence basis |
|---|---|---|---|
| R1 `LSG-H01` | H1 | **Open** | Live dev posture re-verified |
| R1 `LSG-H02` | H2 | **Open** | Source denylist gap + predicate |
| R1 `LSG-H03` | H3 | **Open** | Source period basis (P265 nuance added) |
| R1 `LSG-H04` | H4 | **Open (partial)** | `ME` mapping + cohort gap; RC sub-claim not reproduced |
| R1 `LSG-H05` | H5 | **Open** — initial pass's Superseded verdict **withdrawn** | §20/Appendix C exist; drill executed (mixed state) |
| R1 `LSG-M01` | M6 | **Open** | Branch protection disabled (re-verified) |
| R1 `LSG-M02` | M8 | **Open** | Health provenance gap (re-verified) |
| R1 `LSG-M03` | M9 | **Open** | Localhost WebAuthn defaults (live `rpId` observed) |
| R2 `H-01` | H1 | **Open** | Same root cause as R1 |
| R2 `C-02` | H2 | **Context only** | Critical item not re-scored |
| R2 `H-02` part 1 | H3 | **Open** | Same root cause as R1 |
| R2 `H-02` part 2 | H4 | **Open (partial)** | Same root cause as R1; RC sub-claim superseded |
| R2 `H-03` | H6 | **Open** | Executed: 2 high advisories, versions in range |
| R2 `M-01` | M1 | **Open** — initial pass's Superseded verdict **withdrawn** | Function exists at the cited lines; both defects source-verified |
| R2 `M-02` | M2 | **Open** | Source + live census; inventory sharpened |
| R2 `M-03` | M3 | **Open** | Source confirmed |
| R2 `M-04` | M4 | **Superseded / Closed** | Statutory monitor exists end-to-end; label honesty confirmed; Low residual |
| R2 `M-05` | M5 | **Partially closed** | Harness executed green (catalog + probe subset); residual is the missing CI gate |
| R2 `M-06` | M6 | **Open** | Branch protection disabled (re-verified) |
| R2 `M-07` | M7 | **Closed** | Asymmetry benign-by-construction; evidence corrected |
| R2 `M-08` | — | Covered by M8 | Same provenance/health root cause |

---

## 6. Architecture and control assessment

**Authentication / MFA.** The MFA service rides `pyotp` with a persisted anti-replay counter, device-scoped lockout, and the unified ±1-step tolerance; the step-up path fail-closes on any falsy sid (`mfa_service.py:1027`). The refresh path's lineage fence treats presented falsy sids as real claims (`auth_service.py:563-570`). The public mirror's exposed admin login and development cookies remain the dominant authentication-posture issue (H1), and the runner-default JWT key gap (H2) is the dominant secrets issue.

**Tenant isolation / RLS.** The schema declares shared-schema multi-tenancy with RLS; this pass **executed** the fail-closed probe on live PG17 (no GUC → 0 rows; scratch-org GUC → 1 row) **on both the upgraded and fresh catalogs**, and the full policy expressions diffed byte-identical across the 12-rung upgrade (M5). Fresh-vs-upgraded RLS parity for v1.2.89→v1.2.101 is no longer an open question at catalog level.

**Schema / migration integrity.** The pinned schema is v1.2.101; the live dev databases match (48/158 on both). The rung family's pre-flight adoption is incomplete (15 of 33 scripts, incl. two post-P286 stragglers — M2), and the parity harness that this pass ran manually does not yet exist as a CI gate (M5's residual).

**Retention / audit.** The health endpoints expose audit-emit counters and breach-corpus state publicly (H1/M8). The audit emit guards (auth-shape entity binding, org derivation) behave **identically** on the upgraded and fresh paths (executed probe, M5).

**GST / InvoiceNow.** The coverage ledger reconciles to the F5 earlier-of basis by documented design (H3, P265 doctrine), `ME` sits in the zero-rated family (H4), cohort fields are absent (H4), and the statutory registration threshold monitor **exists end-to-end** — calendar-year CRITICAL, evidenced-forecast WARNING, capital-asset exclusion, API endpoints, frontend banner (M4 superseded).

**Frontend supply chain.** Two High advisories confirmed live, one in the production tree (`es-toolkit` via recharts) and one dev-only (`parse5` via jsdom); the fix chain is a lockfile update away (H6).

---

## 7. Regulatory assessment (engineering only)

This is an engineering assessment, **not tax or legal advice**.

- **InvoiceNow period rule:** coverage membership keys on the F5 earlier-of tax point; the code's own P265 comment states the deliberate reconciliation doctrine. Under the IRAS InvoiceNow requirement, an invoiced supply's transaction date is the document issuance date, so the two bases diverge exactly when a payment or early posting moves the tax point across a period boundary. The engineering gap (no transaction-date basis) stands; adjudicating the intended compliance posture is the tax owner's call.
- **Applicability:** no effective-dated mandate cohort and no transaction-level exclusion state exist (H4). The phased 2025–2031 mandate schedule cannot be expressed by the current model.
- **`ME` treatment:** `ME` is grouped with `ZR`/`ZP` in the zero-rated family (`coverage_service.py:250`). The statutory correctness of that grouping was not re-adjudicated here; the engineering finding is that the classifier does not distinguish the `ME` identity from zero-rated.
- **Reverse charge:** the `supply_class=IMPORTED_SERVICE` path maps to `ZERO_RATED` at this SHA (`:340-341`); R2's "standard-rated" sub-claim was **not reproduced**. Line-level `RS` tax-code behavior remains unexecuted.
- **Registration threshold:** the statutory monitor implements the completed-calendar-year test with the evidenced prospective forecast and capital-asset exclusion (ADR-P182) — the M4 "absent monitor" claim is retired; the residual is a UI-linkage choice.
- No IRAS primary-source retrieval was performed in this pass; the two prior passes' primary-source citations are carried as recorded, and any tax-owner ruling should re-check the current IRAS guidance before remediation is finalised.

---

## 8. Deployment and security posture

- **Mirror profile:** development settings, Django admin reachable, plain HTTP serving, non-secure cookies, `next dev` Turbopack chunks, report-only CSP (H1). **Verified (re-executed).**
- **Health/provenance:** public health exposes internal telemetry and omits `build_sha` on both endpoints (H1/M8). **Verified (re-executed).**
- **WebAuthn:** compose defaults to localhost RP ID/origin; the **live ceremony serves `rpId:"localhost"`**; the E099 production boot guard exists but is dev-profile-exempt; the external recipe omits the overrides (M9). **Verified; ceremony Unverifiable.**
- **Secrets:** development keys hardcoded; production denylist passes the runner default (H2). **Verified (predicate executed).**
- **Branch protection:** `main` is unprotected (M6). **Verified (re-executed).**
- **Restore posture:** the §20 "revert" is a plain-dump replay that provably leaves mixed state (H5). **Verified (drill executed).**
- **Frontend advisories:** 2 high, one production-tree (H6). **Verified (executed).**

The live mirror still cannot be tied to the audited SHA because `build_sha` is absent; live probes establish posture, pinned-source findings establish the engineering record.

---

## 9. Verification gaps and residual risk

| Gap | Why unverified | Exact verification step |
|---|---|---|
| H3 InvoiceNow scenario | No Django/pytest stack | Run the Q1/Q2 scenario tests in the dev compose stack (build_coverage_ledger against a Q1-issued, Q2-tax-point invoice) |
| H4 reverse-charge E2E | No local E2E execution | Create an `IMPORTED_SERVICE` + `RS` purchase in Docker; assert the coverage `supply_type` |
| H5 corrected-procedure drill | The runbook rewrite is pending | Re-run this pass's sentinel/replay drill against the corrected §20 (expect zero mixed state) |
| H6 fix chain | Would mutate the lockfile | On a scratch branch: `npm audit fix && npm run typecheck && npm run lint && npm run build:server && npx vitest run && npm audit` |
| M1 runtime tests | No Django stack | Inter-bank-transfer unit test + `assertNumQueries` on `return_service.py:5052` |
| M3 benchmark | No seeded PG17 app data | Seed 1k/10k/50k coverage rows; measure latency/payload with and without pagination |
| M5 full battery | Bounded subset executed | Rich-population upgrade, full negative-probe battery, mid-transaction kill/replay; then land the harness as CI |
| M9 passkey ceremony | No browser | Run a real passkey ceremony against the public hostname after the H1 cutover |

---

## 10. Remediation plan (risk-ordered)

1. **Cut the public mirror to production posture (H1, M8, M9).** `config.settings.production`, production Next build, admin disabled, HTTPS redirect, `Secure` cookies, enforcing CSP, `HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_BUILD_SHA`, and the public WebAuthn pair (the E099 guard then verifies it at boot). Closure: the H1 probe set comes back clean and `build_sha` appears.
2. **Close the key/denylist gap (H2).** Denylist the runner default and every documented dev default; require operator-supplied high-entropy production secrets. Closure: boot tests for rejected candidates and an accepted high-entropy key.
3. **Rewrite the §20 restore as a fail-closed procedure (H5).** Drop/recreate (or fresh-cluster swap) with `ON_ERROR_STOP=1`, the 48/158 census after restore, and off-container backup storage. Closure: the drill re-run shows zero mixed state.
4. **Patch the frontend advisories (H6).** Scratch-branch `npm audit fix` + the four gates + a clean audit. Closure: `npm audit` 0 high with gates green.
5. **Add the InvoiceNow transaction-date basis (H3)** and **cohort/exclusion model (H4)** with the scenario tests; re-adjudicate `ME` with the tax owner.
6. **Fix M1's netting + hoist** with the two unit tests; **M2's FROM-version pre-check + pre-flight adoption (p288/p294)**; **M3's additive pagination** with the benchmark.
7. **Enable branch protection (M6).** Closure: the API shows an enabled configuration.
8. **Land the M5 parity harness as CI** so every future rung proves fresh-vs-upgraded parity mechanically (this pass's harness is the working reference).
9. **Product decision on the M4 residual** (whether the dashboard card should ride the statutory monitor's verdict); the statutory monitor itself needs no remediation.

---

## 11. Appendices

### A. Severity rubric
Critical = security vulnerability/data loss/production crash; High = wrong common-path behaviour, missing critical error handling, or release-blocking control gap; Medium = edge-case bug, scale/perf issue, or missing important test; Low = style/consistency; Informational = suggestion or verification limitation. Verification limitations are not inflated into product defects (M5's residual is a process gap; M4's residual is a product choice).

### B. Command index
- Source probes: local working tree at `8f38de9d` (doc-only drift from `2a09a999`, proven by `git diff --stat 2a09a999..HEAD`).
- Live probes: `GET http(s)://ledgersg-api.jesspete.shop/health/`, `GET /admin/login/`, `GET /api/v1/nonexistent-audit-probe-xyz/`, `POST /api/v1/auth/webauthn/passwordless/begin/`, `GET https://ledgersg.jesspete.shop/`.
- GitHub API: `GET https://api.github.com/repos/nordeim/ledgersg/branches/main`.
- npm: `npm audit --json` and `npm audit --omit=dev --json` (2026-12-24 registry).
- PostgreSQL: census probes on `ledgersg_dev`/`test_ledgersg_dev` (48/158); the M5 scratch harness (12 rungs + 11-dimension catalog diff + negative probes); the H5 sentinel/replay drill. All scratch databases dropped; the dev databases re-verified untouched (48/158) after the work.

### C. Artifact manifest
Probe outputs were captured in session temp storage (`/tmp/opencode/`) and are not committed. No repository file was modified; no scratch commit exists. The four scratch databases (`audit_parity_upgrade`, `audit_parity_upgrade_test`, `audit_parity_fresh`, `audit_parity_fresh_test`, `audit_h5_drill`) were created and dropped.

### D. Redaction statement
Development key values, tokens, cookies, and any credential material are described by property only (length, prefix class, rejection predicate). The committed Docker Hub PAT and signing-key material referenced by Report 2's Critical items are not reproduced. The tracked `docs/z_sandbox_external_url_env_fix.gz` is noted by presence and size, contents not reproduced.

### E. Corrections register (this pass vs the initial pass)

| Item | Initial pass said | This pass found | Effect |
|---|---|---|---|
| H5 | §20/Appendix C "not found"; finding Superseded | Both exist at `:651/:694`; instruction verbatim; drill executed | **Re-opened High** |
| H6 | Advisory IDs exist; npm not run; Unverifiable | npm audit executed: 2 high, versions in range | **Verified High** |
| M1 | Function absent; Superseded/Unverifiable | Function exists at `gst/services/return_service.py:5052-5074`; both defects verified | **Re-opened Medium** |
| M4 | "No statutory monitor was found" | Monitor exists end-to-end (service/API/banner, ADR-P182) | **Superseded/Closed** |
| M5 | Unverifiable | Harness executed: parity green, residuals named | **Partially closed** |
| M7 | "No `sid` truthiness gate found in mfa_service" | Gate exists at `mfa_service.py:1027` — fail-closed; closed verdict stands | Evidence corrected, disposition unchanged |
| M9 | Live `rpId` not observed; boot check proposed as a fix | Live `rpId:"localhost"` observed; E099 guard already exists (dev-profile-exempt) | Live half Verified; recommendation corrected |
| Line anchors | Several stale (`views.py:157-200`, `dashboard_service.py:110-117`, `run_z_sandbox_tests.sh:45`, `coverage_service.py:204-216`) | Corrected in place (`views.py:345-418`, `dashboard_service.py:226-235`, `run_z_sandbox_tests.sh:62`, `coverage_service.py:399-419/684-690`) | Citations aligned |

---

Validation complete. The report docs/Independent_Code_Review_Audit_Report_2026-12-23_3.md has been updated (the only modified file; the planning sections are preserved intact, the audit-report section is rewritten with executed evidence).
What I validated and found
Environment unlocked more than the report assumed — the local PG 17.12 server, live npm registry, and reachable public mirror let me execute checks the initial pass had to leave Unverifiable. Since the 11 commits after the pinned SHA touch only audit docs, working-tree reads are reads of the pinned SHA.
Three initial-pass verdicts were wrong and are corrected
Finding	Initial pass said	Executed/verified reality
H5 (pg_dumpall runbook)	"§20/Appendix C not found" → Superseded	Both exist (runbook lines 651/694). Executed the sentinel/replay drill on a scratch DB: the documented snapshot form contains 0 DROP statements, the replay raised duplicate-object errors and continued, and post-snapshot data survived — mixed state, not a revert. Re-opened High
M1 (_journal_cash_magnitude)	"Function absent" → Superseded	Exists at gst/services/return_service.py:5052-5074 (exactly R2's cited lines). One-sided sum (inter-bank transfers count as settlement) + per-allocation cash_gl_ids N+1, both source-verified. Re-opened Medium
M4 (statutory threshold)	"No statutory monitor found"	The monitor exists end-to-end — turnover_monitor_service.py (ADR-P182: calendar-year CRITICAL, evidenced-forecast WARNING), turnover-status/snapshots API endpoints, and a frontend banner with tests. Superseded/Closed (honest-label half verified)
Flips from Unverifiable → Verified by execution
- H6: live npm audit — 2 high: es-toolkit 1.44.0 (production tree via recharts, code-injection GHSA-mc5p-3gj7-h877) and parse5 8.0.0 (dev via jsdom, DoS).
- M5: ran the full 12-rung upgrade harness (v1.2.89→v1.2.101 on scratch DBs) — all rungs exit 0, and the catalog is byte-identical across 11 dimensions; behavioral probes identical on both paths. Residual: the harness isn't a CI gate.
- H1/M8/M9 live probes: all re-executed — plain HTTP 200, DEBUG 404 pages, rpId:"localhost" (previously unobserved), Turbopack dev chunks, report-only CSP, telemetry without build_sha.
- M2: live census reads 48/158 on both DBs (the guard would fire); sharpened the inventory — 15 of 33 rung scripts lack _rung_pre_flight, including two post-P286 stragglers (p288/p294).
- M9 correction: the proposed boot check already exists (E099, production.py:672-740) but is dev-profile-exempt by design — the real fix is the recipe + the H1 cutover.
Verdict unchanged, now stronger
NO-GO stands with 6 open High (H1–H6) and 6 open Medium; M4 superseded, M7 closed (with its evidence corrected — the if not sid gate does exist at mfa_service.py:1027 and is fail-closed). All stale line anchors were corrected in place, and a corrections register (Appendix E) documents every initial-pass error. No repository source, dev database, or scratch commit was left behind — the four scratch databases were dropped and ledgersg_dev re-verified at 48/158.

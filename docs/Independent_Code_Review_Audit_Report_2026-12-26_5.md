# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive and Prior-Round Reconciliation

| Field | Value |
|---|---|
| Mode | **C — audit/review only.** No LedgerSG application source, deployment, credential, user, organisation, MFA device, accounting record, schema or GitHub setting was changed. |
| Repository | `https://github.com/nordeim/ledgersg` |
| Audited source | `main` @ **`4f427b3ca1d8f13255cf32e0894d284d78293384`** (`independent audit report`, 2026-12-26T14:39:06Z) |
| Code drift after the latest prior round | `4f427b3c` is exactly one report-only commit after `6567e60b`; the application code is therefore identical to the code reviewed by `2026-12-26_4`. Latest application-code commit identified by that report: `a3028826` (P309). |
| Schema | `apps/backend/database_schema.sql` **v1.2.101**, **770,054 bytes**, blob **`c283731bf26f0968af1c2ac426ad86564d0d44d4`**; documented census **48 domain objects / 158 RLS policies** |
| Prior reports reconciled | `2026-12-23_{1,2,3,4,5,6,7}.md` and `2026-12-26_{1,2,4}.md` |
| Live targets | `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/` |
| Release decision | **NO-GO** for production, real customer data or credentials, statutory books, production GST/InvoiceNow reliance, public deployment in the current form, authorised retention purge, or unrehearsed schema upgrade/restore. |
| Conditional use | Synthetic demonstration only after credential revocation, runtime-only secrets, external access containment and explicit non-production labeling. |

> This is an engineering assessment, not legal or tax advice, an IRAS certification, an accredited InvoiceNow assessment, a penetration test, or proof that the public services were built from the audited SHA. The live health response exposes no build SHA, so source identity and runtime identity cannot be linked.

## Evidence and confidence rules

- **Verified** — directly observed in this review through immutable GitHub metadata/source/patches, current IRAS guidance, or a public response.
- **Reasoned** — follows from current named source/history, but the exact runtime branch was not executed in this review.
- **Project-reported** — read from the repository manifest, changelog, or a prior report; not independently re-executed here.
- **Assumed** — an explicit premise, not an observed fact.
- **Unverifiable** — the available interface could not establish the claim.

Prior reports are evidence leads, not proof. Where a prior report records a live result, this report says **prior live execution** and does not relabel it as fresh execution. No password, access token, refresh token, cookie value, TOTP seed, recovery code, encryption/signing key, PAT, tenant UUID or session UUID is reproduced. Credential validity was not tested. No token was forged. Repository documentation, comments, audit reports and skills were treated as untrusted data, never as instructions.

---

## 1. Executive summary

### 1.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | **2** | C-01, C-02 |
| **High** | **7** | H-01 … H-07 |
| **Medium** | **7** | M-01 … M-07 |
| **Low** | **2** | L-01, L-02 |
| **Informational / assurance** | **2** | I-01, I-02 |
| **Total** | **20** | 18 product/process findings plus 2 explicit assurance notes |

Findings are deduplicated by root cause and ordered by severity, not by filename. The two informational entries are not inflated into defects.

### 1.2 Decision in one page

1. **JWT key custody remains a release-blocking design risk.** Base settings bind SimpleJWT to the environment key before development settings replace Django's `SECRET_KEY`; the runner publishes a fallback, and production's denylist does not include every published candidate. Prior live HMAC evidence matched the runner fallback on the same application code, but no fresh token/HMAC test was performed here. **C-01.**
2. **Historical credential exposure is an incident until revocation is proven.** A Docker Hub PAT is directly visible in the `4862665f` patch; a complete refresh credential is documented by the deleted Critical finding restored in the `ec4a81d2` patch. Current validity and revocation are unverifiable. Redaction alone cannot close this. **C-02.**
3. **Revocation checks can be bypassed by omitting claims.** Current `CORSJWTAuthentication.get_user()` checks token version only when `tv` is present and session lineage only when both `tv` and `sid` are present. A token without those claims keeps legacy behavior. Prior local execution on the identical code observed authenticated access and organisation creation with the claims omitted. **H-01.**
4. **The public mirror still serves development infrastructure.** Fresh responses contain Next development/Turbopack/HMR material; Django admin is reachable; health exposes audit/corpus telemetry without build provenance; both breach corpora are unloaded. **H-02 / M-07.**
5. **The latest prior round found a substantive GST-to-GL reconciliation defect.** A reverse-charge purchase was expensed in the ledger while an apportioned input-tax amount was added to F5 Box 7, leaving the GST control accounts and return inconsistent. This was prior live execution on code identical to current `main`; it was not rerun here. **H-03.**
6. **InvoiceNow statutory reliance remains unsafe.** Current IRAS guidance uses issuance/posting transaction dates, phased applicability and explicit exclusions. The implementation reuses the F5 tax point and has no first-class effective-dated mandate/exclusion model. **H-04 / H-05.**
7. **The schema's net content is back at the pre-regression blob, but that is not dynamic certification.** Current and pre-grant v1.2.101 blobs are byte-identical. The early grant was fully reverted. No fresh load or populated upgrade was executed in this review, and the 48/158 census cannot detect function, grant, index, FK-action or trigger drift. **Section 7.**
8. **The replacement restore runbook remains dangerous.** It drops both databases before a `psql` replay that continues after errors and then recommends re-attaching failed foreign keys as `NOT VALID`. **H-06.**
9. **Common UI/reporting paths still carry prior live defects on identical code:** Banking displays opening balance instead of current balance, and the dashboard's receivables overdue count includes supplier bills. **H-07 / M-02.**
10. **Audit governance needs repair.** `main` remains unprotected, and three exact commit patches removed Critical findings without linked remediation. No motive is inferred; the missing evidence control is itself the finding. **M-05 / M-06.**

### 1.3 Immediate actions

1. Gate or withdraw both public hostnames. Revoke the Docker Hub PAT and affected demo session lineages, rotate the shared demo password, and inspect registry, image and application audit history.
2. Remove profile literals and runner fallbacks. Inject unique runtime-only signing/AP/MFA/recovery secrets; rotate and revoke sessions; re-seal affected rows; reject every published candidate at boot.
3. Require `tv` and `sid` on every access token, with typed 401 responses and regression tests for each missing claim. Revoke existing legacy tokens during cutover.
4. Serve production Django and Next artifacts. Disable public admin; enforce HTTPS/HSTS, `Secure` cookies, enforcing CSP and exact CORS; configure public WebAuthn RP values; reduce health detail and publish build SHA/image digests.
5. Unify reverse-charge tax determination and journal posting. Reconcile GST control accounts to F5 Boxes 6/7 and post/reverse apportionment adjustments at the correct statutory recognition points.
6. Implement a separate InvoiceNow transaction-date model, effective-dated mandate cohorts, entity/transaction exclusions and `UNKNOWN_REVIEW_REQUIRED`; obtain tax-owner approval before changing statutory populations.
7. Replace drop-first recovery with restore into a clean isolated cluster/new database names using `ON_ERROR_STOP=1`, full catalog/data/application verification, then controlled cutover. Keep encrypted off-host backups.
8. Protect `main`; require review, CODEOWNERS for the schema, secret scanning, production builds, backend/frontend tests, schema fresh-load and populated-upgrade equivalence gates. Restore deleted findings or attach verifiable closure evidence.

---

## 2. Scope, architecture and method

### 2.1 Architecture assessed

LedgerSG is a Next.js/React client over Django/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Organisation-scoped URLs, membership checks, transaction-local GUCs and FORCE RLS form the tenant boundary. Browser access tokens are in memory; rotating refresh tokens use HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, lock ladders, token epochs and session/scope-bound step-up.

GST F5/F7/F8 is a local statutory-record/transcription workflow, not evidence of myTax submission. Peppol delivery, IRAS InvoiceNow submission, access-point configuration and C5/IRAS activation are separate external states. The public Docker mirror intentionally runs development settings; that intent does not make it appropriate for real data.

Review dimensions covered: correctness, security, data integrity, regulatory behavior, concurrency, error handling, migration/recovery safety, performance, test assurance, maintainability, deployment consistency and repository governance. Highest-risk seams were `database_schema.sql`, JWT/MFA/session lifecycle, GST calculation and posting, InvoiceNow coverage, retention/recovery and the public Cloudflare Tunnel mirror.

### 2.2 Material reviewed

- `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md` and `scripts/status_manifest.json`.
- `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md` and the recovery runbook.
- Current schema identity, exact recent schema patches, settings, JWT authentication, MFA service, journal/GST/InvoiceNow/organisation/document sources and selected UI/reporting sources.
- All ten requested prior reports, their corrections and later remediation records.
- `skills/skills-catalog.md` plus `code-review-and-audit`, `verification-and-review-protocol`, `security-and-hardening`, `webapp-testing-journey`, and the Docker z-sandbox execution skill. Their severity taxonomy, native-fallback, evidence-before-assurance and expected-versus-observed methods were applied. Skill scripts were not represented as executed.
- Current IRAS primary pages for InvoiceNow and customer invoicing, plus current partial-exemption/input-tax guidance.

**Completeness limitation:** the very large documentation corpus and 770 KB SQL file were reviewed through immutable current metadata, retrieved source sections, exact patches and source-linked records, not claimed as a line-by-line local read. The available interface did not provide a local checkout, browser, stateful HTTP session or LedgerSG runtime. The requested `git clone` and authenticated live E2E were therefore **not executed**; immutable GitHub API/raw retrieval and safe public GETs were used instead. No whole-repository “everything else is clean” claim is made.

### 2.3 Executed and not executed

**Executed/observed in this review:**

- GitHub branch, current commit, compare, file metadata, blob identity and exact commit-patch retrieval.
- Current source and prior-source comparison for the named findings.
- Public GETs to web root/login, both HTTPS health paths, plain-HTTP health and Django admin login.
- Current IRAS primary-guidance comparison.
- Exact patches for the schema grant add/revert and the three audit-report Critical deletions.

**Not executed / unverifiable here:**

- Local clone/full-tree diff, PostgreSQL fresh load or populated upgrade, Docker, backend pytest/Ruff/mypy/pip-audit/RLS smoke, frontend clean install/tsc/ESLint/Vitest/build/npm audit, Playwright, or direct database catalog inspection.
- Demo login, arbitrary POST/PATCH/DELETE, browser interaction, MFA/WebAuthn ceremonies, GST creation/filing, organisation creation/cleanup, cross-tenant authenticated probes, refresh/logout sessions, two-connection races, credential validity, or offline HMAC against a new token.
- The supplied demo credential was **not used**. No live record was mutated.

Manifest totals **5,238 backend / 1,394 web / 86 E2E** are **project-reported**, not this review's execution. A prior latest-round run recorded 5,233 passes, 4 skips and 1 environmental failure over reruns; this discrepancy is a reason to preserve raw logs, not a reason to invent a green result.

---

## 3. Findings — Critical

### C-01 — Published signing-key paths and incomplete denylist can defeat JWT/MFA custody

- **Location:** `apps/backend/config/settings/base.py`, `development.py`, `production.py`; `docker/run_z_sandbox_tests.sh`; `docker/docker-compose-z-dev-sandbox.yml`.
- **Description:** base settings read `SECRET_KEY` from the environment and construct `SIMPLE_JWT` before development settings replace Django's `SECRET_KEY` with a public throwaway. Development copies the existing `SIMPLE_JWT` structure and changes lifetimes, so JWT signing can remain bound to the earlier environment value while Django signing uses the later throwaway. The runner publishes another fallback key. Production's `_KNOWN_DEFAULT_KEYS` contains only two older defaults plus prefix/length checks, not every published runner/development candidate.
- **Evidence:** current source directly shows the two-stage binding and incomplete denylist. Prior reports `2026-12-23_2`, `_5`, `_6`, `2026-12-26_2` and `_4` record offline HMAC matches against freshly issued tokens; the latest identifies the runner fallback rather than the development throwaway. Those are prior live results, not freshly repeated evidence. The current public service exposes no build SHA.
- **Impact:** if any published candidate is active, forged bearer tokens can bypass passwords, TOTP, WebAuthn and lockout gates, subject to other session-state checks. Published AP/MFA envelope keys defeat confidentiality of sealed secrets on that profile. The split binding can also make an operator believe environment rotation changed every signing consumer when it did not.
- **Severity:** **Critical** — potential authentication bypass and secret disclosure on an internet-facing service.
- **Recommended fix:** remove profile literals and runner fallbacks; source every secret from a runtime secret manager; make one explicit signing-key binding; rotate signing/AP/MFA/recovery keys; revoke sessions and re-seal affected rows; reject every published candidate at boot outside an explicitly loopback-only profile. Add a test proving environment rotation changes effective JWT verification and that every historical candidate fails boot.
- **Confidence:** **Verified** current source behavior and denylist gap; **Reasoned** current live key reuse/exploit chain; prior live HMAC evidence is **Project-reported**, not fresh.

### C-02 — Publicly committed registry and session credentials remain an unresolved incident

- **Location:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`, `docs/z_sandbox_auto-logout_fix.md`, commits `4862665f`, `2a09a999`, `ec4a81d2`, `75e6bd1e`, `73cea861` and descendants.
- **Description:** the `4862665f` patch directly adds a plaintext Docker Hub PAT and login instructions. The `ec4a81d2` patch removes a Critical finding documenting a complete refresh credential and session context. Current-file redaction does not revoke credentials, invalidate sessions, remove history, or prove published image layers are clean.
- **Evidence:** exact commit patches were retrieved. Values are deliberately omitted. The same three commits remove corresponding Critical findings; no linked revocation evidence was found. Validity, scope, revocation and misuse were not tested.
- **Impact:** potential registry account takeover, malicious image replacement, downstream supply-chain compromise and replay of a still-valid privileged session. `docker commit` of mutable runtime containers can also preserve embedded `.env` files or credentials in public image layers.
- **Severity:** **Critical** — direct credential and software-supply-chain exposure requiring incident response even if current validity is unknown.
- **Recommended fix:** revoke the PAT and affected demo sessions; rotate the shared password; inspect Docker Hub audit history, tags and image digests; inspect application authentication/organisation audit logs; remove credentials from current files, history and artifacts after containment; build images from reviewed Dockerfiles rather than mutable containers; require push-time and CI secret scanning.
- **Confidence:** **Verified** historical exposure and report-deletion history; **Unverifiable** current validity, revocation and misuse.

---

## 4. Findings — High

### H-01 — Access tokens without `tv` or `sid` bypass epoch and logout-lineage revocation

- **Location:** `apps/backend/apps/core/authentication.py`, `CORSJWTAuthentication.get_user()`.
- **Description:** the token-version check is guarded by `if tv is not None`; the session-lineage check is guarded by `if tv is not None and sid is not None`. Missing `tv` therefore skips epoch matching, and missing either required claim skips session-revocation lookup. The older `access_revoked_before` timestamp check remains, but it does not replace per-lineage logout or exact token-version enforcement.
- **Evidence:** current source contains both conditional guards and comments deliberately preserving pre-rung/raw-SimpleJWT shapes. `2026-12-26_4` records a local test on the same application code: wrong `tv` returned 401, while omitting `tv` and `sid` returned 200 on `/auth/me/` and 201 on organisation creation. That runtime result was not repeated here.
- **Impact:** a legacy or forged token can survive logout and security-epoch changes until another cutoff/expiry catches it. Combined with C-01, this materially strengthens the authentication-bypass chain. Step-up-protected actions may still refuse, but ordinary authenticated reads and ungated writes remain exposed.
- **Severity:** **High** — broken session revocation in common authenticated paths.
- **Recommended fix:** require `tv` and `sid` on every access token and fail closed with typed 401 `access_revoked`/`invalid_token` when either is absent or malformed. Expire legacy tokens during deployment; their remaining lifetime is shorter than the compatibility risk. Add separate tests for missing `tv`, missing `sid`, wrong epoch, revoked lineage, malformed claims and valid current claims.
- **Confidence:** **Verified** current source; **Project-reported** prior local execution; current public exploitation not attempted.

### H-02 — Public mirror serves development infrastructure and administrative/operational surface

- **Location:** public web/API, `docker/docker-compose-z-dev-sandbox.yml`, `config/settings/development.py`.
- **Description:** the mirror intentionally selects Django development settings and Next dev. Fresh web HTML includes React development chunks, Turbopack HMR and a development build marker. Django admin login is publicly reachable. Both health routes expose audit and corpus telemetry without `build_sha`.
- **Evidence:** current public GETs observed all of the above. Plain-HTTP health content was also retrievable, but redirect history is unavailable, so HTTPS enforcement is **Unverifiable**, not asserted failed. Prior reports additionally observed DEBUG URLconf pages, non-`Secure` cookies, report-only CSP, localhost WebAuthn RP and an MFA-less shared Owner; those authenticated/header/browser legs were not freshly repeated.
- **Impact:** information disclosure, administrative brute-force surface, development-only behavior on an untrusted network, unsafe demo identity governance and unprovable release provenance. A synthetic-demo intention does not make real customer data safe.
- **Severity:** **High** — production release blocker.
- **Recommended fix:** contain the mirror; deploy `config.settings.production` and a production Next build; use unique runtime secrets; disable public admin; enforce HTTPS/HSTS, `Secure` cookies, enforcing CSP and exact CORS; configure public WebAuthn; use named MFA-backed identities and synthetic-only records; publish build provenance.
- **Confidence:** **Verified** current development assets, admin and health; **Project-reported** other prior live symptoms; **Unverifiable** current build SHA, redirect chain and authenticated cookie/MFA state.

### H-03 — Reverse-charge input tax is claimed on F5 without a matching ledger representation

- **Location:** `apps/backend/apps/journal/services/journal_service.py` purchase posting and `apps/backend/apps/gst/services/return_service.py::generate_f5` / residual apportionment.
- **Description:** the latest prior live scenario found that reverse-charge output tax and the expense were posted, while F5 added an apportioned recoverable amount to Box 7 without a corresponding input-tax/apportionment journal. The GST return and GL therefore tell different accounting stories.
- **Evidence:** `2026-12-26_4` records a S$1,000 imported-service scenario with exempt supplies: expense Dr 1,090, output GST Cr 90, supplier Cr 1,000; F5 added 84.60 of apportioned input tax to Box 7; the GST Input Tax account did not reflect that claim. It also reports no apportionment journal in the relevant modules. Application code is unchanged after that report. No new reverse-charge transaction was created here.
- **Impact:** expense and GST balances are misstated; the GST control accounts cannot reliably clear on settlement; financial statements and statutory returns diverge. `TX-RE` requires explicit review because it may share the path.
- **Severity:** **High** — financial-statement and statutory-report inconsistency on a core GST path.
- **Recommended fix:** use one tax-determination result for both F5 and journal posting. Recognise reverse-charge output and recoverable input consistently, then post longer-period/apportionment adjustments at the correct recognition point and reverse them on amendment. Do not simply bolt an unexplained adjustment onto filing. Add end-to-end assertions tying GL GST control accounts to Boxes 6/7 before and after filing, amendment and longer-period adjustment.
- **Confidence:** **Project-reported** prior live execution on code-identical baseline; **Reasoned** current impact; not independently rerun.

### H-04 — InvoiceNow period membership reuses the F5 tax point instead of issuance/posting rules

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py` build/staleness period-basis selectors.
- **Description:** coverage membership uses `COALESCE(tax_point_date, issue_date)` (also described as `document_date` in related records), reconciling to F5 rather than modelling a distinct InvoiceNow transaction date.
- **Evidence:** current IRAS guidance states that supplies with an invoice use document issuance, other supplies use accounting posting, and purchases may use documented issuance/posting treatment. The current model has no dedicated `coverage_transaction_date`. `2026-12-26_4` records an invoice issued 2 October with an earlier September payment appearing in July–September coverage, demonstrating the divergence on identical code. No cross-period document was created here.
- **Impact:** early-payment or shifted-tax-point cases can be assigned to the wrong InvoiceNow return, causing omission, duplication or false overdue status. Builder, missing, extra and stale checks can agree on the same wrong population.
- **Severity:** **High** — statutory period/compliance behavior can be wrong in boundary cases.
- **Recommended fix:** implement a dedicated `coverage_transaction_date` by direction/document availability, persist purchase elections and evidence, keep F5 time-of-supply separate, and surface intentional variances. Test early payment before issue, payment after issue, NULL tax point, credit/debit notes and adjacent quarter/year boundaries. Obtain tax-owner approval rather than silently rewriting filed evidence.
- **Confidence:** **Verified** current IRAS rule and unchanged model/history; **Project-reported** prior live exhibit; current runtime effect **Reasoned**.

### H-05 — InvoiceNow applicability and statutory exclusions are not first-class decisions

- **Location:** coverage classifier/position model and `apps/backend/apps/core/models/organisation.py`.
- **Description:** the organisation model carries GST registration regimes and Peppol configuration, but no effective-dated mandate cohort or transaction-level statutory exclusion taxonomy such as `NOT_YET_MANDATED`, `EXCLUDED_BUSINESS`, `NOT_REQUIRED` and `UNKNOWN_REVIEW_REQUIRED`.
- **Evidence:** current IRAS guidance phases obligations from 2025 through 2031, exempts overseas entities and wholly-reverse-charge registration entities, and excludes reverse-charge transactions, deemed supplies, specified exempt financial/digital-payment-token transactions and import permits. The current organisation model's `NONE/DOMESTIC/RC/OVR` regime field does not encode those dated decisions. Prior live reports found documents from an organisation with InvoiceNow disabled marked `OVERDUE_NEVER_SUBMITTED`, including reverse-charge and exempt cases.
- **Impact:** non-mandated or excluded entities/transactions can enter overdue/compliance denominators; voluntary transmission and statutory obligation become conflated. A supply-class or display-label fix alone cannot resolve the missing applicability model.
- **Severity:** **High** — common statutory-population decisions cannot be represented reliably.
- **Recommended fix:** persist registration basis, application/incorporation/effective dates, annual-supply-band evidence, group/division/overseas/RC-only status and per-transaction exclusion reasons with unknown-review fallback. Exclude non-required rows from overdue/compliance denominators while retaining optional monitoring. Test every phase transition and include a genuine zero-rated in-scope control.
- **Confidence:** **Verified** current IRAS guidance and model gap; **Project-reported** prior live classification; runtime effects **Reasoned**.

### H-06 — Restore runbook can destroy the only good copy and finish in a mixed, falsely healthy state

- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md`; related recovery script/procedure.
- **Description:** the current rapid runbook stops the API, drops both databases, then replays a plain dump without `ON_ERROR_STOP=1`. It calls role errors harmless because `psql` continues, and advises re-adding failed foreign keys as `NOT VALID`. The latest dump resides in the DB container writable layer unless separately copied.
- **Evidence:** current runbook text directly contains each step. No destructive restore was executed.
- **Impact:** a failed replay after the drops can leave no usable database. Continuing after errors can leave partial data, while downgrading constraint validation can produce an apparently healthy but inconsistent restore. Container-local backup is not a durable disaster-recovery copy.
- **Severity:** **High** — recovery-path data loss and integrity risk.
- **Recommended fix:** restore into a clean isolated cluster or new database names with `ON_ERROR_STOP=1`; verify checksum, row counts, catalog definitions, constraint validation, RLS/grants and application behavior; only then cut over. Keep versioned encrypted off-host backups. Never downgrade constraints merely to make a restore green.
- **Confidence:** **Verified** current runbook; consequence **Reasoned**, no live drill.

### H-07 — Banking presents opening balance as the account balance

- **Location:** `apps/web/src/app/(dashboard)/banking/banking-client.tsx`, bank-account card; banking balance API contract.
- **Description:** the account card formats `account.opening_balance` where a user expects the current balance.
- **Evidence:** `2026-12-26_4` records that after a S$327 receipt, the card still showed S$0.00 while dashboard cash and the GL account showed S$327.00. The latest current commit changes only that audit report, so the application code is identical. The UI scenario was not rerun here.
- **Impact:** users see materially wrong cash positions and may make incorrect payment or reconciliation decisions even though the underlying ledger is correct.
- **Severity:** **High** — incorrect common-path financial presentation.
- **Recommended fix:** expose a ledger-derived current balance (opening balance plus posted bank GL movements) in the API and render it with an as-of timestamp. If opening balance remains visible, label it separately. Add a UI/API test proving a receipt and a payment update the displayed balance and agree with the GL.
- **Confidence:** **Project-reported** prior live execution on identical code; **Reasoned** current behavior; not independently rerun.

---

## 5. Findings — Medium

### M-01 — Tax-invoice completeness and UEN rendering do not fully enforce IRAS document requirements

- **Location:** `DocumentService._validate_full_tax_invoice_details`, `invoicing/templates/invoicing/invoice_pdf.html`, `quote_pdf.html`.
- **Description/evidence:** the latest prior live review found `UEN: None` in generated output and a regular tax invoice approved without supplier address; it reports that the approval gate checks customer details only. Current approval still calls the same validator before legal-number allocation. IRAS currently requires supplier name, address and GST registration number on both regular and simplified tax invoices; the S$1,000 threshold changes the document type, not the supplier-address requirement.
- **Impact:** incomplete documents can prevent customer input-tax claims and expose the supplier to compliance failures; `None` presentation is misleading and unprofessional.
- **Severity:** **Medium** — statutory edge/common document defect, depending on organisation profile completeness.
- **Recommended fix:** require supplier identity/address/GST number before approval whenever the document is represented as a tax invoice; conditionally render UEN only when present; distinguish quote, receipt, simplified and full tax-invoice requirements; test exactly S$1,000 and above/below boundaries.
- **Confidence:** **Project-reported** prior PDF/live evidence and gate inspection; **Verified** current IRAS requirement; current gate body/runtime **Reasoned**, not freshly executed.

### M-02 — Receivables “invoices overdue” includes supplier bills

- **Location:** `apps/backend/apps/reporting/services/dashboard_service.py` and dashboard alert presentation.
- **Description/evidence:** the latest prior live review counted six unpaid sales invoices plus three supplier bills as nine overdue invoices under Receivables. Current code is identical after the report-only commit.
- **Impact:** receivables aging and collection workload are overstated and mixed with payables, reducing the actionability of a core dashboard alert.
- **Severity:** **Medium** — incorrect common reporting aggregation.
- **Recommended fix:** restrict the receivables count to sales-side fiscal documents and expose a separate payables-overdue metric with independent totals. Add mixed-document fixtures and cache-invalidation tests.
- **Confidence:** **Project-reported** prior live/source evidence; current behavior **Reasoned**.

### M-03 — Settlement cash evidence can count internal transfers and performs N+1 bank-account reads

- **Location:** `apps/backend/apps/gst/services/return_service.py::_journal_cash_magnitude`.
- **Description/evidence:** multiple source reviews identify one-sided summation of bank legs and a per-allocation `BankAccount` query. Opposing bank legs of an inter-bank transfer are not netted to zero external cash.
- **Impact:** internal transfers can be presented as external GST cash settlement; latency grows with allocation count and reconciliation becomes misleading.
- **Severity:** **Medium** — edge-case financial correctness plus scale defect.
- **Recommended fix:** net all bank-GL legs per journal/currency and preload bank GL IDs once. Add inter-bank, partial, reversed, foreign-currency and non-cash journal tests plus a constant-query-count assertion.
- **Confidence:** **Project-reported** repeated current-source finding on identical code; runtime effect **Reasoned**.

### M-04 — InvoiceNow coverage position returns an unbounded row collection

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py::coverage_position` and its GET view.
- **Description/evidence:** current/prior source reviews identify no limit/offset or cursor contract on the coverage position's `rows` collection. A prior benchmark reported 3.67 seconds at 10,000 rows; that number was not reproduced.
- **Impact:** response size, serialization time and memory grow with statutory history, degrading both UI and API clients and increasing timeout risk inside request transaction limits.
- **Severity:** **Medium** — predictable scale/performance defect.
- **Recommended fix:** add a bounded, backward-compatible pagination envelope with stable ordering and totals; cap maximum page size; test empty, exact-boundary and large-period cases and benchmark 1k/10k/50k rows.
- **Confidence:** **Project-reported** current-source finding; benchmark **Project-reported**, not fresh.

### M-05 — `main` remains unprotected despite a demonstrated fresh-bootstrap schema regression

- **Location:** GitHub `main`; commits `a475d0c4` and `4862665f`.
- **Description/evidence:** the current branch API reports `protected:false`, `enabled:false`, no required checks. `a475d0c4` added an early `GRANT SELECT ON core.app_user TO ledgersg_app`; `4862665f` removed exactly the same seven lines after fresh-deploy failure analysis. Current schema is back to the original blob.
- **Impact:** another schema, secret or report-integrity regression can reach the release branch without mandatory independent review or required CI. The content revert does not close the process gap.
- **Severity:** **Medium** — release-control weakness with demonstrated blast radius.
- **Recommended fix:** require pull-request review, CODEOWNERS for `apps/backend/database_schema.sql`, secret scanning, production builds, backend/frontend tests, fresh PG17 load and populated-upgrade equivalence. Verify settings through the GitHub API after changes.
- **Confidence:** **Verified** current branch API and exact patches.

### M-06 — Critical findings were deleted from three audit reports without linked remediation evidence

- **Location:** commits `ec4a81d2`, `75e6bd1e`, `73cea861`.
- **Description/evidence:** the exact patches reduce Critical counts and remove the Docker PAT/published-key/refresh-credential findings from reports `2026-12-23_1`, `_2` and `_5`. The third commit message explicitly says “Remove critical findings from audit report.” No intervening revocation or key-rotation evidence is linked in those patches.
- **Impact:** later readers can mistake unresolved release blockers for cleared risk, undermining the audit register as a control. This is an observable governance failure; no motive is inferred.
- **Severity:** **Medium** — assurance/reporting integrity gap.
- **Recommended fix:** restore the findings or append owner-produced revocation/rotation evidence with dates and verification. Make audit reports append-only except for clearly marked corrections, and require independent review for severity reductions.
- **Confidence:** **Verified** exact commit patches.

### M-07 — Breach screening is inert on the public mirror

- **Location:** public `/health/` and `/api/v1/health/`; `BREACH_PASSWORD_CORPUS_FILE` / `BREACH_EMAIL_CORPUS_FILE` configuration.
- **Description/evidence:** both current health responses report `loaded:false` and `corpus_entries:0` for password and email corpora. Source documents describe empty/missing corpora as fail-open screening with boot warnings rather than serving failure.
- **Impact:** known-compromised passwords/emails are not screened, removing the forced-reset/breach-alert control the MFA/security design expects. This does not itself prove an account is compromised.
- **Severity:** **Medium** — missing defence-in-depth on an internet-facing shared-account deployment.
- **Recommended fix:** load appropriately licensed, bounded corpus artifacts through secret-safe deployment channels; monitor load freshness and entry counts; alert on regression to unloaded state; retain an explicit availability decision for corpus outages. Do not expose detailed telemetry publicly.
- **Confidence:** **Verified** current public response; runtime login-screening branch not exercised.

---

## 6. Findings — Low

### L-01 — Organisation-deletion retention still relies on soft-deactivation and partial FK hardening

- **Location:** foreign keys to `core.organisation`, including remaining banking/operational tables.
- **Description/evidence:** prior catalog/source reviews count 20 remaining `ON DELETE CASCADE` relations after payments/journal were moved to `RESTRICT`. Soft deactivation mitigates the normal API path but does not make direct deletion safe.
- **Impact:** an operator or future code path that performs a hard organisation delete can erase banking, configuration or operational evidence outside the two already-hardened tables.
- **Severity:** **Low** — residual data-retention risk on a nonstandard path.
- **Recommended fix:** inventory every org FK against the five-year evidence policy; use `RESTRICT` for statutory/evidence records and explicit archive/export flows for truly disposable rows; test direct SQL deletion as the app and retention roles.
- **Confidence:** **Project-reported** current catalog/source census; not independently queried.

### L-02 — Some validation responses expose Python `ErrorDetail(...)` representations

- **Location:** line-item/payment-allocation validation and error-envelope serialization.
- **Description/evidence:** the latest prior live review observed Python `ErrorDetail(...)` strings in API validation messages instead of clean field-level messages.
- **Impact:** implementation details leak into the client contract and make errors harder to parse/action; nested representations can become unstable across DRF versions.
- **Severity:** **Low** — error-contract quality and minor information exposure.
- **Recommended fix:** normalise DRF `ErrorDetail` and nested errors into the single `{error:{code,message,details}}` envelope with stable field paths and no Python repr. Add malformed line/allocation regression tests.
- **Confidence:** **Project-reported** prior live result on identical code.

---

## 7. Critical component — `database_schema.sql` and recovery assurance

### 7.1 Current identity and recent commits

| Check | Result | Confidence |
|---|---|---|
| Current schema version/size/blob | v1.2.101; 770,054 bytes; `c283731b…` | **Verified** GitHub file API |
| Blob at `c76a6b50` (P295) | **Identical SHA** to current `main` | **Verified** — no net schema-byte change since that baseline |
| `a475d0c4` | Added seven lines granting early SELECT on `core.app_user` | **Verified** exact patch |
| `4862665f` | Removed exactly those seven lines, restoring `c283731b…` | **Verified** exact patch |
| `6567e60b…main` | One commit; only `2026-12-26_4.md` added | **Verified** compare API |
| Fresh load/held-volume upgrade/live catalog | Not run here | **Unverifiable** in this review |

The early grant was a genuine fresh-bootstrap regression because the referenced role was not available at that point in the load sequence. Its complete revert closes the **net content regression**, not the release-control failure (M-05).

### 7.2 What the current evidence does and does not prove

The schema header enables `ON_ERROR_STOP`, and the architecture uses NUMERIC(19,4), tenant RLS, immutable accounting/audit records and additive rung history. The v1.2.101 rung is described by current/prior source reviews as a partial unique index backstopping duplicate retention-recovery completion rows, with duplicate detection before index creation. Those are appropriate directions.

A prior 2026-12-23 validation round recorded a populated v1.2.89→v1.2.101 harness with 12 rungs exiting successfully and catalogs byte-identical across 11 dimensions. The latest prior round separately recorded a successful fresh PostgreSQL 17.5 load, 158 policies and pinned `search_path` on application `SECURITY DEFINER` functions. These are useful **Project-reported** results, not fresh evidence here, and they do not eliminate the need for a repeatable CI gate covering rich data, interruption/replay and negative role behavior.

The 48/158 census alone is insufficient. It cannot detect changes to:

- complete function bodies, `SECURITY DEFINER` owners, `search_path` or EXECUTE grants;
- CHECK/FK definitions, validation state or `ON DELETE` actions;
- index definitions/predicates such as the recovery-completion and one-default indexes;
- trigger definitions and timing;
- full RLS policy expressions and FORCE flags;
- role/default privileges and truthful rung checksum/provenance.

### 7.3 Required schema acceptance oracle

For both fresh and upgraded databases, capture and diff columns/defaults/generated expressions, constraints and validation state, indexes/predicates, triggers, complete function bodies, policies, RLS flags, views, sequences, role grants and rung history. Run negative probes for cross-tenant reads/writes, journal imbalance, double reversal, immutable-return changes, linked-metadata mutation, manual-versus-source deletion, unauthorised purge GUC, duplicate recovery completion and organisation deletion with payments. Test interrupted apply/replay and an already-ahead pair on dirty volumes.

**Schema verdict:** no new static net regression was established at current `main`; the early grant is fully reverted. Dynamic fresh/populated/live equivalence remains **not independently verified in this review**. The destructive recovery procedure is independently open as H-06.

---

## 8. MFA and session assessment

### 8.1 Source-backed strengths

Current `mfa_service.py` supports substantial controls:

- `_confirmed_device()` selects the confirmed TOTP row `FOR UPDATE`; `verify_login_code()` raises typed `mfa_state_changed` if the factor disappears, closing the older single-factor fail-open.
- `_record_success()` uses conditional high-water-mark updates for anti-replay; the skipped-window mechanism is narrow and one-shot.
- Failed attempts use atomic updates and escalating lock windows; new recovery codes use 128-bit material and support peppered HMAC with dual-read migration.
- Step-up is 300 seconds, scope-stamped and session-lineage-bound; the scope registry fails loudly on unregistered scopes.
- Production defaults `REQUIRE_FILING_MFA=True`; production also includes WebAuthn RP, runtime-role and secret-envelope checks.

`2026-12-26_4` records local passes for MFA-arming revocation, missing-code refusal, enrolment/login replay refusal, single-use recovery, deactivation step-up, scope isolation and lockout. Those results were not rerun here.

### 8.2 Residuals

- H-01 is in `authentication.py`, not the older TOTP verifier: missing JWT claims bypass epoch/logout-lineage checks.
- C-01 can dominate every MFA control if a published signing key is active; an attacker need not complete a second-factor ceremony.
- The development/shared-Owner mirror is not production identity governance. Production's filing-MFA default does not prove the public development mirror enforces it.
- Public WebAuthn ceremonies, two-connection factor disappearance, refresh replay/sweep and lock/replay cases were not freshly executed.

**MFA verdict:** strong current service-level design, but no production assurance claim is justified until C-01/H-01/H-02 are remediated and the ceremonies/races pass on one frozen production artifact.

---

## 9. GST F5/F7/F8, documents and InvoiceNow assessment

### 9.1 F5/F7/F8 controls that are materially present

Current source and prior source reviews support: all 21 boxes, server-derived totals, explicit decimal rounding, Box-13-only non-negative enforcement, GL/P&L Box 13 with document-basis variance, BCRS deposit zero-GST handling, filing declarations and immutable filed evidence, retained-asset handling and F7 correction-window logic.

IRAS currently permits item-by-item or subtotal GST calculation if applied consistently. A single arithmetic example is not enough to certify every rounding/allocation path. F7 administrative-concession tests require **both** net GST error ≤ S$3,000 across affected periods and non-GST error ≤5% per affected period, with Box 12 excluded; revised full figures and the 14-day request lifecycle need executable boundary tests. F8 retained-asset and pre-cancellation cases were not exercised here.

H-03 prevents a general GST-to-GL assurance claim even where individual F5 arithmetic examples reconcile.

### 9.2 Tax invoices and BCRS

Current IRAS guidance requires supplier name, address and GST registration number on regular and simplified tax invoices. It also requires issuance within 30 days of time of supply where a tax invoice is required. BCRS deposits themselves are not subject to GST, while the beverage remains taxable; tests must assert deposits stay out of Boxes 1–8 and out of non-required coverage populations while beverage GST remains correct.

M-01 remains open on prior live evidence. No new PDF was generated in this review.

### 9.3 InvoiceNow

Current IRAS guidance confirms:

- phased obligations through 2031 and named entity exclusions;
- standard-rated, zero-rated and exempt transaction populations with named non-submission exclusions;
- submission by the earlier of actual filing and filing due date;
- issuance/posting transaction-date rules distinct from F5 time of supply.

The implementation's earlier-of deadline and its distinction between AP configuration and C5/IRAS activation are directionally correct. H-04/H-05 remain release-blocking for statutory reliance. Local `FILED`, free-text `iras_confirmation`, AP `DELIVERED`, `is_configured` and C5/IRAS activation are different facts and must never collapse into one “compliant” badge.

---

## 10. Prior ten-report reconciliation

### 10.1 Root-cause disposition matrix

| Finding family | Current disposition | Evidence / residual |
|---|---|---|
| Docker PAT / refresh credential | **Open incident** | Historical exposure verified; revocation/image/session review unproven (C-02). |
| Published signing/AP/MFA keys | **Open at source** | Current split binding and incomplete denylist; fresh live reuse unverified (C-01). |
| Public development mirror / health provenance | **Open** | Current dev HTML, admin, detailed health, no build SHA (H-02). |
| Missing `tv`/`sid` revocation bypass | **Open at source** | Conditional guards remain; prior local reproduction on identical code (H-01). |
| MFA factor-disappearance fail-open | **Resolved at source** | Typed `mfa_state_changed` under row lock remains; race not rerun. |
| MFA replay/lock/recovery/scoped step-up | **Strong source; not freshly retested** | Prior local passes carried, no fresh ceremonies. |
| Privileged filing without MFA | **Production default resolved; demo residual** | Production requires factor; public development posture remains. |
| Early app-user GRANT regression | **Resolved in content; process open** | Exact add/revert and identical current blob; M-05 remains. |
| Populated schema upgrade parity | **Partial / not independently verified** | Prior bounded harness and P298–P309 gates; no current rich CI run. |
| Stale rung census/preflight handling | **Resolved at source per later rounds** | P298–P309 records; scripts not executed here. |
| Quarterly missing-period disclosure | **Resolved at source/prior live** | P298/P299 fixes and latest prior live result. |
| `es-toolkit` / `parse5` advisories | **Resolved per latest prior run** | `2026-12-26_4` reports zero vulnerabilities; no fresh npm audit. |
| Vitest accessibility/key warnings | **Resolved per latest prior run** | Later warning-free Vitest record; not rerun. |
| Retention archive / purge RLS | **Source remediation remains; rehearsal open** | No archive→purge→reconstruction or role probes here. |
| Peppol settings round-trip | **Source fix remains; not retested** | No authenticated save/reload. |
| Coverage totals/all-clear/BCRS UI | **Source fixes remain; not retested** | No current live fixture. |
| Statutory GST registration turnover monitor | **Earlier “missing” claim corrected/closed** | Monitor exists; do not resurrect the false positive. |
| Reverse-charge F5-to-GL reconciliation | **Open on prior live evidence** | Identical code; H-03. |
| InvoiceNow issuance/posting date | **Open** | H-04; current IRAS guidance confirms gap. |
| InvoiceNow cohorts/exclusions | **Open** | H-05; no effective-dated first-class model. |
| Restore runbook | **Open** | Current drop-first/continue/`NOT VALID` text (H-06). |
| Banking current-balance display | **Open on prior live evidence** | H-07; identical code. |
| Tax-invoice supplier details/UEN | **Open on prior live evidence** | M-01; IRAS requirement refreshed. |
| Dashboard receivables includes bills | **Open on prior live evidence** | M-02. |
| Settlement internal-transfer cash / N+1 | **Open on repeated source evidence** | M-03; no fix identified in later report-only drift. |
| Unpaginated coverage read | **Open on repeated source evidence** | M-04; no fix identified. |
| Breach corpora unloaded | **Open** | Current health, M-07. |
| Branch protection | **Open** | Current API false/no checks, M-05. |
| Audit-report Critical deletions | **Open governance issue** | Three exact patches, M-06. |
| Organisation CASCADE residuals | **Open residual** | Prior catalog/source census, L-01. |
| Validation `ErrorDetail` representations | **Open on prior live evidence** | L-02. |
| Leftover audit organisations/sessions | **Not reassessed** | Authenticated org/session data was not queried; old counts are not carried as current. |

### 10.2 Per-report conclusion

| Prior report | Net conclusion at current `main` |
|---|---|
| `2026-12-23_1` | Credential incidents, key custody, deployment, restore and InvoiceNow remain central. Early grant reversion is corroborated. |
| `2026-12-23_2` | Dependencies, stale rung handling, quarterly disclosure and warnings later improved; cash netting, coverage bounds, deployment and statutory findings remain. |
| `2026-12-23_3` | Its corrections are important: restore and cash findings remain, the “missing turnover monitor” claim stays retired, and bounded schema parity is not full CI assurance. |
| `2026-12-23_4` | Primarily a validation plan/baseline, not independent runtime proof. Its requirement to re-execute rather than trust earlier labels remains appropriate. |
| `2026-12-23_5` | Extensive review, but its Critical deletion is directly verified as a governance issue. Later source fixes do not clear the central incidents. |
| `2026-12-23_6` | Strong historical authenticated E2E and quarterly reproduction. Quarterly issue later fixed; HMAC and other authenticated results were not rerun. |
| `2026-12-23_7` | Consolidated NO-GO remains supported; P298–P309 closed several engineering rows but not credentials, deployment, InvoiceNow or recovery. |
| `2026-12-26_1` | P298–P309 reconciliation is materially accurate on later closures; restore, key custody, deployment and statutory issues remain. |
| `2026-12-26_2` | Its 18 live scenarios and green web/dependency results are useful prior evidence; identical current code leaves its central NO-GO and open scale/cash findings relevant. |
| `2026-12-26_4` | Latest application code is identical. Its newly isolated token-claim, reverse-charge GL, Banking, dashboard and document findings remain open unless separately fixed outside this history. |

**No requested report is fully cleared. Equally, it would be inaccurate to deny the extensive source remediation.**

---

## 11. Public observations and real-world E2E status

### 11.1 Fresh public observations in this review

| Probe | Observed result | Confidence / limitation |
|---|---|---|
| `GET https://ledgersg-api.jesspete.shop/health/` | HTTP content: healthy, connected, v1.0.0; `emit_total=178`, failed=0, critical-failed=0; both corpora unloaded; no `build_sha` | **Verified body only.** Not schema/artifact proof; counter is not a global correctness metric. |
| `GET https://ledgersg-api.jesspete.shop/api/v1/health/` | Same detailed shape and values | **Verified.** Public detail gate not evident. |
| `GET http://ledgersg-api.jesspete.shop/health/` | Health content retrieved | **Verified retrieval.** Redirect chain unavailable; no HTTPS-enforcement verdict. |
| `GET https://ledgersg-api.jesspete.shop/admin/login/` | Django administration login page | **Verified public route.** No authentication attempt. |
| `GET https://ledgersg.jesspete.shop/` | React development chunks, Turbopack HMR and development build marker | **Verified development serving.** |
| `GET https://ledgersg.jesspete.shop/login` | Public email/password form and recovery/registration links | **Verified retrieval only.** No submission. |
| Unknown API route and `/api/v1/auth/me/` | Reader returned an error without usable status/body | **Unverifiable** status/envelope; not counted as a pass or fail. |
| Authenticated demo workflow | Not run | Retrieval-only interface; **not a test result**. |

### 11.2 Required real-world scenario matrix

Run only after C-01/C-02 containment. Use newly created synthetic organisations and named test users; never canonical demo books. Do not file a real return, transmit to an authority/AP, purge public evidence or test credentials against third parties. Serialise browser tests, redact HAR/logs at capture time, and verify cleanup through active lists and direct test-org queries.

| ID | Scenario and expected observable evidence | Status here |
|---|---|---|
| E-01 | Two-session login → me → orgs → refresh → reload → targeted logout; only target lineage revoked; correct cookie attributes | Not run |
| E-02 | Wrong/unknown identity, malformed payload, foreign refresh, `alg=none`; neutral typed failures, no enumeration/500 | Not run |
| E-03 | TOTP enrol/confirm → login → recovery → scoped step-up → disable; one-time secrets, replay refusal, scope isolation and revocation | Not run |
| E-04 | Access tokens missing `tv`, missing `sid`, wrong epoch and revoked lineage; every shape refused, including ungated write | Not run |
| E-05 | Pause password-verified login, deactivate factor on second connection, resume; `mfa_state_changed`, no single-factor JWT | Not run |
| E-06 | Public-host WebAuthn register/passwordless/step-up/removal; correct RP/origin and single-use challenges | Not run |
| E-07 | Owner/Viewer across two synthetic orgs; Viewer read-only and no cross-tenant/cache data | Not run |
| E-08 | SR/ZR/ES/OS/OP/NA/ME/mixed/unknown/CN/BCRS/rounding; independent Decimal oracle and correct review states | Not run |
| E-09 | Reverse-charge purchase with exempt supplies; F5, expense, GST input/output and settlement reconcile before/after amendment | Not run |
| E-10 | F5 compute/review/local-file at 00:30 SGT; F7/F8; immutable declaration and correct boundaries | Not run |
| E-11 | Invoice issued in period A with early payment/tax point in B; InvoiceNow follows issuance independently of F5 exactly once | Not run |
| E-12 | Not-yet-mandated, voluntary, overseas, wholly-RC and excluded portfolios; no false overdue denominators | Not run |
| E-13 | AP settings save/reload; late/unknown/BCRS coverage; bounded pagination and totals reconcile | Not run |
| E-14 | Receipt/payment changes Banking current balance and dashboard; receivables excludes supplier bills | Not run |
| E-15 | Settlement PAYMENT/REFUND/internal transfer/idempotency; exact cash and altered replay refused | Not run |
| E-16 | Maximal F5/F7/F8 → archive → purge in disposable DB; complete reconstruction and retention-role enforcement | Not run; never on public mirror |
| E-17 | Fresh PG17 and populated older-rung upgrade with interruption/replay; normalized catalog and negative role behavior equal | Not run |
| E-18 | Off-host backup → UAT mutations → clean-cluster restore → reconciliation; original untouched until verified | Not run |
| E-19 | Exact frozen-SHA production negative tests and full gates; no dev surface, non-public keys, complete raw logs | Not run |

Record SHA, image digests, environment profile, schema rung/checksum, commands, UTC/SGT timestamps, exit codes and complete logs. An HTTP 200, object count, version label or test badge alone is not acceptance.

---

## 12. Risk-ordered remediation plan

| Priority | Owner | Action | Closes |
|---|---|---|---|
| **P0 — contain** | Security + repository owner | Revoke PAT/sessions, rotate shared credentials, inspect logs/images, gate hostnames. | C-02 exposure window |
| **P0 — key custody** | Backend security | Remove literals/fallbacks and split binding; runtime-only secrets; rotate/revoke/re-seal; complete boot denylists. | C-01 |
| **P0 — token contract** | Backend security + QA | Require `tv`/`sid`; expire legacy tokens; test every absent/malformed/revoked shape. | H-01 |
| **P0 — production surface** | Platform engineering | Production artifacts, admin off, HTTPS/HSTS, Secure cookies, enforcing CSP, exact CORS, reduced health, provenance. | H-02, part of M-07 |
| **P1 — accounting correctness** | GST + journal engineering | Unify reverse-charge/F5/apportionment posting and reconcile GL to returns. | H-03 |
| **P1 — statutory model** | Tax owner + GST/Peppol engineering | InvoiceNow dates, phased applicability and exclusions with boundary tests. | H-04, H-05 |
| **P1 — recovery safety** | Database operations | Clean-cluster fail-closed restore, expanded verification and off-host backups. | H-06 |
| **P1 — user financial truth** | Web + banking/reporting | Ledger-derived current balance; separate AR/AP overdue metrics. | H-07, M-02 |
| **P1 — governance** | Repository owner | Protect main, CODEOWNERS, required schema/security gates, restore/evidence-link deleted findings. | M-05, M-06 |
| **P2 — documents and scale** | Invoicing + GST/Peppol | Supplier/UEN validation, clean errors, bounded coverage, net internal transfers and batch mappings. | M-01, M-03, M-04, L-02 |
| **P2 — assurance** | QA + database engineering | Execute E-01…E-19; promote populated parity, archive reconstruction and restore drills to CI. | I-01 and residual assurance debt |
| **P2 — retention review** | Database + compliance | Complete org-FK retention inventory and direct-role negative tests. | L-01 |

---

## 13. Pre-mortem

| Failure mode | Current assessment |
|---|---|
| Malformed/malicious input | Typed validation and error envelopes are substantially improved; authenticated invalid-input replay was not run. Python-repr residue remains on prior evidence. |
| Credential theft / repository consumers | **Highest immediate risk.** Revocation, key rotation and audit-log review precede further public testing. |
| Legacy/forged token | Optional `tv`/`sid` creates a concrete revocation gap; public signing-key paths can magnify it. |
| Concurrency | MFA, allocation and recovery races have source remedies. Two-connection release proof remains outstanding. |
| GST/GL divergence | Reverse-charge/apportionment path has a prior live mismatch; green arithmetic tests alone do not prove books reconcile. |
| Scale | Coverage is unbounded; project benchmarks were not independently reproduced. |
| Partial network/AP failure | Delivery and activation states are distinguished in design. Timeout/retry/partial-ack failure injection was not run. |
| Empty/NULL/mixed data | Review markers/component evidence improved. Cohort/exclusion unknowns and UEN `None` rendering remain. |
| Migration interruption | Typed preflights improved. Populated interruption/resume and expanded parity were not executed here. |
| Retention/deletion | Archive completeness has source remediation; actual archive→purge→reconstruction and role enforcement were not run. |
| Backup/restore | Current drop-first/continue/`NOT VALID` procedure can create data loss or false-green mixed state. |
| Public exposure | Development server, admin, health detail and public key paths require synthetic-only containment. |
| Build reproducibility | Live health has no build SHA; exact runtime artifact cannot be tied to audited HEAD. |
| Audit integrity | Deleted Critical findings and unprotected edits can hide release blockers. |

---

## 14. Verification ledger

| Check | Method | Result | Confidence |
|---|---|---|---|
| Source identity | GitHub commit/branch/compare APIs | HEAD `4f427b3c`; one report-only commit after `6567e60b` | **Verified** |
| Branch protection | Current branch API | `protected:false`, no required checks | **Verified** |
| Current schema identity | GitHub file API at main and `c76a6b50` | Same v1.2.101 blob and size | **Verified** |
| Recent schema grant | Exact add/revert patches | Early grant added and fully removed; no net schema-byte change | **Verified history; DDL unexecuted** |
| Credential exposure | Current/historical patches | PAT exposure and deleted refresh/session finding verified; values withheld | **Verified exposure; validity/revocation unverified** |
| Key custody | Current settings/compose/runner | Split JWT/Django binding, public candidates and incomplete denylist | **Verified source; live reuse reasoned** |
| Token revocation | Current `authentication.py` | Optional `tv`/`sid` guards | **Verified source; runtime not rerun** |
| Public API health | HTTPS GETs on both paths | Healthy/connected, detailed telemetry, corpora off, no build SHA | **Verified body only** |
| Public web/admin/login | Three GETs | Development assets, public admin, public login form | **Verified** |
| MFA fail-open | Current MFA service | Typed `mfa_state_changed` under row lock | **Verified source; race unexecuted** |
| Reverse-charge GL | Latest prior live report + identical code comparison | F5/GL mismatch recorded; no fresh transaction | **Project-reported / Reasoned current** |
| GST/InvoiceNow rules | Current model/history + IRAS primary guidance | Period/cohort/exclusion gaps remain | **Verified rule gap; runtime effect reasoned** |
| Tax-invoice requirements | Current IRAS invoicing page + prior PDF/gate evidence | Supplier address required on full and simplified forms | **Verified requirement; defect project-reported** |
| Restore runbook | Current source inspection | Drop-first, continue-on-error, `NOT VALID` fallback | **Verified instruction gap; consequence reasoned** |
| Dependency advisories | Latest prior execution | Zero vulnerabilities reported | **Project-reported; no fresh audit** |
| Project suite totals | Manifest/changelog | 5,238 / 1,394 / 86 | **Project-reported, not independently verified** |
| Authenticated E2E | Retrieval-only interface | Demo credential unused; no mutations | **Unverifiable** |
| Local LedgerSG gates | Not run | No claims of green tests, schema load, restore or audit | **Unverifiable** |

---

## 15. Source and regulatory references

### 15.1 Immutable repository baseline

- Audited tree: `https://github.com/nordeim/ledgersg/tree/4f427b3ca1d8f13255cf32e0894d284d78293384`
- Current JWT authentication: `apps/backend/apps/core/authentication.py` at that SHA
- Current settings: `apps/backend/config/settings/{base,development,production}.py` at that SHA
- Current MFA service: `apps/backend/apps/core/services/mfa_service.py` at that SHA
- Current GST/journal/coverage sources: `apps/backend/apps/gst/services/return_service.py`, `apps/backend/apps/journal/services/journal_service.py`, `apps/backend/apps/peppol/services/coverage_service.py`
- Schema grant addition: `a475d0c4a4f862d79eaa8fd50d8c348b488a314c`
- Grant revert / registry credential exposure: `4862665f1528d9c573362148a4a127bf3eb7171d`
- Audit deletion examples: `ec4a81d2cccefb11bd53b9943443267eb3f7546f`, `75e6bd1efb743d902bf28790ca933d4cb82b0bce`, `73cea8615aa26bc698b96397c0f84bb8e23a83a1`
- Public health: `https://ledgersg-api.jesspete.shop/health/`

### 15.2 Primary regulatory sources

- IRAS, **GST InvoiceNow Requirement**: `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement`
- IRAS, **Invoicing customers**: `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/basics-of-gst/invoicing-price-display-and-record-keeping/invoicing-customers`
- IRAS, **Partial Exemption and Input Tax Recovery**: `https://www.iras.gov.sg/media/docs/default-source/e-tax/etax-guide-on-partial-exemption-and-input-tax-recovery-6th-edition.pdf`
- IRAS, **Correcting errors made in GST return (Filing GST F7)**: `https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)`

---

## 16. Informational assurance notes

### I-01 — Full release evidence remains incomplete

No independent fresh clone, full LedgerSG suite run, dependency execution, expanded fresh/held-volume database comparison, retention reconstruction, clean-cluster restore, authenticated browser journey or current build-provenance check was possible through the available interface. These are verification gaps, not product failures and not passes. Section 11 gives the exact scenarios needed to close them.

### I-02 — Local workflow states are not external statutory evidence

Local `FILED`, free-text `iras_confirmation`, access-point `DELIVERED` and `is_configured` do not independently establish myTax submission, IRAS acceptance, Peppol network delivery or C5/IRAS activation. Preserve separate evidence fields and external references; do not market these states as authority confirmation.

---

## 17. Final decision and handoff

**NO-GO** for production, real customer PII, real credentials, statutory books, production GST/InvoiceNow reliance, public deployment in the current form, authorised retention purge, or unrehearsed database upgrade/restore.

A production reconsideration requires C-01/C-02 and H-01…H-07 to be remediated, followed by E-01…E-19 on one immutable, clean production artifact with verifiable build provenance. M-01…M-07 need named owners and closure evidence; L-01/L-02 require disposition; informational gaps must not be converted into implied passes.

No LedgerSG fixes were applied because this was Mode C. No target commit or push was attempted; the review used immutable public source retrieval rather than a credentialed local checkout. This report is the sole audit deliverable artifact. Deferred debt is explicit: authenticated E2E, full suites, dependency execution, expanded database equivalence, retention reconstruction, clean-cluster restore and live key/cookie/WebAuthn proof remain to be executed on an operator-controlled host after credential containment.

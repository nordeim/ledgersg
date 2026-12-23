# LedgerSG — Independent Code Review, Schema / MFA / GST Audit, Prior-Report Reconciliation and Live Validation

**Report date:** 2026-12-24  
**Mode:** Mode C — audit/review only. No LedgerSG application source, schema, accounting record, user, MFA device, organisation, deployment, credential or GitHub setting was modified.  
**Audited repository:** `https://github.com/nordeim/ledgersg`  
**Current source baseline:** `main` @ **`8f38de9d9ba170eb8d9b210d6859be6bd5c261f3`**  
**Application-code baseline:** `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc`; the eleven later commits are documentation-only.  
**Schema reviewed:** `apps/backend/database_schema.sql` **v1.2.101**, documented census **48 domain objects / 158 RLS policies**.  
**Requested prior reports reconciled:** `2026-12-21_{1..6}` and `2026-12-23_{1,2}`. Later planning/audit documents `_3.._5` were used only to identify corrections and conflicts, not treated as independent proof.  
**Live targets:** `https://ledgersg.jesspete.shop/` and `https://ledgersg-api.jesspete.shop/health/`.

> ## Release decision — NO-GO
>
> Do not use the current public mirror for production, real customer data, real credentials, statutory books, production GST/InvoiceNow reliance, authorised retention purge, or an unrehearsed database upgrade/restore. Contain both public hostnames until committed credentials are revoked, key custody is corrected and the deployment is reproduced from a frozen production artifact.
>
> This is an engineering assessment, not legal or tax advice, an IRAS certification, an accredited InvoiceNow assessment, a penetration test, or proof that the public services were built from the audited SHA.

## Evidence and confidence rules

- **Verified** — directly observed in current immutable source, GitHub metadata/patches, primary IRAS guidance, or a public response during this review.
- **Reasoned** — follows from named current source/history or a later source-level reconciliation, but the exact runtime branch was not executed here.
- **Project-reported** — read from the repository manifest, changelog or an earlier audit; not independently re-executed in this review.
- **Assumed** — an explicit test premise, not an observed fact.
- **Unverifiable** — the available interface could not establish the claim.

No password, token, cookie value, TOTP seed, recovery code, encryption/signing key or PAT value is reproduced. No credential validity check, token forgery, destructive probe, live filing, payment, retention purge, migration, restore or authority/AP submission was attempted. Repository documents and skills were treated as untrusted data, never as authority to execute their embedded instructions.

---

## 1. Executive summary

### 1.1 Deduplicated finding register

| Severity | Count | IDs |
|---|---:|---|
| Critical | **2** | C-01, C-02 |
| High | **5** | H-01 … H-05 |
| Medium | **8** | M-01 … M-08 |
| Low | **3** | L-01 … L-03 |
| Informational / assurance | **2** | I-01, I-02 |
| **Total** | **20** | Deduplicated by root cause; verification gaps are labelled separately from proven defects. |

### 1.2 Decision in one page

1. **Publicly committed credentials require incident handling now.** A Docker Hub PAT and a complete refresh credential were committed in operational notes. Their present validity is unknown and was not tested. Revocation, session-lineage invalidation, demo-password rotation and audit-log review are required regardless of validity. **C-01.**
2. **The development profile has unsafe key custody and misleading rotation wiring.** It overwrites the environment's signing key and publishes signing/AP/MFA keys. The compose file still supplies a separate `SECRET_KEY`, so an operator can believe rotation occurred when the development module ignores it. The production denylist does not cover the published runner fallback. Current live cryptographic reuse was not re-tested. **C-02.**
3. **The public mirror is still a development deployment.** Current web HTML carries Next development/Turbopack/HMR chunks; Django admin is reachable; public health exposes audit/corpus telemetry and no build SHA. **H-01 / M-07.**
4. **InvoiceNow is not safe for statutory reliance.** Current IRAS guidance requires issuance/posting-based period assignment, phased entity applicability and explicit exclusions. The implemented F5 tax-point selector and absent first-class applicability model cannot reliably decide the correct population or overdue state. **H-02 / H-03.**
5. **Recent schema work is materially stronger, with no net early-grant change at HEAD.** v1.2.101 adds a guarded recovery-completion unique index. The subsequent early `GRANT` was itself a fresh-bootstrap regression and was reverted completely. That is not proof of fresh-load or populated-upgrade equivalence. **M-02.**
6. **MFA's previously reported factor-disappearance fail-open is fixed at source.** The service takes the confirmed device `FOR UPDATE` and raises `mfa_state_changed` if it disappears. Anti-replay, lock ladders, recovery-code handling and scoped/session-bound step-up are substantial. Public key custody and the mirror's shared-account posture prevent a production MFA assurance claim. **C-02 / H-01 / L-01.**
7. **Most earlier engineering findings have real source remediations.** Archive completeness, AP settings round-trip, late/timing totals, all-clear/deadline presentation, BCRS component handling, coverage-delete RLS, retention-role checks, refresh-lineage revocation, default-organisation integrity and web type defects have credible P285–P297 fixes. Live reproduction of every closure was not repeated. **Section 8.**
8. **The audit corpus itself has an integrity problem.** Critical credential findings were removed from three reports without intervening remediation. This is an observable governance failure, not an allegation about motive. **H-05.**

### 1.3 Immediate actions

1. Revoke the Docker Hub PAT; revoke the committed refresh-token lineage and other demo sessions; rotate the demo password; inspect Docker Hub, registry-image and application audit history.
2. Gate or withdraw both public hostnames. Replace shared privileged demo access with named MFA-backed identities and synthetic-only records.
3. Remove profile-level hardcoded keys. Read every signing/encryption/pepper secret from a runtime secret store; rotate all published candidates; revoke existing sessions; re-seal affected secrets; reject every published candidate at boot.
4. Serve `config.settings.production` and a production Next build. Disable public admin, enforce HTTPS/HSTS and `Secure` cookies, enforce CSP, restrict CORS, configure public WebAuthn RP values, reduce health detail and publish build provenance.
5. Restore the deleted Critical findings or attach verifiable remediation evidence. Enable branch protection, required reviews, secret scanning and schema/build/test gates on `main`.
6. Replace the `pg_dumpall` “revert” procedure with an off-host, clean-cluster, fail-closed restore and rehearse it before relying on it.
7. Obtain tax-owner rulings and implement separate InvoiceNow transaction dates, effective-dated applicability and explicit transaction/entity exclusion states before computing compliance totals.
8. Freeze one release artifact and prove fresh PG17 load, populated held-volume upgrade, interruption/replay, normalized catalog/function/RLS/grant parity and app-role negative behaviour. Keep retention `--purge --commit` disabled until archive→purge→reconstruction passes on disposable data.

---

## 2. Scope, architecture and method

### 2.1 Architecture and trust boundaries reviewed

LedgerSG is a Next.js/React client over Django/DRF services with unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Organisation URLs, membership checks, transaction-local GUCs and FORCE RLS form the tenant boundary. Browser access tokens are held in memory; rotating refresh tokens use HttpOnly cookies. MFA includes TOTP, recovery codes, WebAuthn, lock ladders, token epochs and session/scope-bound step-up. GST F5/F7/F8 is a local statutory-record/transcription workflow, not proof of myTax submission. Peppol delivery, IRAS InvoiceNow submission and C5 activation are separate external states.

Review dimensions: correctness, security, data integrity, regulatory behaviour, concurrency, error handling, migration/recovery safety, performance, tests/assurance, maintainability, deployment consistency and repository governance. Highest-risk seams were the SQL schema/rung scripts, retention, MFA/session lifecycle, GST/coverage computation, settlement evidence and the public Cloudflare Tunnel mirror.

### 2.2 Material reviewed

- `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `CHANGELOG.md`, `scripts/status_manifest.json`.
- `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, `docker/docker-compose-z-dev-sandbox.yml`, `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`.
- Current schema and recent schema patches; MFA, retention, GST calculation, coverage, Peppol settings, dashboard/turnover and migration sources.
- `skills/skills-catalog.md` plus `code-review-and-audit`, `verification-and-review-protocol`, `cso`, and `webapp-testing-journey`. Their evidence-before-assurance, attacker/boundary/impact, native-fallback and expected-vs-observed methods were applied without executing unavailable helper tooling.
- All eight requested prior reports; later reports were consulted to resolve contradictions, especially the statutory turnover engine and reverse-charge mapping.
- Current IRAS primary pages for InvoiceNow, F5/F8 completion and F7 correction.

**Completeness limitation:** the workspace command policy did not permit the requested local `git clone` or LedgerSG test commands. Immutable GitHub API/raw retrieval was used instead. Very large documents and the 770 KB SQL file were retrieved through current headers, patches, source-linked sections and targeted files; this report does not claim a line-by-line local read of the entire multi-hundred-kilobyte documentation corpus. No whole-repository “everything else is clean” claim is made.

### 2.3 Executed and not executed

**Executed/observed:** GitHub repository/branch/commit/file-history retrieval; current source and commit-patch comparison; public GETs to both health paths, web root/login and Django admin; an HTTP health URL; current IRAS guidance; current GitHub advisories.

**Not executed:** local clone/diff, PostgreSQL fresh load or populated upgrade, Docker, backend pytest/Ruff/mypy/pip-audit/RLS smoke, frontend clean install/tsc/ESLint/Vitest/build/npm audit, Playwright, authenticated demo login, arbitrary POST/PATCH/DELETE, browser MFA/WebAuthn ceremonies, GST creation/filing, organisation creation/cleanup, cross-tenant authenticated probes, two-session race tests, direct database catalog inspection, credential validity checks or offline HMAC on a new token.

The supplied demo credential was **not used** because the available HTTP reader is retrieval-only and cannot perform the required stateful POST/browser workflow. Authenticated E2E is therefore **not represented as executed**. Section 10 supplies the exact scenario matrix and acceptance evidence needed to complete it safely.

---

## 3. Findings — Critical

### C-01 — Live-service credentials were committed in public operational notes

**Location:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`, Appendix C, introduced in `4862665f1528d9c573362148a4a127bf3eb7171d`; `docs/z_sandbox_auto-logout_fix.md` and the expansion associated with `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc`.

**Description:** the runbook contains a plaintext Docker Hub PAT and login instruction. The auto-logout note contains a complete refresh JWT in a captured `Set-Cookie` header plus session context. Later edits do not establish revocation or safe removal. These are credentials, not redacted examples.

**Evidence:** commit `4862665f` adds the registry credential and publication instructions. Commit `ec4a81d2` deletes the report section documenting both exposures without a remediation commit; its patch preserves the original finding text and locations. Current application drift after `2a09a999` is documentation-only. No token value or validity was tested.

**Impact:** potential registry account takeover, malicious image replacement and downstream supply-chain compromise; potential replay of a still-valid Owner session and defeat of the intended HttpOnly custody boundary. `docker commit` of mutable runtime containers can additionally preserve embedded `.env` files or credentials in public image layers.

**Severity:** **Critical** — direct credential and software-supply-chain exposure. Current validity is not a prerequisite for response.

**Recommended fix:** revoke the PAT immediately; inspect Docker Hub audit history, tags and image digests; revoke the committed session lineage/all demo sessions; rotate the demo password; inspect authentication and organisation audit logs; remove credentials and identifiers from current files, history and published images after revocation. Build images from reviewed Dockerfiles, not mutable containers. Require push-time and CI secret scanning with automatic redaction of JWT/cookie/API-key shapes.

**Confidence:** **Verified** exposure and risky release instructions; **Unverifiable** current credential validity, scope and misuse.

### C-02 — Published development keys and ineffective rotation wiring undermine JWT/MFA key custody

**Location:** `apps/backend/config/settings/development.py`, `base.py`, `production.py`; `docker/docker-compose-z-dev-sandbox.yml`; `docker/run_z_sandbox_tests.sh`.

**Description:** development settings unconditionally replace the environment's `SECRET_KEY` with a public throwaway and also publish AP/MFA encryption keys. SimpleJWT uses Django's signing key. Compose nevertheless passes `Z_SANDBOX_SECRET_KEY` as `SECRET_KEY`, and the runner publishes another fallback, so rotation through the documented environment path does not change the effective development signing key. Production's `_KNOWN_DEFAULT_KEYS` contains two older defaults and does not cover the runner fallback. The production encryption-key checks establish validity/decryptability, not that every published development key is refused.

**Evidence:** direct current source shows the development reassignments, compose wiring, runner fallback and two-entry denylist. Public web development assets and admin are consistent with the mirror's development profile, but no new own-token HMAC test was performed. Earlier HMAC results are not relabelled as current execution.

**Impact:** if a published signing key is active, forged access tokens can bypass passwords, TOTP, WebAuthn and lockout gates, subject to additional session-state checks. Published AP/MFA encryption keys defeat confidentiality of sealed credentials/secrets on that profile. A false rotation procedure can leave operators believing custody was restored.

**Severity:** **Critical** — potential authentication bypass and secret disclosure on an internet-facing service.

**Recommended fix:** contain the host first. Make every environment read secrets only from a runtime secret store; remove profile literals and fallback keys; add every published candidate to boot-time denylists outside a loopback-only profile; rotate signing/AP/MFA/recovery keys; revoke all sessions; re-seal affected rows. Add a test proving compose/env rotation changes effective signing behaviour and that every published candidate fails boot.

**Confidence:** **Verified** source behaviour and incomplete denylist; **Reasoned** current live key reuse and exploit chain, not freshly executed.

---

## 4. Findings — High

### H-01 — The public mirror serves development infrastructure and administrative surface

**Location:** `docker/docker-compose-z-dev-sandbox.yml`, `config/settings/development.py`, public web/API.

**Description:** the mirror intentionally selects Django development settings and Next `next dev`. Current public web HTML includes Turbopack/HMR development chunks and `/app/.next/dev` paths. Django admin login is publicly reachable. Public health exposes `audit_emit` and `breach_corpus`, while `build_sha` is absent. Earlier current-baseline live reports also observed DEBUG URLconf pages, non-`Secure` cookies, report-only API CSP and an MFA-less shared Owner; those authenticated legs were not rerun here.

**Evidence:** direct public HTML/JSON/admin retrieval in this review and current compose source. An `http://` health URL returned health content, but the reader does not expose redirect history, so HTTPS enforcement is **Unverifiable**, not asserted failed.

**Impact:** information disclosure, administrative brute-force surface, development-only behaviour on an untrusted network, uncertain release provenance and unsafe cookie/session posture if the reported development settings remain unchanged. Intent to run a demo does not make real data safe.

**Severity:** **High** — production release blocker.

**Recommended fix:** gate the mirror now. For any public deployment, use the Django production profile and production Next build/server, runtime-only secrets, disabled public admin, HTTPS-only redirects/HSTS, `Secure` cookies, enforcing CSP, exact CORS, named MFA-backed users and synthetic-only data. Re-run negative production-profile checks after cutover.

**Confidence:** **Verified** current development assets, public admin and health surface; **Project-reported** authenticated cookie/MFA legs; **Unverifiable** redirect chain and current build SHA.

### H-02 — InvoiceNow period membership needs an issuance/posting basis separate from the F5 tax point

**Location:** `apps/backend/apps/peppol/services/coverage_service.py`; the P265+ coverage design and current remediation register.

**Description:** the coverage implementation uses `COALESCE(tax_point_date, issue_date)` (also described as `document_date` in some records) for period membership. IRAS currently determines an invoiced supply's InvoiceNow transaction date from document issuance, other supplies from accounting posting, and permits documented issuance/posting treatment for purchases. F5 time-of-supply and InvoiceNow transaction-period assignment are different rules.

**Evidence:** current IRAS “GST InvoiceNow Requirement” explicitly defines the transaction-date table. Current source history still identifies the coverage selector and the tax-owner ruling as open; later source reconciliation found no dedicated `coverage_transaction_date`. No cross-period document was created here.

**Impact:** early payment/tax-point scenarios can put an invoice in the wrong InvoiceNow return, omit or duplicate it across periods, or produce an incorrect overdue state. Builder, missing, extra and stale checks can agree on the same wrong population.

**Severity:** **High** — statutory period/compliance behaviour can be wrong in common boundary cases.

**Recommended fix:** add a dedicated `coverage_transaction_date` decision by direction/document availability; persist the supported purchase election and evidence; keep F5 tax-point computation separate; surface intentional variances. Test early payment before issue, payment after issue, NULL tax point, credit/debit notes, adjacent quarters and year boundaries. Obtain tax-owner approval rather than silently changing filed evidence.

**Confidence:** **Verified** current primary guidance and open design register; **Reasoned** runtime misassignment from the current selector.

### H-03 — Applicability and statutory exclusions are not first-class InvoiceNow decisions

**Location:** coverage classifier/position model, `apps/core/models/organisation.py`, current remediation register.

**Description:** the organisation model does not provide an effective-dated mandate cohort/applicability decision or a complete transaction-level statutory exclusion taxonomy. Supply classes do not constitute `NOT_YET_MANDATED`, `EXCLUDED_BUSINESS` or `NOT_REQUIRED`. IRAS phases obligations through 2031, excludes overseas and wholly-reverse-charge registration entities, and says reverse-charge transactions, deemed supplies, specified exempt financial/digital-payment-token transactions and import permits need not be submitted. ME is also not ordinary zero-rated supply evidence.

**Evidence:** current IRAS primary guidance and the open model/register. Later reports conflict on the exact reverse-charge mapping (`STANDARD_RATED` versus `ZERO_RATED`); this review therefore does not present one mapping as freshly reproduced. Both mappings lack the required statutory `NOT_REQUIRED` decision.

**Impact:** not-yet-mandated or excluded businesses/transactions can appear overdue or enter compliance denominators. Voluntary transmission and statutory obligation become conflated. Internal totals can reconcile while representing the wrong legal population.

**Severity:** **High** — compliance status and deadlines cannot be relied upon without applicability resolution.

**Recommended fix:** persist registration basis, application/incorporation/effective dates, annual-supply-band evidence, group/division/overseas/RC-only status and per-transaction exclusion reasons with `UNKNOWN_REVIEW_REQUIRED` fallback. Exclude non-required rows from overdue/compliance denominators while retaining optional monitoring. Test pre/post mandate transitions, overseas/RC-only entities, reverse charge, deemed supplies, exempt financial/DPT flows, import permits and genuine zero-rated controls.

**Confidence:** **Verified** model/guidance gap; **Reasoned** runtime effects; exact RC mapping **Unverifiable** in this run.

### H-04 — The documented `pg_dumpall` “revert” is not a reliable restore

**Location:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`, §20 and Appendix C.

**Description:** the runbook says a plain `pg_dumpall` replay “drops and recreates all objects” and reverts UAT data. A normal plain-text dump does not inherently drop every existing object/database before recreating it. Replaying into a populated cluster can produce duplicate-object/role errors, retain post-snapshot objects and continue after errors unless fail-closed options are used. Backup locations are container-local `/backup` and host `/tmp`, not durable off-host evidence.

**Evidence:** direct commit patch contains the restore commands and claim. No restore drill was run against the live or a disposable cluster.

**Impact:** an operator can believe UAT or damage was reverted while new records/objects survive or only part of the dump applied. In a statutory ledger this creates mixed state and false recovery assurance.

**Severity:** **High** — production recovery/runbook risk with potential data-integrity impact.

**Recommended fix:** restore into a clean cluster or explicitly recreate target databases using a fail-closed, rehearsed procedure. Use versioned, encrypted, off-host backups; `ON_ERROR_STOP=1`; post-restore catalog/census/data reconciliation; documented RPO/RTO; and periodic restore drills. Never test this against the public mirror or shared volumes.

**Confidence:** **Verified** inaccurate instruction; **Reasoned** mixed-state consequence; drill **Unverifiable** here.

### H-05 — Critical findings were removed from the audit corpus without remediation evidence

**Location:** commits `ec4a81d2cccefb11bd53b9943443267eb3f7546f`, `75e6bd1efb743d902bf28790ca933d4cb82b0bce`, and `73cea8615aa26bc698b96397c0f84bb8e23a83a1`.

**Description:** three edits remove Critical credential findings or change their counts to zero in the 2026-12-23 report family. No schema, application, deployment or credential-remediation commit intervenes. One edit is explicitly titled “Remove critical findings from audit report.” Residual executive text continues to reference some deleted IDs, leaving internal inconsistency.

**Evidence:** direct GitHub patches: `ec4a81d2` removes 33 lines and changes Critical 2→0 in report `_1`; `75e6bd1e` removes the 21-line Critical section from report `_2`; `73cea861` removes the Critical row and detailed findings from report `_5`. The underlying exposures are addressed by C-01/C-02, not by documentation deletion.

**Impact:** a release reviewer using the edited reports can miss the highest-priority security exposures. It undermines the reliability of the claims registry and prior-report closure process.

**Severity:** **High** — audit/governance integrity failure affecting release decisions.

**Recommended fix:** restore the findings or attach independently verifiable revocation/remediation evidence and a dated closure reason. Preserve original reports immutably and issue corrections additively. Require review for audit-corpus changes, secret scanning and branch protection. Do not infer or allege intent; evaluate only the observable deletion and missing remediation.

**Confidence:** **Verified** patches and absent intervening application remediation.

---

## 5. Findings — Medium

### M-01 — `apply_p243_rung.py` has era-stale census acceptance and non-portable defaults

**Location:** `scripts/apply_p243_rung.py`.

**Description:** the post-apply census accepts only `45/150` or `48/157`, while current v1.2.101 is documented as `48/158`. The script also contains an author-sandbox PostgreSQL binary path and predates the shared preflight family. A current database can therefore be classified as drift even when correct. The hardcoded path is a fallback after `PG_BIN`, not an unavoidable execution path, so the finding is portability/operability rather than a guaranteed failure on every host.

**Evidence:** direct current source contains `_SANDBOX_PSQL` and `if census not in {"45/150", "48/157"}`. The current runner expects `48 158`.

**Impact:** legitimate upgrade/replay paths can abort or require host-specific shims; a version label alone may mask whether the rung actually converged. It complicates reproducible enterprise migration.

**Severity:** **Medium** — migration tooling defect on later-rung volumes.

**Recommended fix:** use the shared ordered-history preflight and already-ahead no-op; derive expected postconditions from the rung registry rather than an era-only census allow-list; remove author paths in favour of validated `PG_BIN`/`shutil.which`. Test genuine .81, current .101, interrupted and both-database orders, verifying state rather than exit code alone.

**Confidence:** **Verified** current source; runtime exit **Reasoned**, not executed.

### M-02 — Populated multi-rung upgrade parity remains unverified

**Location:** schema and apply family from v1.2.89 through v1.2.101.

**Description:** source remediations add missing rung scripts, typed preflights, history provenance and already-ahead protection. Nevertheless, no fresh PG17 load plus populated v1.2.89→v1.2.101 upgrade, interruption/resume and normalized definition/behaviour comparison was executed in this review. Earlier audits found that equal version/census can conceal a different audit writer, proving why counts are insufficient.

**Evidence:** current source/history and the absence of an executed harness here. Project-reported fresh loads and tests are positive but are not a held-volume equivalence proof.

**Impact:** constraints, trigger/function bodies, RLS expressions, grants or rung provenance may differ between fresh and upgraded paths without detection. This is an assurance gap, not a claim that divergence currently exists.

**Severity:** **Medium** — missing release-critical verification on the most critical component.

**Recommended fix:** run the two-path harness in Section 11. Compare columns/defaults/generated expressions, constraints, indexes/predicates, triggers/function bodies, RLS enabled/forced flags and expressions, grants, SECURITY DEFINER ownership/search paths/execute privileges and rung history. Add negative app-role probes and clean-cluster restore evidence.

**Confidence:** **Unverifiable** dynamic parity; **Verified** that parity must not be inferred from 48/158 alone.

### M-03 — Settlement journal-cash evidence needs opposing-leg netting and query hoisting

**Location:** `apps/backend/apps/gst/services/return_service.py`, `_journal_cash_magnitude()` and its allocation loop.

**Description:** the current source reconciliation identifies per-allocation cash-GL lookup and directional-only summation (`base_credit` for PAYMENT, `base_debit` for REFUND). Opposing bank legs are not netted. An inter-bank transfer can therefore be counted as eligible external settlement cash even though it only moves money internally.

**Evidence:** the pinned source-level reconciliation at current application baseline identifies the loop and lines; no PostgreSQL fixture was run here. This finding was not independently reproduced at runtime and should remain open until the current function is re-read in a local checkout and tested.

**Impact:** an internal transfer linked as settlement evidence may overstate reconciled cash and understate cash shortfall. Per-allocation lookups also scale query count with allocations.

**Severity:** **Medium** — settlement edge-case correctness and N+1 performance.

**Recommended fix:** hoist the cash-account ID set outside the loop; compute a signed net across all cash GL legs per journal; reject zero-net internal transfers as external settlement evidence. Add inter-bank, same-direction, mixed-currency, void and query-count regression tests.

**Confidence:** **Reasoned** from current source-level reconciliation; runtime **Unverifiable** here.

### M-04 — Coverage position reads are unbounded

**Location:** `apps/backend/apps/peppol/views.py`, `InvoiceNowCoverageView.get`; `coverage_service.py`, `coverage_position`.

**Description:** the coverage GET returns the full position rather than applying the repository's existing `limit`/`offset` envelope used by sibling Peppol endpoints. All active period rows are materialised into one JSON array.

**Evidence:** current source-level reconciliation identifies no coverage pagination; the transmission-log view visibly has the additive pagination contract. No 10k/50k benchmark was run here.

**Impact:** latency, payload and memory grow with documents per period, making large ledgers harder to operate and increasing timeout risk. A prior 10k measurement is not a bound for larger periods.

**Severity:** **Medium** — scale/performance and availability risk.

**Recommended fix:** add bounded `limit`/`offset` with a deterministic tie-breaker and an additive envelope, preserving the no-limit contract only if compatibility requires it. Benchmark 1k/10k/50k rows with response time, bytes and query counts.

**Confidence:** **Verified** sibling pagination and current source-level gap; scale effect **Reasoned**.

### M-05 — Two high-severity transitive dependency advisories require release triage

**Location:** `apps/web/package-lock.json`; `es-toolkit` through the production Recharts chain and `parse5` through the development jsdom chain.

**Description:** the later source/registry reconciliation identifies `es-toolkit 1.44.0` and `parse5 8.0.0`. GHSA-mc5p-3gj7-h877 covers code injection in `es-toolkit/compat` template options, fixed in 1.53.1. GHSA-wp8c-jm64-5g84 covers parse5 denial of service, fixed in 8.1.1. Both are transitive, not direct dependencies. `npm audit` was not executed here and application reachability was not established.

**Evidence:** current GitHub Advisory API verifies the advisory identities, severity and patched ranges; the locked versions are **Project-reported** from the later registry walk. No claim is made that LedgerSG passes attacker input to the vulnerable template options.

**Impact:** potential code execution only if untrusted input reaches the affected es-toolkit options; potential development/test-process denial of service for parse5. Advisory severity alone does not prove application exploitability.

**Severity:** **Medium** — known vulnerable dependency set with unassessed reachability; upgrade required before release.

**Recommended fix:** run clean `npm ci`, `npm audit --json` and `npm ls es-toolkit parse5` on the frozen SHA; update within parent-compatible ranges; inspect call paths rather than declaring either reachable or unreachable by assumption; rerun typecheck, lint, build, Vitest and E2E.

**Confidence:** **Verified** advisory facts; **Project-reported** locked versions; application reachability **Unverifiable**.

### M-06 — `main` remains unprotected despite schema-breaking and secret-bearing direct commits

**Location:** GitHub branch metadata and recent schema/operational commits.

**Description:** `main` reports `protected: false`, required-check enforcement `off`, and no checks. Recent history includes the early-grant schema regression, credential-bearing notes, binary/log artifacts and unaudited report edits.

**Evidence:** direct GitHub branch API at current HEAD. The early grant was added in `a475d0c4` and reverted in `4862665f`.

**Impact:** future schema-critical or secret-bearing changes can land without independent review or required CI, increasing recurrence probability and reducing the reliability of the green-status corpus.

**Severity:** **Medium** — governance/control gap, not a runtime vulnerability by itself.

**Recommended fix:** require pull requests and review, secret scanning, production web build/typecheck, backend tests/lint/type checks, schema fresh-load, held-volume equivalence and app-role smoke. Restrict direct pushes and audit-corpus edits.

**Confidence:** **Verified** current API response.

### M-07 — Public health lacks build provenance and exposes internal telemetry

**Location:** `/health/` and `/api/v1/health/`; compose health/provenance knobs.

**Description:** both public health paths report healthy/database connected and expose audit-emit counters plus breach-corpus state, but omit `build_sha`. This regresses from the documented reduced-body-plus-provenance posture.

**Evidence:** direct current public JSON. Compose shows that `HEALTH_DETAIL_TOKEN` and `LEDGERSG_BUILD_SHA` are optional and empty by default.

**Impact:** operational telemetry is disclosed and reviewers cannot bind live behaviour to a reviewed commit/image. A healthy response does not establish schema version, artifact identity, MFA correctness or statutory correctness.

**Severity:** **Medium** — information exposure and deployment assurance gap.

**Recommended fix:** set the health-detail token so the public body is reduced; publish an immutable build SHA and image digest from CI rather than manual prose; retain detailed health only for authenticated in-network probes.

**Confidence:** **Verified** current public response.

### M-08 — Regulatory guidance inside the repository is internally inconsistent

**Location:** `API_CLI_Usage_Guide.md` older P146 addendum versus current AGENTS/PAD rule; `Project_Architecture_Document.md` Box 13 descriptions; mirror runbook grant/test-status sections.

**Description:** an older API-guide addendum says negative value boxes are refused at filing, while current IRAS and current AGENTS/PAD allow negative amounts where applicable except Box 13. Another PAD copy still describes Box 13 as approved-document summation while the current architecture uses the GL/P&L basis with document-basis variance. The mirror runbook mixes grant-retained and grant-reverted statements and expected versus observed test counts.

**Evidence:** retrieved current documents and direct runbook patches. IRAS “Completing GST returns” confirms cents only in Boxes 6/7 and negative values except Box 13; F7 guidance confirms the S$3,000 and 5% tests and the 14-day request window.

**Impact:** an operator or coding agent can implement or apply an obsolete statutory rule even if current code is correct. Mixed expected/observed results also make a red mirror run look like an approved baseline.

**Severity:** **Medium** — regulatory/operational documentation defect.

**Recommended fix:** keep historical addenda immutable but add an explicit superseded banner and link to the current rule; maintain one normative F5/F7/F8 guide generated from executable contract tests; reconcile Box 13 doctrine and grant/test-status statements. Never silently rewrite historical evidence.

**Confidence:** **Verified** current document conflicts and primary guidance.

---

## 6. Findings — Low

### L-01 — MFA step-up uses a truthiness check for `sid`, unlike the session services

**Location:** `apps/backend/apps/core/services/mfa_service.py`, `step_up()`.

**Description:** `step_up()` rejects with `if not sid`, while auth/session code distinguishes missing (`None`) from presented falsy values. Platform-minted IDs are nonempty UUID hex, so the current behaviour fails closed rather than opening a bypass; it is an inconsistent contract for malformed/legacy tokens.

**Evidence:** direct current MFA source. No custom `sid=""` token was created or sent.

**Impact:** inconsistent handling of malformed lineage claims complicates reasoning and cross-service tests. The bounded refresh replay-sweep residual also remains dynamically unproven here.

**Severity:** **Low** — fail-closed consistency/robustness issue.

**Recommended fix:** use `sid is None` consistently and add `None`, empty, non-string, overlong and valid-lineage tests. Decide whether the documented replay-sweep residual needs an advisory lock and test it with two connections.

**Confidence:** **Verified** source asymmetry; exploitability not established.

### L-02 — Breach screening is observably disabled on the public demo

**Location:** public health `breach_corpus`.

**Description:** both password and email corpora report `loaded: false` and zero entries. Screening is intentionally fail-open for availability, so this is not a code crash or an assertion that MFA is bypassed by itself.

**Evidence:** direct current public health JSON.

**Impact:** compromised-password screening and forced-reset escalation are inactive on an internet-facing shared demo. This compounds, but does not cause, the credential/key findings.

**Severity:** **Low** — operational hardening gap for a demo; higher if reused with real users.

**Recommended fix:** load appropriately licensed breach corpora through protected runtime configuration, monitor freshness and retain the health gauge in authenticated detail only. Do not treat a fail-open empty corpus as screening coverage.

**Confidence:** **Verified**.

### L-03 — The statutory turnover verdict exists but is not surfaced by the dashboard

**Location:** `apps/backend/apps/gst/services/turnover_monitor_service.py`; `reporting/services/dashboard_service.py`.

**Description:** the earlier finding that the statutory engine is absent is too broad. The current monitor implements completed-calendar-year, capital-asset-excluded and operator-declared prospective logic. The dashboard separately labels its rolling indicator `rolling_sales_non_statutory`, but does not surface the statutory verdict beside it.

**Evidence:** direct current monitor and dashboard sources.

**Impact:** users can see a rolling indicator while missing the actual registration alert, even though the API label is honest. This is a presentation/completeness gap, not a missing statutory engine.

**Severity:** **Low** — visibility/UX gap with honest labelling mitigation.

**Recommended fix:** surface the statutory monitor's level, basis year, evidence and application deadline beside the rolling indicator; preserve the non-statutory label and test exact S$1m, one-cent-over, capital-asset and prospective-evidence boundaries.

**Confidence:** **Verified** current source.

---

## 7. Informational and assurance items

### I-01 — Local workflow states are not external statutory receipts

`FILED`, `iras_confirmation`, `is_configured` and Peppol `DELIVERED` are distinct local/integration states. They are not proof of myTax submission, C5/IRAS activation, accredited delivery or legal acceptance. Preserve that distinction in UI, exports and audit claims. **Verified conceptual boundary from current architecture and IRAS onboarding guidance.**

### I-02 — Project test totals are not this review's execution

`scripts/status_manifest.json` reports **5,113 backend**, **1,392 web**, and **86 E2E** tests at P297. These are **Project-reported**, not independently re-run. Earlier source fixes for the web TS2322 defect are credible, and later reports record green builds, but this review cannot claim the current frozen artifact passes any suite. Backend lint/type/security scans, clean web gates, Playwright, fresh-load, upgrade and restore drills remain required. **Unverifiable here.**

---

## 8. Prior-report resolution audit

### 8.1 Root-cause disposition matrix

| Finding family from requested reports | Current verdict | Evidence and residual |
|---|---|---|
| Incomplete retention archive before purge | **Resolved at source; rehearsal open** | Current serializer includes all 21 boxes, declarations, lineage, stamps and complete child maps, with versioned archive/census design. Archive→purge→reconstruction was not executed. |
| Published signing key / development profile | **Open** | Current profile literals, env override and public development surface remain. Current live key reuse not freshly HMAC-tested. C-01/C-02/H-01. |
| InvoiceNow F5 tax-point period basis | **Open** | Current IRAS requires separate issuance/posting basis. H-02. |
| Missing applicability/cohorts and RC/deemed/exempt/import exclusions | **Open** | No first-class effective-dated applicability and complete exclusion model. H-03. |
| Web TS2322 / production build defect | **Resolved at source; project-reported green** | P285 fixes real props; P297 reports tsc/build green. No independent clean build here. |
| Missing rungs, audit-writer divergence, false-success stamps and replay clobber | **Substantially resolved at source; parity open** | P285/P295 restore rungs and typed preflights/provenance. Full normalized populated comparison remains M-02. |
| Peppol settings save wipes AP URL/legal-entity ID | **Resolved at source** | Current `PeppolSettingsView.get()` returns both non-secret fields while secrets remain write-only. Round-trip E2E not rerun. |
| Late/timing evidence omitted from totals | **Resolved at source** | P285 adds late/unknown counters. API totals not re-queried. |
| False all-clear and stored rather than effective deadline | **Resolved at source** | P285 gates review rows and renders effective deadlines. UI not browser-tested here. |
| BCRS deposit causes mixed-review classification | **Resolved at source** | P285 excludes deposit lines from component mixing. No fresh fixture run. |
| Coverage rows cannot delete under RLS | **Resolved at source** | v1.2.97 adds source-row DELETE policy; manual evidence remains guarded. App-role dynamic proof outstanding. |
| Purge GUC unauthenticated / no dedicated role | **Resolved at source** | v1.2.97 requires retention role plus GUC and child floor/hold checks. Actual role-scoped purge drill outstanding. |
| Refresh replay does not revoke family | **Resolved at source; dynamic replay outstanding** | P285 lineage sweep + critical audit. No two-session replay run here. |
| Multiple default orgs / inactive default or writes | **Resolved at source** | P285 demotion and guards, P286 partial unique index and active-default guard. Live write test outstanding. |
| MFA confirmed-device disappearance fail-open | **Resolved at source** | Current `verify_login_code()` raises typed `mfa_state_changed` under `FOR UPDATE`. Two-connection race not rerun. |
| OS/OP F5 crash and NA/ME amount/classification issues | **OS/OP and bounds resolved; ME statutory classification open** | P274 automatic exclusion/bounds. ME mapping remains within H-03 applicability review. |
| UTC filing date and pre-filing deadlines | **Resolved at source** | Singapore local date and earlier-of deadline retained. 00:00–08:00 SGT live edge not rerun. |
| REFUND sign and non-cash settlement evidence | **Resolved at source; opposing-leg residual open** | Signed/measured evidence is present; M-03 concerns inter-bank netting. |
| Statutory turnover monitor “unimplemented” | **Corrected / mostly closed** | Engine exists. Only dashboard surfacing remains L-03. |
| Rung census/path portability | **Open** | Current p243 still has stale pair and sandbox fallback. M-01. |
| Unpaginated coverage | **Open** | M-04. |
| Public health detail and missing build SHA | **Open / regressed from documented posture** | M-07. |
| `pg_dumpall` restore runbook | **Open** | H-04. |
| Branch protection | **Open** | M-06. |
| Direct PAT / refresh credential exposure | **Open incident; validity unknown** | C-01. |
| Audit-report Critical sections removed | **New / open governance finding** | H-05. |

### 8.2 Per-report conclusion

| Prior report | Net conclusion at current application baseline |
|---|---|
| `2026-12-21_1` | Archive incompleteness has a source fix; key custody and InvoiceNow remain open. Upgrade proof and dynamic retention rehearsal remain outstanding. |
| `2026-12-21_2` | Migration stamping/rung handling substantially improved. Transaction-date/applicability remain open; normalized catalog/behaviour parity still requires execution. |
| `2026-12-21_3` | Its optimistic assessment of broad engineering remediation is largely supported, but the development mirror and InvoiceNow reservations remain valid. |
| `2026-12-21_4` | Build, settings, totals, BCRS, default-org and related defects have concrete source fixes. Published keys and statutory concerns remain. |
| `2026-12-21_5` | RLS delete/purge, replay family, inactive/default org and build issues have source fixes. Its live HMAC result is historical evidence, not a current re-test. |
| `2026-12-21_6` | Archive and migration findings have later source remediations. NO-GO conditions are not all cleared; direct credential exposure worsens operational posture. |
| `2026-12-23_1` | PAT/refresh exposures require incident response. Grant add/revert is corroborated. Restore, WebAuthn, health provenance and branch protection remain open. |
| `2026-12-23_2` | Its dependency, cash-netting, pagination and governance findings remain open or rehearsal-gated. The “turnover engine missing” claim needs the L-03 correction. Current live E2E was not independently reproduced. |

**No requested report is fully cleared. Equally, it would be inaccurate to deny the substantial source remediation.** Closure labels above distinguish source resolution from runtime proof.

---

## 9. Critical-component deep dives

### 9.1 `database_schema.sql` recent-change regression review

| Change | Assessment |
|---|---|
| v1.2.90 attribution freeze and ordered audit default-org read | Closes provenance rewrite/determinism class at source; held-volume function parity still needs comparison. |
| v1.2.91 content checksum/build version and manual evidence upgrade | Additive traceability; requires upgrade replay evidence. |
| v1.2.92 statutory FK CASCADE→RESTRICT | Correct data-retention direction; ORM mirrors subsequently aligned. |
| v1.2.93 controlled declaration supersession | Preserves immutable evidence while allowing correction. |
| v1.2.94 mixed/unknown review vocabulary | Refuses to invent certainty; denominators exclude unresolved review rows. |
| v1.2.95 per-family components | Supports explainable mixed classification. |
| v1.2.96 retention floor/legal hold and authorised purge | Strong control; archive completeness was subsequently repaired. |
| v1.2.97 source-row DELETE policy and retention-role GUC guards | Closes RLS rebuild and unauthenticated purge-GUC classes at source. |
| v1.2.98 one-default index, journal RESTRICT and auth-table revokes | Additive integrity/least privilege; dynamic role proof required. |
| v1.2.99 recovery audit vocabulary | Adds explicit recovery evidence. |
| v1.2.100 payment org FK RESTRICT | Prevents payment loss through organisation deletion; dirty-volume fallback avoids deleting evidence to land a constraint. |
| v1.2.101 recovery-completion partial unique index | Narrow, appropriate DB backstop for check-then-emit race. Duplicate detection precedes index creation; apply postconditions must be observed on dirty volumes. |
| `a475d0c4` early `GRANT SELECT ON core.app_user` | **Regression:** role did not exist at that point in fresh schema load. |
| `4862665f` deletion of the same seven lines | **Full revert:** no net early-grant change at HEAD. |

**Schema verdict:** no net early-grant regression at HEAD and no new static defect was established in the v1.2.101 index block. This is **not** dynamic certification. The current file header enables `ON_ERROR_STOP`; the v1.2.101 rung checks existing duplicate completion links before creating the unique index, avoiding deletion of immutable audit evidence. The apply script contains existence/uniqueness/partial-index postconditions; a dirty-volume run should confirm those postconditions fail loudly if index creation was skipped.

### 9.2 MFA and session assessment

**Strong controls observed at source:**

- Confirmed TOTP device selected `FOR UPDATE`; disappearance raises `mfa_state_changed`, closing the single-factor fail-open.
- RFC-6238 verification uses `pyotp`, a shared ±1-step policy, persisted anti-replay counters and conditional updates that prevent concurrent reuse.
- Failed-attempt accounting uses atomic updates and escalating lock windows; new 128-bit recovery codes provide a locked-device escape hatch.
- Recovery digest supports a server pepper with dual-read migration; production gates require suitable recovery/MFA/AP secret posture.
- Step-up windows are 300 seconds, scope-stamped and session-lineage-bound; sensitive scopes are registered centrally.
- Production profile requires privileged filing MFA and refuses localhost/mismatched WebAuthn RP configuration.

**Residuals:** public development key custody can bypass the login/MFA boundary if active (C-02); the mirror's shared Owner posture is not production identity governance (H-01); `sid` truthiness is inconsistent (L-01); two-connection MFA disappearance and refresh replay/sweep scenarios were not executed. No claim is made that all MFA ceremonies pass on the public host.

### 9.3 GST F5/F7/F8 and InvoiceNow assessment

**Material improvements:** all 21 boxes are represented and archived; filing declarations carry computed/filed snapshots and override evidence; rate-less and negative-rate input fails closed; cent calculations use explicit `ROUND_HALF_UP`; BCRS deposits receive zero GST and are excluded from component mixing; Box 13 has a GL/P&L basis with document-basis variance; negative amounts follow the Box-13-only restriction; coverage UI/API has late/unknown and effective-deadline disclosures; the F7 filing seam checks the five-year correction window.

**Open regulatory blockers:** H-02/H-03. In addition, current IRAS F7 guidance requires both administrative-concession tests (net GST ≤ S$3,000 across affected periods and non-GST error ≤5% per affected period), excludes Box 12 from the concession, requires revised full figures, and deletes an F7 request after 14 days. These boundaries must remain executable tests, not only prose. F8 must account for retained assets and pre-cancellation supplies where applicable.

**Operational boundary:** local FILED/transcription and payment evidence do not establish myTax submission. InvoiceNow transmission requires the relevant phased obligation, correct transaction date and exclusions, AP/IRAS activation and external evidence.

---

## 10. Live validation ledger and required E2E completion

### 10.1 Executed public observations

| Probe | Observed result | Verdict / limitation |
|---|---|---|
| `GET https://ledgersg-api.jesspete.shop/health/` | Healthy, connected, v1.0.0; audit telemetry; both corpora unloaded; no build SHA | **Verified body only.** Not schema/artifact proof. |
| `GET https://ledgersg-api.jesspete.shop/api/v1/health/` | Same detailed body | **Verified.** Detail gate not evident publicly. |
| `GET http://ledgersg-api.jesspete.shop/health/` | Health content retrieved | Redirect history unavailable; **HTTPS enforcement Unverifiable**. |
| `GET https://ledgersg-api.jesspete.shop/admin/login/` | Django administration login page | **Verified public route.** No authentication attempt. |
| `GET https://ledgersg.jesspete.shop/` | Next development/Turbopack/HMR chunks and development paths | **Verified development serving.** |
| `GET https://ledgersg.jesspete.shop/login` | Email/password form and account recovery/registration links | **Verified retrieval only.** No submission. |
| Unknown API route | Reader returned an error without usable body | **Unverifiable** DEBUG page in this run; older live observations are not relabelled fresh. |
| Authenticated demo workflow | Not run | Retrieval-only interface; **not a pass/fail result**. |

### 10.2 Required real-world scenario matrix

Run only after C-01/C-02 containment. Use synthetic records in newly created organisations and named test users; never canonical demo books. Do not file a real return, transmit to an authority/AP, purge public evidence or test credentials against third parties. Serialise tests, redact HAR/logs at capture time and verify cleanup through both active lists and direct test-org queries.

| ID | Scenario | Required observable evidence | Status |
|---|---|---|---|
| E01 | Login → me → orgs → refresh → full reload → logout; two sessions | Correct envelope; reload survives; only target lineage revoked; refresh `Secure`, HttpOnly, SameSite and narrow Domain/Path correct; no tokens in logs | Not run |
| E02 | Wrong password/unknown email, malformed payload, foreign refresh, `alg=none` | Neutral typed failures, no 500/user enumeration; foreign refresh refused before side effects | Not run |
| E03 | New synthetic user: TOTP enrol/confirm → login → recovery → scoped step-up → disable | Secret/recovery shown once; replay refused; lock ladder correct; scope A never opens B; factor changes revoke sessions | Not run |
| E04 | Pause password-verified login; deactivate factor on second connection; resume | Typed `mfa_state_changed`; no single-factor JWT; no partial state | Not run |
| E05 | Public-host WebAuthn register/passwordless/assertion/removal | Public RP ID/origin; single-use/type-bound challenge; sign-count and revocation correct | Not run |
| E06 | Owner and Viewer across two synthetic orgs | Viewer cannot mutate; foreign-org consistent 403/404; no cross-tenant contact/document/coverage/audit data | Not run |
| E07 | SR, ZR, ES, OS, OP, NA, ME, mixed/unknown, credit notes, BCRS and rounding boundaries | F5 boxes reconcile to independent Decimal oracle; BCRS excluded from GST while beverage GST remains; unknowns require review | Not run |
| E08 | F5 compute → review → local file at 00:30 SGT; F7/F8 | SGT earlier-of deadline; immutable declaration; F7 S$3,000/5% and 14-day boundaries; F8 asset/going-concern rules | Not run |
| E09 | Invoice issued in period A with early tax point/payment in B; purchase posting election | InvoiceNow follows issuance/posting independently of F5 and appears exactly once | Not run |
| E10 | Not-yet-mandated, voluntary, overseas, wholly-RC, ordinary RC and excluded portfolios | Correct cohort/exclusion states; excluded rows leave overdue denominator; genuine ZR control remains | Not run |
| E11 | AP settings PATCH → reload → unrelated save; late/unknown evidence and BCRS | URL/LEI preserved, secrets never rendered; totals reconcile to rows; no false all-clear | Not run |
| E12 | Settlement PAYMENT/REFUND, partial/excess/reversal, internal transfer, non-cash journal, idempotency mismatch | Exact outstanding/credit/cash; internal transfer not external cash; altered replay refused; immutable attribution | Not run |
| E13 | Maximally populated F5/F7/F8 → archive → purge in disposable DB | Every required field reconstructs/interprets; digest verifies; only retention role succeeds; app-role GUC cannot bypass | Not run; never on public mirror |
| E14 | Fresh PG17 v1.2.101 and populated v1.2.89→v1.2.101; interruption/replay | Normalized catalog equality plus negative app/retention-role behaviour; one truthful history row; no early-grant failure | Not run |
| E15 | Off-host backup → UAT mutations → clean-cluster restore → reconciliation | No post-snapshot residue; exact catalog/data counts; fail-closed logs; application smoke passes | Not run |
| E16 | Two rotated refresh sessions and replay of predecessor | Whole affected lineage revoked, unrelated session survives, critical audit lands or operation fails safely | Not run |
| E17 | Production-profile negative tests | No DEBUG/HMR/admin; HTTPS/HSTS; restricted CORS; enforcing CSP; reduced health; non-public keys; production assets | Not run |
| E18 | Exact frozen-SHA release gates | Backend/frontend lint/type/test/build/audit exit 0 with complete logs and zero unexpected skips | Not run |

### 10.3 Evidence package required per run

Record SHA, image digests, environment profile, schema rung/checksum, command, UTC/SGT timestamps, exit code and full log paths. Redact secrets at capture time and verify redaction before persistence. An HTTP 200, object count, version label or test badge alone is not acceptance.

---

## 11. Minimum migration and retention oracle

For both fresh and upgraded databases capture and diff:

1. Schemas, tables, views, columns, defaults and generated expressions.
2. CHECK/FK/UNIQUE definitions and validation state.
3. Indexes and predicates, including `uq_event_log_recovery_completes` and `uq_user_organisation_one_default`.
4. Trigger definitions and complete function bodies.
5. RLS enabled/forced flags and full policy expressions.
6. App/retention-role grants; SECURITY DEFINER owners, search paths and EXECUTE privileges.
7. Rung version, checksum, applied-by and ordered history.

Run negative probes for cross-tenant reads/writes, journal imbalance, double reversal, linked-metadata mutation, immutable-return changes, manual versus source-row deletion, unauthorised purge GUC, duplicate recovery completion and organisation deletion with payments. Test interruption/resume and already-ahead pairs. For retention, build maximally populated F5/F7/F8 records, archive, purge in a disposable database and prove every required value can be restored or independently interpreted.

---

## 12. Pre-mortem and residual risk

| Failure mode | Current assessment |
|---|---|
| Malformed/malicious input | Typed validation and neutral error envelopes are substantially improved in source/prior live reports; authenticated invalid-input replay was not run. |
| Credential theft / repository consumers | Highest immediate risk. Revocation and audit-log review are required before further public testing. |
| Concurrency | MFA, allocation and recovery races have source remedies. Two-connection release proof remains outstanding. |
| Scale | Coverage is unbounded; project benchmarks were not independently reproduced. |
| Partial network/AP failure | Delivery and activation states are distinguished in design. Timeout/retry/partial-ack failure injection was not run. |
| Empty/NULL/mixed data | Review markers/component evidence improved. Cohort/exclusion unknowns remain unresolved. |
| Migration interruption | Typed preflights improved. Populated interruption/resume and normalized parity are unproven. |
| Retention/deletion | Archive completeness is fixed at source; actual archive→purge→reconstruction and role enforcement are unexecuted. |
| Backup/restore | Current runbook can create false confidence and mixed state; replace and rehearse it. |
| Public exposure | Development server, admin, health detail and public keys require synthetic-only containment. |
| Build reproducibility | Prior build defect has a source fix and project-reported green gate; current independent frozen-SHA build and live provenance are absent. |
| Audit integrity | Deleted Critical findings and unprotected report edits can hide release blockers; restore an immutable, review-gated evidence register. |

---

## 13. Verification ledger

| Check | Method | Result | Confidence |
|---|---|---|---|
| Source identity and drift | GitHub branch/compare APIs | HEAD `8f38de9d`; application baseline `2a09a999`; later changes documentation-only | Verified |
| Branch protection | GitHub branch API | `protected:false`, checks empty/off | Verified |
| Recent schema grant | Exact add/revert patches | Early grant broke ordering and was fully removed; no net early-grant change | Verified history; full DDL unexecuted |
| v1.2.101 rung | Current schema/apply source | Guarded partial unique index and postconditions present | Verified source; dirty-volume run unexecuted |
| Credential exposure | Current/historical commit patches | PAT and refresh-credential exposure documented; values withheld | Verified exposure; validity unverified |
| Key custody | Current settings/compose/runner | Public development keys, env override, incomplete denylist | Verified source; live reuse reasoned |
| Public API health | HTTPS GET on both paths | Healthy/connected, detailed telemetry, no build SHA | Verified body only |
| Public web/admin | HTML retrieval | Next development assets; public Django admin | Verified |
| MFA fail-open | Current service source | Typed `mfa_state_changed` under row lock | Verified source; race unexecuted |
| Retention archive | Current serializer/model comparison | Previously omitted statutory/child fields now present | Verified source; reconstruction unexecuted |
| Settings/coverage fixes | Current view and P285 history | AP fields returned; late/review/deadline/BCRS fixes recorded | Verified source/history; live round-trip unexecuted |
| InvoiceNow rules | Current model/open register + IRAS primary guidance | Period/cohort/exclusion gaps remain | Verified rule gap; runtime effect reasoned |
| Statutory turnover | Current monitor/dashboard | Engine exists; verdict not surfaced | Verified source |
| Dependency advisories | GitHub Advisory API | Advisory IDs, severity and patched ranges confirmed | Verified advisories; locked versions project-reported |
| Project test/fresh-load claims | Manifest/changelog | 5,113 / 1,392 / 86 and 48/158 | Project-reported, not independently verified |
| Authenticated E2E | Retrieval-only interface | Demo credential unused; no mutations | Unverifiable |
| Backup restore | Runbook inspection | Plain dump replay is not a reliable full revert | Verified instruction gap; consequence reasoned |

---

## 14. Source and regulatory references

### 14.1 Immutable repository baselines

- Current HEAD: <https://github.com/nordeim/ledgersg/tree/8f38de9d9ba170eb8d9b210d6859be6bd5c261f3>
- Application baseline: <https://github.com/nordeim/ledgersg/tree/2a09a9997f4d08798a26baa44d7386b4ebbbf3dc>
- Schema grant addition: <https://github.com/nordeim/ledgersg/commit/a475d0c4a4f862d79eaa8fd50d8c348b488a314c>
- Schema grant revert / runbook credential exposure: <https://github.com/nordeim/ledgersg/commit/4862665f1528d9c573362148a4a127bf3eb7171d>
- P285 remediation: <https://github.com/nordeim/ledgersg/commit/53aa2e4190f702a43dc8dc1df29bafd0bc129191>
- v1.2.101 change: <https://github.com/nordeim/ledgersg/commit/c76a6b50f529013debda2830b9568813c9103297>
- Audit-corpus deletion examples: <https://github.com/nordeim/ledgersg/commit/ec4a81d2cccefb11bd53b9943443267eb3f7546f>, <https://github.com/nordeim/ledgersg/commit/75e6bd1efb743d902bf28790ca933d4cb82b0bce>, <https://github.com/nordeim/ledgersg/commit/73cea8615aa26bc698b96397c0f84bb8e23a83a1>
- Public health: <https://ledgersg-api.jesspete.shop/health/>

### 14.2 Primary regulatory sources

- IRAS, **GST InvoiceNow Requirement**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement>
- IRAS, **Completing GST returns (F5/F8)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>
- IRAS, **Correcting Errors Made in GST Return (Filing GST F7)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>
- GitHub Advisory **GHSA-mc5p-3gj7-h877**: <https://github.com/advisories/GHSA-mc5p-3gj7-h877>
- GitHub Advisory **GHSA-wp8c-jm64-5g84**: <https://github.com/advisories/GHSA-wp8c-jm64-5g84>

---

## 15. Final decision and handoff

**NO-GO** for production, real customer PII, real credentials, statutory books, production GST/InvoiceNow reliance, public deployment in the current form, authorised retention purge, or un-rehearsed database upgrade/restore.

A production reconsideration requires C-01/C-02 and H-01…H-05 to be remediated, followed by E01–E18 on one immutable, clean release artifact with verifiable build provenance. M-01…M-08 need named owners and closure evidence; L-01…L-03 require disposition; informational gaps must not be converted into implied passes.

No LedgerSG fixes were applied because this was Mode C. No target commit or push was attempted: the review used immutable public source retrieval rather than a credentialed local checkout. This report is the sole deliverable artifact. Deferred debt is explicit: authenticated E2E, full suites, dependency execution, fresh/held-volume database equivalence, retention reconstruction and clean-cluster restore remain to be executed on an operator-controlled host after credential containment.

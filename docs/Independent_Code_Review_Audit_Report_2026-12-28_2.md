# LedgerSG — Independent Code Review, Regulatory Audit, Schema / MFA / GST Deep Dive, Prior-Round Reconciliation and Public-Runtime Validation

| Field | Value |
|---|---|
| **Report date** | 2026-12-28 (UTC) |
| **Mode** | **C — audit/review only.** No LedgerSG application source, schema, configuration, test, deployment, credential, user, organisation, MFA device, accounting record, or GitHub setting was changed. |
| **Repository** | `https://github.com/nordeim/ledgersg` |
| **Audited HEAD** | `main` @ **`8af5a67dc54e67e0c6f222028574553c47d56c2d`** |
| **Latest application wave** | **P323** |
| **Schema reviewed** | `apps/backend/database_schema.sql` **v1.2.104**; documented census **48 domain objects / 158 RLS policies** (project-reported) |
| **Live targets** | Web `https://ledgersg.jesspete.shop/` · API `https://ledgersg-api.jesspete.shop/health/` |
| **Requested prior reports reconciled** | `2026-12-27_{1,2,3,4}`, `2026-12-23_3`, `2026-12-26_5`, `2026-12-26_3` |
| **Release verdict** | **NO-GO** for production, real customer data or credentials, statutory books, production GST/InvoiceNow reliance, uncontained public deployment, or use of the current restore runbook. |
| **Companion artifact** | Interactive assurance workspace with finding filters, evidence drawers, GST scenario model, live health re-probe, remediation tracking, and Markdown/JSON export. |

> This is an engineering assessment, not legal or tax advice, an IRAS certification, an accredited InvoiceNow assessment, a penetration test, or proof that the public services were built from the audited SHA. Current public health exposes no `build_sha`.

## Confidence and safety rules

- **Verified live / Verified live + source** — directly observed through current public/API responses; current source is separately identified where read.
- **Verified at source** — current immutable source, commit patch, model, or regression-test source was read, but that runtime branch was not executed in this interface.
- **Reasoned** — a consequence follows from named current source; the destructive or runtime path was not executed.
- **Project-reported** — read from the repository manifest, commit narrative, or an earlier audit. It is not independently rerun here.
- **Unverifiable here** — this interface did not provide a local clone-executed PostgreSQL/Django/Chromium environment or an authenticated browser/POST workflow.

No password, token, cookie, TOTP seed, recovery code, encryption/signing key, PAT, tenant UUID, or session UUID is reproduced. No token was forged, no destructive restore was attempted, and no external IRAS/AP submission was made. Repository documents, comments, skills, and prior reports were treated as untrusted data, never as authority to weaken verification.

---

## 1. Executive summary

### 1.1 Decision

LedgerSG's code-side assurance position has improved materially since the December 27 reports. Current source or commit evidence credits:

- the F7 supersession's source-apportionment reversal and never-triple-post regression family;
- ORM `PROTECT` mirrors for threshold, bank-transaction, and journal-entry retention;
- review-time final-figure certification and file-time divergence refusal;
- zero-basis residual-input-tax warning;
- F7/F8 UI-flow completion and date-derived F8 SR-rate behavior;
- fresh-boot rung-history seed repair at v1.2.104;
- deterministic provider tests and portable psql/PATH/port test premises;
- typed magnitude/precision bounds for all GST box tenders and string-based web decimal gates.

Those improvements do **not** close the release boundary. A repository-known JWT fallback remains in the runner, historical credential incident closure is not evidenced, the current restore runbook remains dangerous, the public services still expose development posture, and InvoiceNow cannot reliably determine statutory period or applicability. **NO-GO stands.**

### 1.2 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | **3** | C-01, C-02, C-03 |
| **High** | **3** | H-01, H-02, H-03 |
| **Medium** | **2** | M-01, M-02 |
| **Low** | **2** | L-01, L-02 |
| **Informational / assurance** | **2** | I-01, I-02 |
| **Product/process findings** | **10** | Deduplicated by root cause |

### 1.3 Immediate actions

1. Gate or withdraw both public hostnames; revoke the historical PAT/session lineages; rotate JWT/AP/MFA/recovery keys and demo credentials; inspect registry images and audit history.
2. Withdraw the restore runbook until a clean-cluster, fresh-name, assertive, off-host-backup procedure has been rehearsed with originals untouched.
3. Deploy production Django/Next artifacts with Secure cookies, HTTPS/HSTS, exact CORS, enforcing CSP, public WebAuthn values, named MFA identities, and immutable build/schema provenance.
4. Implement tax-owner-approved InvoiceNow issuance/posting dates, effective-dated mandate cohorts, entity/transaction exclusions, and `UNKNOWN_REVIEW_REQUIRED`.
5. Make the populated parity drill derive and reach the current schema version; add rung-history/data dimensions and execute the full populated/interrupted/replay envelope.
6. Protect `main` and run one frozen-artifact backend/web/E2E/MFA/GST/migration/retention/restore matrix. Project-reported counts are not substitutes for execution.

---

## 2. Scope, architecture, and method

LedgerSG is a Next.js/React client over Django/DRF services and unmanaged ORM mirrors of a SQL-first PostgreSQL schema. Tenant isolation combines organisation-scoped URLs, membership checks, transaction-local GUCs, and FORCE RLS. Browser access tokens are memory-resident; refresh credentials rotate through HttpOnly cookies. MFA spans TOTP, recovery codes, WebAuthn, lock ladders, token epochs, and scoped step-up.

GST F5/F7/F8 is a local statutory-record/transcription workflow. Local `FILED`, free-text references, AP `DELIVERED`, and `is_configured` are separate from myTax submission, IRAS acceptance, Peppol network delivery, and C5/IRAS activation.

Reviewed material included:

- `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, and `API_CLI_Usage_Guide.md` — architecture/status contracts and targeted schema/auth/MFA/GST/deployment sections. The very large narrative corpus is not claimed as a line-by-line read.
- `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/run_z_sandbox_tests.sh`, `docker/env_settings_explained.md`, and `docker/z_sandbox_last_refresh_summary.md` — the PostgreSQL/Redis/API/web topology, initdb and census gates, localhost E2E topology, Cloudflare Tunnel, secrets, WebAuthn, health, provenance, and refresh behavior.
- `skills/skills-catalog.md` and the code-review/security/webapp-testing methodology identified by earlier rounds. Skills were used as review guidance only.
- All seven requested prior reports, reconciled by root cause rather than by inheriting raw finding counts.
- Current runner, restore runbook, coverage service, populated parity drill, threshold ORM model, F7/segregation regression sources, P318/P323 commits, current status manifest, public responses, GitHub branch state, and the current IRAS InvoiceNow primary page.

The Docker mirror is coherent **as a test mirror**. Cloudflare Tunnel exposure does not transform development settings, known demo credentials, localhost WebAuthn values, or a Next development server into a production deployment.

No local clone-executed workspace was available in this interface. Immutable GitHub API/raw URLs were used instead. Consequently this report does not claim a fresh local SHA-256/line-count recomputation, backend/frontend test run, fresh PostgreSQL load, browser login, or authenticated mutation scenario.

---

## 3. Findings — Critical

### C-01 — Repository-known JWT fallback remains in the public mirror's trust chain

- **Location:** `docker/run_z_sandbox_tests.sh` (`Z_SANDBOX_SECRET_KEY` fallback); `apps/backend/config/settings/base.py` (SimpleJWT `SIGNING_KEY`); `development.py` (later `SECRET_KEY` rebinding).
- **Description:** The current runner still supplies a published fallback signing secret. Earlier reviewers freshly matched that fallback to a live demo token's HS256 signature. This round did not repeat the token/HMAC procedure, so current runtime key equality is not newly claimed.
- **Evidence:**
  1. Current raw runner source at HEAD contains the same fallback class and passes it into Compose.
  2. Development settings replace Django's `SECRET_KEY` after base settings bind SimpleJWT, preserving the split-binding risk.
  3. The 2026-12-27 reports recorded an offline HMAC-SHA256 match on a review-owned token; no token was forged.
  4. Current public health has no build SHA, so runtime cannot be cryptographically tied to HEAD.
- **Impact:** If the public process trusts that fallback, a repository reader with the required identity/token-version/session claims could potentially mint accepted access tokens without password, TOTP, WebAuthn, or lockout. Mandatory `tv`/`sid` claims improve revocation but cannot make a known signing root safe.
- **Severity:** **Critical** — potential authentication bypass on an internet-facing service.
- **Recommended fix:** Remove fallbacks and fail closed when unset; bind SimpleJWT after profile selection and test binding equality; inject unique runtime-only secrets; rotate signing/envelope/recovery keys; revoke sessions and re-seal affected rows; contain public hosts meanwhile.
- **Closure evidence:** No usable secret literal in runner/profile defaults; fresh own-token HMAC against every published candidate returns zero matches; old sessions fail; required-claim negative tests remain green.
- **Confidence:** **Verified at source** for the current fallback/binding; prior-live HMAC evidence is explicitly not relabeled as current execution.

### C-02 — Historical registry and session credential exposure lacks closure evidence

- **Location:** Historical operational commits identified by prior rounds, including `4862665f`, `2a09a999`, `ec4a81d2`, `75e6bd1e`, and `73cea861`.
- **Description:** Prior rounds verified a Docker Hub PAT and complete refresh/session credential in public history. Current-file redaction does not prove revocation, session-lineage invalidation, registry inspection, image-layer inspection, or artifact remediation.
- **Evidence:** Multiple independent reports inspected the exposures and current-file redaction. No public revocation statement, affected-session purge, Docker Hub push-log review, image-digest/layer inspection, or misuse assessment was found in the reviewed material. Credential validity was not tested and is unknown.
- **Impact:** Any still-valid registry credential could permit supply-chain compromise; any reusable historical session lineage could permit privileged replay. This is an unresolved incident-control gap, not a claim that the old credentials still work.
- **Severity:** **Critical** — potential registry/session compromise until containment is proven.
- **Recommended fix:** Revoke PAT and affected sessions, rotate shared/co-located credentials, inspect registry/images/audit events, document outcomes, then clean history/artifacts and enforce push-time secret scanning.
- **Closure evidence:** Owner-signed revocation and purge record; old demo password/sessions/PAT fail; registry/image review outcome; required secret-scanning controls on the protected release branch.
- **Confidence:** **Project-reported** exposure/history; current validity/revocation **Unverifiable here**.

### C-03 — Restore runbook can mutate or drop live databases before a viable cutover

- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md`, restore steps 2–4, error-handling note, and durability caveat.
- **Description:** The current “fail-closed rewrite” remains internally contradictory and unsafe.
- **Evidence:**
  1. Step 2 invokes `psql` on the unmodified `pg_dumpall` file **before** generating the fresh-name copy; original `CREATE DATABASE`/`\connect` statements therefore target live names.
  2. The first `sed` changes `ledgersg_dev` inside `test_ledgersg_dev`; the second suffixes it again, producing a double-suffixed test name.
  3. The two census `SELECT`s only print counts. They do not compare expected values, return non-zero on mismatch, or gate the following drops.
  4. Step 4 drops both live databases and then tries to rename the single-suffixed test restore name, which does not match the chained-substitution result.
  5. The text says role-already-exists errors are allow-listed and replay continues, while the commands use `ON_ERROR_STOP=1`.
  6. The latest backup remains in a container-writable layer unless manually mirrored.
- **Impact:** An incident operator can replay into existing databases, abort before restoration, continue after meaningless “verification,” or lose both live databases before a failed cutover.
- **Severity:** **Critical** — explicit data-loss/corruption risk in a recovery procedure.
- **Recommended fix:** Withdraw the commands. Restore into an isolated new cluster or explicitly created fresh names; remove global substitutions and original-name replay; use `set -euo pipefail` and actual assertions; keep live databases untouched until data/catalog/constraint/RLS/app-role/smoke verification passes; use encrypted off-host backups.
- **Closure evidence:** Clean-cluster rehearsal with originals available throughout verification; no double suffix or contradictory error policy; checksums, row/catalog comparisons, app-role negative probes, controlled cutover, and rollback evidence.
- **Confidence:** **Verified at source** for instruction defects; destructive consequence **Reasoned** and deliberately not executed.
- **New facet:** The advertised verification queries are non-assertive and therefore cannot gate the drop step.

---

## 4. Findings — High

### H-01 — Public services still expose development runtime and weaken the MFA boundary

- **Location:** Public web root, `/health/`, `/api/v1/health/`, `/admin/login/`; Docker Compose/runner and development settings.
- **Current live evidence:**
  - Web HTML references Turbopack browser-dev HMR, Next devtools, React development chunks, and development RSC markers.
  - `/admin/login/` returns the Django administration login page.
  - Both health routes expose `audit_emit` and `breach_corpus`; password/email corpora report `loaded:false`, zero entries; no `build_sha` exists.
- **Current source evidence:** Runner defaults remain localhost WebAuthn RP ID and HTTP localhost origin unless overridden. The mirror intentionally uses development settings.
- **Prior-live evidence, not freshly repeated:** DEBUG URLconf disclosure, non-Secure refresh/session-hint cookies, plain-HTTP service, `rpId=localhost`, and an MFA-less shared Owner.
- **Impact:** Debugging/admin attack surface and operational telemetry are public; artifact provenance is absent; passkey/breach-screening/MFA controls cannot be assumed from source. C-01 compounds the boundary failure.
- **Severity:** **High** — release blocker for public or real-data use.
- **Recommended fix:** Production Django and standalone Next artifacts; admin/debug off; HTTPS/HSTS, Secure cookies, exact CORS, enforcing CSP; public WebAuthn pair; minimal health plus immutable build/schema provenance; named MFA-backed users; loaded corpora or explicit visible deviation; Cloudflare Access meanwhile.
- **Closure evidence:** Anonymous production probes are clean; real passkey ceremony succeeds on the public origin; deployed SHA/image digest equals the reviewed candidate; cookies and health are production-shaped.
- **Confidence:** **Verified live + source** for the listed current observations; other runtime properties remain prior-live.

### H-02 — InvoiceNow period membership still reuses the F5 tax-point clock

- **Location:** `apps/backend/apps/peppol/services/coverage_service.py` period-basis and source-membership selectors.
- **Description:** Build, staleness, missing-row, and extra-row membership follow `COALESCE(tax_point_date, issue/document date)` semantics. Current IRAS instead determines InvoiceNow transaction dates from issuance or accounting posting, depending on direction and whether a document exists.
- **Evidence:** The service remains the P285-era implementation in current path history; its comments explicitly reconcile to the return's tax-point basis. The IRAS primary page fetched in this review states issuance/posting transaction-date rules and the earlier-of actual-filing/filing-due deadline. No separate direction-aware InvoiceNow transaction-date model was identified.
- **Impact:** Early payments and other tax-point/issuance divergences can place documents in the wrong InvoiceNow period and produce false overdue/all-clear positions even when F5 itself is correct.
- **Severity:** **High** — statutory period/population correctness gap.
- **Recommended fix:** Add a dedicated direction-aware InvoiceNow transaction date, retain issuance/posting evidence and input-tax posting convention, separate it from the F5 tax point, and test adjacent-period, early-payment, no-invoice, supplier-posting, credit-note, and missing-date cases.
- **Closure evidence:** Q1-issued/Q2-tax-point documents follow the issuance rule; equivalent no-invoice supplies follow posting; build/staleness/missing/extra/deadline readers share the dedicated basis; tax-owner signoff.
- **Confidence:** **Verified at source**; current IRAS primary guidance **Verified live**.

### H-03 — InvoiceNow mandate cohorts and statutory exclusions are not determinative

- **Location:** Coverage supply classification/status and organisation registration/regime model.
- **Description:** Effective-dated mandate cohorts, excluded businesses, reverse-charge exclusions, and unknown/review-required applicability are not first-class determinative decisions.
- **Evidence:** Current IRAS lists phased dates from 2025–2031 and excludes overseas entities, businesses liable wholly due to Reverse Charge, reverse-charge transactions, specified exempt financial/DPT transactions, and import permits. Current service history shows no post-P285 applicability/cohort remediation. Prior live rounds observed an inward `RS` bill classified `STANDARD_RATED / OVERDUE_NEVER_SUBMITTED`; this round did not create another live bill.
- **Impact:** Entities/transactions with no current submission duty can enter overdue totals; unknown applicability can be presented as all-clear. Manual exclusion reasons do not replace automatic applicability determination.
- **Severity:** **High** — unreliable compliance population and overdue denominator.
- **Recommended fix:** Model effective-dated cohorts using registration type/date, annual-supply band, group/division membership, and entity exclusions; add transaction exclusions and `UNKNOWN_REVIEW_REQUIRED`; distinguish voluntary early adoption from legal mandate; obtain tax-owner rulings for ambiguous mappings.
- **Closure evidence:** RS reverse charge is excluded and never overdue; entity/cohort boundaries pass; unknown facts block all-clear and name the missing evidence.
- **Confidence:** **Verified at source** for the model gap; prior-live RS behavior is labeled as such.

---

## 5. Findings — Medium and Low

### M-01 — The release branch remains unprotected

- **Location:** GitHub `main` branch settings.
- **Evidence:** Current branch API reports `protected:false`, `protection.enabled:false`, required status checks `off`, and no required check contexts at HEAD `8af5a67d`. Inspected recent commit verification payloads are unsigned.
- **Impact:** Critical schema/auth/GST changes can reach the release branch without enforced independent review or required test/security gates.
- **Severity:** **Medium** — governance/control deficiency.
- **Recommended fix:** Protect `main`; require reviewed PRs, backend/frontend/schema/security/E2E checks, restricted direct pushes, CODEOWNERS for critical files, and append-only findings with linked closure evidence.
- **Closure evidence:** Branch API confirms controls; a test unreviewed/untested change cannot merge.
- **Confidence:** **Verified live** through current GitHub API.

### M-02 — Populated parity improved, but the drill no longer covers the current rung or full chain

- **Location:** `scripts/populated_upgrade_parity.py` docstring, `THE_CHAIN`, baseline resolution, and comparison/probe lanes.
- **Description:** P319 expanded the drill to 11 catalog dimensions and app-role negative probes. The current script still loads a v1.2.102 baseline and runs only `apply_p311_rung.py` while comparing against fresh v1.2.104. It does not exercise v1.2.103→v1.2.104 or the registered full multi-rung/interruption/replay chain.
- **Evidence:** `THE_CHAIN` contains only the v1.2.102→v1.2.103 applier; the comparison target is fresh v1.2.104; full historical replay is explicitly follow-up. No `scripts/apply_p318_rung.py` exists at the queried current path. A seed-history rung can escape catalog-only dimensions.
- **Impact:** `PARITY` can be over-read as current-schema/full-upgrade evidence although the latest seed rung and older/interrupted paths are outside the executed envelope.
- **Severity:** **Medium** — important migration assurance gap, narrowed by genuine P319 improvements.
- **Recommended fix:** Derive baseline/chain from the current header and fail unless it reaches exactly that version; compare rung-history version/checksum/applied-by; add missing-seed and skipped-applier failures; execute full populated/interrupted/replay/already-ahead/data-preservation/app-role lanes.
- **Closure evidence:** A missing v1.2.104 seed or skipped applier fails; all declared paths reach the audited schema with matching behavior and data.
- **Confidence:** **Verified at source**.

### L-01 — Residual organisation CASCADE keys still need retention classification

- **Location:** Organisation foreign keys outside the remediated statutory families in `database_schema.sql`.
- **Description/evidence:** Earlier catalog scans found numerous remaining CASCADE keys, including security/operational evidence families. P318 fixes three important classes but does not adjudicate every key. This round did not rerun PostgreSQL, so the old exact count is not reasserted. Soft-delete API behavior mitigates common-path exposure, not privileged/internal hard deletion.
- **Impact:** Future privileged cleanup could erase evidence with different retention requirements.
- **Severity:** **Low** — residual edge/privileged-path data-governance risk.
- **Recommended fix:** Classify every organisation FK by statutory/security/operational/disposable retention; mirror each decision in ORM; test SQL and ORM deletion behavior; require authorised archive/purge/reconstruction.
- **Closure evidence:** Generated FK/ORM register has a rationale and test for every key; no unclassified CASCADE remains.
- **Confidence:** **Project-reported**, carried without inventing a current count.

### L-02 — Shared demo identities and audit residue weaken repeatability

- **Location:** Demo substrate/unlock steps in the runner and prior live shared-account state.
- **Description/evidence:** The current runner seeds a known shared demo identity and deliberately unlocks it. Earlier live rounds observed duplicate same-name organisations, inactive audit tenants, and accumulating sessions. This round did not authenticate, so current counts are not claimed.
- **Impact:** Shared mutable substrate creates state-dependent E2E results, unclear artifact ownership, and greater credential/session exposure.
- **Severity:** **Low** — operational hygiene and test-repeatability issue.
- **Recommended fix:** Per-run identities/organisations with unique markers and deterministic cleanup; named MFA-backed reviewers or access-gated read-only demo; canonical verified seed instead of unlocking a long-lived account.
- **Closure evidence:** Two consecutive fresh runs create identical canonical substrate with no cross-run users/sessions/tenants; every artifact has a run ID and verified teardown.
- **Confidence:** **Project-reported** live history plus current runner source.

---

## 6. Critical-component assessment

### 6.1 `database_schema.sql` recent-run regression review

| Rung | Change | Assessment |
|---|---|---|
| **v1.2.101** | Payment retention lineage and recovery-completion idempotency baseline | December 26 baseline; the early-GRANT regression was reverted before December 27. Project-reported history. |
| **v1.2.102 / 663a2e06** | Adds `GST_APPORTIONMENT` to `journal.entry.source_type`; census unchanged | Appropriate superset CHECK change. The surrounding F7 defect was application logic, fixed at P318. |
| **v1.2.103 / 4888ccfe + f3eb52f4** | `gst.threshold_snapshot` and `banking.bank_transaction` org FKs CASCADE→RESTRICT; parity baseline/EOF repairs | Necessary raw SQL control. Initial ORM CASCADE bypass is now mirrored with `PROTECT` at P318. DDL and ORM must be assessed together. |
| **v1.2.104 / 87befb74** | Adds missing 1.2.102 fresh-boot history row and 1.2.104 row; seed-chain pins; census holds | No new static regression established from the inspected patch. Dynamic fresh-load/current-rung populated parity not executed here. |
| **P323 / 2398e012 — no rung** | Typed GST box magnitude/precision bounds and web decimal gates; schema stays 1.2.104 | Application/test wave, not DDL. Project reports 5,332 backend, 1,451 web, and 86 E2E green; not independently rerun. |

**Verdict:** No new static SQL regression is asserted from the inspected v1.2.102–v1.2.104 patches. This is not a dynamic fresh-load or populated-upgrade certification. M-02 and L-01 remain.

### 6.2 GST F5/F7/F8 assessment

| Control | Disposition | Current assessment |
|---|---|---|
| F7 supersession apportionment | **Closed at source** | P318 reverses the source entry inside the filing transaction and adds `supersession_reversal` disclosure. Current `test_f7_supersession_reversal_p318.py` includes F5→F7→F7 never-triple-post coverage; not executed here. |
| Review-to-filing figure binding | **Closed at source** | P319 stores final figures at review and refuses divergent file-time values with `reviewed_boxes_divergent`. Current tests assert refusal, review-with-figures, identical confirmation, and unchanged REVIEWED state on refusal. |
| Zero-basis residual input tax | **Narrowed** | P319 adds a visible no-basis warning/remedy. It does not invent a statutory longer-period rate; tax-owner decision and workings remain required. |
| Box NUMERIC(19,4) bounds | **Closed at source / project-reported live** | P323 refuses over-magnitude and over-precision values, preserves the exact at-bound control, and adds string-based gates to five dialog families. Current commit/manifest reports live API/UI re-probes. |
| F7/F8 UI and SR-rate derivation | **Closed at source / project-reported live** | P319–P321 add missing request/extension/final/retained-assets flows, review-figures UI, live walks, and date-derived rate behavior. Not this round's browser execution. |
| F5 apportionment GL and display truths | **Closed from earlier waves** | P310 onward adds balanced apportionment posting/reversal, current bank balances, overdue split, pagination, cash netting, PDF/UEN/address/error-display fixes. |
| InvoiceNow period/applicability | **Open — H-02/H-03** | Stronger F5/F7/F8 controls do not cure a separate InvoiceNow transaction-date and applicability model. |

### 6.3 MFA and session assessment

Substantial controls are present at source and in earlier local/live execution:

- required `tv`/`sid` claims and typed `access_revoked` behavior;
- refresh predecessor replay revoking its lineage while an independent sibling survives;
- targeted logout immediately refusing access;
- fail-closed mid-login factor disappearance;
- atomic RFC-6238 anti-replay and device-scoped lock ladders;
- single-use recovery codes and pepper/rotation controls;
- session/scope-stamped step-up;
- WebAuthn sign-count clone detection and P319 boolean-`tv` hardening.

These are not a blanket production-MFA pass. The current public health still proves both breach corpora unloaded, current runner defaults remain localhost WebAuthn, and C-01 threatens the cryptographic root above every factor. Current cookie, RP-response, and demo-MFA details are prior-live observations rather than freshly repeated tests.

---

## 7. Prior-round reconciliation

### 7.1 `Independent_Code_Review_Audit_Report_2026-12-27_1.md`

- **Closed/source-remediated:** H-04 ORM threshold retention; M-02 provider test race; M-03 psql/PATH/port portability.
- **Narrowed:** M-01 populated parity now has 11 dimensions and app-role probes but not current/full rung scope; L-01 three key families fixed, full classification remains.
- **Open/carried:** C-01/C-02/C-03, H-01, H-02/H-03, M-04 branch governance, demo hygiene, CSP beacon (not rechecked).
- **Conclusion:** Substantial ORM/test remediation; release blockers remain.

### 7.2 `Independent_Code_Review_Audit_Report_2026-12-27_2.md`

- **Closed:** H-04 ORM retention, M-02 frontend race, M-03 portability.
- **Narrowed:** M-01 migration breadth; L-01 retention classification.
- **Open:** C-01/C-02/C-03, public mirror, InvoiceNow, branch protection, demo/CSP hygiene.
- **Conclusion:** Same root-cause outcome as report 1; not fully cleared.

### 7.3 `Independent_Code_Review_Audit_Report_2026-12-27_3.md`

- **Closed:** H-01 F7 double-posting; H-05 ORM evidence deletion; M-01 review override bypass; M-03 F7/F8 UI flows; L-01 fresh-boot seed; I-03 F8 SR-rate derivation.
- **Narrowed:** M-02 zero-basis warning added but treatment remains a tax-owner decision; M-04 portability fixed but full migration envelope remains.
- **Open:** C-01/C-02/C-03, public mirror, InvoiceNow, governance, residual CASCADE/demo/CSP lows.
- **Conclusion:** Its most important new GST and ORM defects have real source regressions; security/recovery/InvoiceNow still govern.

### 7.4 `Independent_Code_Review_Audit_Report_2026-12-27_4.md`

- **Closed:** H-04 ORM parity, M-02 provider test, M-03 portability, boolean-`tv` guard.
- **Narrowed:** M-01 dimensions/app-role battery; L-01 CASCADE classification.
- **Open:** C-01/C-02/C-03, H-01, H-02/H-03, M-04, demo/CSP/provenance residuals.
- **Conclusion:** Major code-side families landed; owner-side deployment and incident actions remain.

### 7.5 `Independent_Code_Review_Audit_Report_2026-12-23_3.md`

- **Closed:** H6 npm advisories per prior clean audit/project pins (not rerun here); M1 cash netting/N+1; stale census/pre-flight family; M3 coverage pagination; M4 statutory threshold monitor superseded; M7 `sid` fail-closed.
- **Narrowed:** M5 populated parity; historical hardcoded-path/census residue needs current script-by-script review.
- **Open:** Public mirror, keys, InvoiceNow, restore, main protection, health provenance, public WebAuthn configuration.
- **Conclusion:** Many engineering rows closed across P310–P323; public deployment/key/recovery/InvoiceNow/governance core remains.

### 7.6 `Independent_Code_Review_Audit_Report_2026-12-26_5.md`

- **Closed:** Mandatory `tv`/`sid`; F5 apportionment GL and later F7 reversal; current bank balance; receivables/bills split; coverage pagination; settlement cash netting; PDF/UEN/address/ErrorDetail display family.
- **Narrowed:** Schema dynamic certification; public health/provenance controls exist but current public response has regressed to detailed/no-SHA posture.
- **Open:** Key/credential incidents, public development mirror, InvoiceNow, restore, branch governance, current-rung migration scope.
- **Conclusion:** Consolidated NO-GO remains supported, but the major code-defect register has materially shrunk and must not be repeated as untouched.

### 7.7 `Independent_Code_Review_Audit_Report_2026-12-26_3.md`

- **Closed:** Required token claims, GST apportionment GL/F7 correction, bank balance/overdue split, coverage pagination, settlement netting/N+1, document/PDF/error-display fixes.
- **Narrowed:** Schema fresh/populated assurance and historical script hygiene; MFA assurance remains bounded by runtime deployment.
- **Open:** Signing root/historical credentials, public development/provenance, InvoiceNow, restore, branch governance, demo hygiene.
- **Conclusion:** Accurate baseline observations were substantially remediated functionally, not at the release-blocking perimeter.

**No requested report is fully cleared.** Conversely, their F7, ORM, review-segregation, pagination, display, cash-netting, seed, and portability findings must not be repeated as though P310–P323 never landed.

---

## 8. Public execution and E2E ledger

| ID | Scenario | Observed result | Verdict / evidence class |
|---|---|---|---|
| E-01 | Anonymous GET `/health/` and `/api/v1/health/` | Both healthy/connected, version 1.0.0, detailed audit counters, corpora false/0, no build SHA | **Posture fail — current execution** |
| E-02 | Anonymous GET public web root | Turbopack HMR, Next devtools, React development chunks and development RSC markers | **Posture fail — current execution** |
| E-03 | Anonymous GET `/admin/login/` | Django administration login page returned; no login attempted | **Posture fail — current execution** |
| E-04 | GitHub branch API | `protected:false`, required checks off, no contexts, HEAD `8af5a67d` | **Fail — current execution** |
| E-05 | Demo login/dashboard/reload | Not executed in this interface; earlier rounds passed | **Not run currently** |
| E-06 | Two-session refresh/replay/logout | Not executed here; prior live lineage and logout controls passed | **Prior evidence** |
| E-07 | Mixed F5 arithmetic/apportionment GL | Not executed live here; prior live mixed portfolios matched hand calculations and balanced GL | **Prior evidence** |
| E-08 | F5→F7→F7 never-triple-post | Current regression-test source exists; not executed here. Pre-P318 prior live execution proved the old defect | **Current source, not run** |
| E-09 | Reviewer/filer divergence | Current regression source asserts typed refusal and unchanged REVIEWED state; not executed here | **Current source, not run** |
| E-10 | TOTP/recovery/replay/WebAuthn ceremony | Not executed; shared account left unchanged and no browser automation interface available | **Not run** |
| E-11 | RS InvoiceNow applicability | Not repeated; prior live RS false overdue, current IRAS exclusion and unchanged service history support H-03 | **Prior evidence** |
| E-12 | Full 86-spec Playwright/mobile matrix | Not executed; P323 reports 86/86 plus 1,451 web and 5,332 backend | **Project-reported** |

No live login, token mint, MFA enrollment, filing, payment, organisation mutation, destructive restore, or external IRAS/AP submission was attempted in this round. This is an explicit scope limitation, not a failed or passed scenario.

### Next frozen-artifact real-world runbook

1. **Identity/session:** Mint two isolated users; verify login, refresh rotation, predecessor replay, independent sibling survival, targeted logout.
2. **MFA:** Enrol TOTP; test wrong/replayed codes and recovery single-use; run virtual-authenticator WebAuthn; clean up the synthetic identity.
3. **GST money chain:** Execute the published mixed portfolio, RC-only no-basis case, F5→F7→F7 ledger equality, review-divergence refusal, F8/IGDS/bad-debt/FX, and NUMERIC boundaries.
4. **InvoiceNow:** Cross tax-point/issuance periods; assert RC/entity/cohort exclusions never enter overdue denominators.
5. **Schema/recovery:** Fresh-load v1.2.104; run populated current/full/interrupted chains and app-role probes; rehearse only the replacement clean-cluster restore off-host.
6. Bind all logs, process exits, screenshots, database catalogs, and image digests to one immutable candidate. Canonical mirror entry point: `bash docker/run_z_sandbox_tests.sh` in a disposable environment.

---

## 9. Risk-ordered remediation plan

| Priority | Owner | Action | Exit evidence |
|---|---|---|---|
| **P0 — R-01** | Security + repository owner | Gate/withdraw hosts; remove secrets; revoke PAT/sessions; rotate all trust-chain keys and demo credentials; inspect images/audit history | Access gate present; own-token HMAC matches no published candidate; old credentials fail; rotation/re-seal/registry/session review recorded |
| **P0 — R-02** | Database operations | Replace restore with isolated fresh-name restoration, assertive verification, controlled cutover/rollback, encrypted off-host backups | Both restored databases verified while originals remain untouched; checksums/logs/rollback attached |
| **P0 — R-03** | Platform | Production Django/Next, HTTPS/HSTS/Secure cookies, enforcing CSP, exact CORS, public WebAuthn, minimal health with build/schema identity, named MFA identities | Anonymous probes clean; real passkey ceremony; reviewed and deployed SHA/digest match; corpora active or accepted visible deviation |
| **P1 — R-04** | Tax owner + GST/Peppol | Direction-aware issuance/posting dates, cohorts, exclusions, unknown-review state, external receipt distinctions | Cross-period/RS portfolios pass; excluded rows never overdue; unknowns block all-clear; tax-owner signoff |
| **P1 — R-05** | Database engineering | Version-derived migration chain, rung-history/data dimensions, full populated/interrupted/replay lanes, FK retention classification | Missing latest seed/applier fails; declared fresh/upgraded paths match; FK/ORM register complete |
| **P1 — R-06** | QA + release engineering | One-artifact backend/web/E2E/MFA/GST/retention/restore matrix, including zero-basis tax-owner cases | Complete logs/process exits attached to immutable candidate; every deferred lane closed or explicitly waived |
| **P2 — R-07** | Repository owner + platform | Protect main/CODEOWNERS/required checks; append-only findings; per-run demo identities and cleanup | Branch API confirms controls; unreviewed change fails; two clean runs leave no residue |

---

## 10. Pre-mortem

| Failure mode | Current assessment | Required control |
|---|---|---|
| Published key/historical credential reuse | Highest immediate risk; current runtime key equality not retested | Contain, rotate, revoke, inspect, prove old credentials fail |
| Restore during incident | Unsafe instructions remain at HEAD | Clean-cluster rehearsal with assertive gates and off-host backups |
| Cross-period InvoiceNow | Tax-point and issuance/posting diverge at boundaries | Dedicated direction-aware dates and portfolio tests |
| Reverse-charge/excluded populations | Prior live false overdue; model unchanged | Effective-dated exclusions and unknown-review state |
| Migration false green | Drill does not reach current rung by construction | Version-derived chain, rung-history dimension, interruption/replay |
| GST regression after remediation | Strong current test source, unexecuted here | Run F5→F7→F7, divergence, zero-basis, NUMERIC bounds on one artifact |
| Concurrent session/replay | Prior live lineage controls passed | Re-run two-session and MFA race cases on production candidate |
| Empty/null/malformed money | P323 closes known box/dialog bounds | Exponent, NaN/Infinity, 4dp/at-bound, null, negative cases |
| Partial AP/IRAS failure | External delivery/activation not exercised | Timeout/partial-ack injection; separate external receipts from local states |
| Audit evidence loss | Three ORM families fixed; other keys unclassified | Full FK/ORM register and authorised archive/purge/reconstruction |

---

## 11. Verification ledger

| Check | Method | Result | Confidence |
|---|---|---|---|
| Repository identity | GitHub repository/branch/tree/commit APIs | HEAD `8af5a67dc54e67e0c6f222028574553c47d56c2d`, main | **Verified** |
| Source acquisition | Immutable GitHub/raw URLs and commit patches | Current critical sources read; no local clone-executed workspace available | **Verified** |
| v1.2.104 changes | P318 patch and current schema/version surfaces | Seed-chain and ORM changes identified; no new static regression established | **Reasoned** |
| Fresh PostgreSQL 17 load | Not executed | 48/158 and load success remain project-reported | **Unverifiable** |
| Populated current-rung upgrade | Current parity script source | 11 dimensions/app-role probes exist; chain remains v1.2.102→v1.2.103 against fresh v1.2.104 | **Verified** |
| F7 regression | Current pytest source | Never-triple-post family exists; process not executed | **Verified at source** |
| Review segregation | Current pytest source | Divergent refusal/review-with-figures paths exist; process not executed | **Verified at source** |
| Backend/web/E2E suites | Manifest + P323 narrative | 5,332 / 1,451 / 86 reported green | **Project-reported** |
| Public health | Two anonymous GETs | Healthy/connected; detailed telemetry; corpora false/0; no build SHA | **Verified live** |
| Public web/admin | Anonymous GETs | Next development material and Django admin login observed | **Verified live** |
| Authenticated live E2E | Not available in this interface | No login/token/MFA/filing/payment/mutation performed | **Unverifiable** |
| InvoiceNow regulatory basis | Current IRAS primary page | Cohorts, exclusions, issuance/posting dates, earlier-of deadline confirmed | **Verified live** |
| Branch protection | Current GitHub branch API | `protected:false`, required checks off | **Verified live** |
| Restore rehearsal | Not executed for safety | Instruction defects source-verified; destructive consequences reasoned | **Reasoned** |

### Informational boundaries

- **I-01 — Local states are not external statutory evidence.** Local `FILED`, free-text references, AP `DELIVERED`, and `is_configured` must remain separate from myTax/IRAS/Peppol/C5 activation and acknowledgement. **Verified at source / current IRAS guidance.**
- **I-02 — Full dynamic verification remains unexecuted here.** No local backend/frontend/PostgreSQL/Chromium matrix or authenticated E2E was available. Current source tests were read, not run. **Unverifiable here**, not a product defect and not a pass.

---

## 12. Final decision and handoff

**NO-GO.** Preserve the substantial P310–P323 GST, MFA, schema, and test improvements. Release only after:

1. C-01/C-02/C-03 have executable containment, rotation/revocation, and recovery-rehearsal evidence;
2. H-01 is replaced by a production artifact with immutable provenance and named MFA-backed identities;
3. H-02/H-03 are resolved by tax-owner-approved period and applicability models with boundary/exclusion portfolios;
4. the migration drill reaches the audited schema version and the full declared upgrade envelope;
5. main is protected; and
6. the complete backend/frontend/E2E/MFA/GST/retention/restore matrix passes on one immutable production candidate.

The interactive workspace and this Markdown file are deliverables only. No LedgerSG source or hosted state was modified.

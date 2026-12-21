# LedgerSG — Independent Code Review, Schema / MFA / GST Audit, Prior-Round Reconciliation and Live E2E Report

**Date:** 21 December 2026 (UTC)  
**Mode:** Mode C — independent audit/review; no application fixes  
**Audited repository:** `https://github.com/nordeim/ledgersg.git`  
**Audited revision:** `main` @ **`4d5c0f7840f661218d5df7a14b10b9eba6983d5a`**  
**Application baseline:** P284 + `d3312859`; `git diff d3312859..HEAD -- apps` is empty  
**Schema reviewed:** `apps/backend/database_schema.sql` **v1.2.96**, 13,499 lines  
**Live API observed:** healthy, database connected, version `1.0.0`, build **`d3312859`**  
**Requested prior reports reconciled:** `2026-12-20_{1..8}` and `2026-12-21_{1..2}`; the two newer reports already present at HEAD were also checked for conflicting claims

> **Release decision: NO-GO** for production, real customer data or credentials, statutory GST/InvoiceNow reliance, authorised retention purge, or held-volume upgrade. The public host is suitable only for synthetic demonstration after access containment and signing-key rotation.
>
> **Schema decision:** fresh v1.2.96 installation succeeded on PostgreSQL 17.12. A real v1.2.89→v1.2.96 upgrade reached the same version label and matched the fresh catalog on the compared columns, indexes, triggers and policies, but **was not semantically equivalent**: its audit writer differed. Migration automation also returned success after a failed stamp, and replaying an older rung removed a newer retention safeguard.
>
> **MFA decision:** the previously reported mid-flight factor-disappearance fail-open is fixed at source and its focused tests pass. Session-specific logout/revocation works live. These controls do not compensate for the publicly known HS256 signing key verified on a newly issued token.
>
> **GST decision:** substantial F5/F7/settlement remediation is real and 208 focused backend tests passed. InvoiceNow period/applicability/exclusion semantics, Peppol settings persistence, evidence totals and coverage presentation still prevent statutory reliance.

## Confidence and scope

- **Verified** — executed or directly observed during this review, or a current primary-source fact checked directly.
- **Reasoned** — follows from named current code but the exact runtime branch was not executed.
- **Assumed** — an explicit test premise, not an observed production fact.
- **Unverifiable** — not established by the available evidence.

No password, token, cookie value, TOTP seed, recovery code, signing key, encryption key or raw tenant UUID is reproduced. No forged token was created or sent. No live filing, payment, F7/F8 correction, MFA enrolment, retention purge, cross-tenant attack or authority/AP submission was attempted. Disposable live organisations contained only synthetic DRAFT data and dummy non-working AP values; each was soft-deleted and the active list was checked afterward.

This is an engineering assessment, not legal advice, an IRAS certification, an accredited InvoiceNow assessment, a penetration test, or proof that no other deployment exists.

---

## 1. Executive findings summary

**26 deduplicated findings: 2 Critical, 9 High, 10 Medium, 2 Low, 3 Informational.** Assurance limitations are identified separately from product defects. “Owner-acknowledged development mirror” explains intent; it does not make the host safe for real use.

| Severity | IDs | Release significance |
|---|---|---|
| Critical | C01–C02 | Published signing key verified live; incomplete archive precedes statutory-record deletion |
| High | H01–H09 | Upgrade divergence/false success/replay regression; broken production web gate; InvoiceNow rules; settings and totals; public development attack surface |
| Medium | M01–M10 | Misleading coverage UI, classification and supersession residuals, default-org integrity, archive recovery, cash evidence, scale/provenance/governance |
| Low | L01–L02 | Unserialised manual write boundary; accessibility/test hygiene |
| Informational | I01–I03 | External acknowledgement, deployment attestation and unexecuted assurance boundaries |

### Immediate release blockers

1. **Contain and re-key the public mirror.** A fresh own-token HMAC check matched the repository-published fallback. Revoke existing sessions after rotation. Do not use real identities or data on the current host.
2. **Disable commit-mode retention purge.** The archive omits filed boxes, filing declarations, correction/payment lineage and child evidence before the corresponding rows are deleted. Existing archives must be treated as potentially incomplete.
3. **Stop held-volume upgrades using the current rung family.** Ship a forward repair for the audit writer, make per-database stamping fail closed, and make already-ahead replay a true preflight no-op before any DDL.
4. **Restore a clean release build and require it.** `tsc --noEmit` and `build:server` fail at HEAD; the audited HEAD's GitHub frontend job fails at the same TypeScript step. `main` is unprotected.
5. **Obtain tax-owner rulings and implement the InvoiceNow model.** IRAS's issuance/posting-date, phased applicability and exclusion rules are not interchangeable with the current F5 tax-point selector.
6. **Fix the verified settings and totals regressions before onboarding users.** A frontend-like second save changed `is_configured` from true to false; late/unknown evidence rows produced all-zero totals.

---

## 2. Detailed findings

### C01 | Critical | Authentication / deployment | Verified

**Location:** `docker/run_z_sandbox_tests.sh:62`; `apps/backend/config/settings/base.py` SimpleJWT signing configuration; live login response.

**Description:** The public API signs HS256 access tokens with the fallback key published in the repository.

**Evidence:** During this review, a normal demo login returned an HS256 token with a 3,600-second lifetime. Offline HMAC-SHA-256 recomputation over that token's signed input matched its signature using the published fallback. Only the caller's own token was inspected; no token was forged or replayed. The token carried session-lineage/version claims, whose independent forgery resistance was not tested.

**Impact:** The authentication root of trust is public. Password, TOTP, WebAuthn, lockout and RLS controls cannot make a disclosed signing key safe. Exact end-to-end account takeover was not attempted and is not claimed as executed.

**Recommended fix:** Gate both hostnames with Cloudflare Access or withdraw them; inject a high-entropy runtime-only key from a secret manager; reject every published candidate at boot outside an explicitly loopback-only profile; rotate related development secrets; revoke all sessions; replace the shared Owner with named MFA-backed users. Verify a fresh token does not match any published candidate.

**Confidence:** **Verified** current signature reuse; broader exploit chain **Reasoned**, not executed.

### C02 | Critical | Retention / statutory data loss | Verified at source and serializer execution

**Location:** `apps/backend/apps/core/services/retention_service.py:111–238,323–417`; `apps/backend/apps/core/models/gst_return.py:68–335`; `apps/backend/apps/peppol/models.py:295–497`; `apps/backend/apps/core/models/settlement_allocation.py:47–210`; `tests/security/test_retention_archive_completeness_p284.py`.

**Description:** The authorised archive-before-purge flow does not archive the complete statutory record.

**Evidence:** An independent serializer harness populated a return with Boxes 9–17, 19 and 21 plus declaration/lineage fields. `_serialize_return()` omitted 30 reviewed statutory/lineage fields, including Box 13, `filing_declaration`, `retained_asset_declaration`, apportionment workings, IRAS confirmation, filing/review/payment stamps and F7 lineage. Coverage child maps omit evidence references/timestamps, counterparty UEN, exclusion/supersession and component amounts; allocation maps omit reversal and cash-linkage attribution. `purge_return()` writes this selective JSON, deletes the children and return, then audits a digest of that JSON. The repository's P284 tests check FK-family inclusion and digest round-trip, not field-level reconstruction.

**Impact:** A successful authorised post-floor purge can permanently destroy information required to reconstruct or interpret the filed position. The digest proves integrity of the incomplete JSON, not completeness. The five-year floor and legal-hold checks themselves were not bypassed.

**Recommended fix:** Disable `retention_purge_admin --purge --commit`. Define a versioned statutory-evidence contract covering all return boxes/declarations/lineage and complete child evidence. Add a maximally populated F5/F7/F8 archive→purge→reconstruction test and a field-census gate. Preserve existing archives and mark their completeness unknown until reconciled.

**Confidence:** **Verified** missing fields and deletion path; actual production data loss is **Reasoned**, not executed live.

### H01 | High | Database upgrade correctness | Verified on PostgreSQL 17.12

**Location:** `apps/backend/database_schema.sql:6075–6083,13254–13366`; P274 standalone rung.

**Description:** An upgraded v1.2.96 database does not have the same `audit.append_event` definition as a fresh v1.2.96 database.

**Evidence:** Fresh HEAD SQL and the v1.2.89 schema from `03c0aa8c` loaded successfully. The v1.2.90/v1.2.91 standalone blocks and P278–P282 apply programs were executed against two held-volume clones. Fresh and upgraded catalogs both reported v1.2.96 and 157 policies. Comparison found 785 matching column projections, 160 matching indexes, 157 matching policies and 82 matching non-internal triggers. Of 38 selected function signatures, only `audit.append_event` differed: the upgraded function lacks `ORDER BY uo.accepted_at DESC, uo.created_at DESC`. The standalone P274 block describes the audit-writer change but replaces only the allocation function. The only changed constraint text was action-literal ordering with the same members.

**Impact:** With multiple default memberships, fallback audit attribution can select a different organisation depending on installation history. The same version stamp conceals the divergence. Even the fresh ordering needs a unique default invariant/tie-break policy.

**Recommended fix:** Ship a forward-only `CREATE OR REPLACE FUNCTION` repair preserving owner/security/grants; verify normalized function definitions, not counts. Test tied/null acceptance dates and explicit-vs-fallback organisation attribution on fresh and upgraded volumes.

**Confidence:** **Verified**.

### H02 | High | Migration automation | Verified by fault injection

**Location:** `scripts/_stamp_schema_rung.py:55–93,119–145`; `scripts/apply_p281_rung.py:105–137`; same stdout-matching pattern in P278–P282 callers.

**Description:** Migration automation can print completion and exit 0 after a real stamp failure.

**Evidence:** Database A was already at v1.2.96; database B's history table was deliberately renamed. P281 performed its idempotent DDL, printed A's ordered-history refusal and B's `relation ... does not exist` insert error, then printed “done — both databases” and exited **0**. `_ordered_history_gate()` treats every history-read failure as permission to continue; the caller treats the phrase “ordered-history gate” anywhere in combined output as an already-ahead warning.

**Impact:** Deployment automation can claim convergence while provenance is missing or unknown. DDL occurs before this misleading result, making retry and incident assessment harder.

**Recommended fix:** Return typed per-database outcomes; distinguish ahead, absent, unreadable and write-failed states. Any unreadable history or failed postcondition must be fatal. Check already-ahead status before DDL. Test both database orders, genuine already-ahead pairs, interrupted restart and replay preservation.

**Confidence:** **Verified**.

### H03 | High | Migration replay / retention safeguard | Verified on PostgreSQL 17.12

**Location:** `scripts/apply_p279_rung.py:58–144,179–268`; `apps/backend/database_schema.sql` final `gst.coverage_guard_manual_evidence()` body.

**Description:** Replaying P279 on a v1.2.96 database replaces the current trigger with an older body and removes the authorised-purge carve-out.

**Evidence:** On two fresh v1.2.96 clones, the function initially contained `app.retention_purge`. P279 emitted preflight warnings, re-applied its older trigger, reported both databases already ahead, printed completion and exited **0**. The carve-out was absent afterward.

**Impact:** A documented idempotent replay silently changes runtime behavior and can make the authorised retention purge fail on manual evidence. This is not a harmless no-op and demonstrates that ordered-history refusal does not protect DDL.

**Recommended fix:** Preflight and return before any writes when ahead; never reinstall historical function bodies on replay. Extract the required final body from a versioned manifest or compose rungs without clobbering later arms. Add a fresh-v1.2.96 replay test asserting byte/semantic equivalence and successful authorised purge behavior.

**Confidence:** **Verified**.

### H04 | High | Frontend release gate / CI | Verified

**Location:** `apps/web/src/app/(dashboard)/reports/__tests__/coverage-dialog-review.test.tsx:140–153`; `.github/workflows/ci.yml:326–331,368–373`.

**Description:** The production web build and standalone typecheck fail at HEAD.

**Evidence:** The test passes non-existent `organisationId` and omits required `onClose`; `CoverageDialog` requires `orgId` and `onClose`. `npm run typecheck` exited 2 with TS2322. `npm run build:server` compiled, then failed type checking at the same line. GitHub run `50828624345` for audited HEAD `4d5c0f78` is red; its frontend job fails at “TypeScript Strict Check.” This is High rather than Critical under the requested taxonomy: it blocks release but is not a running-production crash, direct data loss or vulnerability.

**Impact:** The documented standalone production artifact cannot be reproduced from clean HEAD. The public mirror remains usable only because it runs a development server without this production gate.

**Recommended fix:** Correct the test props, run clean `npm ci && npm run typecheck && npm run build:server`, and require that job before merge. Do not exclude the test tree from type checking or suppress TS2322.

**Confidence:** **Verified**.

### H05 | High | InvoiceNow period assignment | Verified against code and current IRAS guidance

**Location:** `apps/backend/apps/peppol/services/coverage_service.py:377–410,631–699,702–884`.

**Description:** Build, missing, extra and stale checks consistently select non-null F5 tax point, falling back to issue date. IRAS uses a separate InvoiceNow transaction-date rule.

**Evidence:** Current IRAS guidance states that invoiced supplies use document issuance date; other supplies use accounting posting date; documented purchases may use supplier-document issuance or posting date. The code deliberately chooses `tax_point_date` first in all four checks. Consistency among those checks does not validate the underlying statutory basis.

**Impact:** An early-payment/tax-point example can be counted in the wrong InvoiceNow period, changing deadline and overdue status even when F5 boxes are correct. That concrete runtime example was not created in this review.

**Recommended fix:** Add a separately persisted InvoiceNow transaction-date decision by direction/document availability and the organisation's supported purchase-posting election. Keep F5 tax point separate. Test adjacent quarters, early payments, credit/debit notes, NULL dates and historical reconciliation without rewriting filed evidence.

**Confidence:** **Verified** rule mismatch; specific misassignment consequence **Reasoned**.

### H06 | High | InvoiceNow applicability and exclusions | Verified at source / primary guidance

**Location:** `apps/backend/apps/peppol/services/coverage_service.py:205–365,367–631,1487–1659`; organisation/settings models.

**Description:** The engine has no first-class effective-dated organisation mandate decision or complete transaction-level statutory exclusion model.

**Evidence:** Current IRAS guidance phases obligations from 2025–2031 and excludes overseas entities and entities liable wholly due to reverse charge. It also excludes reverse-charge transactions, deemed supplies, exempt financial/digital-payment-token transactions and import permits. The code selects by organisation, type, status and period, and separately reports AP configuration. `ME` maps to `ZERO_RATED`; the OVR quartet can map to `ZERO_RATED`; positive-rate reverse-charge lines can enter the standard-rated family. There is no `NOT_YET_MANDATED`/complete `NOT_REQUIRED` decision with evidence.

**Impact:** Non-mandated entities or excluded transactions can be presented as reportable or overdue. Voluntary monitoring is not equivalent to a statutory obligation. Upstream reachability of every tax-code combination was not asserted.

**Recommended fix:** Maintain effective-dated cohort, registration-basis, entity exclusion and override evidence. Distinguish optional, unknown, excluded and mandatory. Route reverse charge, import permits, deemed supplies and specified exempt services using transaction evidence. Resolve the `ME` mapping with the tax owner.

**Confidence:** **Verified** model gap; all transaction-specific outcomes **Reasoned** unless separately named.

### H07 | High | Peppol settings integrity | Verified live in disposable organisation

**Location:** `apps/backend/apps/peppol/views.py:147–168,176–257`; `apps/web/src/app/(dashboard)/settings/components/invoicenow-settings-card.tsx:76–121`; `apps/backend/apps/peppol/models.py:256–281`.

**Description:** GET omits the URL/legal-entity fields that the web form prefills and unconditionally PATCHes.

**Evidence:** A synthetic Storecove configuration initially PATCHed successfully with `is_configured=true`. GET omitted both fields. Replaying the form's behavior with empty fallback values and an unrelated settings change returned 200 with both fields in `updated_fields` and changed `is_configured` to **false**. No real AP call or credential was used.

**Impact:** After a reload, saving an unrelated InvoiceNow setting can silently disable the configured AP integration and cause later transmission refusal.

**Recommended fix:** Return the non-secret URL/legal-entity values on GET, keep API keys write-only, and add a PATCH→GET→reload→unrelated-save round-trip test. Consider partial-form semantics so omitted fields are not cleared accidentally.

**Confidence:** **Verified live**.

### H08 | High | InvoiceNow evidence reporting | Verified live in disposable organisation

**Location:** `apps/backend/apps/peppol/services/coverage_service.py:1194–1242,1487–1575`.

**Description:** `LATE_SUBMITTED` and `TIMING_UNKNOWN` rows do not increment any primary total.

**Evidence:** Two synthetic manual declarations were created: one evidence reference without timestamp and one after the deadline. GET returned their correct row statuses but `submitted`, `declared`, `pending`, `overdue`, `excluded`, `never_submitted` and `review_required` were all zero. Their two rows therefore vanish from every aggregate bucket.

**Impact:** Summary counts cannot be reconciled to active rows and understate evidenced activity. Late evidence is not the same as missing evidence; unknown timing must remain visible.

**Recommended fix:** Add disjoint `late_submitted` and `timing_unknown` counters and define the reconciliation invariant explicitly; do not merely hide both inside a green submitted count. Test every status and mixed collections, excluding the derived `never_submitted` value from the sum.

**Confidence:** **Verified live**.

### H09 | High | Public deployment security | Verified live

**Location:** public web/API; `docker/docker-compose-z-dev-sandbox.yml`; `apps/backend/config/settings/development.py`; refresh-cookie writer.

**Description:** The internet-facing mirror serves development profiles and privileged shared access.

**Evidence:** Invalid API routes return Django DEBUG URLconf HTML; `/admin/login/` returns 200; plaintext `http://.../health/` returns 200 without redirect; login cookies lack `Secure`; web HTML includes Turbopack/HMR development assets; API CSP is report-only; the shared Owner reports MFA `enabled=false`. Web HSTS and enforcing CSP are present, and CORS allows the exact web origin while refusing an attacker origin. HMR 502s and the CSP-blocked Cloudflare beacon match the repository's documented development noise.

**Impact:** Route disclosure, admin attack surface, cleartext downgrade exposure and un-attributed privileged access make the host unsuitable for real credentials/data. C01 is the separate key-compromise root cause.

**Recommended fix:** Serve `config.settings.production` and a production Next build, disable public admin/DEBUG, enforce HTTPS and Secure cookies, use enforcing CSP, gate the tunnel, and issue named MFA-backed accounts. Preserve the working exact-origin CORS policy.

**Confidence:** **Verified** current deployment posture; this is a deployment-selection issue, not proof that the production settings file itself is broken.

### M01 | Medium | Coverage presentation | Verified at source and test-oracle review

**Location:** `apps/web/src/app/(dashboard)/reports/coverage-dialog.tsx:330–388,417–478`; `coverage-dialog-review.test.tsx:52–215`; `coverage_service.py:1534–1617`.

**Description:** Review-only rows can still select the green all-clear, and the table renders the stored deadline instead of the effective deadline.

**Evidence:** The banner gates on staleness, `never_submitted` and `declared`, not `review_required`. The review fixture has `review_required=2` with the other gap counts zero but has no banner assertion. The API exposes `effective_deadline`; the table renders `row.deadline`.

**Impact:** Unresolved classification can coexist with “Every covered document carries…”, and early-filed manual rows can display a later date than the timeliness calculation uses.

**Recommended fix:** Give review a distinct warning before success; reserve green for complete, reconciled, zero-review, zero-gap states. Render effective date first and label stored provenance separately. Add review-only, early-filed, late-only, empty and mixed component tests.

**Confidence:** **Verified** branch/test gap; early-filing display consequence **Reasoned** here.

### M02 | Medium | Coverage classification | Reasoned from current source

**Location:** `apps/backend/apps/peppol/services/coverage_service.py:205–326`.

**Description:** `_component_amounts()` does not exclude BCRS deposit lines when deriving document families.

**Evidence:** The function scans every tax-coded line and has no `is_bcrs_deposit` predicate. A standard-rated line plus an out-of-scope BCRS deposit therefore produces SR+OS families and `MIXED_REVIEW_REQUIRED`, although BCRS is a statutory component of the invoice rather than a second independent supply classification requiring the same ambiguity review.

**Impact:** Ordinary invoices containing BCRS deposits can be sent to review and excluded from normal coverage denominators. No independent live BCRS transaction was created in this round.

**Recommended fix:** Have the tax owner define BCRS's component semantics, skip or separately disclose the deposit line as appropriate, and test SR+BCRS, ZR+BCRS, deposit-only and mixed-genuine cases through F5 and coverage.

**Confidence:** **Reasoned** from the current classifier; runtime reachability is plausible, not newly executed.

### M03 | Medium | Manual supersession concurrency / audit atomicity | Reasoned

**Location:** `apps/backend/apps/peppol/services/coverage_service.py:1245–1375`.

**Description:** The original declaration is read before `transaction.atomic()` and without `select_for_update()`; its audit emission is not marked critical.

**Evidence:** Two requests can both read ACTIVE before either terminal UPDATE. The database trigger may reject one as an uncontrolled exception rather than a typed conflict, and the docstring's “cannot be audited does not happen” guarantee is not backed by `critical=True` on this emission. Focused sequential supersession tests pass; they do not prove this race.

**Impact:** Concurrent corrections can produce a 500 or an audited-state gap instead of one effective successor with a deterministic typed loser.

**Recommended fix:** Lock the original inside the transaction, re-check status after lock acquisition, make the audit emission critical, and test two connections plus rollback after audit failure.

**Confidence:** **Reasoned**; no two-connection live race was attempted.

### M04 | Medium | Superseded evidence selection | Verified at source; consequence Reasoned

**Location:** `coverage_service.py:631–699,1378–1484`.

**Description:** Manual-evidence upgrade and missing-source identity reads do not consistently restrict rows to `declaration_status="ACTIVE"`.

**Evidence:** `submit_manual_evidence()` uses an unordered `.first()` across the original/successor chain; `count_unmaterialised_source_documents()` reads all declaration states. Other build/position paths correctly filter ACTIVE.

**Impact:** An upgrade can target a superseded original or an obsolete identity can satisfy source presence. Normal supersession creates a successor atomically, so malformed-chain impact depends on the actual row state.

**Recommended fix:** Filter ACTIVE at both seams, lock the selected row for evidence upgrade, and test original/successor pairs, reversed insertion order and stale-chain refusal.

**Confidence:** **Verified** predicate difference; exact user-facing result **Reasoned**.

### M05 | Medium | Organisation / audit attribution integrity | Verified live and at source

**Location:** `apps/backend/apps/core/services/organisation_service.py:361–393`; auth membership read; `database_schema.sql` membership constraints.

**Description:** Creating an organisation always creates another default membership; no one-default invariant was observed.

**Evidence:** The live membership endpoint reported 18/18 defaults before the successful disposable scenario and 19/19 after creation. Earlier failed attempts did not create organisations. Soft-deleted organisations remain in the explicit membership history; the active organisation list still contained only the canonical organisation after cleanup. `_assign_owner_role()` sets `is_default=True` without demoting siblings. H01 proves that upgraded audit attribution is additionally unordered.

**Impact:** “Default” is not a unique organisation choice, making UI defaults and audit attribution dependent on read path/history rather than a single invariant.

**Recommended fix:** Demote siblings transactionally, add a partial unique index for one default per user where the product requires it, align active filtering across routes, and test concurrent creation plus deactivated memberships. Repair existing duplicates through an explicit adjudication, not arbitrary deletion.

**Confidence:** **Verified**.

### M06 | Medium | Archive recovery / transaction boundary | Reasoned

**Location:** `apps/backend/apps/core/services/retention_service.py:241–260,323–417`.

**Description:** Filesystem output and database deletion are not one recoverable transaction.

**Evidence:** The command checks target existence, writes the final file, then performs child/parent deletion and audit emission in a database transaction. A later DB failure cannot roll back the file; a retry refuses the existing target. Concurrent commands can also invalidate the initial existence check.

**Impact:** An archive can remain without a committed purge and block a naive retry. This is an orphan/recovery risk, not evidence that records were lost in the tested path.

**Recommended fix:** Serialize on the return, stage an exclusive durable export, fsync/verify it, persist a resumable manifest, recheck holds/children at commit, and test disk-full, duplicate workers, audit failure and restore. Never overwrite an orphan archive merely to make retry pass.

**Confidence:** **Reasoned** from current I/O and transaction order.

### M07 | Medium | Settlement evidence | Reasoned

**Location:** `apps/backend/apps/gst/services/return_service.py:5052–5086`.

**Description:** Journal cash recognition sums same-direction cash legs but does not net opposite legs or require a tax-authority counter-leg.

**Evidence:** The helper caps at matching bank GL credits for payments and debits for refunds and rejects reversed entries, which is a real improvement. A transfer crediting bank A 100 and debiting bank B 100 can still present 100 as payment evidence if admitted, despite zero net external outflow. Cash account IDs are also re-read for each linked journal.

**Impact:** A journal link alone need not prove payment to IRAS; internal transfers can overstate reconciled cash. Focused payment/refund/sign tests pass but do not cover this two-bank fixture.

**Recommended fix:** Require counter-leg/payment-reference evidence and signed net external cash; reject pure transfers and reused legs. Load account IDs once and test transfers, fees, partials, refunds and reversals.

**Confidence:** **Reasoned**; the exact transfer was not posted.

### M08 | Medium | Coverage scale / consistency evidence | Reasoned

**Location:** `apps/backend/apps/peppol/views.py:358–410`; `coverage_service.py:367–884,1487–1659`.

**Description:** Reads materialise all active rows and separately perform missing, extra and stale analyses without pagination or a shared generation snapshot.

**Evidence:** Build materialises document IDs and prefetches lines, which removes earlier N+1 patterns but does not bound memory/response work. Project records claim a 10k rebuild measurement; no independent 10k/100k latency, memory, lock or query-count benchmark was run here.

**Impact:** High-volume periods can consume disproportionate resources and read inconsistent snapshots during rebuild. No production latency failure is claimed.

**Recommended fix:** Paginate details independently of exact summary totals, carry generation IDs, and benchmark cold/unchanged/one-row-dirty periods at 1k/10k/100k with p95, SQL count, memory and lock duration.

**Confidence:** **Reasoned** current complexity; performance impact unmeasured.

### M09 | Medium | Migration provenance / runbook truth | Verified

**Location:** `docker/run_z_sandbox_tests.sh:188–203`; SQL standalone seeds; `docs/DEPLOYMENT.md:4035–4135`.

**Description:** Installation path and rung instructions do not provide reliable provenance.

**Evidence:** The sandbox runner updates the current fresh-boot row to `applied_by='manual'` to satisfy a test expectation. Standalone upgrade blocks insert fresh-boot sentinels. The deployment guide labels P275/P278 inconsistently around v1.2.91/v1.2.92 and describes P274's audit-writer alignment although its standalone block does not apply that function. These are distinct from H01/H02's executable consequences.

**Impact:** Operators cannot reliably distinguish fresh installation from upgrade or infer that all required objects were applied.

**Recommended fix:** Publish one ordered manifest with explicit ranges, expected predecessors and object postconditions. Record actual script/path/revision immutably; make tests accept genuine fresh provenance rather than rewriting it.

**Confidence:** **Verified**.

### M10 | Medium | Repository governance / release assurance | Verified via GitHub API

**Location:** GitHub `main`; `.github/workflows/ci.yml`.

**Description:** Schema-critical direct commits can land while required gates are red.

**Evidence:** The GitHub branch API reports `protected:false` at audited HEAD. The latest five examined pushes all have failed CI. At HEAD, frontend fails at TypeScript; backend jobs fail during test-DB/bootstrap steps before pytest, and the no-backend Playwright job succeeds. The latter backend setup failures are not relabelled as failing backend test cases.

**Impact:** Red migrations and the H04 build break can reach `main` without a branch-protection stop, while badges/status documents continue to describe green states.

**Recommended fix:** Require typecheck/build, backend tests, schema fresh/upgrade equivalence and E2E on `main`; require up-to-date branches and reviewed deployments for schema changes. Diagnose backend bootstrap jobs separately from the reproduced frontend defect.

**Confidence:** **Verified**.

### L01 | Low | API input boundary | Verified at source

**Location:** `apps/backend/apps/peppol/views.py:412–461`.

**Description:** Manual coverage POST still passes a raw dictionary to service validation rather than a strict DRF serializer.

**Evidence:** The view uses `request.data if isinstance(..., dict) else {}`. Service-side checks provide many typed refusals, so this is not an assertion of an open injection or universal 500.

**Impact:** Contract drift and inconsistent malformed-payload behavior are harder to prevent at the HTTP boundary.

**Recommended fix:** Add a strict serializer for all write/supersede/evidence payloads and tests for unknown keys, wrong types, blanks and boundary decimals while retaining database invariants.

**Confidence:** **Verified**.

### L02 | Low | Accessibility / test hygiene | Verified

**Location:** frontend Vitest output; several dialog tests/components not isolated to a single production route.

**Description:** The passing frontend suite still emits accessibility warnings that can conceal later regressions.

**Evidence:** All 168 files / 1,381 tests passed, but output included repeated Radix `DialogContent requires a DialogTitle` warnings. The successful test run does not establish that every warning corresponds to a production accessibility failure.

**Impact:** Warning noise can hide future accessibility regressions and contradicts a warning-clean test surface.

**Recommended fix:** Add required titles or test-only accessible wrappers as appropriate, then run the affected render tests and an axe check on the actual dialogs. Do not suppress the warnings globally.

**Confidence:** **Verified** warnings; production WCAG impact **Unverifiable** from this run alone.

### I01 | Informational | External statutory acceptance | Verified boundary

Local `FILED`, manual references, AP configuration and delivery states are not IRAS/C5/Peppol acceptance. No myTax submission, accredited AP acknowledgement or authority test-environment reconciliation was performed. Obtain external evidence and bind it to period, document set and ledger before statutory reliance.

### I02 | Informational | Deployment attestation | Verified boundary

Public health reports connectivity/version/build only. Empty application diff from live SHA to HEAD supports source parity for `apps`, but does not prove identical images, configuration, data, installed DDL, workers or tunnel behavior. Require a private attestation with image digests, effective profile, catalog/function hashes, migration history and test evidence.

### I03 | Informational | Unexecuted assurance | Verified limitation

The full 4,807-test backend suite, mypy, RLS smoke, full 86-test Playwright suite, populated legacy-data migration, app-role grant/ACL comparison, real authenticator ceremony and 100k performance run were not executed. Published counts are not claimed as this review's results. The focused executed evidence is listed below.

---

## 3. Recent `database_schema.sql` regression review

### 3.1 Rung-by-rung assessment

| Change | Commit | Intended control | Assessment at audited HEAD |
|---|---|---|---|
| v1.2.90 / P274 | `7e74a9ec` | Freeze allocation attribution; order default-org audit fallback | Fresh body present; **held-volume writer diverges (H01)** |
| v1.2.91 / P275 | `1ca4a995` | Content checksum/build version; two-way build model | Columns present after documented block; no dedicated apply wrapper; provenance issues remain |
| v1.2.92 / P278 | `dfc848e8` | Ten statutory FKs CASCADE→RESTRICT | Applied successfully on empty held-volume baseline; populated orphan/delete graphs not exercised |
| v1.2.93 / P279 | `768456d0` | Manual declaration supersession | Sequential behavior/tests pass; **replay clobbers v1.2.96 purge arm (H03)** |
| v1.2.94 / P280 | `3919eb0a` | Mixed/unknown review classes; scoped correction step-up | Focused tests pass; UI and BCRS residuals remain |
| v1.2.95 / P281 | `f37fce64` | Eight component fields | Definitions matched after upgrade; **stamp false success reproduced (H02)**; web test introduced H04 |
| v1.2.96 / P282 | `59b9d2cb` | Retention floor/legal hold and purge arms | Fresh controls present; replay and archive-completeness defects block purge |
| P283/P284 | `617f83d0`, `49feaae3` | Export-before-purge and reminder completeness | Reminder family is included; **field-level archive remains incomplete (C02)** |

### 3.2 Executed fresh-vs-upgrade method

1. Installed official PostgreSQL 17.12 binaries in a private user-space prefix and started a socket-only disposable cluster.
2. Loaded HEAD SQL into a fresh database and the pre-P274 v1.2.89 schema from `03c0aa8c` into another; both succeeded with stop-on-error. PostgreSQL 15 was **not** used after the schema's own version guard correctly refused it.
3. Applied the standalone v1.2.90/v1.2.91 block, cloned the upgraded baseline, and ran P278, P279, P280, P281 and P282 against the pair. Every script returned zero; both databases reported v1.2.96.
4. Compared logical definitions by identity: 785 information-schema column projections, 295 constraints, 160 indexes, 82 non-internal triggers, 157 policies and 38 selected ordinary function signatures. Results: H01 plus one semantically equivalent action-order difference; no other differences in those projections.
5. Used separate clones for H02/H03 fault injection. No shared or live database was touched.

**Positive result:** the fresh schema loads and the reviewed recent DDL contains substantial integrity controls. This is not a claim that the entire schema is defective.

**Limits:** the baseline was schema-default data, not a sanitised populated tenant. This was not a full v1.2.81→v1.2.96 rehearsal. Owners, ACLs, comments, physical column order, all views, every app-role execution path, actual tenant deletion graphs, interruption at every statement, backup/restore and PG16 were not proven equivalent. Counts are evidence only for the stated queries, not portable completeness guarantees.

---

## 4. MFA and session assessment

### Controls verified at source and by focused tests

- `verify_login_code()` now raises typed `mfa_state_changed` when a previously confirmed factor disappears rather than completing single-factor login.
- Login and step-up share replay/skew handling; the future-window one-shot exception and recovery-code transition are implemented.
- Step-up is scope-, session-lineage- and TTL-bound; the reviewed scope registry includes filing, amendment, payment, correction, exports and other privileged operations.
- Recovery codes use conditional single-use consumption, pepper-capable HMAC migration and lifecycle revocation; enrolment/disarm uses critical audit paths.
- The 125-test settlement/MFA focused set passed, including TOTP, future-window, state atomicity, lifecycle revocation and step-up cases. The MFA disappearance file's 4 tests passed separately.

### Live session evidence

1. Session 1 refreshed successfully; Session 2 was independently authenticated.
2. Session 1 logout returned 200; its access token then received 401 and its refresh cookie also received 401.
3. Session 2 `/auth/me/` remained 200.
4. The shared demo Owner reports `enabled=false, pending=false`; this is a deployment risk, not evidence that enrolled users can skip MFA.
5. Full browser reload remained on Reports without a login form, confirming the split-host hint-cookie behavior.

### Outstanding acceptance evidence

No real TOTP/WebAuthn enrolment or recovery ceremony was performed, the shared account's MFA settings were not changed, and no two-connection deactivation race was run beyond the repository's focused test. Test TTL/TTL+1, scope separation, revocation between gate and verification, passkey cancellation, audit events and absence of business writes on a dedicated identity. C01 remains an independent authentication blocker regardless of these positive controls.

---

## 5. GST returns and regulatory assessment

### F5 / F7 / F8 / settlement

- **F5:** the automatic out-of-scope exclusion reason is present without weakening its CHECK. Eleven focused OS/OP tests passed. No new live filing was performed and no filed box set was independently recomputed.
- **F7:** seven filing-window tests passed. Current code checks the 14-day request lifetime and the five-year calendar-anniversary horizon at request/amend/file seams. Current IRAS guidance confirms both limits and requires revised full values, not deltas. Authority-issued exceptions still need a tax-owner-approved process.
- **F8:** creation/final-period and retained-asset paths were source-reviewed; no F8 mutation was executed. Deregistration cutoff, retained assets, Boxes 1/6, source evidence and F8↔F7 lineage remain required controlled scenarios.
- **Settlement:** payment/refund sign, cash truth and direction focused tests pass. M07 is a narrower unexecuted internal-transfer residual, not a claim that the old REFUND/non-cash defects remain unfixed.
- **InvoiceNow:** H05–H08 and M01–M04 prevent using coverage totals/banners as statutory assurance. AP presence and local status are not external acknowledgement.

### Regulatory references checked directly

- [IRAS — GST InvoiceNow Requirement](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement): phased dates, entity/transaction exclusions, earlier-of deadline and issuance/posting transaction dates.
- [IRAS — Correcting errors in GST returns (F7)](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)): five-year horizon, 14-day request window and revised values.
- [IRAS — Keeping records](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/basics-of-gst/invoicing-price-display-and-record-keeping/keeping-records): at least five years and retrievable supporting records. Entity-specific application still requires a qualified tax owner.

---

## 6. Prior-audit resolution matrix

**Status meanings:** **Addressed** = corresponding current source change plus focused evidence where named, not universal live certification. **Partial** = material residual remains. **Open** = concern remains supported. **Unverified** = not independently retested, neither confirmed nor cleared. IDs are interpreted within each original report, not as a global namespace.

### 2026-12-20_1 — 10 findings

- **Addressed:** GST-01 OS/OP reason; GST-03 Singapore date; DB-01 attribution freeze; UI-02 degraded schema.
- **Partial:** GST-02 API effective deadline vs M01 display; UI-01 stale gating vs review-only green; FIN-01 journal measurement vs M07 net-transfer residual; FIN-02 sales KPI vs statutory decision; OPS-01 prefetch vs M08 bounded work.
- **Open:** GST-04 applicability/cohort, now H06.

### 2026-12-20_2 / LSG26 — 19 findings

- **Addressed:** H04 date; H06 supersession; M01 attribution; M02 MFA race; M03 review/component model, subject to M02/H08 residuals.
- **Open:** H01 period basis; H02/H03 applicability/exclusions; H05 public profile/key; M04 provenance rewrite; M07 branch protection; M08 framework path. L02 runbook remains inconsistent.
- **Partial:** M05 retention has stronger FK/floor controls but C02 reopens completeness; M06 adjustment workflow remains a product/tax-owner decision; L01 repository metadata was not independently assessed.
- **Unverified/boundary:** I01 external acceptance; I02 catalog equivalence is now narrowed by H01, not cleared; I03 full historical test counts were not rerun.

### 2026-12-20_3 — CRIT/HIGH/MED/LOW/INFO

- **Addressed:** CRIT-01 extractor now returns 8,451 characters/74 non-comment lines with real DDL; HIGH-01 OS/OP; HIGH-02 signed refund behavior; HIGH-03 explicit P244/P251 rung versions/fatal stamps; MED-03 amount bounds; MED-05 base currency; LOW-01 immutable default target; LOW-02 ESLint passes.
- **Open:** CRIT-02/HIGH-04 deployment; MED-06 report-only API CSP and Django upgrade constraint.
- **Partial:** MED-01 UI parity now includes H07/M01; MED-02 NA improved but `ME`/exclusions remain; MED-04 cash evidence has M07 residual.
- **Boundary:** INFO-01 external acknowledgement and INFO-02 environment limits remain material.

### 2026-12-20_4 / LSG24 — 15 findings

- **Addressed at source:** H04 code classification improvements; M04 session revocation, now also live-verified.
- **Partial:** H01 effective deadline/history; H02 cash presentation vs M07; H03 migration tooling vs H01–H03/M09; M01 evidence timing vs H08; M02 turnover; L01 documentation parity; M06 F7 is improved but full exception/lineage acceptance remains.
- **Open:** C01 published key; H05 is **addressed** for active filtering (only one active org observed), not open as originally stated; M05 public HTTP posture remains.
- **Unverified:** M03 real AP onboarding, L02 prior F5 box resolution and I01 external certification.

### 2026-12-20_5 / R16

- **Addressed:** H01 OS/OP; H02 overdue alert; M03 attribution; M04 MFA disappearance; L03 original opaque OS/OP 500 is replaced by typed source behavior in focused tests.
- **Open:** C01/H03 deployment; H04 coverage population; M02 multiple defaults, now live-verified; M05 statutory registration interpretation; M06 branch protection; L01 demo hygiene remains a concern (inactive test organisations accumulate).
- **Partial:** H05 dates/display; H06 green state; H07 cash evidence; M01 proxy identity not retested; M07 scale; L02 console noise is documented development posture.
- **Informational:** I01 positive controls are not blanket recertification; I02 quarterly default was independently observed as an intentional frequency guard; I03 stored-markup output encoding was not retested; I04 route aliases are not defects.

### 2026-12-20_6 — 12 findings

- **Addressed:** H01 OS/OP; M01 attribution; M03 Singapore date; M04 absent-evidence review; L01 UNAVAILABLE.
- **Open:** H02 period basis; H05 applicability; M06 migration assurance, now strengthened by H01–H03 evidence.
- **Partial:** H03 API projection vs rendered date; H04 review green; M02 cash evidence; M05 late-status rows vs H08 totals; M07 scale.

### 2026-12-20_7 / LSG27

- **Addressed:** H02 OS/OP; H06 Singapore date; H08 supersession; M01 attribution; M02 MFA race; M03 review classes; M08 dashboard degraded state; L01 deadline subtitle/copy improvement.
- **Open:** C01/H01 deployment; H03–H05 InvoiceNow basis/applicability/exclusions; M05 migration provenance; M12 branch controls.
- **Partial:** H04/H07 deadline display/projection; H09 cash evidence; M04 timing vs H08; M06 retention vs C02; M07 scale; M09 turnover; M11 review/totals; L02 runbook.
- **Unverified:** M10 adjustment posting and L03 repository metadata beyond the checks described here. I01–I04 remain distinct external/migration/test/dependency boundaries; migration uncertainty is narrowed, not eliminated.

### 2026-12-20_8 / AUD

- **Addressed:** C01 extractor; H01 OS/OP; H03 Singapore date; M01 attribution; M03 MFA disappearance; L01 degraded dashboard.
- **Open:** H02 coverage population; M02 mixed stamp failure, reproduced as H02; C02 deployment.
- **Partial:** H04 correction/projection vs display; H05 review green; H06 cash evidence; M04 scale; M05 registration; M06 raw dictionary validation remains L01; L03 populated/IGDS upgrade proof remains.
- **Unverified:** L02 current web warnings are now observed as L02 here; L05 old shared fixtures not retested; L04 external acknowledgement remains a boundary.

### 2026-12-21_1 / LSG31

- **Confirmed open with stronger evidence:** C01 archive incompleteness (independent 30-field census); C02 key reuse (new own-token HMAC proof); H01/H02 InvoiceNow; H03 build blocker (independently reproduced); H04 public development profile; H05 upgrade assurance (H01–H03 now reproduce concrete defects); M02 documentation contradictions; M03 unprotected main.
- **Still open / owner decision:** M01 statutory turnover; L01 Django 6.1 dependency path.
- **Assurance boundaries narrowed but not eliminated:** I01 project totals are not this run's totals; I02 external acknowledgement; I03 has substantial new authenticated E2E but not full acceptance; I04 scope ownership remains required.

### 2026-12-21_2 — 12 findings

- **Reproduced and still open:** DB-01 upgraded writer; DB-02 false-success stamp; GST-01 period basis; GST-02 applicability/exclusions; GST-03 late/unknown totals (now live); UI-01 review banner/effective date; DB-03 archive/file transaction boundary; FIN-01 net settlement residual; OPS-01 unbounded reads; OPS-02 provenance; DOC-01 runbook drift; REL-01 health is not deployment/schema certification.
- **No prior finding in this round is marked resolved by the current HEAD.** H03 adds an independently executed replay regression beyond that report's P279 concurrency concern.

### Newer reports already at HEAD

The `_3` and `_4` reports were reviewed to avoid missing later claims. This review **does not reproduce `_4`'s Vitest failure**: the complete run exits successfully with 1,381 passing tests in this environment, although DialogTitle warnings remain. It does reproduce `_4`'s TypeScript/build failure, settings wipe, totals omission, default memberships and migration concerns. The `_3` statement that no release-blocking schema regression was found is not supported by the executed upgrade/replay evidence here.

**No requested prior report should be quoted as fully cleared.** Equally, the focused tests and live session evidence show substantial real remediation rather than stagnant code.

---

## 7. Executed live E2E ledger

| ID | Scenario | Observed result | Verdict |
|---|---|---|---|
| E01 | HTTPS health and source identity | 200 healthy/database connected/build `d3312859`; application diff to HEAD empty | Pass for connectivity only |
| E02 | Anonymous Chromium | Dashboard shell redirected to rendered login; initial `/auth/me/` 401; no page exception | Pass |
| E03 | Demo browser journey | Login 200 → Command Center; Reports and Settings rendered; full reload stayed on Reports; no page exception or HTTP 5xx | Pass for these routes |
| E04 | Two API sessions | S1 refresh 200 → logout 200 → S1 access/refresh 401; independent S2 `/auth/me/` 200 | Pass |
| E05 | Canonical read-only account/GST | One active org; one observed COMPUTED return; coverage returned 12 overdue rows; MFA disabled; Peppol GET omitted fields | Read pass; security/config findings remain |
| E06 | Disposable organisation/default invariant | Create 201; all memberships default before and after; no canonical business writes | M05 reproduced |
| E07 | Disposable Peppol round trip | Initial configured=true; GET omitted URL/LEI; frontend-like second save made configured=false | H07 reproduced |
| E08 | Disposable late/unknown evidence | Correct row statuses; every aggregate total zero; DRAFT only | H08 reproduced |
| E09 | Transport/CORS | Plain HTTP health 200 without redirect; HTTPS healthy; exact web origin allowed with credentials; attacker origin receives no CORS grant | CORS pass; H09 transport issue |
| E10 | Cleanup | Each created org DELETE 204; active list after each scenario contained only `Ledger Demo Pte Ltd`; API logout used | Pass |

A default Python User-Agent initially received edge 403s; normal browser headers and Chromium succeeded. This was treated as edge/client filtering, not an application 403 finding. UI sign-out is not marked passed; the API logout/session revocation path was tested independently. No live mutation was performed on the canonical organisation, its returns, its AP settings or its MFA state.

---

## 8. Verification ledger

| Check | Executed method | Observed result |
|---|---|---|
| Revision/history | Full clone, `git log`, focused diffs | HEAD `4d5c0f78`; last SQL change `59b9d2cb`; live SHA differs only outside `apps` |
| Required documentation | Programmatic full-file reads/hashes plus targeted manual architecture, deployment, API and sandbox review | All named documents and ten requested prior reports covered; not represented as a line-by-line human review of every historical addendum |
| Skills | `skills/code-review`, `code-review-checklist`, `rootless-postgresql`, `webapp-testing`; catalog consulted | Fixed-point/spec split, audit dimensions, disposable PG and browser contracts applied as methods, not authority |
| Fresh schema | Private PostgreSQL 17.12, stop-on-error | Fresh v1.2.96 load succeeded; 157 policies |
| Upgrade | v1.2.89 baseline + .90/.91 + P278–P282 pair | Both report .96; H01 semantic divergence |
| Migration fault tests | Separate disposable clones | H02 exit 0 after failed stamp; H03 exit 0 and purge-arm removal |
| Focused backend | Python 3.12.16, Django 6.0.11, isolated preloaded test DB | **208 passed** across MFA/F7/coverage/retention/settlement files; warnings recorded, no failures |
| Backend lint | `ruff check apps common config` | All checks passed |
| Python dependencies | `pip-audit` on locked environment | No known vulnerabilities found; local `ledgersg-api` itself not on PyPI and therefore not audited as an external package |
| Frontend install/audit | `npm ci`, `npm audit --omit=dev` | 611 packages installed; 0 reported vulnerabilities |
| TypeScript | `npm run typecheck` | **FAIL TS2322** at review-dialog test line 148 |
| Production web build | `npm run build:server` | **FAIL** at same type error after successful compilation |
| ESLint | `npm run lint` | Pass, no output/errors |
| Vitest | `npm test` | **168 files / 1,381 tests passed**, exit 0; DialogTitle warnings |
| Live browser | Playwright Chromium 145 | Anonymous and authenticated journeys in E02–E03; no page exception/5xx |
| Live API | Sanitised normal/disposable scenarios | E04–E10 as above; no forged token or authority call |
| GitHub controls | Public branch/actions APIs | `protected:false`; audited HEAD CI red at frontend typecheck; backend setup failures separately labelled |

**Not executed:** Docker, full backend 4,807, mypy, RLS smoke, full Playwright 86, production frontend start, populated legacy migration, app-role full-family/ACL census, real AP/IRAS integration, real authenticator, destructive live tests or performance benchmarks. No prior project suite total is claimed as this run's result.

---

## 9. Prioritized remediation and acceptance plan

### P0 — containment and irreversible-risk controls

1. Rotate the signing key and related public secrets, revoke sessions, gate/withdraw the hostnames, and repeat the own-token negative check.
2. Disable commit purge; preserve existing archives; implement C02's complete versioned archive and reconstruction proof before re-enabling.
3. Freeze held-volume upgrades. Repair H01 with a forward migration; replace H02's stdout heuristic with typed per-DB outcomes; make H03 replay a preflight no-op. Rehearse populated upgrade, interruption, restart, restore and app-role behavior.
4. Fix H04 and require clean CI plus branch protection. Do not merge schema changes over red required checks.

### P1 — regulatory and data correctness

1. Tax owner signs off H05/H06 effective-dated cohort, transaction-date and exclusion policies; engineering implements separate F5/InvoiceNow bases with historical reconciliation.
2. Fix H07 readback/round-trip and H08 disjoint totals; add the exact live scenarios as automated regressions.
3. Gate M01 green/deadline presentation on truthful state; define BCRS and `ME` semantics; make M03/M04 correction paths lock- and ACTIVE-aware.
4. Adjudicate existing duplicate defaults, enforce the intended invariant, and verify audit attribution on fresh/upgraded databases.
5. Add M07 internal-transfer settlement fixtures and M06 archive failure recovery tests.

### P2 — operability and assurance

1. Implement resumable archive manifests, truthful migration provenance and one ordered deployment manifest.
2. Paginate coverage detail and benchmark 1k/10k/100k with memory/query/lock evidence.
3. Replace raw write dictionaries with strict serializers, clear DialogTitle warnings at their source, and align status badges only to reproducible gates.
4. Complete the acceptance matrix: dedicated MFA identities and two-connection races; F5/F7/F8 compute/review/file/correction on isolated tenants; cross-tenant negative tests; real authority/AP test acknowledgements; fresh and held-volume production candidates.

**Release reconsideration requires one immutable clean artifact with all Critical/High findings closed and their acceptance evidence attached. A version stamp, health response, object count, local FILED state or test badge is not a substitute.**

---

## 10. Pre-mortem and final assessment

| Failure mode | Assessment |
|---|---|
| Malformed or malicious input | Many typed boundaries and focused tests are strong; raw manual POST remains a consistency gap. No fuzzing or exploit claim is made. |
| Concurrency | MFA and sequential supersession improvements are real; correction and default-org races still need two-connection proof. |
| Partial migration failure | Independently reproduced false success and semantic drift; current automation is not release-safe. |
| Filesystem/DB failure | Archive output can diverge from DB commit; retry/recovery requires a manifest and failure injection. |
| Empty/NULL/mixed data | Review classes improve honesty; BCRS, late/unknown totals and review banners still misstate aggregates/presentation. |
| Scale | Query batching improved; end-to-end memory, latency and snapshot behavior remain unmeasured at high volume. |
| External service failure | No real AP/IRAS failure was injected; local states must not be represented as authority acceptance. |
| Public deployment | Published signing key and development profile dominate operational risk independent of application MFA quality. |

**Final verdict: NO-GO.** The code has absorbed many earlier findings and the focused evidence confirms meaningful MFA, F5/F7, settlement and schema-control improvements. The remaining issues are not cosmetic: a verified public signing root, incomplete statutory archive, non-equivalent/unsafe upgrade path, broken production build, and material InvoiceNow/configuration/reporting defects. Synthetic demonstration can continue only with containment, non-public secrets and clear non-production labeling.

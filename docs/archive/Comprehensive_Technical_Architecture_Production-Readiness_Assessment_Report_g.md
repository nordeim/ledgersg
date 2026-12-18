# LedgerSG — Comprehensive Technical Architecture & Production-Readiness Assessment

**Repository:** https://github.com/nordeim/ledgersg  
**Assessment date:** 18 December 2026  
**Reviewed milestone:** P250  
**Schema:** v1.2.85  
**Technology:** Django 6 · DRF · Next.js 16 · React 19 · Tailwind CSS 4 · PostgreSQL 17 · Redis · Celery

---

## 1. Executive Summary

LedgerSG demonstrates a technically sophisticated approach to building a Singapore-focused double-entry accounting platform.

Its technology choices are appropriate, its architectural principles are generally sound, and its engineering practices demonstrate considerable attention to accounting integrity, database security, regression prevention, and Singapore-specific compliance requirements.

The strongest architectural decisions are:

1. PostgreSQL as the authoritative financial data store.
2. SQL-first database design with explicit database-level invariants.
3. PostgreSQL Row-Level Security for multi-tenant isolation.
4. Decimal-based financial calculations.
5. A service-oriented Django backend.
6. A modular monolithic architecture rather than premature microservices.
7. Separation of frontend UI state and server state.
8. Dedicated accounting, security, and compliance regression tests.
9. An explicit claim-to-proof documentation system.

The P250 milestone represents substantial engineering progress.

However, there is an important distinction between engineering maturity and independently demonstrated production readiness.

The repository provides strong evidence of an advanced application architecture, but additional evidence is required for high-availability operations, disaster recovery, independent security assurance, and comprehensive accounting correctness.

**Overall conclusion:** LedgerSG has a strong architectural foundation and is a credible candidate for controlled production deployment after the identified issues and operational requirements are addressed. Its enterprise operational readiness has not yet been independently established.

## 2. Verified Project State

The current P250 source identifies:

| Component | Reported state |
|---|---:|
| Backend tests | 4,388 |
| Frontend Vitest | 1,343 |
| Playwright E2E | 86 |
| Combined test inventory | 5,817 |
| Database schema | v1.2.85 |
| Architecture census | 47 objects / 154 policies and covered-table census entries as recorded by the schema |
| Current milestone | P250 |

The P250 changelog documents seven additional frontend tests for the GST InvoiceNow coverage-dialog feature.

The machine-readable status manifest confirms the 5,817 test inventory.

The schema's v1.2.85 version history records the 47/154 census. Some other documentation still contains the older 47/151 value and must be updated.

## 3. Technology-Stack Evaluation

| Technology | Assessment |
|---|---|
| Django 6 | Excellent choice |
| Django REST Framework | Excellent choice |
| PostgreSQL 17 | Excellent choice |
| SQL-first database architecture | Very good, with higher maintenance complexity |
| Next.js 16 | Very good |
| React 19 | Excellent |
| Tailwind CSS 4 | Very good |
| Zustand 5 | Very good |
| TanStack Query 5 | Excellent |
| Celery | Very good |
| Redis 7 | Very good |
| Vitest | Excellent |
| Playwright | Excellent |
| WeasyPrint | Very good |

### Recommendation

Retain the existing technology stack.

There is no compelling architectural justification for replacing the principal frameworks.

The greatest opportunity lies in strengthening integration contracts, financial invariants, operational reliability, and deployment automation.

## 4. Architecture Assessment

The modular monolith is appropriate.

The Django backend separates major financial domains, while PostgreSQL provides the shared transactional foundation.

The frontend is independently implemented using Next.js and communicates with the backend through a structured API.

The architecture offers:

- Clear domain separation.
- Centralized financial processing.
- Consistent transaction management.
- Strong database-level enforcement.
- Independent frontend development.
- Asynchronous task execution.
- Opportunities for horizontal scaling.

Microservices would introduce unnecessary distributed-transaction complexity at this stage.

### Recommendation

Retain the modular monolith and strengthen domain boundaries.

Extract services only when measurable performance, scaling, or organizational requirements justify doing so.

## 5. SQL-First Database Architecture

This is one of LedgerSG's strongest architectural decisions.

Using handwritten PostgreSQL DDL as the authoritative schema is defensible for an accounting platform with sophisticated database-level constraints.

The architecture includes:

- Multiple domain schemas.
- NUMERIC monetary columns.
- Database functions.
- Triggers.
- Deferred constraints.
- RLS policies.
- Least-privilege database roles.
- Versioned schema changes.
- Schema-rung history.

### Main concern

Unmanaged Django models and manual SQL upgrades create significant schema-maintenance responsibilities.

The large schema file also introduces ordering and upgrade complexity.

### Recommendation

Continue SQL-first development, but institutionalize:

1. Versioned migration artifacts.
2. Automated fresh-install validation.
3. Automated upgrade validation.
4. Fresh-install versus upgraded-schema comparison.
5. Trigger and policy conformance checks.
6. Deployment rollback and forward-recovery procedures.
7. Schema-version verification before application startup.

## 6. Accounting Integrity

The accounting architecture has strong foundations.

Positive characteristics include:

- Decimal-only monetary calculations.
- Rejection of floating-point monetary inputs.
- Explicit rounding policies.
- Exact debit/credit validation.
- Deferred database balancing checks.
- Immutable posted journal lines.
- Reversal-based corrections.
- Fiscal-period enforcement.
- Posting transaction lineage.

These decisions are appropriate for financial software.

However, accounting correctness must be demonstrated across the entire business lifecycle.

Additional verification should cover:

- Invoice approval and posting.
- Credit-note posting.
- Payment allocations.
- Payment reversals.
- Banking reconciliation.
- Foreign-exchange accounting.
- GST calculations.
- Fiscal-period closure.
- Year-end closing.
- Financial statement reconciliation.

## 7. Security and Multi-Tenancy

The security architecture is sophisticated.

Positive elements include:

- JWT authentication.
- HttpOnly refresh cookies.
- Refresh-token rotation.
- Access-token revocation.
- Token blacklisting.
- TOTP MFA.
- WebAuthn/passkeys.
- CSP nonce handling.
- Rate limiting.
- Database-role restrictions.
- PostgreSQL FORCE RLS.
- Transaction-scoped tenant context.
- Append-only audit mechanisms.

The tenant middleware demonstrates careful attention to transaction boundaries and context-variable cleanup.

### Remaining concerns

RLS is not a complete security boundary against arbitrary SQL execution under a compromised trusted application role.

Further testing should include:

- Concurrent tenant switching.
- Exception-path context cleanup.
- Celery tenant isolation.
- Privileged SQL execution.
- Membership revocation.
- Database connection reuse.
- Independent penetration testing.

## 8. InvoiceNow Coverage Ledger Findings

The P249/P250 implementation is a valuable addition, but static source inspection identifies issues requiring remediation.

### LSG-A01 — Incorrect supply classification

**Priority: High**

The coverage service classifies documents with positive GST as standard-rated and documents with zero GST as zero-rated.

The schema supports four classifications, including exempt and out-of-scope.

This creates a potential misclassification of zero-GST documents.

**Action:** Derive supply classification from authoritative tax codes and supply classifications. Add regression tests for all four categories.

### LSG-A02 — Peppol channel classification

**Priority: Medium**

Only successfully delivered transmissions are considered when determining the channel.

Failed and pending Peppol attempts may therefore be classified as non-Peppol.

**Action:** Track channel identity independently from transmission success.

### LSG-A03 — Concurrent duplicate declarations

**Priority: Medium**

The duplicate pre-check and subsequent insertion are separate operations.

The unique database constraint protects data integrity, but concurrent conflicts need explicit typed-error handling.

**Action:** Convert database uniqueness races into the same documented duplicate response.

### LSG-A04 — Evidence immutability semantics

**Priority: Medium**

The schema describes the coverage ledger as append-only but grants UPDATE and permits updates through its RLS policy.

**Action:** Either enforce a restricted immutable-evidence lifecycle or accurately describe the table as mutable, audit-tracked evidence.

Also review cascade deletion and filed/amended-return restrictions against the statutory retention policy.

## 9. Frontend Architecture

The frontend technology choices are sensible.

Positive elements include:

- Separation of UI and server state.
- Typed API client.
- Zod validation.
- Decimal.js calculations.
- Reusable accessible components.
- Server-side pagination.
- Explicit workflow states.
- CSP nonce handling.
- Playwright integration tests.

### Remaining improvements

- Strengthen backend/frontend API contract verification.
- Ensure frontend calculations always match backend authoritative results.
- Align framework and linting dependency versions.
- Test session expiration and organisation switching comprehensively.
- Expand accessibility testing beyond the login flow.

## 10. Testing and QA

The 5,817 reported tests demonstrate substantial investment in regression testing.

The project particularly benefits from:

- Database invariant tests.
- RLS tests.
- Authentication regression tests.
- Accounting workflow tests.
- Frontend component tests.
- E2E workflow tests.
- Claims-to-proof traceability.

Nevertheless, test inventory is not equivalent to code coverage or complete business correctness.

Additional investment should include:

- Property-based accounting tests.
- Mutation testing.
- Load testing.
- Deadlock and concurrency testing.
- Failure-injection testing.
- Backup restoration testing.
- API contract tests.
- Independent GST calculation fixtures.

## 11. Production and Enterprise Readiness

### Existing strengths

The repository documents a production deployment using:

- Django production settings.
- Gunicorn.
- Next.js standalone.
- Nginx and TLS.
- Redis.
- Celery.
- Celery Beat.
- systemd.
- Environment-sourced secrets.
- PostgreSQL application-role separation.

It also documents PostgreSQL backup and restoration procedures.

### Areas requiring additional evidence

- Automated encrypted off-site backups.
- Point-in-time recovery.
- Disaster-recovery exercises.
- Defined RPO and RTO.
- High availability.
- Database failover.
- Production load benchmarks.
- Centralized observability.
- Incident-response procedures.
- External penetration testing.

The contained backend Docker Compose configuration is not itself the production deployment: it uses Django's development server and source mounts.

A separate production-oriented deployment artifact would improve operational clarity.

## 12. Singapore Regulatory Suitability

LedgerSG has a meaningful Singapore-specific architecture.

Its domain features include GST F5 preparation, BCRS, UEN, reverse charge, overseas vendor registration, InvoiceNow, Peppol, and statutory record management.

The claims registry appropriately distinguishes preparing GST information from claiming official IRAS approval or successful submission.

Similarly, the InvoiceNow documentation distinguishes Access Point configuration from actual C5/IRAS activation and directory onboarding.

This is good compliance-claim discipline.

Further independent validation is required before making broad claims of complete regulatory compliance.

## 13. Documentation and Governance

The project has good engineering documentation and a useful claims registry.

However, documentation drift remains.

The current P250 census is 47/154, whereas older documentation still references 47/151.

PostgreSQL version references also differ between the schema, README, architecture diagram, and deployment artifacts.

The frontend manifest also has a Next.js versus eslint-config-next version-alignment concern.

### Recommendation

Expand the machine-readable status manifest to include:

- Milestone.
- Schema version.
- Architecture census.
- Git SHA.
- Test counts.
- Supported database versions.
- Open security findings.
- Production verification state.

Generate current-status documentation from that manifest.

## 14. Recommended Remediation Priorities

### P0 — Financial and security correctness

1. Fix and test coverage supply classifications.
2. Correct Peppol channel classification.
3. Review statutory evidence mutation and retention.
4. Verify all journal-posting pathways.
5. Revalidate tenant isolation and database-role assumptions.

### P1 — Production reliability

1. Complete database migration governance.
2. Establish automated backup and restoration.
3. Implement disaster-recovery procedures.
4. Strengthen API contract testing.
5. Create a dedicated production deployment profile.
6. Reconcile documentation and version information.

# **LedgerSG — Continued Deep-Dive Assessment**

## **14. Additional architectural risks and areas requiring deeper scrutiny**

The next stage of the assessment should focus on something more important than whether the architecture looks good on paper:

**Can the architecture preserve correctness when components fail, requests execute concurrently, external services become unavailable, and users perform unexpected operations?**

This is where accounting platforms distinguish themselves from ordinary business applications.

I would concentrate on eight areas: transaction boundaries, idempotency, financial-period governance, reconciliation, audit integrity, asynchronous processing, API contracts, and tenant isolation.

### **14.1 Financial transaction atomicity**

**Assessment: Strong implementation, but transaction coverage must be audited end-to-end.**

The journal service demonstrates several good concurrency controls.

In `journal_service.py`, `create_entry()`:

- Validates document-currency debit/credit equality before inserting.
- Checks fiscal-period availability.
- Checks GST period locks.
- Opens an atomic database transaction.
- Locks referenced accounts using `SELECT FOR UPDATE`.
- Acquires locks in sorted order to reduce deadlock risk.
- Rejects archived and header accounts.
- Creates the journal header and lines within the same transaction.
- Creates explicit base-currency FX rounding entries.
- Invalidates affected caches only after successful commit.

This is good implementation discipline.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub+3



I particularly approve of the sorted account-lock acquisition. It addresses a real deadlock scenario in which two concurrent journal operations acquire overlapping account locks in opposite orders.

There is also a useful distinction between document-currency balancing and base-currency balancing.

The implementation does not use a tolerance to conceal a document-currency imbalance. Instead, it creates a visible rounding line for base-currency conversion residuals.

That is preferable to silently accepting financial discrepancies.

**Remaining concern: idempotency across financial posting workflows.**

Atomicity and idempotency solve different problems.

Atomicity protects an individual transaction from partial completion.

Idempotency protects against duplicate execution of the same business operation.

For example:

1. An invoice is approved.
2. Its journal entry is committed.
3. The HTTP response is lost.
4. The client retries the approval request.
5. The backend receives the same logical operation again.

The system must guarantee that the invoice is not posted twice.

I would require database-backed idempotency or an equally strong document-state transition invariant for every financially consequential operation.

This includes:

- Invoice approval.
- Credit-note posting.
- Payment creation.
- Payment allocation.
- Payment reversal.
- GST filing.
- Bank reconciliation.
- Peppol submission.
- Settlement allocation.
- Period closing.

The existing locking and unique-constraint approach is a good foundation, but I would not infer universal idempotency from it.

### **14.2 Bank reconciliation: an important additional finding**

High-priority accounting review

File:

`apps/backend/apps/banking/services/reconciliation_service.py`

The `reconcile()` method locks both the bank transaction and payment rows. It also checks that:

- The transaction is not already reconciled.
- The payment is not voided.
- The payment is not already matched elsewhere.
- Both records belong to the same bank account.

These are good safeguards.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub



However, I identified an important issue in the amount-matching policy.

The service allows a payment to be reconciled when its amount differs from the bank transaction by up to S$1.00:

```
tolerance = Decimal("1.00")if abs(transaction_obj.amount - payment.amount) > tolerance:    raise ValidationError(...)
```

After this check, it marks both records as reconciled.

There is no corresponding adjustment journal or explicit bank-fee/rounding transaction created by this method.

**Why this matters**

Consider:

| Item                         | Amount     |
| ---------------------------- | ---------- |
| Payment recorded in LedgerSG | S$1,000.00 |
| Actual bank transaction      | S$999.50   |
| Difference                   | S$0.50     |

The service accepts this match and marks both records reconciled.

But the S$0.50 discrepancy has not necessarily been explained or accounted for.

This creates a distinction between:

- Matching two records.
- Explaining the difference between two records.
- Correctly reconciling the accounting balances.

Those should not be treated as interchangeable.

**My recommendation:**

- Retain tolerance-based matching for suggestions.
- Require exact matching for automatic reconciliation.
- Allow explicit adjustment workflows for bank charges, rounding, FX differences and other legitimate variances.
- Require the adjustment to generate an auditable accounting entry.
- Display the original and adjusted amounts separately.

I would classify this as a High-priority review finding because it affects financial reconciliation correctness. Whether it is a confirmed financial misstatement depends on the wider payment and adjustment workflows.

Source: `ReconciliationService.reconcile()` and `suggest_matches()`.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub+1



### **14.3 Bank statement import and duplicate prevention**

The CSV import implementation has several good properties:

- A 5 MB file-size limit.
- A 10,000-row limit.
- UTF-8 and Latin-1 handling.
- Decimal parsing.
- Amount-capacity validation.
- Per-row savepoints.
- Explicit duplicate reporting.
- Import-batch identification.
- Audit-event emission.

The P97 improvement to use bank references rather than free-text descriptions as the primary duplicate identity is particularly sensible.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub+1



However, the deduplication implementation performs:

1. A SELECT to check whether the row exists.
2. An INSERT if no duplicate is found.

These are separate operations.

The bank-transaction schema does not define a corresponding unique constraint for this exact import identity.

Consequently, two simultaneous imports of the same statement could potentially pass the duplicate check and insert duplicate rows.

Medium-priority concurrency risk

I recommend introducing a database-backed import identity where the bank's external transaction identifier is available.

Where it is unavailable, a carefully designed fingerprint could be used, with explicit handling for legitimate identical transactions.

The import service should also avoid holding a single database transaction open across the entire parsing and processing of a large file where practical.

A better design would parse and validate the upload first, then insert bounded batches under controlled transaction boundaries, while preserving import-batch auditability.

Sources: `reconciliation_service.py`, `database_schema.sql` §8d.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub+2



### **14.4 InvoiceNow coverage ledger: further P249 analysis**

The additional source inspection reveals two more issues beyond the initial findings.

**Finding LSG-A05 — Manual declaration deadline inconsistency**

Medium priority

The automatic materialization path calculates the deadline using:

```
_earlier_of(doc.due_date, gst_return.filing_due_date)
```

However, the manual declaration path uses:

```
deadline = _earlier_of(document_date, gst_return.filing_due_date)
```

The latter uses the document date rather than a document due date.

The two paths therefore calculate deadlines using different source fields.

This is particularly important because the ledger is supposed to provide a consistent deadline view regardless of whether a document originated within LedgerSG or was manually declared.

**Recommendation:** Define one canonical deadline rule and use it consistently for both paths. Ensure the manual declaration API collects the required source information and tests both earlier-of scenarios.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub+1



**Finding LSG-A06 — Coverage declaration validation is distributed across service and database layers**

Medium priority

The manual declaration service accepts values for:

- Channel.
- Supply type.
- GST amount.
- Net amount.
- Submission evidence.
- Exclusion reason.

Some validation is delegated to database constraints, while other validation appears to depend on the API serializer.

For example, the service itself does not explicitly validate that an excluded document has a meaningful exclusion reason before creating the row.

The database schema also permits an `exclusion_reason` to be null.

The result is that the service is not a complete standalone domain-validation boundary.

**Recommendation:**

Create a dedicated coverage-domain validator that enforces the same rules regardless of whether the operation originates from an API endpoint, background task, management command or internal service.

The rules should include:

- Valid channel and supply classifications.
- Nonnegative amounts where required.
- GST amount consistency.
- Valid submission-evidence combinations.
- Mandatory exclusion reasons.
- Valid document dates.
- Correct organisation and return ownership.
- Prohibition on modifying filed-period evidence except through an explicitly governed correction process.

Sources: `coverage_service.py` and schema v1.2.85.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub+1



**Finding LSG-A07 — The declared append-only contract is not technically append-only**

Medium priority

The P249 schema explicitly describes the coverage ledger as append-only evidence.

Yet:

- The application role receives UPDATE permission.
- An UPDATE RLS policy exists.
- The service uses `update_or_create()` for source-linked rows.
- The database audit trigger records updates.

This is an important distinction.

Audit-tracked mutation is not the same as immutable evidence.

I would not necessarily prohibit updates to automatically materialized coverage rows. Updating a derived snapshot when its source document changes can be legitimate.

However, the system should distinguish:

1. Source-derived, refreshable coverage data.
2. Manually declared compliance evidence.
3. Submission receipts.
4. Exclusion decisions.
5. Corrections to previously recorded evidence.

My preferred design would make submission evidence and manual declarations immutable, while allowing source-derived rows to be refreshed under an explicitly recorded versioned process.

The schema should also reconsider the cascade-delete relationships to the organisation and GST return, given the retention obligations associated with compliance evidence.

Sources: schema v1.2.85 and `coverage_service.py`.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub+2



### **14.5 Summary of additional findings**

| ID  | Finding                                                             | Severity             | Recommended action                                     |
| --- | ------------------------------------------------------------------- | -------------------- | ------------------------------------------------------ |
| A01 | GST supply classification based only on GST amount                  | Medium               | Derive from authoritative tax classification           |
| A02 | Failed/pending Peppol attempts potentially classified as non-Peppol | High review priority | Separate channel from transmission outcome             |
| A03 | Concurrent duplicate declaration race                               | Medium               | Translate unique-constraint race into typed response   |
| A04 | Append-only claim versus UPDATE capability                          | Medium               | Clarify and enforce evidence lifecycle                 |
| A05 | Manual versus automatic deadline calculation                        | Medium               | Standardize deadline derivation                        |
| A06 | Incomplete domain-level declaration validation                      | Medium               | Centralize invariant enforcement                       |
| A07 | Mutable compliance evidence and cascade-delete risk                 | Medium               | Define immutable and refreshable evidence separately   |
| A08 | Reconciliation accepts unexplained amount differences               | High review priority | Separate matching tolerance from adjustment accounting |
| A09 | Concurrent duplicate bank imports                                   | Medium               | Add database-backed import identity                    |

These findings are based on source inspection. They have not been independently reproduced against a running production database.

One important qualification regarding A01: the service comments that the source tax classification carries additional reverse-charge and overseas-vendor nuances. The specific concern is that the coverage table itself supports four supply classifications, while `_supply_type()` currently returns only two. The appropriate treatment of every source tax code must therefore be established against the Singapore GST reporting rules before deciding the exact correction.

## **15. Audit trail and financial evidence integrity**

This deserves its own section because it is central to an accounting platform's credibility.

The database implements a dedicated `audit.event_log` table.

The documented design includes:

- Database-triggered audit records.
- A SECURITY DEFINER event-writing function.
- Restricted application-role permissions.
- Changed-field tracking.
- Tenant-aware audit records.
- Audit records for sensitive lifecycle operations.
- Export and retention mechanisms.

The claims registry identifies dedicated tests for audit immutability, changed fields and audit export.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub+1



I particularly like the decision to derive the organisation identity from a live, whitelisted source row rather than blindly trusting a caller-supplied organisation ID.

The schema also explicitly pins the SECURITY DEFINER function's search path. This is important because an improperly configured search path can introduce privilege-escalation vulnerabilities.

### **Remaining concerns**

An immutable audit table does not automatically create an immutable accounting system.

There are several different questions:

- Can the application modify a financial record?
- Can the application modify its audit record?
- Can a database administrator modify both?
- Can an administrator change the database triggers?
- Can an attacker alter backups?
- Can the audit history be independently verified?
- Can an auditor reconstruct the complete lifecycle of a transaction?

The current design provides a meaningful database-level audit trail.

However, I would strengthen it with:

1. Periodic cryptographic hash chaining or independently signed audit checkpoints.
2. Export to separate, access-controlled storage.
3. Explicit retention-lock policies.
4. Independent audit-log integrity verification.
5. Monitoring for trigger or permission changes.
6. A tested procedure for reconstructing a financial document's complete lifecycle.

I would also distinguish a normal application audit trail from a tamper-evident regulatory evidence archive.

The former is implemented. The latter requires additional controls.

## **16. Asynchronous processing and external integration resilience**

Celery and Redis are sensible choices for LedgerSG.

I would retain them.

They provide an established mechanism for handling:

- Email delivery.
- InvoiceNow transmissions.
- Scheduled filing reminders.
- Periodic processing.
- Long-running report generation.
- Background maintenance.
- Other work that should not block a user-facing HTTP request.

The Celery configuration uses Django settings and automatic task discovery. Production settings explicitly disable eager execution.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub+1



However, I would require a more explicit resilience architecture for financially significant external operations.

### **16.1 The transactional outbox recommendation**

Consider a document that is approved and posted successfully.

The database transaction commits, but the Celery broker becomes unavailable immediately afterward.

If the application relies exclusively on an `on_commit()` callback to enqueue the task, the financial operation can succeed while the external notification or integration task is never dispatched.

A transactional outbox addresses this class of failure.

**Recommended integration architecture**

**Financial business transaction**

Invoice / payment / GST / Peppol event

**One PostgreSQL transaction**

- Update business records.
- Create journal entries.
- Insert an outbox event.

**Outbox dispatcher**

Claims pending events and publishes them to Celery

**Celery workers**

Retry · Backoff · Deduplication · Dead-letter handling

**External services**

Peppol AP · SMTP · Other integrations

The outbox provides durable evidence that an operation needs to be dispatched, even if Redis is unavailable.

The worker should still be idempotent because message delivery is generally at-least-once, not a universal exactly-once guarantee.

### **16.2 Required resilience controls**

| Control                  | Recommendation                                                    |
| ------------------------ | ----------------------------------------------------------------- |
| Task retry               | Exponential backoff with jitter                                   |
| Duplicate task execution | Idempotency keys                                                  |
| Poison messages          | Dead-letter state and operator visibility                         |
| Broker outage            | Durable pending events                                            |
| External API outage      | Circuit breaker and retry budget                                  |
| Worker crash             | Recoverable task state                                            |
| Task timeout             | Explicit execution limits                                         |
| Long-running jobs        | Heartbeats and progress state                                     |
| Credential failure       | Typed error and operator alert                                    |
| Tenant context           | Explicit tenant identity, never implicit thread-local inheritance |

**My verdict:** Celery is a good architectural choice. The important next step is ensuring that financial commits and asynchronous side effects are durably coordinated.

## **17. API contract and domain-boundary governance**

The Django/DRF plus Next.js/TypeScript architecture is sensible, but it creates an API contract maintenance obligation.

A typical endpoint has multiple representations:

1. Database schema.
2. Django model.
3. DRF serializer.
4. API view.
5. Domain service.
6. TypeScript API type.
7. Zod runtime schema.
8. React Query hook.
9. UI component.

This is a substantial number of places where the same contract can diverge.

### **My recommendation: make the API contract machine-verifiable**

I would introduce a release gate that:

- Generates OpenAPI from the actual DRF endpoints.
- Validates serializer output against the published specification.
- Generates or checks TypeScript types.
- Validates frontend Zod schemas against the same contract.
- Runs contract tests for error responses.
- Verifies pagination semantics.
- Verifies nullable and optional fields.
- Verifies monetary values are serialized as decimal strings where appropriate.

This should include typed business errors, not just successful responses.

For example, the P250 coverage dialog correctly distinguishes typed backend errors such as duplicate declarations and already-filed periods rather than presenting all failures as generic errors.

That is exactly the kind of contract discipline I would like to see applied throughout the platform.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub



## **18. Performance, scalability and database capacity**

The current architecture should be capable of serving a meaningful Singapore SMB customer base.

I would not recommend microservices or distributed database infrastructure at this stage without measured evidence.

However, accounting workloads have some unusual characteristics:

- Many small transactional writes.
- Increasingly expensive historical reports.
- High concurrency around document numbering.
- Tenant-specific query patterns.
- Large document attachments.
- GST-period aggregation.
- Bank-statement imports.
- Financial-period closing.
- Repeated balance and trial-balance calculations.

### **18.1 Potential bottlenecks**

| Component         | Potential bottleneck      | Recommendation                                    |
| ----------------- | ------------------------- | ------------------------------------------------- |
| PostgreSQL        | Lock contention           | Measure transaction duration and lock waits       |
| RLS               | Query-plan overhead       | Verify index usage under actual tenant predicates |
| Journal reporting | Historical aggregation    | Benchmark trial balance and general ledger        |
| GST computation   | Large document-line scans | Review query plans and indexes                    |
| Redis             | Cache churn               | Monitor hit rate and memory                       |
| Celery            | Queue backlog             | Queue-depth and task-age alerts                   |
| PDF generation    | CPU and memory            | Separate worker pool                              |
| CSV imports       | Long transactions         | Bounded batch processing                          |
| Next.js           | Dynamic rendering         | Measure TTFB and server rendering latency         |

### **18.2 What I would measure**

I would establish measurable targets before claiming enterprise scalability.

For an initial SMB deployment, reasonable provisional targets could be:

| Metric                         | Initial target      |
| ------------------------------ | ------------------- |
| Normal API read p95            | Below 300 ms        |
| Normal API write p95           | Below 500 ms        |
| Financial posting p95          | Below 1 second      |
| Critical API availability      | 99.9%               |
| Background task success        | At least 99.9%      |
| Database connection saturation | Below 80% sustained |
| Critical task queue age        | Below 60 seconds    |
| Recovery point objective       | 15 minutes          |
| Recovery time objective        | 4 hours             |

These are proposed engineering targets, not measured LedgerSG performance or claims about existing capabilities.

I would use k6 or Locust for API load testing and `pg_stat_statements` for database analysis.

The most important performance test is not a simple request-per-second benchmark.

It is a realistic multi-tenant workload that includes concurrent invoice approvals, journal postings, payment allocations, reporting and bank imports.

## **19. What I would change — and what I would deliberately leave alone**

After examining the additional implementation details, I would resist the temptation to redesign LedgerSG from scratch.

The architecture is fundamentally sound. The priority should be tightening the existing design, not introducing another framework or replacing working infrastructure.

### **19.1 Keep these decisions**

Retain

| Existing decision                  | My recommendation                    |
| ---------------------------------- | ------------------------------------ |
| Django 6 + DRF                     | Keep                                 |
| PostgreSQL 17                      | Keep                                 |
| SQL-first database                 | Keep, improve migration governance   |
| RLS multi-tenancy                  | Keep, strengthen adversarial testing |
| Modular monolith                   | Keep                                 |
| Service-layer business logic       | Keep                                 |
| Decimal-based financial arithmetic | Keep                                 |
| Next.js 16 + React 19              | Keep                                 |
| Zustand + TanStack Query           | Keep                                 |
| Celery + Redis                     | Keep                                 |
| Playwright + Vitest + pytest       | Keep                                 |
| Database-level journal constraints | Keep                                 |
| Explicit audit trail               | Keep, strengthen tamper evidence     |

### **19.2 Change or strengthen these areas**

Improve

| Area                  | Proposed improvement                            |
| --------------------- | ----------------------------------------------- |
| Financial idempotency | Consistent operation-level idempotency          |
| Bank reconciliation   | Explicit difference and adjustment accounting   |
| Bank imports          | Database-enforced duplicate identity            |
| InvoiceNow ledger     | Correct classification and evidence lifecycle   |
| Async integration     | Transactional outbox                            |
| SQL governance        | Automated schema-drift and upgrade verification |
| API contracts         | OpenAPI-driven contract validation              |
| Audit                 | External tamper-evident evidence                |
| Operations            | Automated DR and recovery exercises             |
| Performance           | Realistic concurrent multi-tenant benchmarks    |
| Documentation         | Generated status and version metadata           |

### **19.3 Avoid these architectural mistakes**

I would specifically avoid:

- Migrating from Django to FastAPI merely for performance.
- Splitting the accounting engine into microservices.
- Introducing Kafka without a demonstrated event-throughput requirement.
- Introducing Kubernetes solely to claim enterprise readiness.
- Replacing PostgreSQL RLS with application-only tenant filtering.
- Using floating-point arithmetic for financial calculations.
- Allowing the frontend to determine authoritative financial outcomes.
- Introducing event sourcing across the entire system without a compelling business justification.
- Adding abstractions that duplicate the existing domain-service architecture.

There is a real risk that a project with an already sophisticated architecture becomes less maintainable through unnecessary architectural expansion.

The next phase should make existing invariants easier to understand, test, and enforce.

## **20. Final verdict: Is LedgerSG genuinely production-ready?**

My answer is nuanced.

**LedgerSG demonstrates a serious, technically credible foundation for a production-grade accounting platform. Its technology choices are appropriate, and its architectural decisions are generally wise.**

It is substantially more sophisticated than a typical CRUD-based accounting application.

I particularly appreciate that the project has addressed difficult engineering problems rather than concentrating exclusively on visible product features:

- Financial precision.
- Deferred database constraints.
- Tenant isolation.
- Authentication revocation.
- Database privilege restrictions.
- Fiscal-period locking.
- Reversal integrity.
- GST reconciliation.
- Multi-currency accounting.
- Filing governance.
- Compliance evidence.
- Regression testing.
- Schema migration governance.

These are meaningful engineering achievements.

However, I would make three distinctions.

**1. Architecture maturity**

Strong

The technology stack and architectural foundation are appropriate for the intended application.

I would approve the architectural direction.

**2. Application engineering maturity**

Advanced

The repository demonstrates significant implementation discipline, test investment, security controls and accounting-specific engineering.

I would consider it a credible advanced-stage software project.

**3. Independently demonstrated production readiness**

Not yet established

Production readiness requires evidence from actual deployments, financial reconciliations, operational monitoring, security assessments, concurrency testing and recovery exercises.

The repository's engineering maturity cannot substitute for that evidence.

### **My final assessment**

| Question                                                                                      | Verdict                                          |
| --------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| Are the technology choices wise?                                                              | Yes                                              |
| Is the architecture appropriate?                                                              | Yes                                              |
| Is the project unnecessarily overengineered?                                                  | No, although complexity is increasing            |
| Is the accounting architecture credible?                                                      | Yes                                              |
| Is the multi-tenancy design strong?                                                           | Yes, subject to continuous security verification |
| Is the testing investment substantial?                                                        | Yes                                              |
| Does 5,817 tests prove correctness?                                                           | No                                               |
| Is it enterprise-quality software engineering?                                                | Considerable evidence of it                      |
| Is enterprise operational readiness proven?                                                   | No                                               |
| Is production deployment technically feasible?                                                | Yes                                              |
| Would I authorize unrestricted financial production use based on repository inspection alone? | No                                               |

My recommendation would be to classify LedgerSG as:

**Advanced engineering maturity — production-oriented architecture — production readiness pending final independent assurance.**

That is a much more defensible description than either dismissing the project as unfinished or declaring it fully enterprise-ready simply because it has reached P250.

## **21. Important limitations of this assessment**

To avoid overstating the conclusions, the following distinction is important.

Source inspected

The additional review examined actual repository source, including:

- `apps/backend/apps/journal/services/journal_service.py`
- `apps/backend/apps/banking/services/reconciliation_service.py`
- `apps/backend/apps/peppol/services/coverage_service.py`
- `apps/backend/config/settings/production.py`
- `apps/backend/config/celery.py`
- `apps/backend/database_schema.sql`
- `docs/CLAIMS_REGISTRY.md`
- `CHANGELOG.md`

The P250 milestone and schema version were independently corroborated from the repository's current artifacts.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://raw.githubusercontent.com\&sz=32)

GitHub+1



Not independently executed

I have not established through this review that:

- All 5,817 reported tests execute successfully.
- The application builds successfully from a clean checkout.
- Fresh PostgreSQL 17 initialization succeeds.
- Existing database upgrades succeed.
- The system passes production load tests.
- The identified issues reproduce in a running environment.
- A real production backup can be restored successfully.
- External InvoiceNow/Peppol onboarding and regulatory acceptance have been completed.

I therefore regard the report as a substantial source-level architecture and code assessment, not a completed runtime audit, penetration test, statutory accounting certification, or production acceptance test.

## **22. Recommended next step: Independent P250 deep audit**

I believe the most valuable next exercise would be a structured independent audit that goes beyond this assessment and attempts to prove or disprove the important architectural claims.

I would organize it into five deliverables:

1. **Accounting correctness audit:** Independently trace every financial posting pathway, from document creation through journal posting, payment, reversal and reporting.
2. **Security audit:** Adversarial RLS testing, authorization analysis, authentication lifecycle testing and database privilege verification.
3. **Database audit:** Fresh-install testing, migration testing, trigger verification, constraint verification and schema/model drift analysis.
4. **Operational audit:** Production deployment, load testing, fault injection, backup restoration and recovery verification.
5. **Compliance audit:** Independently reconcile GST F5, InvoiceNow coverage, Peppol transmission evidence and statutory document-retention requirements.

Each finding should have:

- Unique finding ID.
- Severity and business impact.
- Exact file and line references.
- Reproduction scenario.
- Root cause.
- Proposed minimum safe remediation.
- Regression-test requirements.
- Actual verification evidence.
- Closure status.

**My strongest recommendation:** Prioritize accounting correctness and data integrity over adding further features. LedgerSG already has a substantial feature and engineering foundation. Its next major milestone should demonstrate that the platform can reliably preserve financial truth under failure, concurrency, operational stress and independent scrutiny.

That would be a much more meaningful achievement than simply progressing from P250 to P300.

> https://chatgpt.com/share/6b251d41-97fc-83ec-afb6-ba6a1d486e61


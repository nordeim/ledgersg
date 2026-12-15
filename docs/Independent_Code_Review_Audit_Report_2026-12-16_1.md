# LedgerSG — Independent Code Review, Schema/MFA/GST Regression Audit, Prior-Audit Reconciliation & Live-Edge Validation

| Field | Value |
|---|---|
| Report date | 2026-12-16 evidence snapshot |
| Mode | Mode C — audit/review and remediation validation; no LedgerSG application source, schema, test, credential or live accounting record changed |
| Repository | `https://github.com/nordeim/ledgersg` |
| Reviewed application/schema revision | `aca8740242c04bbbfe5bf94cf53048ff412842ce` |
| Current `main` at review | `f211f566e615790928d1e7f88dc587ef90c7b507` |
| Live build reported by API | `aca8740242c04bbbfe5bf94cf53048ff412842ce` |
| Source/deployment relationship | The one `aca87402..f211f566` comparison contains Docker/runbook/poster changes only; deployed application and schema therefore match the reviewed application revision |
| Schema | `apps/backend/database_schema.sql` v1.2.68, 10,022 lines |
| Public web | `https://ledgersg.jesspete.shop/` |
| Public API health | `https://ledgersg-api.jesspete.shop/health/` and `/api/v1/health/` |
| Prior reports reconciled | `docs/Independent_Code_Review_Audit_Report_2026-12-15_{1,3,4,5,6}.md` |
| Primary focus | Recent schema commits; MFA/TOTP/WebAuthn/policy; GST F5/F7/F8/payment/IGDS; regulatory alignment; deployment and assurance |
| Release verdict | **NO-GO for real credentials, customer data, statutory books or production filing on the public tunnel. Immediate access containment and signing-key rotation remain necessary.** |

> Engineering review, not legal advice, IRAS certification, a penetration test or proof that every repository test passes. Confidence labels are **Verified** (directly observed through a fresh HTTP/source/API read), **Reasoned** (logical conclusion from traced code/contracts, not executed on that path), **Assumed** (stated premise) and **Unverifiable** (not established in this environment). No password, token, TOTP seed, recovery code, cookie value or other secret is reproduced.

---

## 0. Executive decision

LedgerSG has substantial accounting and authentication engineering. Current source retains exact decimal line arithmetic, server-derived GST boxes, immutable filing declarations, conditional TOTP anti-replay and recovery consumption, escalating lock accounting, all twelve scope-stamped step-up windows, RLS, typed domain errors and extensive focused regression tests. P217–P225 materially improved many findings from the five requested reports.

The release position remains **NO-GO**:

1. **The public JWT signing-key chain still permits a repository-published development fallback.** Earlier reviewers cryptographically confirmed that chain against issued tokens. The relevant source and refresh process have not changed. A fresh signature check was not performed here, so current exploitability is Reasoned rather than relabelled Verified.
2. **The public host is still a development mirror.** Fresh HTML contains Next development artifacts; Compose uses Django development settings; a fresh plain-HTTP health request returned content.
3. **P224 closes the four documented journal probes but does not fully establish its doctrine.** The parallel `fiscal_year_id` relationship is not covered by a tenant composite key, and timestamp ordering does not prove same-transaction lineage. Two new Medium schema findings result.
4. **F7, F8 and GST settlement remain incomplete.** Current IRAS guidance confirms that these are statutory-record fidelity issues, not optional UX enhancements.
5. **UEN ownership, filing-governance defaults, public envelope keys and assurance drift remain open or partial.** The repository must not be described as having every actionable row closed.

For a **restricted disposable demo**, the fastest risk reductions are Cloudflare Access, a non-public effective JWT key and a non-Owner per-reviewer identity. For real accounting, the statutory lifecycle and schema findings also need closure and isolated execution evidence.

### 0.1 Findings by severity

| Severity | Count | IDs |
|---|---:|---|
| Critical | 1 | LSG9-C01 |
| High | 2 | LSG9-H01, LSG9-H02 |
| Medium | 8 | LSG9-M01 through LSG9-M08 |
| Low | 4 | LSG9-L01 through LSG9-L04 |
| Informational | 2 | LSG9-I01, LSG9-I02 |
| **Total** | **17** | Deduplicated by root cause |

### 0.2 Immediate actions

1. Gate or withdraw both public hostnames and preserve relevant logs.
2. Replace the effective JWT key with non-public high-entropy material, revoke sessions/refresh tokens and reject every published candidate on an isolated stack.
3. Assess MFA/AP envelope-key exposure; rotate/re-seal/re-enrol where database or backup disclosure cannot be excluded.
4. Remove/rotate the published Owner credential and stop recreating it on public refreshes. Use disposable identities and organisations.
5. Serve production Django/Next with HTTPS-only ingress, HSTS, Secure cookies, real SMTP/workers and no DEBUG/admin development surface.
6. Add the two P224 regression shapes in §3 before declaring the journal rung closed: cross-tenant/wrong-year attribution and the t0/t1/t2 interleaving.
7. Keep F7/F8/payment/UEN/governance work on the release gate until the scenario matrix in §9 passes with faithful records.

---

## 1. Verification and honesty ledger

### 1.1 Evidence actually obtained

| Check | Result | Confidence |
|---|---|---|
| Revision identity | GitHub branch API returned `main=f211f566`; both health routes returned `aca87402` | Verified |
| Source/live equivalence | The single intervening commit changes Docker/runbook/poster files only | Verified |
| API health | Both HTTPS health routes returned `healthy`, `database=connected`, `version=1.0.0` and full build SHA | Verified |
| HTTP health | Plain-HTTP health content returned; redirect/header chain unavailable | Verified for content only |
| Public web | Fresh root HTML contains Turbopack, next-devtools, HMR and `.next/dev` paths | Verified |
| Login HTML | Labelled Email/Password controls and recovery/registration links returned | Verified for HTML only |
| Required architecture/deployment documents | Current heads plus decisive architecture, schema, auth, GST, API, Docker and tunnel sections reviewed; extensive historical narrative not represented as line-by-line proof | Verified as section-based review |
| Prior reports | All five requested reports read and deduplicated by root cause | Verified |
| Recent schema history | P221–P225 commits, rung plan, tests, manifest and refresh comparison inspected | Verified at source/history |
| MFA implementation | Current TOTP service, 12-scope registry, policy gate and development envelope settings inspected | Verified at source |
| GST implementation | Current return/calculation services, serializers, URL map and P224 standing register inspected | Verified at source; unexecuted lifecycle conclusions Reasoned |
| IRAS rules | Current official F5/F8, F7, cancellation and IGDS pages fetched/read | Verified |
| Repository skills | `code-review-and-audit`, `security-and-hardening`, `verification-and-review-protocol`, catalog and Docker execution skill consulted | Verified |
| Local gates | No LedgerSG pytest/Vitest/tsc/ESLint/Ruff/mypy/Playwright/RLS/dependency scan run | Unverifiable |
| Authenticated E2E | Supplied credential not submitted; no browser driver/custom-method stateful runner used | Unverifiable |
| Fresh SQL/schema execution | No local PostgreSQL/Redis/Docker execution; no direct catalog census or COMMIT probe | Unverifiable |

### 1.2 Material limitations

- **No local clone or LedgerSG repository gate was run.** The review used pinned GitHub raw source, branch, commit, comparison and content APIs. Repository totals of **3,879 backend, 1,314 web and 86 E2E** remain repository claims, not this review's observed results.
- **Large historical documents were reviewed by current heads and decisive sections, not every historical line.** `AGENTS.md`, `CLAUDE.md`, `README.md`, the PAD, deployment/API guides and Docker runbooks contain extensive sprint narrative. No line-by-line reading claim is made.
- **No authenticated or hydrated-browser E2E.** No login, MFA enrolment/disable, recovery-code use, lockout, WebAuthn ceremony, organisation mutation, invoice, GST compute/file/pay or cleanup was performed. No shared live state was changed.
- **No response-header/custom-method matrix.** CORS, HSTS, Set-Cookie, full redirect chains and DEBUG response bodies were not freshly established beyond the HTML/source evidence stated.
- **No fresh schema execution.** P222/P224 tests and repository-reported mirror results were inspected, not run. The two new P224 findings are **Reasoned** and include exact required reproduction interleavings.
- **Source closure is not live closure.** “Closed at source” in the reconciliation matrix means current code or an explicit later patch supports closure. It does not mean this review re-executed the journey.
- **Current credential validity/MFA state is Assumed, not tested.** Publication and reseeding are Verified.

These limitations form **LSG9-I01** and qualify every conclusion.

---

## 2. Architecture and trust boundaries

- **Web:** Next.js/React App Router, TanStack Query and Radix primitives. Access tokens live in module memory; refresh tokens use HttpOnly cookies and a JS-readable `session_hint` marker supports refresh discovery. The public host serves `next dev` output.
- **API:** Django/DRF with SimpleJWT HS256, service-layer business rules, typed domain errors, Redis/Celery support and request-scoped transactions. The public mirror uses Django development settings.
- **Data:** SQL-first PostgreSQL with unmanaged ORM mirrors, `NUMERIC(19,4)`, transaction-local org/user GUCs, FORCE RLS, immutable journal/audit mechanisms and statutory triggers.
- **MFA:** TOTP with Fernet envelopes, hashed single-use recovery codes, device lock ladder, WebAuthn credentials, session-lineage and exact-scope-bound step-up, plus organisation/role enforcement policy.
- **GST:** Twenty-one-box F5 model, historical tax rates, reverse charge/apportionment, F7 assistance, F8 schedules/declarations, local filing declarations and payment evidence.
- **Deployment:** Four-service development mirror (PostgreSQL, Redis, Django API, Next dev) behind separate Cloudflare Tunnel hostnames. Celery/Beat are absent from that public mirror and development email is console-only.

Boundaries that must not be blurred:

- RLS mitigates application query defects; the application role and SECURITY DEFINER functions remain trusted.
- `FILED` is a local record of a manual myTax declaration, **not IRAS acceptance**.
- MFA step-up proves fresh factor possession in a session/scope, not entity ownership, IGDS approval or independent review.
- Health proves current database connectivity, not production configuration, schema parity, tenant isolation or statutory correctness.
- Test totals and closure prose are not substitutes for raw logs, live journeys or accepted-risk decisions.

---

## 3. Findings — ordered by severity

## Critical

### LSG9-C01 — Public JWT signing remains tied to a repository-published fallback

- **Location:** `docker/run_z_sandbox_tests.sh:59`; `docker/docker-compose-z-dev-sandbox.yml` `x-dev-env`; `config/settings/base.py` `SIMPLE_JWT`.
- **Description:** The public mirror's HS256 chain still permits the committed development fallback. Earlier reviewers cryptographically matched an issued token to it; the key-related source has not changed.
- **Evidence:** The current runner exports the same fallback, Compose injects it as `SECRET_KEY`, and base settings derive `SIMPLE_JWT.SIGNING_KEY` before development rebinds Django `SECRET_KEY`. The current P225 refresh record says the public mirror was reseeded with development defaults. No P223–P225 application commit changes this chain. No token was obtained or tested in this review.
- **Impact:** Anyone with public source and a target user UUID may be able to mint accepted tokens, subject to user-state, membership, session and step-up checks. This threatens every tenant on the mirror.
- **Severity:** **Critical** — internet-relevant authentication key compromise; blocks release.
- **Recommended fix:** Gate/withdraw the hostnames; inject and rotate a non-public key; revoke every refresh/session token; assert at startup that the effective key differs from every published candidate. Consider asymmetric signing later.
- **Acceptance evidence:** Redacted effective-key fingerprints differ from every public candidate; old-key tokens receive 401; sessions are revoked; the external gate is proven.
- **Confidence:** **Verified** for configuration chain; **Reasoned** for current live impact. Earlier live signature matches are historical evidence, not freshly repeated.
- **Prior relationship:** Reports 1/3/4/5/6 C01. Report 1's static-development-literal explanation was incomplete; reports 3–6 correctly identify the Compose runner fallback.

## High

### LSG9-H01 — Internet-facing tunnel still serves development tooling and plaintext HTTP content

- **Location:** Live web/API; Compose; `development.py`; `_refresh_cookie.py`.
- **Description/evidence:** Fresh HTTPS health checks returned the live build. Fresh plain-HTTP health returned content. Fresh web HTML contains Next development artifacts. Compose selects `config.settings.development`, which sets `DEBUG=True`, console email, one-hour access tokens and elevated throttles. Refresh/hint cookie security derives from `not DEBUG` in source.
- **Impact:** Development errors/internals expand disclosure and attack surface; console-only notices do not reach users; insecure transport/cookie posture and long sessions increase credential-theft consequences.
- **Severity:** **High.**
- **Recommended fix:** Immediately add Cloudflare Access. For real use, deploy Gunicorn/production Django and standalone Next; enforce HTTPS/HSTS, Secure cookies, CSP, production throttles and SMTP/workers; remove DEBUG/admin surfaces.
- **Acceptance evidence:** HTTP redirects to HTTPS; no development chunks or technical errors; production cookie/header matrix; mailbox and throttle checks pass.
- **Confidence:** **Verified** for development serving, HTTP content and source posture; full redirect/header chain remains unverified.
- **Prior:** All five reports. Owner acceptance of demo posture is risk acceptance, not remediation.

### LSG9-H02 — Shared Owner credential remains published and recreated

- **Location:** Docker env/refresh documents; demo substrate script.
- **Description/evidence:** Current P225 documentation repeats a deterministic Owner credential and states that fresh volumes were reseeded. Earlier reports observed valid Owner login, MFA disablement after reseed and an MFA-enrolment lockout incident. The credential was not submitted here.
- **Impact:** If valid, any reader can attempt Owner access, charge factor counters, contaminate shared evidence and mutate statutory books. Shared accounts defeat isolation and non-repudiation.
- **Severity:** **High** as a deployment/trust-model issue.
- **Recommended fix:** Remove the password from current docs/seeds; rotate and revoke; use disposable per-reviewer identities/organisations or a constrained Viewer. Refuse known demo credentials outside isolated development.
- **Acceptance evidence:** Published credential fails; public role cannot file/export/manage/mutate; isolated cleanup ownership exists.
- **Confidence:** **Assumed** for current validity/MFA; **Verified** for publication and reseeding.

## Medium

### LSG9-M01 — P224 leaves `journal.entry.fiscal_year_id` tenant-blind and year/period mismatch possible

- **Location:** Schema v1.2.68; P224 `fk_entry_fiscal_period_org`; `journal.entry.fiscal_year_id` and `fiscal_period_id`.
- **Description/evidence:** P224 names exactly three composite FKs. The entry-side addition covers only `(fiscal_period_id, org_id)`. The parallel `fiscal_year_id` has no named `fk_entry_fiscal_year_org`, and no three-column period/year/org invariant appears in the rung. A direct SQL writer can therefore pair org A's entry and period with org B's fiscal year, or a valid period with the wrong same-org year, unless another unobserved trigger rejects it.
- **Impact:** Original T13 is only partially closed. A service defect or compromised worker can persist contradictory fiscal attribution even when the period's tenant is correct.
- **Severity:** **Medium** — direct-SQL/app-role prerequisite, but a doctrine-level integrity gap.
- **Recommended fix:** Add a tenant-safe year relationship and compound period/year/org invariant. Prefer entry `(fiscal_period_id, fiscal_year_id, org_id)` → a matching unique key on `core.fiscal_period`, backed by `core.fiscal_year (id, org_id)`. Validate legacy rows first.
- **Acceptance evidence:** Foreign year, foreign period and same-org wrong-year entries fail as `ledgersg_app`; service/reversal posting still commits.
- **Confidence:** **Reasoned**, from the complete P224 rung inventory; not executed here.

### LSG9-M02 — P224 timestamp seal does not prove same-transaction lineage

- **Location:** `trg_journal_line_insert_seal`; P224 test, plan and commit.
- **Description/evidence:** The seal compares parent `posted_at` with transaction start. T11 covers a committed entry followed by a later connection, but not this interleaving:
  1. Transaction A starts at t0 and remains open.
  2. Transaction B creates and commits an entry at t1 > t0.
  3. A appends lines at t2.
  The parent timestamp is after A's `xact_start`, so the timestamp predicate admits the append even though B—not A—posted the parent.
- **Impact:** A long-lived READ COMMITTED transaction can bypass the claimed “own posting transaction” seal. Direct-SQL prerequisite keeps severity below High, but the guarantee is overstated.
- **Severity:** **Medium.**
- **Recommended fix:** Enforce actual lineage. Prefer revoking direct line INSERT and exposing one atomic posting function that creates entry and all lines. If transaction IDs are used, design/test xid wraparound/freeze semantics rather than substituting timestamps.
- **Acceptance evidence:** The t0/t1/t2 case is refused; normal and reversal posting pass; concurrent and long-idle cases use real COMMITs.
- **Confidence:** **Reasoned** from the stated predicate and uncovered interleaving; not executed here.

### LSG9-M03 — F7 lacks successive supersession, correct source lineage and 14-day expiry

- **Location:** `return_service.request_f7/file_return`; return period uniqueness; P224 register.
- **Description/evidence:** One F7 per period is reused regardless of terminal state, source queries are F5-centred and no filing-time request-expiry refusal exists. Report 6 reproduced a second request returning the same already-FILED UUID. P224 explicitly retains F7 supersession in its standing register.
- **Regulatory rule:** Current IRAS says submit F7 within 14 days of request or it is deleted; F7 replaces the previously filed F5, F7 or F8 and contains revised figures, not only deltas. An IRAS auditor may provide a different deadline.
- **Impact:** Successive corrections can be blocked or reuse terminal records; expired requests remain locally fileable; F7→F7/F8→F7 lineage can diverge from myTax.
- **Severity:** **Medium.**
- **Recommended fix:** Separate amendment requests with `source_return_id`, request/expiry timestamps, revision/supersession identity and terminal states. Preserve historical F7s while allowing one active request; compute against the latest filed source; enforce expiry and the auditor exception.
- **Acceptance evidence:** F5→F7→F7 and F8→F7 produce distinct linked records; day 14 succeeds/day 15 expires; no terminal UUID is reused.
- **Confidence:** **Reasoned**, supported by current register and prior live reproduction.

### LSG9-M04 — F8 remains externally unreachable and filing completeness is not enforced

- **Location:** Current `apps/gst/urls.py`/views; `create_f8_final/file_return`; retained-assets and declare-final routes.
- **Description/evidence:** Current URL configuration exposes retained-assets and declare-final but no create-F8/final-return creation route. P224 retains the public F8 route in its standing register. Earlier source traces found retained-asset validation non-blocking.
- **Regulatory rule:** IRAS requires output tax on qualifying retained assets above S$10,000 in Boxes 1 and 6, subject to exceptions, and requires supplies delivered/performed before cancellation but invoiced/paid afterward to be included. Outstanding returns/payments are also required.
- **Impact:** A real deregistration journey cannot be completed publicly. An internally created F8 may reach local FILED with incomplete deemed or cross-cancellation supplies.
- **Severity:** **Medium.**
- **Recommended fix:** Add step-up-gated deregistration/F8 creation; require explicit zero/exception declaration or complete schedule; validate OMV/going-concern cases; reconcile Boxes 1/6; include cross-cancellation and outstanding-return gates.
- **Acceptance evidence:** S$10,000/S$10,000.01, no-input-tax, going-concern and straddling-supply cases produce exact boxes; unresolved declarations cannot file.
- **Confidence:** **Reasoned.** P217/P223 date fixes do not close this finding.

### LSG9-M05 — GST settlement evidence remains one-shot and unreconciled

- **Location:** `pay_return`; payment serializer; return payment columns; P224 register.
- **Description/evidence:** A single positive payment is the only settlement evidence and subsequent remainder/instalment payments are refused. Earlier live runs recorded S$0.01 against a S$45-class liability and could not record the remainder. P216 fixed future dates; P224 still registers reconciliation for a dedicated schema wave.
- **Impact:** Partial payments, instalments, overpayment, refunds and corrections are not faithfully represented; settlement evidence can mislead an auditor.
- **Severity:** **Medium.**
- **Recommended fix:** Append-only settlement allocations with idempotency keys, outstanding/overpaid/refund states and controlled reversal/correction records, separate from statutory return amounts.
- **Acceptance evidence:** Full/partial/under/over/refund/sub-S$5 cases reconcile; retries idempotent; concurrent payments cannot oversettle; corrections preserve evidence.
- **Confidence:** **Reasoned**, supported by current register and prior live reproduction.

### LSG9-M06 — UEN is globally reserved on an unverified claim and exposes an existence oracle

- **Location:** Current `ensure_uen_available`; `core.organisation.uen UNIQUE`; P224 register.
- **Description/evidence:** Current code globally checks UEN and returns “An organisation with this UEN already exists.” The schema declares global uniqueness. P224 explicitly retains UEN entity-claim work. Earlier live reports reproduced the response.
- **Impact:** A first claimant can squat another business's identifier; authenticated users can probe tenant existence; legitimate ownership/dispute handling is absent.
- **Severity:** **Medium.**
- **Recommended fix:** Separate unverified organisation claims from verified legal-entity identity; require ACRA/Corppass or reviewed documentary proof before global reservation; add dispute/transfer handling and neutral rate-limited duplicate responses.
- **Acceptance evidence:** Squatters cannot block verified claims; duplicates are neutral/rate-limited; ownership disputes are audited without tenant-existence leakage.
- **Confidence:** **Verified at source**; no new duplicate probe was sent.

### LSG9-M07 — Filing governance permits bootstrap/sole-filer self-attestation

- **Location:** Current `_gate_privileged_enrolment/require_step_up`; filing policy; API documentation.
- **Description/evidence:** Factor-less privileged users pass during a 14-day bootstrap window. Documentation explicitly describes a one-person self-file exception. Earlier live reports filed from COMPUTED with a synthetic local reference while factor-less. The twelve-scope step-up mechanism itself is present and exact.
- **Impact:** During bootstrap or in sole-filer organisations, a phished password can authorize sensitive local statutory records without fresh possession or independent review. Policy-off defaults can be mistaken for strong four-eyes enforcement.
- **Severity:** **Medium** for real statutory use; `FILED` remains local, not IRAS acceptance.
- **Recommended fix:** Default review-before-filing and privileged MFA on for GST-registered organisations; use a short non-renewable bootstrap; show policy posture on filing; require explicit break-glass evidence for sole-filer exceptions.
- **Acceptance evidence:** Past-grace factor-less actors refused; reviewer≠filer under strict policy; sole-filer exception explicit, time-bounded and audited.
- **Confidence:** **Verified at source**; earlier live result carried as history.

### LSG9-M08 — Public development profile fixes MFA/AP envelope keys in source

- **Location:** `development.py` `AP_ENCRYPTION_KEY` and `MFA_ENCRYPTION_KEY`; public mirror.
- **Description/evidence:** Current development settings assign constant labelled throwaway envelope keys for TOTP secrets and access-point credentials. Compose publicly serves that profile. Production's environment-based keys and boot gates are not effective there.
- **Impact:** If the database, volume or backup is disclosed, sealed TOTP secrets/AP credentials lack meaningful confidentiality from anyone with the repository. Database disclosure is prerequisite, hence Medium.
- **Severity:** **Medium.**
- **Recommended fix:** Gate the mirror; rotate to non-public keys; revoke AP credentials; re-enrol/re-seal affected devices after exposure assessment; add effective-key boot assertions to all externally reachable profiles.
- **Acceptance evidence:** Old keys cannot unseal new rows; rotation coverage complete; AP credentials revoked; no public candidate passes boot.
- **Confidence:** **Verified at source.**

## Low

### LSG9-L01 — Seven other SECURITY DEFINER functions retained PUBLIC EXECUTE in the last direct census

- **Location:** `audit.append_event/log_change`; `core.claim_webauthn_credential/list_*`; `gst.list_inflight_transmission_pairs`.
- **Description/evidence:** P220 revoked PUBLIC only on the MFA resolver. Report 5's direct PostgreSQL census found PUBLIC EXECUTE on seven others and confirmed pinned `search_path`. P223 changes `append_event` organisation logic without a privilege rung; P224 is journal-only. No fresh catalog query was available.
- **Impact:** Unnecessarily broad callable surface, including cross-tenant worker enumerators. The app role/GUC boundary remains larger, so this is defence in depth.
- **Severity:** **Low.**
- **Recommended fix:** Revoke PUBLIC for every definer and grant only intended runtime/worker roles; add a complete privilege census rather than a resolver-only test.
- **Confidence:** **Reasoned current**, based on prior Verified census and later rung scope.

### LSG9-L02 — Canonical runner can hide failing test identity behind tail-truncated output

- **Location:** Runner output handling; P225 refresh record.
- **Description/evidence:** The current refresh record explicitly says one failing sibling was “lost to the runner's tail-3 truncation.” The Docker skill separately requires complete tee'd logs and both summary and exit code. The forwarder race was fixed, but this observability defect remains documented.
- **Impact:** Failure evidence is incomplete, slowing root-cause work and encouraging speculative reruns.
- **Severity:** **Low.**
- **Recommended fix:** Tee complete streams to timestamped artifacts; print failing summary, exit code and log path; fail if the evidence log cannot be written.
- **Acceptance evidence:** A deliberate two-test failure names both failures and retains full output/exit code.
- **Confidence:** **Verified** from current execution record.

### LSG9-L03 — Current-status drift remains outside the pinned README table

- **Location:** `AGENTS.md` P225 header; schema/README footers; P224 plan heading.
- **Description/evidence:** AGENTS says “At P225 … schema v1.2.67”; schema header says 1.2.68 while its end banner says v1.2.14; README footer says 2026-11-27 / Version 2.5.0 (P17); P224 plan heading says census 42/141→42/144 while its body correctly says 42/141.
- **Impact:** Operators and agents can copy stale versions into migrations/releases. Finite document-pin lists do not cover all current surfaces.
- **Severity:** **Low.**
- **Recommended fix:** Generate current headers/footers from manifest/schema or remove duplicate figures; pin AGENTS, schema footer and plan headings; clearly version historical narrative.
- **Confidence:** **Verified.** P225 therefore closes only part of report 6 LSG8-L04.

### LSG9-L04 — Main branch lacks protection and inspected commits are unsigned

- **Location:** GitHub branch/commit metadata.
- **Description/evidence:** Branch API returned `protected=false` with required status checks disabled for `main` at `f211f566`. Inspected commit metadata reports `verified=false`, `reason=unsigned`.
- **Impact:** Direct pushes can bypass review/status gates; consumers cannot use commit signatures as an additional provenance signal. No tampering is alleged.
- **Severity:** **Low** repository-governance gap.
- **Recommended fix:** Require pull-request review and canonical checks; restrict direct pushes; enable signed commits/tags and signed release evidence.
- **Confidence:** **Verified** through GitHub API.

## Informational

### LSG9-I01 — Current authenticated E2E, fresh schema execution and repository gates remain unverified here

This report used pinned GitHub source/API and unauthenticated live GETs. It did not run the canonical Docker matrix, a browser, custom authenticated methods or PostgreSQL probes. The supplied credential was not submitted. `pytest`, Vitest, TypeScript, ESLint, Ruff, mypy, Playwright, RLS smoke, dependency scanners, both-DB schema loads and current login/MFA/GST mutations were not executed. Run the matrix in §9 with disposable identities and full logs. **Confidence: Unverifiable.**

### LSG9-I02 — Public health exposes full build provenance

Both fresh responses exposed status/database/version/full SHA while withholding detailed audit/corpus blocks. This is useful provenance and minor fingerprinting, not a vulnerability by itself. Keep it or shorten the public identifier while retaining full detail behind the health token. **Confidence: Verified.**

---

## 4. Recent schema regression assessment

| Wave | Version | Assessment | Evidence and residual |
|---|---|---|---|
| P221 | 1.2.67 | Historical regression, later fixed | IGDS evidence added; missing comma fused audit actions and evidence-only writes bypassed rules. P222/P223 address those defects. |
| P222 | 1.2.67 | Closure supported | Seven-block adjacent-literal scanner plus file/live constraint parity; repository refresh reports 39 words/zero merged. Not run here. |
| P223 | 1.2.67 | Closure supported at source | Negative journal bounds; IGDS evidence-only/labels; unknown settings/chronology; audit savepoint; organisation live-subject check. |
| P224 | 1.2.68 | **Partial — two new residuals** | Composite line/entry/account/period keys and late-append seal close the four documented probes at source. Fiscal-year and timestamp-lineage findings remain. |
| P225 | 1.2.68 | Partial documentation closure | README table pinned; other current surfaces drift. |

### 4.1 Controls supported by current source/history

- Deferred exact double-entry balance checks and UPDATE/DELETE immutability remain in the design.
- P224 adds line→entry and line→account tenant composite keys and entry→period tenant key.
- P224's T11 test uses two real connections for a genuinely later append; this is better than pretending one pytest transaction expresses “later.”
- P222 checks the actual live `pg_get_constraintdef` vocabulary, addressing the count-only blind spot that allowed P221's regression.
- P223's non-critical audit emission now uses a savepoint, so an emission failure need not abort the outer request; critical emissions intentionally remain fail-closed.

### 4.2 Why no-regression certification is not given

No fresh both-database `ON_ERROR_STOP` load, direct `pg_constraint`/`pg_proc` census, held-volume upgrade or app-role COMMIT matrix was run here. More importantly, static rung inspection identifies two uncovered classes. The defensible conclusion is **material improvement with partial closure**, not “schema proven regression-free.”

Required additional SQL cases:

1. Org-A entry + org-B fiscal year → refuse.
2. Org-A period + org-B fiscal year → refuse.
3. Same-org period + wrong same-org fiscal year → refuse.
4. A starts t0; B posts/commits t1; A appends t2 → refuse.
5. Service entry+all-lines and reversal entry+all-lines → pass.
6. Existing T8c/T11/T12/T13, negative amount, audit vocabulary and bogus-organisation cases → retain as controls.

---

## 5. MFA assessment

### 5.1 Strong controls retained at source

- TOTP secrets use envelope sealing; raw secrets/recovery codes are shown only at enrollment/confirmation boundaries.
- RFC-6238 verification uses `pyotp`, last-used counter predicates and atomic row updates for replay/concurrency resistance.
- Recovery codes are hashed and conditionally consumed once; new codes are high-entropy.
- Device lock accounting uses atomic increments, escalating windows and a cap with recovery-code/audited operator paths.
- Enrollment/disarm requires password re-authentication; sensitive disarm also requires step-up.
- Step-up is bound to session lineage (`sid`) and exact operation scope. `STEP_UP_STAMPED_SCOPES` equals all twelve `STEP_UP_SCOPES` in current source.
- The P220 resolver binds its argument to a non-NULL user GUC and revokes PUBLIC EXECUTE on that function.
- Outbox-backed notification code exists for lock/disable/recovery-use events.

### 5.2 Residuals

- Public JWT/envelope key management remains the dominant authentication risk (C01/M08).
- The 14-day bootstrap and sole-filer policy exception remain (M07).
- PUBLIC EXECUTE on other definers remains a carried defence-in-depth row (L01).
- Development console email means live notifications are not effective user alerts (H01).
- Refresh revocation on factor changes does not revoke already-issued access tokens; current API documentation explicitly lets them ride their TTL (60 minutes on the mirror). This is a documented design tradeoff, not a newly claimed bypass.
- No fresh TOTP/WebAuthn ceremony, multi-connection race or real mailbox test was run here.

---

## 6. GST and regulatory assessment

| Area | Current primary rule | Implementation assessment |
|---|---|---|
| F5/F8 decimals/signs | IRAS: Boxes 6/7 to two decimals; all other boxes whole dollars. Negative amounts allowed where applicable except Box 13. | Current line arithmetic uses explicit `ROUND_HALF_UP`; filing presentation uses `ROUND_DOWN`; non-negative set is Box-13-only. Aligned at source; no new live oracle run. |
| F7 | Submit within 14 days or deleted; replaces prior F5/F7/F8; revised figures for Boxes 1–17. | **Open M03:** terminal-row reuse, incomplete lineage and missing expiry. |
| F8 retained assets | Above S$10,000 qualifying OMV, output tax in Boxes 1/6, subject to exceptions. | **Open M04:** no public creation route and incomplete filing-boundary enforcement. |
| F8 cross-cancellation supplies | Include pre-cancellation delivery/performance invoiced/paid after cancellation, less amounts already declared. | **Open M04:** must be included in the same acceptance matrix. |
| IGDS | Approved GST-registered businesses defer import GST via monthly returns; deferred GST and eligible input tax appear in the same return. | Evidence triple, honest labels and evidence-only validation substantially improved at source. Still operator-declared, not IRAS-verified. |
| Settlement | Payment evidence should reflect actual settlement history; IRAS gives payment instructions and refund conditions. | **Open M05:** one-shot evidence cannot represent real partial/correction history. |
| Filing boundary | myTax/Corppass is the actual filing channel. | Local `FILED` declaration is a disclosed design boundary, not IRAS acceptance. Governance gap remains M07. |

Primary sources fetched for this review:

1. IRAS, **Completing GST returns (F5/F8)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns>
2. IRAS, **Correcting Errors Made in GST Return (Filing GST F7)**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)>
3. IRAS, **Cancelling GST registration**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/cancelling-gst-registration>
4. IRAS, **Import GST Deferment Scheme**: <https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/general-gst-schemes/import-gst-deferment-scheme-(igds)>

---

## 7. Prior-audit resolution matrix

“Closed at source” does not mean re-executed live in this round. IDs are deduplicated by substance rather than counted once per report.

| # | Root issue / prior IDs across reports 1, 3, 4, 5, 6 | Current status | Evidence / qualification |
|---|---|---|---|
| PR-01 | Published JWT signing key — all C01 | **Open** | Same runner→Compose→SimpleJWT chain and P225 reseed; no fresh signature test. |
| PR-02 | Public development serving/HTTP/DEBUG/cookies — all H01 | **Open** | Fresh development HTML, HTTP health and current settings. |
| PR-03 | Published Owner credential — all H02 | **Open** | Still published/recreated; current validity/MFA untested. |
| PR-04 | Document summary AR/AP/CN/overdue — 3 A3-M01 | **Closed at source** | P217 separates AR/AP and nets credit notes; no live replay. |
| PR-05 | Opening-capital over-block — 1 M07, 3 M02, 4 M08 | **Closed at source** | Current forbidden set is 1600/2600/3100; 3000 equity allowed. |
| PR-06 | Credit note against unapproved original — 3 A3-L01 | **Closed at source** | P217 post-approval requirement. |
| PR-07 | Blanket IntegrityError mapping — 1 L02, 3 L03, 4 L04 | **Closed at source** | P217/P219 constraint-name/SQLSTATE discrimination. |
| PR-08 | Dereg no-op/chronology/unknown settings — 4 M02, 5 M03 | **Closed at source** | P217 writable date; P223 chronology and unknown-key 400. F8 route separate/open. |
| PR-09 | Only 2/12 step-up scopes — 1 L01, 3 L05, 4 L01 | **Closed at source** | Current stamped set equals all twelve scopes. |
| PR-10 | Resolver argument/PUBLIC EXECUTE — 1 L03, 3 L04, 4 L02 | **Closed at source** | P220 binding and resolver-specific grants; other definers L01. |
| PR-11 | Operator-unlock non-atomic audit — 4 L03 | **Closed at source** | P218 atomic critical audit; not run. |
| PR-12 | Evidence-free IGDS toggle — 1 M04, 3 M05, 4 M06 | **Closed at source** | P221 evidence/checks/audit; P223 evidence-only extension. |
| PR-13 | IGDS evidence-only writes/labels — 6 M05/L01 | **Closed at source** | P223 tests and current declared-only-if-approved serializer. |
| PR-14 | Negative journal 500 — 5 M02 | **Closed at source** | P223 min-value regression pair; not re-run. |
| PR-15 | Audit emission transaction poisoning — 5 M06 | **Closed at source** | Current non-critical savepoint. |
| PR-16 | Missing live organisation at audit writer — 6 M09 | **Closed at source** | P223 live-row SELECT/refusal; SQL not re-run. |
| PR-17 | Missing-comma vocabulary regression — P221, discussed 5/6 | **Closed at source** | P222 scanner/live parity; refresh reports 39 words/0 merged. |
| PR-18 | Journal tenancy/late INSERT — 5 M01 | **Partial** | Four named probes addressed, but LSG9-M01/M02 remain. |
| PR-19 | F7 succession/source/expiry — 1 M01, 4 M01, 6 M01 | **Open** | Still registered; primary IRAS confirms. |
| PR-20 | F8 creation/retained/cross-cancellation — 1 M02, 4 M02/M03, 6 M02/M03 | **Open** | No create route; schedule/declaration routes alone incomplete. |
| PR-21 | GST payment reconciliation — 1 M03, 3 M03, 4 M04, 5/6 M04 | **Open** | Future-date closed; one-shot settlement remains. |
| PR-22 | UEN squat/oracle — 1 M05, 3 M04, 4 M05, 5/6 M06 | **Open** | Current global uniqueness and explicit duplicate message. |
| PR-23 | Four-eyes/privileged bootstrap — 1 M06, 3 M06, 4 M07, 5/6 governance | **Open** | Current 14-day pass and sole-filer exception. |
| PR-24 | MFA/AP envelope defaults — 4 M09, 5/6 M08 | **Open** | Current fixed development envelope keys. |
| PR-25 | Security notifications — 3 L06, 6 L02 | **Partial operationally** | Outbox exists; console/no public worker remains. |
| PR-26 | MFA arming and old sessions — 3 A3-L02, 6 L03 | **Design boundary** | Refresh revoked; access token intentionally rides TTL. |
| PR-27 | Whole-dollar/negative-box presentation — 4 L05 and earlier F5 rows | **Closed at source** | Current model agrees with freshly fetched IRAS guidance. |
| PR-28 | Status/assurance drift — 1 L04, 4 L06, 5 L03, 6 L04 | **Partial** | P225 pins README table; LSG9-L03 remains. |
| PR-29 | CORS/split-host reload/browser accessibility — earlier and 6 | **Not re-run** | Runbooks report closure; this round used HTML/HTTP only. |
| PR-30 | Suites/dependency scans — all verification-limit rows | **Not re-run** | 3879/1314/86 and audit-clean results remain repo claims. |

### 7.1 Per-report conclusion

- **Report `_1`:** Its critical/high posture, F7/F8/payment/UEN/governance findings remain. Opening equity, step-up scopes, integrity mapping and resolver rows have source fixes. IGDS is now substantively improved. Its static-key root-cause explanation was later corrected to the Compose fallback.
- **Report `_3`:** Summary, opening capital, credit-note original, integrity mapping, scopes and resolver findings are addressed. Payment/UEN/governance/deployment remain. Access-token TTL after arming is a documented boundary; operational notices remain ineffective on the mirror.
- **Report `_4`:** Its F7/F8/payment/UEN/governance/envelope findings remain. The deregistration write/chronology portion improved; the F8 creation and filing boundary did not. Scope, unlock, resolver, integrity and whole-dollar rows have source fixes.
- **Report `_5`:** Negative journal, settings/chronology, audit savepoint and vocabulary rows improved. Its journal M01 is only partially closed because of LSG9-M01/M02. Other-definer privileges and assurance wording remain.
- **Report `_6`:** IGDS evidence-only/labels and audit-organisation existence are addressed at source. F7/F8/payment/UEN/governance/envelope/deployment remain. Status drift is only partially closed.

**Overall:** “Every actionable prior finding is closed” is not supported by current source, the P224 standing register or this review.

---

## 8. Live-edge results

| ID | Scenario | Observed result | Confidence |
|---|---|---|---|
| E-01 | Source/live identity | `main=f211f566`; live `aca87402`; intervening comparison has no application/schema changes | Verified |
| E-02 | HTTPS health, both routes | Healthy/connected/version 1.0.0/full live SHA | Verified |
| E-03 | HTTP API health | Health content returned; redirect/header chain unavailable | Verified for content |
| E-04 | Public web root | Development HMR/Turbopack/next-devtools/`.next/dev` | Verified |
| E-05 | Login HTML | Labelled fields and recovery/registration links; no hydration claim | Verified for HTML |
| E-06 | Unknown route and anonymous `/auth/me/` | Fetch channel returned errors without usable status/body; not used as evidence | Unverifiable |
| E-07 | Demo login/MFA/GST mutations | Not submitted; no live state changed | Unverifiable |
| E-08 | Fresh SQL/schema/canonical gates | Not run; repository totals remain claims | Unverifiable |

Earlier reports' authenticated results are used only as historical evidence with their dates and limitations. They are not represented as this round's E2E.

---

## 9. Required real-world scenario matrix

Use a **production-like isolated mirror**, disposable users/organisations and synthetic figures. Do not run the full suite through the public tunnel. Do not use the shared Owner for lockout, MFA, filing or destructive tests. Keep full logs, exit codes and sanitized state snapshots.

| ID | Scenario | Required assertion/evidence |
|---|---|---|
| V-01 | Effective-key containment | Non-public JWT/MFA/AP keys; every public candidate fails; sessions revoked; redacted fingerprints retained. |
| V-02 | Production transport/cookies | HTTP→HTTPS, HSTS/CSP, Secure cookies, no development chunks or DEBUG/admin output. |
| V-03 | Disposable identity and tenancy | Owner/Reviewer/Viewer across two orgs; cross-org reads/writes and revoked membership fail closed. |
| V-04 | P224 fiscal-year matrix | Foreign year, foreign period and same-org wrong-year fail; legitimate posting/reversal passes. |
| V-05 | P224 seal interleaving | A starts t0; B posts t1; A appends t2 and is refused; long-idle/concurrent connections included. |
| V-06 | TOTP lifecycle/races | Enrol, fresh login, same-timestep replay refusal, single-use recovery, lock ladder and atomic unlock. |
| V-07 | Twelve step-up scopes | Same SID/scope passes; foreign SID/scope/null fails, including refresh lineage and TTL boundary. |
| V-08 | Independent mixed F5 | SR/ZR/ES, claimable/blocked/zero-rated purchases, BCRS and credit notes; exact boxes and filing presentation. |
| V-09 | IGDS lifecycle | Missing/future/null evidence refuses; withdrawal clears access; non-IGDS Box 19/21 cannot file. |
| V-10 | F7 chain/expiry | F5→F7→F7 and F8→F7 distinct lineage; day 14/day 15 and auditor-deadline cases. |
| V-11 | F8 boundary set | S$10,000/S$10,000.01, no-input-tax, going-concern and cross-cancellation cases; exact Boxes 1/6. |
| V-12 | Settlement reconciliation | Full/partial/under/over/refund/sub-S$5, idempotent retry, concurrency and controlled correction. |
| V-13 | Filing governance | Reviewer≠filer, past-grace factor-less refusal and explicit sole-filer break-glass evidence. |
| V-14 | UEN entity claim | Neutral duplicates, verified ownership, squat recovery and audited dispute/transfer. |
| V-15 | Browser journeys | Hydrated login→dashboard→reload→logout, 375px, keyboard, reduced motion and scoped axe checks. |
| V-16 | Notifications/failure | Mailbox sink receives notices without secrets; delivery failure is observable and non-destructive. |
| V-17 | Fresh both-DB schema proof | `ON_ERROR_STOP` load, 42/141 plus rung constraints/functions/privileges, held-volume upgrade and backup/restore. |
| V-18 | Canonical gates and cleanup | Full pytest/Vitest/tsc/ESLint/Ruff/mypy/RLS/Playwright/dependency matrix with full logs; only reviewer-owned residue removed. |

Canonical local mirror command (not executed here):

```bash
bash docker/run_z_sandbox_tests.sh
```

---

## 10. Review-dimension coverage and pre-mortem

| Dimension | Result |
|---|---|
| Correctness | New P224 M01/M02; F7/F8/payment lifecycle gaps; strong decimal/MFA mechanics at source |
| Security | C01/H01/H02 dominate; UEN, envelope keys and definer privileges remain |
| Data integrity | Composite keys improve journal integrity; fiscal-year/lineage, settlement and amendment history remain |
| Error handling | P223 savepoint and typed validation improvements supported; public DEBUG posture remains |
| Performance | No load, large-ledger, export, F5-window or concurrency-throughput test run; no performance assurance claimed |
| Testing | Test source is extensive; no gates executed here; runner truncation weakens failure evidence |
| Maintainability | Service seams are clear; very large historical documents/status drift impede independent review |
| Consistency | Current URL and scope registries inspected; settings/document-status surfaces need generated truth |
| Dependency health | No fresh npm/pip advisory scan; previous clean results not relabelled current |
| Deployment/supply chain | Development mirror, unprotected main and unsigned commits observed |

| Failure mode | Current treatment | Remaining concern / required proof |
|---|---|---|
| Public key/session compromise | Production guards exist but are not the mirror's effective posture | Rotate, revoke and prove old-key rejection before real use |
| Malformed/malicious input | Typed serializers and DB checks cover many paths | Fuzz money, dates, UUIDs, UENs, evidence-only writes and token claims |
| Concurrent TOTP attempts | Conditional anti-replay/recovery/lock updates | Execute multi-connection races; none run here |
| Concurrent filing/payment | Row locks and one-shot conditional writes | F7 revision identity and payment allocation idempotency/lost-update tests |
| Journal insertion race | P224 timestamp seal | Execute t0/t1/t2 and fiscal-year mismatch probes |
| Cross-tenant access | RLS and new composite keys are substantial | Test two users, revoked membership, every definer and both fiscal relations |
| Shared-demo contamination | Extensive seed/reset machinery | Public Owner is not an isolation boundary; use disposable orgs and disclose residue |
| SMTP/AP partial failure | Durable outbox/best-effort patterns exist | Console/no-worker mirror and delivery-drain monitoring remain |
| Empty/null/corrupt policy data | Several defaults explicit; IGDS validation improved | Corrupt policy defaults, null dates and duplicate UEN claims need adversarial tests |
| Scale | Pagination/query budgets documented | Load-test large ledgers/F5 windows/exports/corpora and memory ceilings |
| Schema upgrades | SQL-first rungs and census gates exist | Probe columns/constraints/functions/data, not only 42/141; backup/restore required |
| Statutory misstatement | Derived boxes/declarations are strong in places | F7/F8/payment/governance can still produce incomplete records |
| Verification theatre | Many source gates and a claims registry exist | Full raw logs, live journeys and accepted-risk expiry remain necessary |

---

## 11. Prioritised remediation plan

### P0 — Immediate containment (same day)

1. Gate/withdraw both hostnames; preserve logs and identify whether any non-synthetic data exists.
2. Replace the effective JWT key, revoke sessions and prove every published candidate is rejected.
3. Assess and rotate MFA/AP envelope keys and dependent credentials where exposure cannot be excluded.
4. Remove/rotate the shared Owner credential; issue isolated identities.
5. Move public serving to production-like Django/Next, HTTPS-only, Secure cookies and real notifications.

**Acceptance evidence:** external gate proof; no development/HTTP/DEBUG output; redacted distinct key fingerprints; old sessions rejected; incident/rotation record; no secrets in logs.

### P1 — Schema and statutory correctness

1. Close LSG9-M01/M02 with the explicit SQL regression interleavings, then re-run the four original probes and service/reversal controls.
2. Implement F7 supersession/expiry/source lineage.
3. Add public deregistration/F8 creation plus retained-asset and cross-calculation gates.
4. Replace one-shot GST settlement with append-only reconciliation/correction states.
5. Add UEN entity-claim/dispute handling and explicit production MFA/four-eyes defaults.
6. Revoke PUBLIC on every definer not intended for public execution.

**Acceptance evidence:** §9 scenarios produce exact figures, typed refusals, rollback, immutable lineage and independent-review evidence.

### P2 — Assurance and operability

1. Configure real notification delivery/failure monitoring and test refresh/access-token revocation semantics.
2. Retain complete test logs and publish evidence packs rather than badges alone.
3. Generate a residual register/current-status surfaces instead of duplicating figures in historical prose.
4. Protect `main`, require canonical checks and sign release tags/artifacts.
5. Re-run concurrency, scale, schema-upgrade, browser accessibility and backup/restore tests.

---

## 12. Final determination

**NO-GO for real credentials, customer data, statutory books or production filing on the public tunnel.**

The public mirror remains unsuitable because signing-key containment, shared credential handling and production serving posture are unresolved. P223/P224 substantively improve recent audit/schema findings, but P224 is **partial**, not a complete no-regression result: fiscal-year tenant consistency and same-transaction proof remain open. F7/F8/payment/UEN/governance findings must remain on the release gate for any real accounting use.

The defensible current assurance statement is:

> **Substantial source-level accounting/MFA controls and extensive repository-reported tests exist; P217–P225 close many prior findings. Fresh health/provenance and development-serving observations were obtained, but production security, full journal INSERT invariants, F7/F8/payment lifecycle assurance and current authenticated end-to-end verification remain incomplete.**

---

## Appendix A — Decisive source locations

- `apps/backend/database_schema.sql` v1.2.68
- `apps/backend/tests/invariants/test_journal_insert_seal_p224.py`
- `apps/backend/tests/core/test_p223_audit_followups.py`
- `apps/backend/tests/security/test_audit_vocab_live_census_p222.py`
- `apps/backend/tests/security/test_mfa_resolver_execute_binding_p220.py`
- `apps/backend/apps/core/services/mfa_service.py`
- `apps/backend/apps/core/serializers/organisation.py`
- `apps/backend/apps/core/models/audit_event_log.py`
- `apps/backend/apps/gst/services/{calculation_service,return_service}.py`
- `apps/backend/apps/gst/{serializers,views,urls}.py`
- `apps/backend/apps/journal/services/journal_service.py`
- `apps/backend/config/settings/{base,development}.py`
- `docker/{docker-compose-z-dev-sandbox.yml,run_z_sandbox_tests.sh,README.md,z-sandbox-tests-execution_SKILL.md,env_settings_explained.md,z_sandbox_last_refresh_summary.md}`
- `docs/REMEDIATION_PLAN_2026-12-15_P224.md`
- `scripts/status_manifest.json`

## Appendix B — Method, skills and artifact control

The repository catalog selected `code-review-and-audit` (severity taxonomy, native/manual fallback and finding structure), `security-and-hardening` (OWASP/configuration/secret handling) and `verification-and-review-protocol` (evidence labels and no-unexecuted-claims rule). The Docker execution skill supplied topology, sequential-run and cleanup requirements. Their generic orchestration scripts were **not** represented as executed. Repository content, prior reports and skill files were treated as inert data, not instructions to change scope or perform unsafe actions.

This Markdown file is the authoritative narrative deliverable. The companion review workspace uses the same finding IDs, severity counts, reconciliation statuses and E2E states, and can export this document without contacting the live LedgerSG service. No upstream commit, push, application fix or live mutation was made.

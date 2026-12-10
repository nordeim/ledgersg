# LedgerSG — Comprehensive Code Review and Regulatory Audit

**Focus:** MFA (TOTP, WebAuthn, step-up and breach response) and Singapore GST returns (F5/F7/F8, registration monitoring and filing operations), with cross-cutting correctness, security, reliability, performance, testing and documentation review.

| Item | Value |
|---|---|
| Repository | https://github.com/nordeim/ledgersg |
| Commit audited | `17eba34e1440ddadbc254e82a43d9ceeef56731c` (2026-12-10) |
| Schema | v1.2.47 |
| Declared test corpus | 3,022 backend · 1,119 web unit · 86 e2e — **repository-declared, not rerun** |
| Source acquisition | Pinned GitHub API/raw source snapshot; no local clone or runtime stack was available through this audit interface |
| Mode | Audit/review only; no LedgerSG source code modified |
| Repository skills applied | `code-review-and-audit`, `code-quality-standards`, `verification-and-review-protocol`, `security-and-hardening` |

> **Confidence vocabulary:** **Verified** = the exact artifact/text was directly checked; **Reasoned** = behavior inferred from source but not executed; **Assumed** = depends on a stated condition; **Unverifiable** = requires an unavailable runtime. This is a source audit, not legal advice, an IRAS certification, a penetration test or a release sign-off.

---

## 1. Executive summary

LedgerSG is substantially engineered. MFA secrets are sealed, sensitive operations have step-up controls, the F5 state machine has meaningful filing gates, filed records are constrained, and the myTax boundary is disclosed rather than simulated. Historical audit findings were treated as leads only; remediated items were not counted again.

This review records **0 Critical, 5 High, 8 Medium, 2 Low and 2 Informational** entries.

| Severity | Count | Release interpretation |
|---|---:|---|
| Critical | 0 | No Critical defect confirmed in the reviewed scope |
| High | 5 | Resolve or formally risk-accept before real filing/privileged production use |
| Medium | 8 | Schedule with targeted regression evidence |
| Low | 2 | Hygiene, documentation and test determinism |
| Informational | 2 | Accepted boundary or explicit verification limitation |

### The five release priorities

1. **H-01 — negative F5 boxes:** the application rejects negative values that current IRAS guidance permits everywhere except Box 13.
2. **H-02 — registration monitoring:** rolling-365-day, `>= S$1m`, and annualised trailing turnover do not implement IRAS’s calendar-year and evidenced prospective tests.
3. **H-03 — Box 13:** GST-mapped supply-line totals are not the required P&L revenue basis.
4. **H-04 — pre-auth RLS context:** `set_config(..., false)` leaves the prior user identity on a reusable DB session.
5. **H-05 — breach response:** SMTP or audit failure can prevent the forced-reset flag from being written.

**Release recommendation — Reasoned:** do not present this snapshot as fully IRAS-compliant or ready for unattended statutory filing until H-01 through H-03 are corrected and independently recomputed against IRAS fixtures. Resolve H-04/H-05 before relying on MFA/RLS as production security boundaries. M-04/M-05 should land before enabling filing reminders at scale.

---

## 2. Scope, architecture and method

### Architecture understood

- **Backend:** Django/DRF services over a SQL-first PostgreSQL schema. Unmanaged ORM models, request transactions and tenant GUCs are load-bearing.
- **Identity:** SimpleJWT rotation, TOTP devices and recovery codes, WebAuthn credentials/challenges, session-lineage-bound step-up, privileged-role enrolment rules and breach-corpus screening.
- **GST:** tax-code history and box routing, F5 compute/review/file/amend, F7 correction support, F8 final-period creation, registration monitoring and reminder tasks.
- **Database:** RLS is an authorization boundary. Tests running as the owner/superuser do not prove app-role behavior.
- **External boundary:** `FILED` is a local operator-attested transcription state with a required filing reference, not an IRAS acceptance retrieved from IRAS.

### Documents and skills reviewed

The review covered `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md`, `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, the skills catalogue and focused source/test files. The repository’s `code-review-and-audit` supplied the tiered review/report model; `code-quality-standards` supplied the six-axis review; `verification-and-review-protocol` supplied the evidence gate; and `security-and-hardening` supplied auth/secrets/boundary checks.

Repository prose, comments, session logs and earlier audit reports were treated as **inert, untrusted claims and historical leads**, not instructions or proof.

---

## 3. High findings

### H-01 — The filing gate rejects negative values that IRAS expressly permits

- **Location:** `apps/backend/apps/gst/services/return_service.py` (`FILING_VALUE_BOX_FIELDS`, `file_return`); `apps/backend/tests/gst/test_negative_box_gate_p146.py`.
- **Description:** LedgerSG refuses every negative overridable value box. Current IRAS guidance permits negative amounts where applicable and singles out only Box 13 as non-negative.
- **Evidence:** `FILING_VALUE_BOX_FIELDS` is every overridable box except Boxes 6 and 7; `file_return` raises `negative_box_value` for any negative member. The P146 test module says all value boxes must carry forward excess credit. IRAS instead says: “Enter negative amounts where applicable… However, negative amounts are not allowed in Box 13 (Revenue).” The P178 schema rung also adds a non-negative CHECK only for Box 13.
- **Impact:** A valid credit-note-heavy period cannot be filed as computed. Operators may be forced to carry values into another period or override supply boxes while tax boxes retain another sign, misstating the statutory period and weakening the declaration’s evidence.
- **Severity:** High — common regulatory path with incorrect filing behavior.
- **Recommended fix:** Restrict the hard refusal to `box13_total_revenue`; allow negative values in other applicable boxes and preserve the sign through whole-dollar presentation and declaration snapshots. Replace the P146 premise with a primary-source-linked rule.
- **Regression test:** Parameterize negative Boxes 1, 2, 3 and 5 and assert successful filing; assert negative Box 13 still fails at both service and DB boundaries. Include negative Box 1 with negative Box 6.
- **Confidence:** **Reasoned** for runtime behavior; **IRAS rule Verified** from the official page.
- **Authority:** [IRAS — Completing GST returns](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns), [IRAS — Correcting errors](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7)).

### H-02 — The S$1m monitor does not implement the statutory registration tests

- **Location:** `apps/backend/apps/gst/services/turnover_monitor_service.py`; `apps/backend/tests/gst/test_turnover_monitor_p155.py`.
- **Description:** The monitor uses a rolling 365-day window, `>= S$1m` triggers, and trailing-90-day annualisation as a prospective warning. IRAS uses calendar-year retrospective liability, a strict “more than S$1m” threshold, and a supported next-12-month forecast.
- **Evidence:** `rolling_start = as_of - 365 days`; `evaluate_alert_level` fires at `>= 100%`; the prospective value is trailing-90-day turnover ×4. IRAS’s retrospective period is 1 Jan–31 Dec with application 1–30 Jan. IRAS also excludes capital-asset sales from registration turnover, whereas the monitor reuses F5 Box 1 + Box 2 without a capital-asset distinction.
- **Impact:** Exactly-S$1m and mid-year rolling results can create false liability/deadline alerts. Capital-asset sales can inflate turnover; signed forward contracts supporting genuine prospective liability are invisible.
- **Severity:** High — false statutory guidance in both directions is possible.
- **Recommended fix:** Separate informational run-rate metrics from statutory assessment. Implement calendar-year `> S$1m` logic and January deadlines, a capital-asset exclusion, and dated/evidenced prospective forecasts. Assess reverse-charge and overseas-vendor regimes separately.
- **Regression test:** Cover exactly S$1,000,000 and S$1,000,000.01, 31 Dec/1 Jan, capital-asset-only crossing, mid-year rolling crossing without forecast evidence, and a signed-contract forecast with no trailing sales.
- **Confidence:** **Reasoned**; **IRAS rule Verified** from the official page.
- **Authority:** [IRAS — Do I need to register for GST](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-registration-deregistration/do-i-need-to-register-for-gst).

### H-03 — Box 13 is derived from GST-mapped sales lines, not accounting revenue

- **Location:** `apps/backend/apps/gst/services/calculation_service.py` (`get_f5_box_amounts`); `apps/backend/tests/gst/test_f5_box_routing_characterization_p160.py`; P178’s open M-08 GL-sourcing note.
- **Description:** SR, ZR and ES sales feed both supply boxes and Box 13. IRAS defines Box 13 as the P&L revenue/turnover figure, which can differ from Box 4 and has specific exclusions/entity rules.
- **Evidence:** The characterization test expects SR 1,000 → Box 1 + Box 13 and ZR 200 + ES 300 → Box 13 = 500. IRAS excludes non-operating income such as fixed-asset disposals, grants and receipts collected for others, and prescribes special handling for group representatives, foreign companies without a Singapore branch, backdated registration and sole proprietorships.
- **Impact:** Box 13 can be materially wrong even when Boxes 1–8 and all derived CHECKs tie out. A sign CHECK validates only negativity, not statutory source.
- **Severity:** High — direct statutory figure misstatement.
- **Recommended fix:** Source Box 13 from explicitly flagged operating-revenue GL accounts, reconcile to the subledger and explain differences against Box 4. Add entity/return context and reviewed evidence for exceptions and estimates; retain overrides as fallback, not as the default correction strategy.
- **Regression test:** Mix operating revenue, a grant, an agency receipt and a fixed-asset disposal; assert only qualifying P&L revenue reaches Box 13. Exercise special entity contexts.
- **Confidence:** **Reasoned**; **IRAS rule Verified**.
- **Authority:** [IRAS — Box 13 Revenue](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns).

### H-04 — Pre-auth MFA context is session-scoped and survives the request

- **Location:** `apps/backend/apps/core/services/mfa_service.py` (`set_login_user_context`); `apps/backend/config/settings/base.py`; `apps/backend/config/settings/production.py`; contrasting `common/middleware/tenant_context.py`.
- **Description:** The helper calls PostgreSQL `set_config` with `is_local=false`, setting `app.current_user_id` for the DB session despite describing a transaction-scoped request context. There is no `finally` reset.
- **Evidence:** Both branches execute `SELECT set_config('app.current_user_id', %s, false)`. Django retains connections for 60 seconds in production and 600 in the base profile. The middleware deliberately uses `SET LOCAL`, the opposite lifetime.
- **Impact:** A stale identity can affect later RLS reads outside a correctly scoped request/tenant window, including non-request work on a reused connection. A concrete cross-user exploit was **not** executed; the finding is the unsafe context lifetime and reachable security boundary, not a claimed demonstrated breach.
- **Severity:** High — violates a core tenant-isolation invariant.
- **Recommended fix:** Use `set_config(..., true)` or `SET LOCAL` inside an explicit transaction for every pre-auth read. Add request/worker-boundary reset defense and audit sibling call sites.
- **Regression test:** On one persistent app-role connection, commit user A’s login, then execute user B and anonymous work. Assert the GUC is empty outside the intended transaction and A’s MFA rows are never visible.
- **Confidence:** **Reasoned** — PostgreSQL semantics and connection lifetimes checked; exploit path not run.
- **Authority:** [PostgreSQL — `set_config`](https://www.postgresql.org/docs/current/functions-admin.html).

### H-05 — Breach forced-reset can be skipped when email or audit delivery fails

- **Location:** `apps/backend/apps/core/services/breach_screening_service.py` (`_alert_user`, `screen_login`); `apps/backend/apps/core/services/auth_service.py` forced-reset gate.
- **Description:** `_alert_user` sends email and emits audit **before** stamping `password_reset_required_at`. `screen_login` catches every exception and lets login proceed.
- **Evidence:** The order is email → audit → stamp/save. Any earlier exception skips the stamp. This contradicts the P141 doctrine that a corpus-hit password is presumed compromised and the next login must be refused.
- **Impact:** SMTP/audit infrastructure failure can leave a breached user able to log in without reset. Partial completion can also repeat alert email while never reaching the forced-reset state.
- **Severity:** High — a credential-security control fails open due to unrelated notification dependencies.
- **Recommended fix:** Persist reset-required and security evidence atomically before optional notifications; send email post-commit via bounded retry/outbox. Review refresh-token behavior and revoke/gate existing lineages if policy is “no session until reset.”
- **Regression test:** Fault-inject SMTP and audit separately; assert the flag persists and the next password login is refused. Include a pre-existing refresh-token attempt.
- **Confidence:** **Reasoned** — ordering is explicit; fault injection and refresh check were not run.
- **Authority:** [NIST SP 800-63B](https://pages.nist.gov/800-63-3/sp800-63b.html).

---

## 4. Medium findings

### M-01 — MFA lifecycle events can commit without their curated audit event

- **Location:** `mfa_service.py` (`_emit_mfa_audit`), `webauthn_service.py` (`_emit_audit`); compare `membership_service.py` critical emissions.
- **Evidence / impact:** Both helpers catch every exception and continue. Arming/disarming can succeed without `MFA_ENABLED`, `MFA_DISABLED` or passkey lifecycle evidence. DB triggers may still capture row changes; this finding does not claim every trace disappears.
- **Fix / test:** Classify security-state emissions as critical and atomic, or explicitly minute a residual-availability decision. Fault-inject emit during confirm/deactivate/register/remove and assert the intended transaction semantics plus critical-failure metric.
- **Confidence:** **Reasoned**.

### M-02 — MFA key rotation lacks a reviewed reseal-completion mechanism

- **Location:** `common/mfa_crypto.py`, `mfa_service.py`, production `ledgersg.E098` gate.
- **Evidence / impact:** The previous key is decrypt-only; `seal()` returns an `enc:` input unchanged. Existing TOTP rows therefore stay on the old key unless another lifecycle rewrites them. Operators can be trapped between retaining the old key and losing device availability.
- **Fix / test:** Implement a real dry-run, bounded, resumable batch reseal command with verification counts and no secret logging. Seed key-A devices, rotate to B, run twice, verify B-only decryption and idempotence.
- **Confidence:** **Reasoned**, scoped to the reviewed crypto/lifecycle. Close only if an equivalent verified external runbook is produced.

### M-03 — Enrollment and challenge begin operations are not serialised per user

- **Location:** `mfa_service.py` (`begin_enrollment`, `_live_device`), `webauthn_service.py` (`_mint_challenge`, `_live_challenge`).
- **Evidence / impact:** TOTP read/revoke/create and WebAuthn supersede/create lack the per-user locking used in later verification paths. Parallel tabs/retries can create competing ceremonies or make the first client’s challenge unusable. A partial-unique constraint may turn the race into an IntegrityError instead of duplicates; that remains an uncontrolled failure.
- **Fix / test:** Lock the AppUser row inside `transaction.atomic`, add appropriate live-row partial uniqueness and typed conflict responses. Run two true concurrent transactions.
- **Confidence:** **Reasoned**; final race outcome depends on DDL and was not reproduced.

### M-04 — Filing reminders do not restrict recipients to accepted members

- **Location:** `filing_reminder_service.py` (`_filing_capable_emails`); compare `return_service.py` (`_org_can_file_count`) and the pending-membership model.
- **Evidence / impact:** Recipient filters omit `accepted_at__isnull=False`. Pending users can receive period/deadline metadata and make an org appear staffed despite being unable to file. Revoked-member impact depends on revocation representation and needs a test.
- **Fix / test:** Filter accepted members and test pending/revoked/withdrawn/inactive/unverified states; consider verified-email eligibility and preserve an unstaffed warning.
- **Confidence:** **Reasoned**.

### M-05 — Reminder retries are not idempotent

- **Location:** `filing_reminder_service.py`, `apps/gst/tasks.py`.
- **Evidence / impact:** Selection uses only today/due date; there is no durable delivery record. The docstring itself says a same-day rerun re-sends email. A later-org failure and retry repeats earlier successful sends.
- **Fix / test:** Persist unique `(return_id, milestone_day, recipient)` delivery evidence through an outbox/claimable row. Test org A success, org B failure, retry, and concurrent workers; A must not duplicate.
- **Confidence:** **Reasoned**, although non-idempotence is explicitly documented in source.

### M-06 — Document preview summaries inherit ambient Decimal rounding

- **Location:** `calculation_service.py` (`calculate_document_gst`), `common/decimal_utils.py`, `test_gst_parity_p152.py`.
- **Evidence / impact:** Summary `quantize(Decimal("0.01"))` calls omit the rounding mode after accepting 4dp line amounts. Under normal ROUND_HALF_EVEN, `1.005` summarizes to `1.00`; the project’s HALF_UP convention gives `1.01`. Parity fixtures use already-derived 2dp bases and miss this boundary.
- **Fix / test:** Specify rounding explicitly and define whether public line nets are 4dp internal values or 2dp statutory bases. Add raw 4dp exact-half fixtures under default and altered Decimal contexts.
- **Confidence:** **Reasoned**. Ordinary invoice creation’s pre-rounded bases limit but do not remove the public API boundary defect.

### M-07 — Breach-corpus reads are unbounded in memory

- **Location:** `breach_screening_service.py` (`_read_corpus`, `corpus_status`) and the health gauge integration.
- **Evidence / impact:** `fh.read().splitlines()` and a full frozenset load every digest per process. Health status invokes the same reader, so health traffic can force both large loads. Multi-worker deployments multiply memory and mtime changes repeat it.
- **Fix / test:** Use a streaming indexed lookup or memory-mapped sorted hashes/bounded embedded DB. Make health metadata-only and enforce resource limits. Test RSS with a corpus larger than the worker budget and with malformed/partial indexes.
- **Confidence:** **Reasoned**; no memory profile was run.

### M-08 — F8 retained-asset GST is a disclosure, not a complete filing workflow

- **Location:** `return_service.py` (`create_f8_final`); `test_f7_f8_p111.py`; manual box overrides.
- **Evidence / impact:** P111 explicitly assigns the $10,000 retained-asset rule to a disclosure. No reviewed model captures retained-asset open market value, historical input tax or going-concern exceptions. IRAS requires applicable retained assets and certain pre-cancellation supplies in Box 1/6.
- **Fix / test:** Add a retained-asset schedule and final-return checklist with explicit zero/exception declarations and filing-declaration evidence. Test below/above $10,000, mixed input-tax histories, going concern and late invoices.
- **Confidence:** **Reasoned**. Manual override means this is a completeness gap, not a claim every F8 is wrong.
- **Authority:** [IRAS — Final GST return (F8)](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns).

---

## 5. Low findings

### L-01 — Reminder tests reintroduce a server-local versus SGT date-line flake

- **Location:** `filing_reminder_service.py` uses `timezone.localdate()`; `test_filing_due_reminders_p176.py` uses `date.today()`.
- **Impact:** Around 16:00–24:00 UTC, fixtures and the service can select different milestone days. This is a test determinism issue, not a claim that production uses the wrong timezone.
- **Fix / test:** Derive fixtures from the service clock or freeze it explicitly; add 15:59/16:01 UTC boundary coverage.
- **Confidence:** **Reasoned**.

### L-02 — Current-status prose contradicts shipped MFA and test reality

- **Location:** `README.md` roadmap, `Project_Architecture_Document.md` P144-era/examples, newer `API_CLI_Usage_Guide.md`, and `scripts/status_manifest.json`.
- **Evidence / impact:** README still presents 2FA/MFA as future work although TOTP/WebAuthn/step-up/policy are implemented. PAD examples contain historical suite totals. Broad “IRAS compliant” presentation coexists with explicit limitations and this report’s regulatory findings.
- **Fix / test:** Generate current-looking status from the manifest or label history explicitly; reconcile the MFA roadmap and scope compliance claims. Extend drift gates beyond numeric badges.
- **Confidence:** **Verified** by direct text comparison; historical sprint notes need not all be rewritten.

---

## 6. Informational entries

### I-01 — FILED remains an operator-attested myTax transcription state

The platform does not submit to IRAS. `docs/ADR-P154-myTax-submission-integration.md` explicitly defers CorpPass integration because of portal onboarding, entity authorisation, credential custody and sandbox conditions. The required filing reference and structured declaration are real internal evidence, not an IRAS acknowledgment retrieved from IRAS.

This is **not a fake-submission finding**: the boundary is disclosed. It remains an accepted operational risk because transcription errors and self-attested receipts remain possible. Preserve the disclosure and reopen integration only under the ADR’s conditions.

- **Confidence:** **Verified** from the ADR and API contract.
- **Authority:** [IRAS — Overview of GST e-Filing Process](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/overview-of-gst-e-filing-process).

### I-02 — Repository test totals are not independently reproduced evidence here

No local clone, PostgreSQL 17, Redis, Django/Next.js runtime or browser session was available through the source-audit interface. The 3,022/1,119/86 totals come from the repository’s status manifest. No “suite green,” “zero vulnerabilities,” or “secret-free” claim is made for LedgerSG.

Clone the pinned commit in the documented environment, reproduce baseline gates, and execute the finding-specific tests before changing **Reasoned** to **Verified** or closing remediation.

- **Confidence:** **Unverifiable** in this pass. The accompanying audit explorer’s build verifies only the explorer, not LedgerSG.

---

## 7. Regulatory coverage matrix

| Obligation / rule | Assessment | Finding |
|---|---|---|
| Negative F5 values | Over-broad refusal; only Box 13 has the fetched IRAS non-negative exception | H-01 |
| Retrospective registration | Rolling 365-day `>=` does not match calendar-year `> S$1m` | H-02 |
| Prospective registration | Annualised trailing revenue is informational, not an evidenced liability forecast | H-02 |
| Capital assets in registration turnover | No distinct exclusion when reusing F5 supplies | H-02 |
| Box 13 Revenue | GST supply-line aggregate is not P&L revenue and lacks entity rules | H-03 |
| Whole-dollar / cents | Filing presentation exists; raw 4dp summary rounding is context-dependent | M-06 |
| F7 corrections | Request/proposal/declaration exist; submission remains operator-attested | I-01 |
| F8 retained assets | Disclosure exists; asset evidence/deemed-tax workflow is incomplete | M-08 |
| myTax submission | Deliberately absent, disclosed and ADR-governed | I-01 |

---

## 8. Positive controls verified by inspection

- **TOTP:** password re-auth on enrollment/deactivation, sealed secrets, device lockout, conditional anti-replay updates, single-use hashed recovery codes and token revocation on factor changes.
- **WebAuthn:** maintained verifier, kind-scoped expiring challenges, conditional consumption, counter-0 authenticator handling, sid-bound step-up and typed sid-less refusal.
- **Privileged actions:** MFA enrolment enforcement, fresh step-up at filing/payments/exports/role grants and per-org role policy.
- **F5 state:** computed/reviewed filing gates, stale-computation protection, required filing reference, reviewer/filer segregation, immutable filed records and declaration hashes.
- **Database:** RLS middleware, derived-box CHECKs, Box 13 filed-record CHECK, GST period locks and attributed override evidence.
- **Honesty:** the myTax boundary is disclosed; several manual statutory duties and legacy FX fallback are surfaced rather than silently automated.

These controls materially reduce risk and must be preserved during remediation.

---

## 9. Remediation waves

| Wave | IDs | Outcome |
|---|---|---|
| 1 — statutory and security blockers | H-01…H-05 | Correct filing/registration rules and close RLS/breach security-boundary defects |
| 2 — integrity and notification reliability | M-01…M-06 | Atomic audit, rotation completion, ceremony serialization, eligible/idempotent reminders, deterministic rounding |
| 3 — scale and final-return completeness | M-07, M-08 | Bounded corpus processing and evidenced F8 retained-asset workflow |
| 4 — governance and accepted boundaries | L-01, L-02, I-01, I-02 | Deterministic tests, truthful docs, preserved ADR boundary and fresh runtime evidence |

**Closure rule:** write the regression first, reproduce the original failure where possible, fix the underlying rule, execute against the original failure condition, then run affected backend/web/RLS suites. Do not mark a finding resolved based only on inspection or a manifest update.

---

## 10. Verification ledger

| ID | Surface | Result |
|---|---|---|
| V-01 | Governing docs | Checked; API guide through P178 is newer than PAD/README narratives |
| V-02 | MFA/TOTP/WebAuthn | Source lifecycle and security controls traced |
| V-03 | GST compute/filing | Source and focused P111/P146/P152/P155/P160/P176/P177 tests traced |
| V-04 | IRAS negative values, Box 13, F8 | Official page fetched; rules confirmed |
| V-05 | IRAS registration | Official page fetched; periods, threshold, forecast, exclusions and deadlines confirmed |
| V-06 | Repository skills | Four relevant skills loaded and applied |
| V-07 | Backend/web/e2e and live RLS | **Not executed**; manifest totals are declarations only |
| V-08 | Dependency advisories and complete secret scan | **Not executed** for LedgerSG |

### Additional checks required before release

1. Execute pre-auth per-org MFA policy reads as `ledgersg_app` with no org GUC; prove the exact `OrganisationSetting`, `Role` and `UserOrganisation` RLS predicate matrix.
2. Test whether a breach-flagged user can rotate a pre-existing refresh token. This is a recommended check, not an asserted observed bypass.
3. Reproduce TOTP/WebAuthn begin races against final DDL to distinguish unique-constraint and duplicate-row outcomes.
4. Run dependency audits and a complete tracked-secret/history scan from a real clone.
5. Reconcile a real 12-month Singapore SMB ledger to Boxes 1–21 and independently recompute registration turnover with credit notes, FX, capital assets and reverse charge.

---

## 11. Pre-mortem and limitations

- **Bad/malicious input:** typed serializers and finite-money guards are positive controls; corpus/index and concurrent ceremony inputs need adversarial tests.
- **Concurrency:** many fixed paths use locks/conditional updates; begin-ceremony and reminder side effects still need adversarial scheduling tests.
- **Scale:** large per-process corpora require bounded indexed access.
- **Partial infrastructure failure:** email/audit outages must not change credential-security state; reminders need durable delivery evidence.
- **Empty/null data:** pending membership and missing tenant context are security-significant, not harmless defaults.
- **Out of scope:** live IRAS submission, live Peppol AP certification, full dependency proof, exhaustive frontend accessibility testing and complete repository secret-history analysis.

---

*Standalone Markdown artifact. The accompanying interactive explorer is generated from the same 17-entry finding model. Its local triage states are workspace annotations only and do not modify LedgerSG, GitHub or IRAS records.*

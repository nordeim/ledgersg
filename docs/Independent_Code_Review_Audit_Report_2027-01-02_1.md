# LedgerSG — Independent Code Review & Audit Validation Report

**Date:** 2027-01-02 · **Repo:** `nordeim/ledgersg` @ `0cc26c03` (HEAD, 2027-01-02 03:53 +0800) · **Schema rung:** v1.2.109 · **CHANGELOG:** 3.166.0 (P345)
**Live services:** `https://ledgersg.jesspete.shop` (web) · `https://ledgersg-api.jesspete.shop` (API) — the intentional dev/demo mirror behind a Cloudflare Tunnel
**Auditor:** independent review session (z.ai coding specialist), read-only on the repository

---

## 1. Executive summary

**Verdict:** No regression was found in the most critical component (`apps/backend/database_schema.sql`): the 14,544-line file loads cleanly into a real PostgreSQL 17.12 with `ON_ERROR_STOP`, reproduces the repo's own census exactly (48 domain objects / 158 RLS policies, 27-rung ladder 1.2.83→1.2.109, 0 PUBLIC-executable SECURITY DEFINER functions), and the v1.2.109 trigger arms behave as designed when exercised with direct SQL (9 of 10 checks; the tenth was a vacuous fixture on my side). The GST F5/F7 lifecycle, filing immutability, the zero-activity lifecycle and the browser login/reload/logout journeys all pass against the live mirror.

**The two reported harness failures are harness defects, not product regressions** — but investigating them surfaced genuine product/compliance gaps in the InvoiceNow coverage ledger and the F5 form model (F-02, F-04, F-05, GSTA-01, GSTA-02, GSTA-05) and several deployment-posture gaps (F-06…F-11). My provisional deadline finding (F-03) was withdrawn after the delegated GST audit verified the code's rule against the current IRAS guide.

| Severity | Count | IDs (this report's own findings) |
|---|---|---|
| Critical | 0 | — |
| High | 1 | F-01 (harness: a check that can never pass) |
| Medium | 4 | F-02, F-04, F-05, F-06 |
| Low | 6 | F-07, F-08, F-09, F-10, F-11, F-12 |
| Informational | 3 | F-13, F-14, F-15 |
| Withdrawn | 1 | F-03 (see Section 6) |

Delegated audits (Section 9), reported as their authors stated them: **GST return engine** — 2 High (`GSTA-01` box labels 10–21 follow the pre-revision IRAS form; `GSTA-02` Regulation 34 classification is disclosure-only and overstates Box 7), 4 Medium, 4 Low, 2 Informational. **MFA** — 0 Critical / High / Medium, 7 Low, 4 Informational (`MFAA-01`–`MFAA-11`). **Prior-report findings** (Section 8) — of 222 rows: 67 resolved-verified, 11 partially resolved, 21 still present (all registered by the repo), 95 registered/deferred, 2 not reproduced, 6 never dispositioned.

**All four delegated deep-dives returned** and are summarised in Sections 8 and 9: the MFA implementation audit (11 findings, none above Low), the GST return engine audit (12 findings incl. 2 High, verified against IRAS sources), and two ledgers re-checking every finding of the ten prior audit reports at source (222 rows). Their full evidence files are delivered alongside this report; their verdicts are reported as the delegates stated them.

---

## 2. Scope and method

**Mode:** Audit / Review (no code changed in the repository). Precedence followed the repo's standing instructions: `skills/` used only as methodology, the z_sandbox dev/demo posture (DEBUG on, dev secrets, demo password) treated as intentional, Django 6.1 upgrade skipped, z-mirror not rebuilt.

**Method:** the repo's `thermo-nuclear-review` (diff-focused, trace end-to-end, never present unfinished research), `code-review-checklist` (12-category scan) and `webapp-testing` (discover → map → scan → test) skills. Every claim is tagged **Verified** (executed/observed), **Reasoned** (from code, not executed) or **Assumed**.

**Environment actually used:** PostgreSQL 17.12 provisioned rootless via the repo's own `docs/setup_pg_z.sh` (Debian 17.12-0+deb13u1, `pg_trgm` present); Python 3.12 stdlib harnesses run with `python3 -I`; Playwright 1.57 / Chromium 1200 for the browser probe; `curl` for HTTP header probes.

---

## 3. Live end-to-end results (executed 2027-01-01 22:07–22:20 UTC)

| Harness | Result | Evidence file |
|---|---|---|
| `apps/web/audit_live_api.py` | **42 passed / 2 failed / 44** — byte-identical to the reported run (same two failures) | `docs/audit_evidence_2027-01-02_1/live_api_run1.txt` |
| `apps/web/audit_zero_filing.py` | **20 passed / 0 failed / 20** | `docs/audit_evidence_2027-01-02_1/zero_filing_run1.txt` |
| `apps/web/audit-browser-probe.mjs` (390×844 viewport) | **8/8 checks pass, 0 uncaught page errors, 0 fatal** | `docs/audit_evidence_2027-01-02_1/browser_probe_run1.json` |
| Diagnostic coverage probe (my harness, same payloads as the repo harness) | completed, cleaned up (org deleted 204, default restored, logged out) | `docs/audit_evidence_2027-01-02_1/probe_live_coverage.json` |
| `GET /health/` and `GET /api/v1/health/` | 200, `status: healthy`, `database: connected` | Section 7 |

What the passing legs prove live: demo login; HS256 token signed with the published runner key (mirror fact); MFA status read; synthetic org creation and soft-delete cleanup; fiscal-calendar derivation from the most recent closed period (Dec 2026); mixed F5 box arithmetic matching independent expectations (Box 1 1,900.00 · Box 2 500.00 · Box 3 300.00 · Box 4 2,700.00 · Box 5 700.00 · Box 6 171.00 · Box 7 57.15 · Box 8 113.85 · Box 13 2,300.00); the 87 % standard-method apportionment (residual 45.00 → 39.15); the below-direct Box 7 review override (57.15 → 10.00) posting a controlled reduction to GL 1600 (−8.00, GL 1600 = 10.00); F5 filing preserving the computed snapshot and review evidence; F7 request → compute → review (12.00) → file, supersession evidence surviving a fresh read, GL 1600 = 12.00; `return_filed_immutable` typed refusal with `details`; the zero-activity F5 → F7 lifecycle with `no_entry_to_reverse`; login → dashboard → reload-preserves-session → reports → invoices → logout → no resurrection.

Browser console observations (not failures): a CSP report for `https://static.cloudflareinsights.com/beacon.min.js` (Cloudflare injects its Web Analytics beacon at the edge; the app's `script-src` does not allow it — F-07), and four `401`s on `/api/v1/auth/me/` consistent with the anonymous login-page boot and the post-logout refetch.

---

## 4. Root cause of the two harness failures — Verified

Both failures come from the InvoiceNow coverage read `GET /api/v1/{org}/peppol/invoice-now-coverage/?limit=20` and both reproduce identically.

### 4.1 `FAIL pre-mandate InvoiceNow rows currently marked overdue {"overdue_row_count": 0}`

**Root cause — a wrong response key, and a wrong expectation.**

- The coverage row serializer emits the status under **`submission_status`** (`apps/backend/apps/peppol/services/coverage_service.py:1876`, present since P249, commit `fcc551e7`, 2026-12-18). The harness reads **`row.get("status")`** (`apps/web/audit_live_api.py:314`), a key the row has never carried — so the filter can never match. `git log -S` shows the harness has only ever read `"status"`.
- Even with the correct key the check would still fail: the live rows answer `submission_status: "REVIEW_REQUIRED"`, not `OVERDUE_NEVER_SUBMITTED`, because both synthetic documents classify as `MIXED_REVIEW_REQUIRED` (see 4.2 and F-04), and the ledger excludes review rows from the pending/overdue totals (`totals: {review_required: 2, overdue: 0, never_submitted: 0}`).
- Live evidence: `coverage_A_row_keys` = `channel, components, counterparty_name, counterparty_uen, deadline, document_date, document_ref, document_type, effective_deadline, evidence_ref, exclusion_reason, gst_amount, id, net_amount, submission_status, submitted_at, supply_type` — no `status` key (`docs/audit_evidence_2027-01-02_1/probe_live_coverage.json`).

### 4.2 `FAIL reverse-charge coverage excluded {"matching_rows": 0}`

**Root cause — the harness's expectation contradicts the P330 design doctrine.**

- The harness's purchase invoice mixes three lines: `TX` 200.00, `TX-RE` 100.00 and the reverse-charge code `RS` 400.00 (`audit_live_api.py:256-261`). In `_supply_type` (`coverage_service.py:376-424`) the two taxed lines contribute the `SR` family, the RC line adds the `RC` marker, and `len(families) > 1` returns **`MIXED_REVIEW_REQUIRED`**. Only a *pure* reverse-charge document (every non-deposit line an RC line) falls through to `OUT_OF_SCOPE` with the "Reverse charge transaction — IRAS excludes reverse charge transactions…" reason (`coverage_service.py:417-424`, `470-475`). The docstring states this explicitly: "an RC line beside another family reads MIXED_REVIEW_REQUIRED … while a pure-RC document falls through to the OUT_OF_SCOPE arm".
- Live evidence: `BILL-00001` (INWARD) → `supply_type: MIXED_REVIEW_REQUIRED`, `components: [{SR, 300.0000, 27.0000}]`, `exclusion_reason: null`.
- The harness was added on 2027-01-01 (`a929db27`), *after* the P330 doctrine (2026-12-29/30), so this is a mis-specified expectation rather than a regression.

### 4.3 Harness hygiene defects (F-09)

- `audit_live_api.py` **exits 0 with two failures** (`SUMMARY … "failed": 2` then `exit=0`) — a CI gate watching the exit code would pass.
- The BCRS assertion `BCRS deposit excluded from coverage net amount` is **silently skipped** because it is gated on account `2510` existing (`if deposit_liability:`); on the live mirror a fresh org's `?is_active=true` chart of accounts has no `2510` (see F-05), so that leg has never executed on the mirror.
- The step labelled `create January F5 period` actually creates the **December 2026** period (`period_start: 2026-12-01`) — a stale label.
- Each run leaves a soft-deleted `ZZ-AUDIT-*` organisation on the demo account; the demo user now belongs to 6 organisations, 4 of them audit tombstones (F-12).

---

## 5. Schema review — `apps/backend/database_schema.sql` (the critical component)

### 5.1 Recent commits reviewed at diff level (P325 → P338, rungs v1.2.103 → v1.2.109)

| Commit | Wave | Change | Regression assessment |
|---|---|---|---|
| `02244603` | P325 | populated-upgrade chain completion | additive applier chain; no DDL regression seen |
| `c065c89d` | P331 | v1.2.107 — `audit.append_event` re-created with `RECOVERY_CODE_USED` in the auth-shape whitelist | function-body rung; census-blind; verified live (50 unmerged vocabulary words) |
| `8d722733` | P332 | v1.2.108 — `chk_igds_evidence` VALIDATED + `audit.event_log` INSERT grant revoked; populated-database reload guard | NOTICE `P332: audit.event_log INSERT revoked from ledgersg_app` observed on load; append-only posture holds |
| `0f6a1843` | P334 | drill/applier tail | no DDL |
| `caa709f8` | P336 | **v1.2.109** — six moves (see 5.2) | **no regression** (5.2–5.3) |
| `9eeae455` | P336 cont. | rung brought to family standard | header/ordering only |
| `26e0579e` | P337 | relabel 1.2.90/1.2.91 ledger rows `fresh-boot` | data fix only |
| `2b280a0a` | P338 | scopes that relabel below the fresh-boot seed anchor so the held-volume applier path excludes it | comment-only diff; the provenance reasoning is sound |

### 5.2 The v1.2.109 rung, item by item (Verified by load + direct SQL unless noted)

- **(a) `email_outbox_kind_check` widened** by `MFA_ENABLED`, `MFA_PASSKEY_ADDED` — `DROP CONSTRAINT IF EXISTS` + `ADD CONSTRAINT`; widening cannot reject existing rows. Live CHECK text confirmed on the scratch DB.
- **(b) `ALTER DEFAULT PRIVILEGES IN SCHEMA audit REVOKE INSERT ON TABLES FROM ledgersg_app`** — affects only future tables created by the loading role; the existing table's INSERT was already revoked at P332. Correct and inert on a fresh load.
- **(c) `gst.prevent_filed_return_mutation` — FILED→AMENDED arm** now requires the notes to grow by a literal prefix, `OLD.filing_declaration <@ NEW.filing_declaration` (JSONB containment) and **every other column byte-identical** except `status`/`notes`/`filing_declaration`/`updated_at`. I traced the only writer — the F7 supersession stamp at `apps/backend/apps/gst/services/return_service.py:3284-3324` — which sets exactly `status`, appends to `notes`, appends to `filing_declaration` **only when it is already non-NULL**, then `save()`. The service's write shape therefore satisfies the new arm; the live F7 leg passed (`F7 supersedes source F5 as AMENDED`). Direct SQL: sanctioned transition **ACCEPT**; declaration rewrite **REFUSE**; extra column change (`revision_no`) **REFUSE**; notes shrink **REFUSE**.
- **(d) `core.claim_webauthn_credential`** resolves the live (`revoked_at IS NULL`) row first, falls back to any row, then pins `app.current_user_id`; `SECURITY DEFINER`, `search_path = core, pg_temp`. No issue found (Reasoned).
- **(e) `gst.prevent_snapshot_rewrite`** (`trg_return_snapshot_immutable`, BEFORE UPDATE) — snapshot may change only when `computed_at` also changes. Direct SQL on a DRAFT row: snapshot-only change **REFUSE**; snapshot + `computed_at` **ACCEPT**. The live compute/review/file legs passed, so the service does not rewrite the snapshot outside the compute statement.
- **(f)** ledger relabel — data only.

### 5.3 Real load on PostgreSQL 17.12 (`docs/audit_evidence_2027-01-02_1/schema_load.json`, `docs/audit_evidence_2027-01-02_1/schema_trigger_tests.json`)

| Probe | Result |
|---|---|
| Whole-file load, `ON_ERROR_STOP=1` | **rc 0, zero errors** (no recurrence of the P221 merged-comma class) |
| Domain objects (`core,coa,gst,journal,invoicing,banking,audit`, excl. `auth_%`) | **48** (47 tables + 1 view) — matches the repo census |
| RLS policies | **158** — matches |
| RLS-enabled tables / tables without RLS | 43 / 4 — the four are the documented globals `core.app_user`, `core.currency`, `coa.account_type`, `coa.account_sub_type` |
| PUBLIC-executable SECURITY DEFINER functions | **0** |
| Triggers / functions in domain schemas | 83 / 39 |
| Rung ladder | 27 rows, 27 distinct, **1.2.83 → 1.2.109 contiguous**, latest 1.2.109 |
| `chk_event_log_action` vocabulary | 50 words, 0 merged |
| Trigger semantics (10 direct-SQL checks) | **9 behave as designed**; T5 (NULL→value declaration introduction) was a vacuous fixture — the fixture row already had a declaration, so `UPDATE 0` — **not exercised** |

**Conclusion for the critical component:** no regression found. One untested corner remains — the FILED→AMENDED transition on a legacy row whose `filing_declaration` is NULL (the service deliberately stamps nothing in that case, so the DB arm is never reached; Reasoned).

---

## 6. InvoiceNow coverage ledger — product findings behind the harness noise

Live rows from the diagnostic probe (synthetic org, documents dated 2026-12-01, F5 due 2027-01-31, read on 2027-01-02 SGT):

```
BILL-00001 INWARD  MIXED_REVIEW_REQUIRED  net 700.0000  deadline 2027-01-31  submission_status REVIEW_REQUIRED
INV-00001 OUTWARD MIXED_REVIEW_REQUIRED  net 2300.0000 deadline 2027-01-31  submission_status REVIEW_REQUIRED
totals: submitted 0 · declared 0 · pending 0 · overdue 0 · excluded 0 · never_submitted 0 · review_required 2
activation: ap_configured false · c5_activation_verified false
```

### F-03 — Coverage deadline drops the "30 days from invoice date" arm · **WITHDRAWN**

> **Withdrawn.** I raised this on the premise that IRAS requires transmission "within 30 days of the invoice date or by the GST return due date, whichever is earlier". The delegated GST audit read the current IRAS InvoiceNow guide (2nd edition, 9 March 2026; extracts in `docs/audit_evidence_2027-01-02_1/iras_sources/SOURCES.md`) and reports that it contains **no "30 days from invoice date" arm** — the code's earlier-of-filing-date-and-due-date rule is correct (`GSTA-11`). The observation below stands as fact; the defect claim does not. What remains wrong is the harness's expectation that the rows be overdue.

- **Location:** `coverage_service.py:147-179` `_coverage_deadline`.
- **Evidence:** pre-filing the function returns `gst_return.filing_due_date` only; post-filing `min(filed_at, filing_due_date)`. The P263 change removed `min(doc.due_date, filing_due_date)` because a customer *payment term* is not an arm of the rule — but it did not substitute the invoice-date arm. Live: a 2026-12-01 invoice reads `deadline 2027-01-31`.
- **Impact:** if the IRAS rule is "transmit within 30 days of the invoice date or by the GST return due date, whichever is earlier" (as the repo's own P263 docstring and the harness author both assume), the ledger understates lateness by up to one filing period for monthly filers (longer for quarterly filers) and never marks a never-transmitted invoice overdue until the F5 due date. I did **not** re-verify the wording on iras.gov.sg in this session — confirm before changing code.
- **Fix:** compute `min(document_date + 30 days, filing_due_date)` (and `min(filed_at, …)` post-filing), store it on the row, add a RED-first test with a Dec-1 invoice.

### F-04 — Ordinary mixed-tax invoices are parked in `REVIEW_REQUIRED` and never surface as overdue · Medium · Verified (live) / Reasoned (design intent)
- **Location:** `coverage_service.py:336-435` `_supply_type` (P280 doctrine: 2+ families → `MIXED_REVIEW_REQUIRED`), `_row_status`/`_status_and_effective` (review rows excluded from the compliant/overdue denominators).
- **Evidence:** the perfectly normal sales invoice `SR 1,500 + ZR 500 + ES 300` reads `MIXED_REVIEW_REQUIRED / REVIEW_REQUIRED`; `overdue` and `never_submitted` both 0.
- **Impact:** a business whose invoices commonly mix standard-rated, zero-rated and exempt lines gets no `OVERDUE_NEVER_SUBMITTED` signal for them until an operator resolves each row; the "honest read" is honest about the gap but the headline totals read clean. This is a documented design choice (the operator resolves ambiguity), so I class it as a compliance-observability gap rather than a bug.
- **Recommendation:** either count review rows past their deadline in a dedicated `review_overdue` total, or classify by the dominant/taxable family for the deadline signal while keeping the review marker for composition.

### F-05 — Fresh organisation's active chart of accounts lacks `2510 Deposits Received` (and the GST control accounts are absent from the list) · Medium · Verified (live) / cause not isolated
- **Evidence:** `GET /accounts/?is_active=true` on a brand-new GST-registered org returns 65 accounts whose 2xxx codes are only `2000` and `2700`; no `2100/2110/2200…2510/2520/2600/2610`; `1600` is also absent from the list although the trial balance reports GL 1600 = 10.00 after F5 filing. `database_schema.sql:4968-4982` seeds `2510` per organisation, so the account exists but is either inactive or filtered by the list query — not isolated in this session.
- **Impact:** the harness's BCRS leg is silently skipped; `payment_service.py:1677` posts unallocated payment remainders to `deposit_code = "2510"`, and the BCRS deposit toggle needs a liability account — the behaviour when the account is inactive was not verified.
- **Fix:** make the harness fail loudly when `2510` is missing; decide whether the GST/deposit accounts should be `is_active` in a new org's list; add a truth test.

### F-02 — Harness expectation vs design for mixed reverse-charge documents · Medium · Verified
See 4.2. Resolution is a harness change (use a pure-RC document, or assert `MIXED_REVIEW_REQUIRED` with the `RC` marker), unless the owner decides a mixed document carrying RC lines should carry the statutory exclusion reason on its row — a product decision.

### F-16 — Reverse-charge box treatment · To verify (regulatory) · Verified (code behaviour) / regulatory basis unconfirmed
The live F5 includes the RC imported-service value (400.00) in **Box 1** (1,900 = 1,500 + 400) and **Box 5** (700 = 200 + 100 + 400), adds 36.00 to both Box 6 and Box 7, leaves Box 13 unchanged and excludes the 400 from the apportionment numerator/denominator; the `RS` code has `f5_tax_box 7` and no `f5_supply_box`. **Resolved by the delegated GST audit (`GSTA-11`):** it verified the reverse-charge boxes, the apportionment formula and rounding and the S$40,000 De Minimis as correct against IRAS, with one nuance — the seeded `RS` code is non-claimable and rides the residual pool, so "Box 7 += 36 before apportionment" holds only for `RS-AT`. Treat as Reasoned (the delegate's reading of the IRAS sources, not mine). The separate, larger labelling problem is `GSTA-01`.

---

## 7. Live deployment, Docker and transport posture

**Provenance (Verified from the repo's own record, not from the service):** the live mirror does not self-identify. `/health/` answers `version: "1.0.0"` (the `ledgersg-api` package version in `apps/backend/pyproject.toml:3`, not the CHANGELOG 3.166.0 or schema 1.2.109) and carries no `build_sha`. The committed transcript `docker/z-dev-sandbox-verify.md` records a rebuild with `ledgersg_dev` and `test_ledgersg_dev` both stamped `1.2.109 @ 2027-01-01 18:54 UTC`, census 48/158 on both, a 27-rung ladder, sanity 10/10 and 4/4 healthy containers — about three hours before the user's failing run (21:41 UTC). That transcript is the only evidence the mirror is at the current rung; my live results are consistent with it.

**How the services are exposed (from the docker docs):** `docker/docker-compose-z-dev-sandbox.yml` runs four containers (`z_sandbox_db` PostgreSQL 17-trixie, `_redis`, `_api` on the development settings with `runserver`, `_web` on the Next dev server), ports bound to 127.0.0.1 only, a Cloudflare Tunnel routing `ledgersg.jesspete.shop → :3000` and `ledgersg-api.jesspete.shop → :8000` (confirmed live: `server: cloudflare`, `cf-ray … HKG`). The newest commits (`8a09d421`, `32639c57`, `84e6c622`, `0cc26c03`) add a second helper family (`docker/z-dev-sandbox.sh`, `z-dev-sandbox-verify.sh/.env/.md`, `down-z-dev-sandbox.sh`, `README-z-dev-sandbox.md`) that is not described in the five docker docs the task listed.

| ID | Finding | Severity | Status |
|---|---|---|---|
| **F-06** | The committed `docker/z-dev-sandbox.env` omits the P193 knobs `Z_SANDBOX_BUILD_SHA`, `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_TRUSTED_PROXIES`, `Z_SANDBOX_WEBAUTHN_RP_ID/_ORIGIN`. Consequences observed live: the **ungated full health body** (`audit_emit`, `breach_corpus`) is public and `build_sha` is absent. Consequence reasoned, not probed: with the localhost RP-ID defaults, **passkeys are dead on the public hostname** (AGENTS.md P193 note). | Medium | Verified (health) / Reasoned (WebAuthn) |
| **F-07** | API responses carry **`content-security-policy-report-only`** (not enforcing) and **no `Strict-Transport-Security`** header; the web app's CSP is violated by the **Cloudflare-injected `static.cloudflareinsights.com` beacon** (console error in the browser probe). The report-only CSP is the documented dev posture; the edge-injected third-party script on a financial application and the missing HSTS are deployment decisions worth revisiting before any real data. | Low | Verified |
| **F-08** | `breach_corpus.password.loaded: false`, `email.loaded: false` on the live mirror — breached-password/email screening is inert (the runner arms the corpus only for its test leg). Acceptable for the demo mirror; must be on in any real deployment. | Low | Verified |
| **F-09** | Harness hygiene: exit 0 on failures, silently skipped BCRS leg, stale "January" label (Section 4.3). | Low | Verified |
| **F-10** | Unknown `/api/v1/*` paths return Django's **HTML technical 404 page** (`<title>Page not found at …</title>`) instead of the JSON `{error:{code,message,details}}` envelope — the API namespace is inconsistent for routing misses (and confirms DEBUG on). | Low | Verified |
| **F-11** | Version truth: the public `version` field is the stale package version `1.0.0`; nothing public ties the service to CHANGELOG 3.166.0 / schema 1.2.109. | Low | Verified |
| **F-12** | Each harness run leaves a soft-deleted `ZZ-AUDIT-*` org on the shared demo account (6 orgs listed, 4 tombstones). Consider a hard-purge path for `NOT-IRAS` synthetic orgs or a dedicated audit account. | Low | Verified |
| **F-14** | `docker/z-dev-sandbox-verify.md` is a pasted assistant chat transcript (incl. host paths `/home/pete/…`, `/home/project/Ledger-SG`) committed as verification docs; `README-z-dev-sandbox.md` says to keep the env file out of git "it contains the dev secrets" while `z-dev-sandbox.env` **is** committed. I scanned both committed env files: only the documented dev values (`ledgersg_secret_to_change`, the published runner key, `CHANGE_ME_IN_PRODUCTION`, the dev Redis password) — **no tunnel token or non-dev secret found**. | Informational | Verified |
| **F-13** | As `ledgersg_app` with **no tenant GUC set**, four tables return rows: `core.role` (5 system roles), `gst.tax_code` (37 master codes), `core.schema_rung_history` (27) — the documented globals — and **`audit.event_log` (45 rows)** via the policy `org_id IS NULL AND core.current_org_id() IS NULL` (`rls_select_event_log`). This is the P64 "pre-org LOGIN/LOGOUT" shape; the NULL-org rows are readable by any app-role session. | Informational | Verified |
| **F-15** | The tax-code list API does not expose `is_reverse_charge` (every code read `null` live although the server honours the flag — the RC box arithmetic is correct). The UI cannot identify RC codes from the list endpoint. | Informational | Verified (read) / Reasoned (UI impact) |

---

## 8. Previous audit findings — resolution status (delegated verification, returned)

The ten reports (`…2026-12-29_1/_2/_5`, `…2026-12-30_1/_2/_3/_4`, `…2026-12-31_1/_2`, `…2027-01-01_1`, ≈4,170 lines) were split into two verification ledgers and delegated with instructions to extract every finding ID, locate the repo's disposition in the P339–P345 plans' validation ledgers/§3 registers, and independently re-verify every FIXED and every High/Critical row at source. **Both ledgers were written** (`docs/audit_evidence_2027-01-02_1/prior_findings_setA.md`, `docs/audit_evidence_2027-01-02_1/prior_findings_setB.md`). Counts (rows; one ID may split into sub-rows where it bundles several causes; the reports' informational assurance notes are excluded):

| Report | Rows | Resolved-verified | Resolved-partial | Not resolved | Registered / deferred | Not reproduced | No disposition |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-12-30_4 | 34 | 10 | 1 | 6 | 11 | 0 | 0 |
| 2026-12-30_2 | 24 | 5 | 1 | 6 | 8 | 0 | 0 |
| 2026-12-30_1 | 26 | 8 | 0 | 5 | 9 | 0 | 1 |
| 2026-12-29_5 | 19 | 6 | 1 | 2 | 6 | 0 | 0 |
| 2026-12-29_2 | 20 | 5 | 1 | 1 | 8 | 0 | 2 |
| 2026-12-31_2 | 22 | 2 | 0 | 1 | 17 | 0 | 2 |
| 2026-12-31_1 | 35 | 16 | 3 | 0 | 14 | 2 | 0 |
| 2026-12-30_3 | 27 | 11 | 1 | 0 | 15 | 0 | 0 |
| 2026-12-29_1 | 13 | 4 | 3 | 0 | 6 | 0 | 0 |
| 2027-01-01_1 (its 2 own findings) | 2 | 0 | 0 | 0 | 1 | 0 | 1 |
| **Total** | **222** | **67** | **11** | **21** | **95** | **2** | **6** |

Reading: about a third of the prior rows are verified fixed at source; the largest block (95) is explicitly registered or deferred by the repo rather than fixed; 21 are still present in code (every one registered); 6 were never dispositioned.

**Still present at HEAD (all registered by the repo):** the F5 form-version / 2027 SCTP fields (H-03 across the 12-30 reports; 12-29_5 H-05); the InvoiceNow cohort engine (H-04 — no organisation-level evaluator in `coverage_service.py`, the same gap as `GSTA-05`); the InvoiceNow tax-point clock (H-05 / 12-29_2 H-02 — membership still keys on `tax_point_date`, `coverage_service.py:497-511`); the filed-GL/settlement reconciliation (H-06 — `file_return` still swallows apportionment failures as `posting_error`, `return_service.py:3238, 3254`); the part-payment tax point (M-04 / M-01 / M-03 — any earlier payment moves the whole document's tax point, `payment_service.py:811-813`); the SQL twin `gst.compute_f5_return` (still `+ INTERVAL '1 month'`, `database_schema.sql:2520`, no posting-type filter on the reverse-charge block `:2918-2926`; deferred to a v1.2.110 rung that has not landed in five waves); and **12-31_2 H-02** — `config/settings/service.py:65` runs only the length/prefix `SECRET_KEY` check and has no `TRUSTED_PROXIES` gate (both exist only in `production.py:96-135`), so the `service` profile that `apps/backend/docker-compose.yml:66` boots accepts the repo-published dev key; the verifier judges P340's filing of it as a mirror-posture row "by instruction" to be a mis-classification that no wave will pick up.

**Partially resolved:** the restore/replay path still tolerates role and FK errors (`|| true`, NOT VALID re-attachment — H-07, OPS-01); the populated-upgrade drill still starts at v1.2.102 and probes only two RESTRICT families; the InvoiceNow reverse-charge and BCRS exclusions are fixed but the cohort engine is absent; the filed-period 409 is present but the displaced-supply indicator is not built.

**Orphaned — raised by a report, never dispositioned anywhere:** `_cors_allows` compares `netloc` case-sensitively (`_same_site.py:93`; 12-30_1 L-03b / 12-31_2 L-05); React `act(...)` warnings in three report test files (12-29_2 L-03b; vitest not re-run); the finding-deletion commits remain in history (12-29_2 M-01b); `z_sandbox_pg_complete_database_recovery.py:467` tolerates `database ".*" already exists` for any database name (2027-01-01_1 N-02); residual CASCADE on non-org child FKs (12-31_2 M-05); masking `REDIS_URL`/`CELERY_*` in exception reports (12-31_2 C-01, second ask); `docs/AUDIT_INDEX.md` rows 109/111/112/113 have an empty "Consumed by" cell. The newest report (2027-01-01_1) was dispositioned by P340 only (N-01 registered, N-02 never mentioned); P342–P345 carry only the blanket register.

**Regression risk on schema rungs:** every rung v1.2.103→v1.2.109 has an applier in `THE_CHAIN` and at least one `tests/security/` gate (v1.2.109: `test_p336_schema_rung_p336.py`, 12 rows). **Not done by the verifiers:** commit-signing status (`git log --format=%G?`) not re-run; no test suite executed. These are the delegates' verdicts as reported; I have not re-opened each cited line. The repo's own record (P339 commit message, CHANGELOG 3.160.0) states MFA-03, GST-11, MFA-09 and L-07 were fixed and MFA-06, GST-03/04/05/09/10, L-03, M-07/M-08 registered, with DOC-01 and the "override_divergence is dead" claim not reproduced — those statements are **unverified by me**.

---

## 9. MFA and GST return deep-dives (delegated audits, returned)

**MFA — delegated audit completed (`docs/audit_evidence_2027-01-02_1/audit_mfa.md`; 0 Critical / 0 High / 0 Medium / 7 Low / 4 Informational).** The full report carries the per-finding evidence (file:line, snippet, fix, confidence) and a "what is solid" paragraph for the paths the auditor found correct. Findings, renumbered `MFAA-nn` here so they do not collide with the prior reports' `MFA-nn` IDs:
- **MFAA-01 (Low)** — an un-peppered recovery-code mint is accepted at runtime; only the next boot gate (E100) refuses it.
- **MFAA-02 (Low)** — the passwordless *begin* response is not fully indistinguishable: the allow-list size and real credential IDs are disclosed.
- **MFAA-03 (Low)** — a `totp_code` containing a lone UTF-16 surrogate raises `UnicodeEncodeError` (HTTP 500) and skips failure accounting, so the attempt earns no lockout credit.
- **MFAA-04 (Low)** — `confirm_enrollment` discards the `_record_success` rowcount; the row lock lives in its own atomic block.
- **MFAA-05 (Low — the auditor's most important)** — the 14-day `mfa_enrolment_deadline` grace window read by `_gate_privileged_enrolment` is renewed whenever an org manager re-saves the MFA policy, so two factor-less managers can keep re-issuing each other's grace indefinitely; `REQUIRE_FILING_MFA=True` (the safe production default) gates only filing, F7 amend and GST payment — payments, exports, role grants, org deactivation, GST registration, bank details and coverage corrections stay reachable to a factor-less privileged actor inside the window.
- **MFAA-06 (Low)** — `is_active` is not re-checked at passkey *finish* or on refresh-token rotation.
- **MFAA-07 (Low, hygiene)** — no CHECK constraints on the MFA tables; DELETE protection relies on GRANT/REVOKE rung ordering.
- **MFAA-08 / 09 / 10 / 11 (Informational)** — concurrency-serialisation claims are pinned by source-regex gates rather than executed parallelism; the `deactivate` docstring's "ONE factor per user" is inaccurate (TOTP + passkey coexist); a password holder can force-burn the recovery set and force an operator unlock; non-lifecycle MFA audit rows (consume, step-up, lock) ride the fail-open emission leg.

These are the delegated auditor's verdicts as reported by it; I did not independently re-open each cited line, so treat them as **Reasoned** pending triage. Verified by me directly: `GET /api/v1/auth/mfa/` answers 200 with `enabled/pending/recovery_codes_remaining`; the v1.2.109 `core.claim_webauthn_credential` resolves the live credential first and pins the user GUC; the audit vocabulary carries `MFA_ENABLED`, `MFA_PASSKEY_ADDED` and `RECOVERY_CODE_USED` unmerged. Passkey RP-ID binding on the public hostname remains unverified (F-06).

**GST returns — delegated audit completed (`docs/audit_evidence_2027-01-02_1/audit_gst.md`, with the IRAS source citations it relied on in `docs/audit_evidence_2027-01-02_1/iras_sources/SOURCES.md`; 0 Critical / 2 High / 4 Medium / 4 Low / 2 Informational).** Renumbered `GSTA-nn` here to avoid colliding with the prior reports' `GST-nn` IDs:
- **GSTA-01 (High — the auditor's most important)** — boxes 10–21 are labelled with the numbering from *before* IRAS revised the GST return in late 2026: reverse charge is now Box 12 and revenue Box 11 on the revised form, and a reviewer section was added. A filer keying figures into myTax by box number reports them in the wrong boxes, and the hashed filing declaration is keyed to the old names. The effective date of the revised form was not found in the sources read.
- **GSTA-02 (High)** — Regulation 34 business classification is disclosure-only; the compute still applies the regulation-33 numerator and overstates Box 7 for those businesses.
- **GSTA-03 (Medium)** — the De Minimis rule is never applied to the computed Box 7, and the longer-period adjustment proposal covers only calendar-quarter filers. (The IRAS threshold is an average of S$40,000 per month; my brief's S$20,000 was wrong.)
- **GSTA-04 (Medium)** — mixed-tax documents become `REVIEW_REQUIRED` and are excluded from the pending/overdue totals (the same gap as F-04).
- **GSTA-05 (Medium)** — no per-organisation InvoiceNow mandate start date; rows turn overdue on the F5 deadline regardless of phase (the repo's registered H-04).
- **GSTA-06 (Medium)** — apportionment GL postings are swallowed on failure with no retry and have no DB-level uniqueness.
- **GSTA-07 (Low)** — boxes other than 6 and 7 are carried to cents; the form requires whole dollars.
- **GSTA-08 (Low)** — the coverage GET without `?return_id=` targets the latest open return, which may not be the document's period.
- **GSTA-09 (Low)** — `is_reverse_charge` and `is_residual_input_tax` are not exposed in the tax-code API serializers (the same gap as F-15).
- **GSTA-10 (Low)** — error-handling inventory: broad excepts; the period-lock check sits outside its atomic block; no float arithmetic found.
- **GSTA-11 (Informational)** — verified correct against IRAS: the reverse-charge boxes, the apportionment formula and rounding, the S$40,000 De Minimis, the filing due date, the InvoiceNow deadline, immutability and the F7 lifecycle.
- **GSTA-12 (Informational)** — the seeded tax codes look right for IRAS 2026; the Box 5/Box 7 mapping of `ZP`, `ME`, `EP` and `OP` was not checked.

Not finished by that audit: whether the F5 filing gate blocks on `REVIEW_REQUIRED` coverage rows; the GST (General) Regulations text on sso.agc.gov.sg was unreachable, so regulation numbers come from the IRAS guides' own citations. Verified by me directly on the live mirror and by direct SQL: the F5 box arithmetic, apportionment, below-direct override → GL 1600, filing snapshot, F7 supersession/reversal, immutability refusals and the zero-activity lifecycle behave as documented, and the v1.2.109 DB guards behave as designed.

---

## 10. Verification ledger

| Checked | How | Result |
|---|---|---|
| Repo identity | `git log -1` | HEAD `0cc26c03`, 1605 commits, clean tree |
| `audit_live_api.py` | executed against live API | 42/2/44, both failures reproduced, exit 0 |
| `audit_zero_filing.py` | executed | 20/20 |
| `audit-browser-probe.mjs` | executed (Playwright 1.57/Chromium 1200) | 8/8, 0 page errors |
| Coverage response shape | diagnostic probe, same payloads | key is `submission_status`; both docs `MIXED_REVIEW_REQUIRED`; deadline 2027-01-31 |
| Coverage classifier | code read `coverage_service.py:206-435` + live rows | mixed RC → `MIXED_REVIEW_REQUIRED` by design |
| Coverage deadline | code read `coverage_service.py:147-179` + live | F5 due date only |
| Fresh-org chart of accounts | live `GET /accounts/?is_active=true` | no `2510`, no `1600` in list; GL 1600 posted |
| Schema load | real PG 17.12, `ON_ERROR_STOP` | rc 0, 0 errors |
| Schema census | `information_schema`/`pg_policies`/`pg_class` | 48 / 158 / 43+4 / 0 public definers / ladder 1.2.83→1.2.109 |
| v1.2.109 trigger arms | 10 direct-SQL checks | 9 as designed, 1 vacuous (T5) |
| Supersession write shape | `return_service.py:3284-3324` | only `status`/`notes`/`filing_declaration` |
| Health endpoint | `curl -i` | 200; full body ungated; no `build_sha`; no HSTS; CSP report-only; breach corpus unloaded |
| Committed env files | read + secret scan | dev values only |
| Prior-report findings (ten reports) | delegated — returned | 222 rows: 67 verified / 11 partial / 21 present / 95 registered / 2 not reproduced / 6 undispositioned — `docs/audit_evidence_2027-01-02_1/prior_findings_setA.md`, `…setB.md` |
| MFA implementation audit | delegated — returned | 11 findings (0 / 0 / 0 / 7 / 4) — `docs/audit_evidence_2027-01-02_1/audit_mfa.md` |
| GST return engine audit | delegated — returned | 12 findings (0 / 2 / 4 / 4 / 2) — `docs/audit_evidence_2027-01-02_1/audit_gst.md` + `docs/audit_evidence_2027-01-02_1/iras_sources/SOURCES.md` |

---

## 11. Recommended next steps (ordered)

1. **Fix the harness** (`apps/web/audit_live_api.py`): read `submission_status`; make the RC check use a pure-RC document or assert the `MIXED_REVIEW_REQUIRED` doctrine; fail loudly (non-zero exit) when `2510` is missing; relabel the December period step. Re-run both harnesses.
2. **Confirm the IRAS InvoiceNow deadline rule** on iras.gov.sg and, if the 30-day arm applies, fix `_coverage_deadline` test-first (F-03).
3. **Decide the mixed-invoice policy** for the coverage ledger (F-04) and whether the 1.2.109 `REVIEW_REQUIRED` parking should surface in the dashboard.
4. **Re-apply the P193 knobs** in `docker/z-dev-sandbox.env` (`Z_SANDBOX_BUILD_SHA`, `Z_SANDBOX_HEALTH_DETAIL_TOKEN`, `Z_SANDBOX_TRUSTED_PROXIES`, WebAuthn RP ID/origin) and rebuild so the mirror self-identifies and passkeys work (F-06).
5. **Triage the MFA audit's two actionable rows** — `MFAA-05` (the renewable factor-less grace window) and `MFAA-03` (surrogate input causing a 500 that skips failure accounting) — then the remainder of `docs/audit_evidence_2027-01-02_1/audit_mfa.md`.
6. **Triage the GST audit's two High rows first** — `GSTA-01` (box labels 10–21 follow the pre-revision IRAS form; confirm the revised form's effective date, then relabel test-first) and `GSTA-02` (Regulation 34 must change the Box 7 numerator, not just disclose) — then re-classify the `service`-profile key/proxy gate (12-31_2 H-02) and disposition the six orphaned prior-report rows.
7. Lower priority: JSON 404 envelope for `/api/*` routing misses (F-10); a public version/build field (F-11); HSTS + Cloudflare beacon decision (F-07); audit-org hygiene (F-12); expose `is_reverse_charge` in the tax-code serializer (F-15).

---

## 12. Artefacts

- `docs/audit_evidence_2027-01-02_1/live_api_run1.txt`, `docs/audit_evidence_2027-01-02_1/zero_filing_run1.txt` — full harness output
- `docs/audit_evidence_2027-01-02_1/browser_probe_run1.json` — browser probe result incl. console events
- `docs/audit_evidence_2027-01-02_1/probe_live_coverage.json` — diagnostic coverage probe (rows, keys, accounts, tax codes, returns)
- `docs/audit_evidence_2027-01-02_1/schema_load.json` — schema load result and census
- `docs/audit_evidence_2027-01-02_1/schema_trigger_tests.json` — the 10 direct-SQL trigger checks
- `docs/audit_evidence_2027-01-02_1/audit_mfa.md` — the delegated MFA implementation audit (full findings)
- `docs/audit_evidence_2027-01-02_1/audit_gst.md` + `docs/audit_evidence_2027-01-02_1/iras_sources/SOURCES.md` — the delegated GST audit and the IRAS source citations it relied on
- `docs/audit_evidence_2027-01-02_1/prior_findings_setA.md`, `docs/audit_evidence_2027-01-02_1/prior_findings_setB.md` — the prior-report resolution ledgers
- `docs/audit_evidence_2027-01-02_1/probe_live_coverage.py`, `docs/audit_evidence_2027-01-02_1/load_schema_scratch.py`, `docs/audit_evidence_2027-01-02_1/schema_trigger_tests.py`, `docs/audit_evidence_2027-01-02_1/audit-browser-probe.mjs` — the harnesses that produced the above (copies; the repository was not modified)

*Confidence legend: **Verified** = executed and observed; **Reasoned** = logical inference from code; **Assumed** = stated assumption.*

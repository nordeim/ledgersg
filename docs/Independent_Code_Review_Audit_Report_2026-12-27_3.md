# LedgerSG: Code Review, Regulatory Audit, E2E Validation and Prior-Round Reconciliation

**Date:** 2026-12-27  
**Baseline:** `nordeim/ledgersg` `main` at `0d4bfbee` (schema v1.2.103)  
**Live targets:** `https://ledgersg.jesspete.shop/`, `https://ledgersg-api.jesspete.shop/`  
**Mode:** audit only. No application code was changed, and nothing was committed or pushed.

**Confidence labels:** **Verified** = executed or observed by me. **Reasoned** = inferred from source. **Assumed** = rests on a stated assumption. **Unverifiable** = could not be checked from here.

---

## 1. Summary

### Verdict: NO-GO for production or real taxpayer data

The schema is in good shape and the core MFA controls work. The blockers are a live signing key that is published in the repository, open credential and recovery-runbook issues, and GST/InvoiceNow correctness defects. One of those, a ledger double-posting, is not in the recent audit reports.

| Severity | Count | IDs |
|---|---|---|
| Critical | 3 | C-01 to C-03 |
| High | 5 | H-01 to H-05 |
| Medium | 5 | M-01 to M-05 |
| Low | 8 | L-01 to L-08 |
| Informational | 4 | I-01 to I-04 |

### New in this round
I found no mention of these in a keyword search of the recent reports.

| ID | Finding | How shown |
|---|---|---|
| **H-01** | Filing an F7 posts the GST apportionment journal a second time | Live and local test |
| **M-01** | The filer can change boxes after a second person has reviewed the return | Local test |
| **M-02** | Reverse-charge input tax is silently dropped in a period with no supplies | Live |
| **M-03** | The web UI cannot request an F7 | Source search |
| **L-01** | A fresh database lacks the `1.2.102` rung-ledger row | PostgreSQL 17 |

### Do these first
1. Take the public hosts behind an access gate. Rotate the signing, encryption and recovery keys, and the demo password (C-01).
2. Revoke the historically committed Docker token and session credentials (C-02).
3. Withdraw or rewrite the restore runbook (C-03).
4. Fix the F7 double-posting and repair affected ledgers (H-01).

---

## 2. Scope, method and limits

**Executed**
- Loaded `database_schema.sql` on PostgreSQL 17, and upgraded a v1.2.101 database with the shipped rung scripts.
- Ran the backend and frontend test suites, the frontend typecheck, lint and production build, and npm and Python dependency audits.
- Wrote targeted reproductions against the service layer.
- Ran live API scenarios, a headless Chromium pass at 1280×850 and 375×812 with axe, and a local MFA lifecycle.

**Read**
- The GST filing, amendment and apportionment paths, the MFA core paths, the tenant middleware, the exception handling, the recent schema diff, and the restore runbook.
- The two 2026-12-27 reports closely. The other seven by their headings and relevant sections.

**Limits**
- The six core documents total about 2.1 MB. I did **not** read them in full. I used headers, opening sections and searches of `AGENTS.md` and `Project_Architecture_Document.md`, and the code as the source of truth. I did not meaningfully review `CLAUDE.md`, `README.md`, `docs/DEPLOYMENT.md` or `API_CLI_Usage_Guide.md`, so documentation accuracy is **not audited**.
- This is not a line-by-line review of the whole codebase. Banking, invoicing, PDPA and Peppol transport were not reviewed beyond what the tests and scenarios touched.
- Of the `skills/` folder and catalogue I listed the files but did not load or apply any skill. The review followed the severity and evidence rules given in the engagement brief.
- Regulatory points are engineering observations, not tax or legal advice.

---

## 3. Findings

### Critical

#### C-01: The live API signs JWTs with a key published in the repository
- **Location:** `docker/run_z_sandbox_tests.sh:73` (fallback value); `config/settings/base.py:391` (`SIGNING_KEY`). The same literal also appears in the refresh summary, the denylist and its test, and earlier reports.
- **Evidence:** I computed HMAC-SHA256 offline over my own freshly issued demo token. Of about 2,460 repository-derived candidate strings, exactly one matched: the 64-character runner fallback. No token was forged or sent.
- **Impact:** anyone who has read the repository can sign tokens. Accepted tokens also need valid identity, `tv` and `sid` claims, which limits but does not remove the risk. I did not test forgery.
- **Why the existing fix does not help:** the production denylist includes this string, but the public host runs the development profile.
- **Fix:** remove the fallback and fail closed if unset. Inject a new runtime-only secret, rotate the other keys, and revoke all sessions.
- **Confidence:** Verified (key match); Reasoned (exploitability).

#### C-02: Historically committed registry and session credentials
- **Location:** git history, including `4862665f` and `455f286e`.
- **Evidence:** the current tree has 0 matches for the Docker token pattern. History still matches. I did not test validity and saw no proof of revocation.
- **Impact:** image supply-chain compromise or session replay if anything is still valid.
- **Fix:** revoke and rotate, inspect registry and access logs, record the outcome, then consider history cleanup. Add push-time secret scanning.
- **Confidence:** Verified (history match); Unverifiable (current validity).

#### C-03: The restore runbook can drop live databases without a restored copy
- **Location:** `docs/z_sandbox_db_backup_RESTORE_RUNBOOK.md`.
- **Evidence:**
  1. Step 2 first replays the **unmodified** dump, with original names, against the live server.
  2. With `ON_ERROR_STOP=1`, a `pg_dumpall` replay on an existing cluster aborts at `role "ledgersg" already exists` (exit 3, reproduced on my scratch cluster). The text says role errors are tolerated and replay continues.
  3. The two `sed` expressions chain. `test_ledgersg_dev` becomes `test_ledgersg_dev_restore_restore` (reproduced).
  4. Step 4 runs `dropdb` on both live databases, then renames names that may not exist.
- **Impact:** an operator pasting the block, which has no `set -e`, can lose both live databases.
- **Fix:** restore into an isolated new cluster. Verify data and catalogue there, then cut over. Never drop before verification.
- **Confidence:** Verified (steps 2 and 3); Reasoned (end-to-end loss; I did not run the destructive sequence).

### High

#### H-01 (new): Filing an F7 double-posts the input-tax apportionment journal
- **Location:** `apps/gst/services/return_service.py`, the F7 supersession block in `file_return` (about lines 2730–2775). `reverse_apportionment_adjustment` is called only from `amend_return` (about line 2960).
- **Description:** filing an F7 marks the source F5 `AMENDED` and posts a new apportionment journal for the F7. The source journal is never reversed.
- **Evidence (live, throwaway organisation, Q1 2026):**

| Step | Box 7 in force | Ledger 1600 net | Live apportionment journals |
|---|---|---|---|
| F5 filed | 27.00 | 27.00 | 1 × 9.00 |
| F7 requested and filed | 27.00 | **36.00** | **2 × 9.00** |

  Local test: 23.49 became 28.98. Control case, `amend` and then F7: 23.49 and 23.49, correct.
- **Impact:** input tax is overstated and expense understated, once more for each further F7 revision. It affects organisations with residual input tax (`TX-RE`, `RS`). The filed box figures are not changed. The general ledger is.
- **Severity note:** this is silent ledger corruption. I rate it High, not Critical, because the web UI cannot request an F7 today (M-03), so only API users reach it. Fix it before adding that UI.
- **Fix:**
  - In the supersession block, reverse the source's journal inside the filing transaction.
  - Share the amendment path's period-lock override helper. Watch the dating: the F7 itself now covers `period_end`, so reverse before saving it as `FILED`, or choose a date that is open.
  - Disclose a failed reversal. Today the helper returns `None` on refusal.
  - Add a test that ledger 1600 equals Box 7 after F5 → F7 → F7. The existing P310 reconciliation gate does not cover this path.
- **Find affected data:**

```sql
SELECT e.org_id, r.id AS superseded_return, e.id AS live_entry
FROM journal.entry e
JOIN gst.return r ON r.id = e.source_id AND r.org_id = e.org_id
WHERE e.source_type = 'GST_APPORTIONMENT'
  AND r.status = 'AMENDED' AND NOT e.is_reversed;
```
  The query parses and runs on the v1.2.103 schema. Review each row before posting reversals.
- **Confidence:** Verified.

#### H-02: The public mirror is a development deployment
- **Evidence (live):**
  - A 404 page shows `DEBUG = True` and the URLconf, and `/admin/login/` answers 200.
  - The web host serves HMR and Turbopack assets, and CSP allows `unsafe-eval`.
  - The `refresh_token` and `session_hint` cookies lack `Secure`. `session_hint` is scoped to `.jesspete.shop`.
  - Plain HTTP `/health/` answers 200.
  - Passkey `rpId` is `localhost`, so passkeys cannot work on the public host.
  - Both breach corpora report `loaded: false`, and no build SHA is published.
  - The demo Owner has no MFA, and its password is in the repository.
  - Development settings do not require MFA to file (`REQUIRE_FILING_MFA` defaults to false outside production).
- **Fix:** production settings and builds, HTTPS only with HSTS and Secure cookies, correct WebAuthn origin, admin off or gated, and an access gate in front meanwhile.
- **Confidence:** Verified (observations); Reasoned (filing without MFA on this host, from the settings default).

#### H-03: InvoiceNow period membership follows the F5 tax point
- **Location:** `apps/peppol/services/coverage_service.py` (about lines 399–415, 685, 760, 828).
- **Description:** coverage selects by `tax_point_date`, else document date. IRAS dates InvoiceNow transactions by invoice issue date, posting date, or the supplier's invoice date.
- **Impact:** documents whose tax point differs from those dates can land in the wrong period and get the wrong overdue status.
- **Fix:** a separate InvoiceNow transaction date per direction, with cross-period tests.
- **Confidence:** Reasoned (source and IRAS guidance; I did not create an early-payment case).

#### H-04: InvoiceNow has no mandate cohort or transaction exclusions
- **Evidence (live):** an inward imported-service `RS` bill (400.00 net, 36.00 GST) appeared as `STANDARD_RATED`, `OVERDUE_NEVER_SUBMITTED`, with no exclusion reason. The organisation was registered in 2025, so it is not an obvious early-phase registrant.
- **Regulation:** [IRAS](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement) says reverse-charge transactions need not be submitted. Phases for existing registrants run from April 2028 to April 2031. Overseas entities and reverse-charge-only registrants are excluded.
- **Impact:** false overdue figures and unreliable "all clear" status.
- **Related:** `ME` is grouped with zero-rated codes (`coverage_service.py:250`). A tax owner should confirm that mapping.
- **Fix:** effective-dated mandate cohort, entity and transaction exclusions, and an "unknown, review" state.
- **Confidence:** Verified (behaviour); guidance checked on the IRAS page via search.

#### H-05: The ORM deletes statutory evidence that the database protects
- **Location:** `apps/core/models/threshold_snapshot.py:81` and sibling models.
- **Evidence:** `Organisation.delete()` on an organisation with one threshold snapshot succeeded and left 0 rows, although the foreign key is `ON DELETE RESTRICT`. Django deletes children first, so the restriction never fires.
- **Wider pattern:** the ORM says `CASCADE` where the database says `RESTRICT` for `ThresholdSnapshot`, `BankTransaction`, `Payment` and `JournalEntry` organisation keys. I reproduced deletion only for `ThresholdSnapshot`. Other rules or triggers may block the other three.
- **Exposure:** the public API only soft-deactivates (verified: `DELETE` returned 204 and the organisation became inactive). This is a privileged or internal path.
- **Fix:** `on_delete=models.PROTECT` on all four, plus an automated test comparing ORM `on_delete` with `pg_constraint`.
- **Confidence:** Verified.

### Medium

#### M-01 (new): Box overrides bypass the second-person review
- **Location:** `file_return`, the override branch (`if boxes and status != "REVIEWED"`).
- **Evidence:** user A reviewed the return (Box 6 = 90.00, Box 8 = 66.51). User B then filed with Box 6 = 0.00 and a text reason. It filed, with Box 8 = −23.49.
- **Impact:** the reviewer never sees the figures actually filed, which defeats segregation of duties. An override trail is recorded, so this is detectable afterwards.
- **Fix:** store overrides before review, have the review attest a hash of the final boxes, and refuse different figures at filing.
- **Confidence:** Verified.

#### M-02 (new): Reverse-charge input tax vanishes when a period has no supplies
- **Location:** `GSTCalculationService.compute_apportionment` (returns 0 when total ≤ 0).
- **Evidence (live, Q2 2026):** the only transaction was the `RS` imported service. Output tax was 36.00, Box 7 was **0**, `residual_input_tax` 36.00, `recovery_rate` null, `warnings` `[]`.
- **Impact:** net GST can be overstated by the full residual amount, with no prompt to the user. This applies to all residual codes.
- **Fix:** do not treat "no basis" as 0% recovery without saying so. Block or require an explicit decision, using a tax-approved basis such as a longer-period rate.
- **Confidence:** Verified (behaviour); **the correct statutory treatment needs a tax adviser's confirmation.**

#### M-03 (new): The web UI cannot complete the GST correction or final-return flows
- **Evidence:** `apps/web/src` has no caller for `request-f7`, `extend-f7-deadline`, `declare-final` or `retained-assets`. It has an F7 *proposal* view, and file, review and amend actions.
- **Impact:** a user can amend a filed return in the UI but cannot then request the F7 there. F8 users cannot declare retained assets, which filing requires.
- **Also:** some API errors tell users to `POST /api/v1/...`.
- **Fix:** add these flows, after H-01 is fixed.
- **Confidence:** Verified (source search); not exercised in the browser.

#### M-04: Test and release assurance depend on the environment
- **Evidence:** 2 tests fail on harness premises even with a CI-like setup (one requires `DB_NAME`, one assumes `psql` is missing). The populated-upgrade drill is narrower than a full data and role check.
- **Fix:** make both tests self-contained. Extend the drill with data preservation and app-role negative probes.
- **Confidence:** Verified (failures); Reasoned (drill coverage, carried from the 12-27 reports).

#### M-05: Repository governance closure is unproven
- Branch protection could not be checked (GitHub API rate limit). Earlier reports record direct commits to `main` and findings removed from reports.
- **Fix:** protect `main`, require checks, keep findings append-only.
- **Confidence:** Unverifiable here; carried.

### Low

| ID | Finding and evidence | Fix | Confidence |
|---|---|---|---|
| L-01 (new) | The block commented "v1.2.102 fresh-boot seed" inserts `1.2.103`. A fresh ledger has no `1.2.102`; an upgraded one does. | Insert the `1.2.102` row and test ledger equality | Verified |
| L-02 | axe: `label-content-name-mismatch` (organisation switcher and another button on Settings; "serious", WCAG 2.5.3) and `heading-order` | Include visible text in accessible names; fix heading levels | Verified |
| L-03 | Many organisation foreign keys still `CASCADE` (for example break-glass, breach log, consent records) | Classify statutory or operational per key | Verified |
| L-04 | The demo login has duplicate "Demo Tenant Two" organisations and many inactive audit leftovers, some now mine | Reset demo data | Verified |
| L-05 | CSP blocks the Cloudflare Insights beacon, a console error on every page | Disable Insights, or allow it after review | Verified |
| L-06 | `pillow 13.0.0` (via WeasyPrint): CVE-2026-137940. Search results show no fixed release on PyPI. I found no app use of `ImageMath`. | Upgrade when 13.1.0 ships | Verified (audit); Reasoned (exposure) |
| L-07 | Older rung scripts keep a hardcoded `/home/z/...` `psql` path and era-specific census checks | Retire or parameterise | Verified (path); carried (census) |
| L-08 | Default DB, app-role and Redis passwords in the runner; two different "demo passwords" documented | Require explicit secrets; document one source | Verified |

### Informational
- **I-01:** local `FILED`, `iras_confirmation` and `is_configured` are not IRAS or Peppol receipts. The API says so; keep the UI equally clear.
- **I-02:** `wrap_response` and the typed-exception handler return errors without rolling back the request transaction. The MFA lockout counter relies on this. Any service that writes and then raises a typed error needs its own `atomic()` block. I did not sweep all services (Reasoned).
- **I-03:** the F8 retained-asset check hard-codes 9%. Derive the rate from the tax point.
- **I-04:** the dashboard threshold card uses rolling 12-month sales, labelled `rolling_sales_non_statutory`. The statutory monitor is separate.

---

## 4. `database_schema.sql`: regression review

**Verdict: no schema regression found. One ledger-seed defect (L-01).**

**Recent changes (`4862665f` to HEAD)**

| Change | Assessment |
|---|---|
| v1.2.102: `GST_APPORTIONMENT` added to `journal.entry.source_type` | Superset change, idempotent. The service around it has H-01. |
| v1.2.103: `threshold_snapshot` and `bank_transaction` organisation keys `CASCADE` → `RESTRICT` | Correct in the database. The ORM was not updated (H-05). |
| Fresh-boot rung seeds | `1.2.102` missing (L-01) |

**Executed checks**
- Fresh load on PostgreSQL 17 succeeds: 48 tables, 158 policies.
- v1.2.101 upgraded with `apply_p310_rung.py` and `apply_p311_rung.py`: the schema-only dump differs from a fresh load by **0 lines**.
- No table with `org_id` in `core`, `coa`, `gst`, `journal`, `invoicing` or `banking` lacks enabled and forced RLS.

**Not covered:** upgrades from before v1.2.101, preservation of populated data, interrupted upgrades, and the live database (no access).

---

## 5. MFA assessment

**Executed against a local instance of the same code (Verified)**

| Scenario | Result |
|---|---|
| Enrol and confirm with password re-authentication | Pass |
| Login without a code / wrong code / replayed code | `mfa_required` / `invalid_totp` / `invalid_totp` |
| Valid TOTP, then recovery code | Pass |
| Recovery code reused | Refused |
| Disable without step-up | 403 `mfa_step_up_required` |
| Repeated wrong codes | Locks at five failures; the counter persists despite request transactions |

**Live (Verified):** unverified accounts cannot sign in, enrolment with a wrong password is refused, and passwordless begin returns a decoy credential for unknown emails.

**Gaps:** `rpId` is `localhost` (H-02); the published signing key undermines every factor (C-01); Django admin is password-only and public (Reasoned).

**Not tested:** a real passkey ceremony, concurrent code submission, and the password-reset interaction with MFA.

The demo account's MFA was deliberately left unchanged.

---

## 6. GST return assessment

**Verified live**
- F5 for Q1 2026: Box 1 1000.00, Box 3 650.00, Box 4 1650.00, Box 5 300.00, Box 6 90.00, Box 7 27.00, Box 8 63.00.
- Regulation 33 exempt supplies gave 100% recovery, and ledger 1600 matched Box 7 after F5.
- Back-dated approval into the filed period was refused (the draft itself can be created).
- A negative quantity was refused.
- An invoice above S$1,000 without the customer's address was refused.
- A code outside its effective dates was refused. The invoice form offers only date-effective codes.

**Defects:** H-01, M-01, M-02, M-03, and for InvoiceNow H-03 and H-04.

**Not tested:** F8 filing, payments and settlement, FX documents, bad-debt relief, IGDS boxes. The test suite covers some of these; I did not review them.

---

## 7. Live E2E ledger

| # | Scenario | Result |
|---|---|---|
| 1 | Health endpoints | 200, database connected, corpora unloaded |
| 2 | Demo login, cross-origin | 200, correct CORS origin, HS256, 3600 s |
| 3 | DEBUG 404, admin, dev assets, plain HTTP | Exposed (H-02) |
| 4 | Signing-key check | **Match** (C-01) |
| 5 | Browser: 8 authenticated pages at 2 widths | 200, no horizontal overflow; only the CSP beacon console error |
| 6 | Create organisation, contacts, sales and purchases, approve | Pass |
| 7 | F5 compute and file | Pass |
| 8 | F7 request, compute, file | **Ledger double-post** (H-01) |
| 9 | Period lock, negative quantity, full-tax-invoice rule | Refused correctly |
| 10 | Demo document via another organisation / foreign organisation / tampered token | 404 / 403 / 401 |
| 11 | Invoice PDF | 200, PDF |
| 12 | Reverse charge F5 and InvoiceNow coverage | M-02, H-04 |
| 13 | Demo bank balance | Current 2,600.00 against opening 0 (old defect fixed) |

`/gst/` and `/settings/security/` returned 404 because I guessed those routes. GST lives under Reports, so this is not a defect.

### What I left on the live system
- Organisation `ZZ-AUDIT throwaway (safe to delete)` (`e93bb58e-…`), now **deactivated**. It holds test documents and a locally "filed" F5 and F7. No access point is configured.
- One unverified user, `zz-audit-mfa-<random>@example.com`.
- One wrong-password MFA enrolment attempt on the demo account, followed by successful logins.
- My API session was logged out. About five headless-browser demo sessions remain; revoke them when you rotate the password.

---

## 8. Gates executed

| Gate | Result |
|---|---|
| Backend `pytest`, first run | 5,184 passed, 105 failed, 4 skipped |
| Rerun of all 42 failing files after correcting my environment | 293 passed, **2 failed** (M-04) |
| Frontend tests | 1,395 passed in 170 files, exit 0 |
| `tsc --noEmit`, ESLint | Pass |
| Next.js production (standalone) build | Pass |
| `npm audit` | 0 vulnerabilities |
| `pip-audit` | 1 (L-06) |
| Schema fresh load and upgrade comparison | Pass |
| Playwright E2E suite from the repo | **Not run** |

The first-run failures came from my sandbox: database encoding, a missing app-role login, missing Pango libraries and a missing `.venv` path. I did not repeat the full suite afterwards.

---

## 9. Reconciliation with prior rounds

### By root cause

| Prior finding | Status now | Basis |
|---|---|---|
| Published JWT key on the live host | **Open** (C-01) | Verified live |
| Docker token and session credentials in history | **Partial** (C-02) | Redacted; revocation unproven |
| Development public mirror, localhost passkey origin | **Open** (H-02) | Verified live |
| Restore runbook | **Open** (C-03) | Verified in part |
| InvoiceNow period basis | **Open** (H-03) | Source |
| InvoiceNow cohorts, exclusions, reverse-charge false overdue | **Open** (H-04) | Verified live |
| Threshold evidence deletable through the ORM | **Open** (H-05) | Reproduced |
| Organisation `CASCADE` keys | **Partial** (L-03) | Database query |
| Tokens without `tv`/`sid` bypass revocation | **Closed** | Source and passing tests |
| Reverse-charge/apportionment ledger mismatch | **Partial**: F5 and amend fixed, **F7 path wrong** (H-01) | Verified |
| Bank balance showed opening balance | **Closed** | Verified live |
| Overdue invoices counted supplier bills | **Closed** | Separate fields live |
| Quarterly missing-period dates | **Closed** | Passing suite |
| Settlement internal-transfer netting and N+1 | **Closed** | Passing suite; 12-27 source review |
| Unbounded coverage read | **Closed** | Pagination in source |
| UEN "None", supplier address, `ErrorDetail` text | **Closed** | Suite; plain errors seen live |
| High npm advisories | **Closed** | `npm audit` |
| Frontend unhandled rejections (12-27 M-02) | **Not reproduced** | One clean run; may be intermittent |
| Environment-fragile backend tests | **Open**, smaller (M-04) | 2 failures |
| Populated upgrade parity | **Partial** (M-04) | Schema-only comparison passes |
| Branch protection, deleted findings | **Unverifiable** (M-05) | API rate limit |
| Breach corpora unloaded | **Open** (H-02) | Verified live |
| Demo tenant hygiene | **Open** (L-04) | Verified live |
| CSP and Cloudflare beacon | **Open** (L-05) | Verified live |
| Stale rung-script census and paths | **Open** (L-07) | Path verified |
| `sid` truthiness asymmetry | **Closed** (fail-closed) | Source |
| Dashboard threshold is non-statutory | **Closed**, labelled (I-04) | Source |

### By report

| Report (`Independent_Code_Review_Audit_Report_…`) | Cleared? | Still open | Main items now closed |
|---|---|---|---|
| `2026-12-23_3` | No | H1–H5 (mirror, keys, InvoiceNow ×2, restore), M2, M8, M9; M5 and M6 partial or unverifiable | H6 npm, M1, M3, M4, M7 |
| `2026-12-23_6` | No | R3-C01, H01, H02, M02 (on this mirror), M05, L01, L02, L04 | H03 npm, M01 quarterly; M04 narrowed. M03 unverifiable; L03 (development rate limits) unchanged by design |
| `2026-12-26_1` | No | C-01, C-02, mirror, restore, InvoiceNow, corpora | Coverage pagination, netting and N+1 |
| `2026-12-26_2` | No | Key, credentials, mirror, InvoiceNow, restore | Quarterly, dependencies, bank balance, overdue split |
| `2026-12-26_3` | No | C-01, C-02, H-01 to H-04, M-01, M-02, M-06, L-02 | M-04, M-05. L-01 and L-03 are informational |
| `2026-12-26_4` | No | C-01, C-02, H-04 to H-06 | H-01, H-03; H-02 only partly (see H-01 here) |
| `2026-12-26_5` | No | C-01, C-02, H-02, H-04 to H-06, M-05 to M-07, L-01 | H-01, H-07, M-01 to M-04, L-02; H-03 partly |
| `2026-12-27_1` | No | C-01 to C-03, H-01 to H-04, M-01, M-03, M-04, L-01 to L-03 | M-02 not reproduced |
| `2026-12-27_2` | No | Same set as `_1` | Same |

**No requested report is fully resolved.** Commits after the 12-27 baseline added an audit report, not fixes, as far as I checked (`c537517f..HEAD` changes one report file).

---

## 10. Remediation plan

| Order | Action | Done when |
|---|---|---|
| P0 | Gate the public hosts; rotate keys, demo password and credentials (C-01, C-02) | The offline key check finds no match; revocation is recorded |
| P0 | Replace the restore runbook (C-03) | A rehearsal restores both databases with originals untouched |
| P0 | Fix the F7 reversal and repair data (H-01) | F5 → F7 → F7 keeps ledger 1600 equal to Box 7; the detection query returns 0 rows |
| P1 | Production deployment profile (H-02) | No debug page or admin exposure; Secure cookies; real `rpId` |
| P1 | ORM `PROTECT` and a parity test (H-05) | The deletion reproduction is refused |
| P1 | Bind review to the filed figures (M-01); tax decision on the zero-basis case (M-02) | Regression tests pass |
| P1 | InvoiceNow date, cohort and exclusion model (H-03, H-04) | Imported-service bill is not overdue; cross-period tests pass |
| P2 | F7 and F8 UI flows (M-03) | Flows work end to end in the browser |
| P2 | Test fragility, ledger seed, accessibility, governance, Low items | Full gates exit 0 |

### Evidence file
`audit_evidence/test_zz_audit_repro.py` holds the reproductions for H-01 (with its control), M-01 and H-05. Copy it to `apps/backend/tests/gst/` and run with `pytest -s`. These tests **print** the defective values rather than assert correct behaviour, so turn them into failing regression tests when fixing.

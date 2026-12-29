# LedgerSG: Code Review and Audit Report, 2026-12-29

Audited commit `ea6b61ba`. Schema v1.2.104. Confidence labels: **Verified** (run and observed), **Reasoned** (inferred from source), **Unverifiable** (could not be checked here).

## 1. Verdict

**Not ready for production or real taxpayer data.** The database layer held up under every probe and I found no schema regression. There is a new ledger-corrupting GST defect, and the public mirror still signs tokens with a key published in the repository.

| Severity | Count | IDs |
|---|---|---|
| Critical | 3 | N-1, C-01, C-02 |
| High | 4 | N-2, H-01, H-02, H-03 |
| Medium | 7 | M-1 to M-7 |
| Low | 5 | L-1 to L-5 |

Not counted: C-03 (restore runbook), which I did not re-adjudicate.

## 2. Findings

### N-1 (Critical, new): overriding Box 7 at review still posts the computed apportionment to the ledger
- **Location:** `apps/gst/services/apportionment_service.py` `post_apportionment_adjustment` (reads `apportioned_input_tax`); `return_service.py` `review_return` (changes Box 7 but not that field).
- **Evidence (Verified, local and live):** computed Box 7 = 135.00. Reviewer certified Box 7 = 0.00. The return filed with Box 7 = 0 and Box 8 = 270. Account 1600 GST Input Tax was then **debited 135.00**.
- **Impact:** the general ledger claims input tax that was never claimed from IRAS, and expense is understated. The API's own apportionment note tells regulation 34 businesses to override Box 7 this way, so this is an intended path.
- **Fix:** derive the journal amount from the figure actually filed (filed Box 7 minus directly attributable input tax). Refuse or require a manual journal if that is negative. Add a test asserting 1600 equals filed Box 7 after a review override. Fix this before relying on overrides.
- **Find affected data** (not run against real data):

```sql
SELECT r.org_id, r.id, r.box7_input_tax_claimable, r.apportioned_input_tax, e.id AS journal_id
FROM gst.return r
JOIN journal.entry e ON e.source_type = 'GST_APPORTIONMENT' AND e.source_id = r.id AND NOT e.is_reversed
WHERE r.notes LIKE '%box7_input_tax_claimable: computed=%';
```

### N-2 (High, new): the filing declaration records reviewed figures as "computed"
- **Location:** `file_return`: `computed_snapshot`, `overrides` and `snapshot_sha256` are built from the row that `review_return` already overwrote.
- **Evidence (Verified, local and live):** computed Box 7 was 135, but the declaration shows `computed_snapshot.box7 = 0.0000` and `overrides = []`. There is no `override_divergence` block.
- **Impact:** the structured statutory evidence hides the override and hashes the wrong baseline. Only a free-text line in `notes` keeps the true figure.
- **Fix:** persist an immutable snapshot at compute time and build the declaration from it. Record review-stage overrides with reviewer, reason and time.

### C-01 (Critical, open): the public API signs JWTs with a repository-published key
- **Evidence (Verified today):** an offline HMAC of my own demo access token matches the `Z_SANDBOX_SECRET_KEY` fallback in `docker/`. I did not forge or send any token.
- **Impact:** the signature trust root of the public host is public. Token forgery is the expected consequence (Reasoned; `sid`/`tv` checks were not attacked).
- **Fix:** rotate to a secret held only on the host, remove the fallback so startup fails without it, and gate the tunnel with Cloudflare Access.

### C-02 (Critical, carried): historically committed registry and session credentials
- A pattern scan of HEAD found no Docker PAT or long JWT (Verified, limited patterns). History was not rewritten or re-scanned by me.
- Revocation is **Unverifiable**. Revoke the token and session lineages and record evidence.

### H-01 (High, open): the public mirror is a development deployment
- **Verified today:** `DEBUG=True` 404 page; `/admin/login/` returns 200; Turbopack/HMR markers; CSP allows `unsafe-eval`; `refresh_token` and `session_hint` cookies lack `Secure`; plain HTTP `/health/` returns 200; both breach corpora unloaded; access tokens last 3600 s; the demo Owner has no MFA and filed GST returns without it.
- **Improved:** a foreign `Origin` preflight was not reflected.
- **Fix:** production settings and build, secure cookies, HTTPS redirect, admin behind Access, load the corpora.

### H-02 (High, open): InvoiceNow period membership uses the GST tax point
- **Location:** `apps/peppol/services/coverage_service.py` `build_coverage_ledger` (`tax_point_date`, falling back to `issue_date`). Verified at source.
- **Rule:** [IRAS](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/gst-invoicenow-requirement) keys on document issue date (or posting date), due by the earlier of the filing date and the filing due date.
- **Fix:** a separate transaction-date field for InvoiceNow.

### H-03 (High, open): no InvoiceNow mandate cohort; reverse charge not excluded
- **Evidence:** `_automatic_exclusion_reason` excludes only `OS`/`OP`/`NA`, not `RS`. I found no cohort model (Reasoned from a targeted search).
- **Rule:** IRAS phases the mandate from 2025-11-01 to 2031-04-01 and excludes reverse-charge transactions, among others. Businesses not yet mandated can be shown as overdue.
- **Fix:** effective-dated cohort per organisation, explicit exclusion taxonomy, and an "unknown, review required" state. Confirm treatment with a tax adviser.

### Medium

| ID | Finding, location and impact | Fix | Confidence |
|---|---|---|---|
| M-1 | **F7 `supersession_reversal` is never saved.** It is set after the last `gst_return.save()` in `file_return`. The POST response shows it; a later GET returns none. The audit trail loses the reversal entry id. (Also reported in 28_1.) | Save after the supersession block and test by re-reading the row | Verified local and live |
| M-2 | **A refused reversal is reported as `no_apportionment_entry`.** With no open period for the filing day, both the F5 reversal and the new F7 posting are refused (the F7 row itself locks `period_end`). The ledger silently stays at the F5 figure. In my run the two figures were equal. The amend path uses the same reason text. | Reverse before marking the F7 `FILED`; distinguish "refused" from "nothing to reverse"; surface it to the user | Verified (refusal); Reasoned (imbalance when figures differ) |
| M-3 | **`PATCH /api/v1/{org}/` returns 200 and drops `gst_filing_frequency` and `gst_dereg_date`.** A user can believe deregistration or monthly filing was recorded. | Reject unknown fields with 400, or implement them | Verified live |
| M-4 | **Tests fail on the 29th to 31st.** Fixtures end today's fiscal period on day 28: 10 failures in `test_filed_period_ack_p134`, `test_tax_point_warning_p130` and `test_f7_supersession_reversal_p318`. All 22 tests in those files pass with a month-end fixture. | Use `calendar.monthrange` or freeze time | Verified |
| M-5 | **ORM retention residual:** `Payment` inherits `on_delete=CASCADE` from `TenantModel` while the database says `RESTRICT`. Other `PROTECT` relations would often block the delete first. | Override `org` with `PROTECT`; add an ORM-versus-`pg_constraint` test | Verified (definition); Reasoned (impact) |
| M-6 | **`main` is unprotected:** GitHub API returns `"protected": false`. | Require reviews and status checks | Verified |
| M-7 | **Populated-upgrade drill covers only v1.2.102 to v1.2.103.** | Extend to v1.2.104 and the full chain | Reasoned (source) |

### Low

| ID | Finding | Confidence |
|---|---|---|
| L-1 | A `REVIEWED` return cannot be re-reviewed, yet the divergence refusal tells the user to use the review endpoint. Only a force recompute works. | Verified |
| L-2 | Three lint-gate tests hard-code `apps/backend/.venv/bin/ruff`. | Verified |
| L-3 | A quarter with residual input tax and no supplies now warns, but filing is not blocked or acknowledged. | Verified (warning); Reasoned (filing) |
| L-4 | 18 foreign keys to `core.organisation` still `CASCADE`; classify each for retention. | Verified |
| L-5 | The demo account holds leftover audit organisations; repo docs name two different demo passwords. | Verified |

## 3. `database_schema.sql`: regression review

The latest schema commit is `87befb74` (P318, v1.2.104). It adds the missing 1.2.102 ledger row and the 1.2.104 row. Later commits do not touch the file. **No regression found.**

| Check (PostgreSQL 17, UTF-8) | Result |
|---|---|
| Fresh load with `ON_ERROR_STOP` | Pass |
| Second load over the same database | Pass |
| Census | 48 tables, 158 policies |
| App role with no tenant context | 0 rows in `gst.return` |
| Edit, un-file or rewrite declaration of a `FILED` return | Refused by trigger |
| `FILED` to `AMENDED` while changing Box 6 | Refused |
| Delete return or journal entry; update or delete audit log | Permission denied |
| Edit a journal line in a filed period, including with the override setting | Refused |
| Tables with RLS not forced | `core.schema_rung_history` only (informational) |

Not tested: upgrading a populated older database, or backup and restore.

## 4. MFA assessment

Verified over HTTP on a local server running as the app role:
- Five wrong TOTP codes lock the device; the sixth attempt and a valid code are refused.
- A recovery code works while locked (and clears the lock), and cannot be reused.
- A replayed TOTP code is refused.
- A wrong password increments the account counter.

I suspected `ATOMIC_REQUESTS` would roll back the failure counters. It does not. No new MFA defect found. Not tested: WebAuthn ceremonies, step-up expiry, password-reset interplay. I did not enrol MFA on the shared demo account, to avoid locking out its owner. `REQUIRE_FILING_MFA` defaults to false outside production settings.

## 5. GST return assessment

- **Works (Verified):** compute with partial-exemption apportionment (135 of 180 residual at 75%); override at filing needs a prior review; divergent figures are refused; a filed return cannot be re-filed; F7 request and filing; a normal F7 leaves 1600 at 135 with no double posting; full tax invoices require both addresses; cross-organisation access returns 403.
- **Broken:** N-1, N-2, M-1, M-2, L-1.
- **Not exercised:** F8, payments and settlement, IGDS boxes, monthly filing.

## 6. Live E2E ledger (public URLs)

| Scenario | Result |
|---|---|
| Health, login, `/me`, MFA status, organisation list | Pass |
| New GST organisation, contact, sales (SR, ES) and purchase (TX-RE), approve | Pass |
| F5 compute | Pass (Box 1 3000, Box 6 270, Box 7 135) |
| Review override then file | **Fail: N-1, N-2** |
| Request and file F7 | Files; **M-1 fails** |
| PATCH filing frequency and deregistration date | **Fail: M-3** |
| Re-file a filed return; cross-organisation read | Refused correctly |
| InvoiceNow coverage | Not tested (I used a wrong path and got 404) |

**Left on the live system:** organisation `1f20fb99-8e62-4a57-b7f2-0e5d6120af4d` ("ZZ-AUDIT-2026-12-29 throwaway"), deactivated (HTTP 204). Its filed test returns and journals remain in the database. Nothing was sent to IRAS. The web app was checked at HTTP level only, with no browser UI walk-through.

## 7. Prior findings: status now

| Root cause (source rounds) | Status | Basis |
|---|---|---|
| Published signing key on mirror (all nine rounds' family) | **Open** | C-01, Verified |
| Committed credentials | **Open / Unverifiable** | C-02 |
| Restore runbook destructive (26_3, 26_5, 27_x, 28_x) | **Not re-adjudicated** | The `pg_dump`/`pg_restore` procedure in DEPLOYMENT that I read is not drop-first; The older `pg_dumpall` procedure is likely in `docs/z_sandbox_pg_complete_database_recovery_SKILL.md` or the mirror deployment procedure, which I did not review. Treat as open. |
| Development mirror | **Open** | H-01 |
| InvoiceNow tax point; cohorts and exclusions | **Open** | H-02, H-03 |
| F7 double-posting (27_3) | **Resolved** on the normal path | Live; edge case M-2 |
| Box override bypassing review (27_3) | **Partly resolved** | Divergence refused; N-2 is the new evidence gap |
| Residual input tax vanishing silently (27_3) | **Partly resolved** | L-3 |
| Web lacks F7/F8 flows (27_3) | **Resolved** at source | Callers and dialogs exist; not clicked through |
| ORM cascade over retention (27_x) | **Mostly resolved** | M-5 residual (28_1 was right) |
| `supersession_reversal` not saved (28_1) | **Open** | M-1 |
| PATCH silently drops fields (28_1) | **Open** | M-3 |
| Box NUMERIC(19,4) bounds (P323) | **Resolved** at source | Gate code; not live-probed |
| Tokens without `tv`/`sid` accepted (26_5) | **Resolved** at source | `authentication.py` requires both |
| Overdue mixes supplier bills; banking shows opening balance (26_5) | **Resolved** at source | Split by document type; `current_balance` shown |
| Reverse-charge input tax missing from ledger (26_5) | **Resolved** at source (Reasoned) | `journal_service.py` handles the flag |
| Tax-invoice completeness (26_5) | **Resolved** for addresses | Approval refused without them |
| Frontend unhandled rejections; backend test portability (27_x) | **Resolved** | Test results below; new M-4 |
| Fresh-boot 1.2.102 ledger row | **Resolved** | Fresh load |
| Populated parity drill narrow | **Open** | M-7 |
| Unprotected `main` | **Open** | M-6 |
| Breach corpora unloaded | **Open** | Live health |
| Coverage pagination; settlement N+1 and internal transfers; `ErrorDetail` leakage | **Not re-checked** | |

Per report: `26_3`, `26_5`, `27_1`, `27_2` and `27_4` still carry C-01, C-02, H-01 to H-03 and the runbook item. `27_3` has its new code findings fixed or partly fixed. `28_1`, `28_2` and `28_3` carry the same blockers; `28_3`'s request for live F7 proof is now met and exposes M-1.

## 8. Gates executed

| Gate | Result |
|---|---|
| Backend pytest (full) | 5313 passed, 14 failed, 5 skipped |
| The 14 failures | 10 date fixtures (M-4), 3 missing `.venv` (L-2), 1 DB connection test that passed on rerun |
| `ruff check .` | Pass |
| Web `tsc --noEmit` | Pass |
| Web lint | No findings printed (exit code not captured) |
| `npm audit --omit=dev` | 0 vulnerabilities |
| Vitest | 1437/1437 tests; 176/177 files. The remaining file needs a repo-root fixture missing from my copy of `apps/web` |
| mypy, Playwright e2e, `pip audit` | Not run |

## 9. Remediation order

1. **Today:** rotate the mirror signing key, gate the hostnames, revoke historical credentials.
2. **Next:** N-1 and N-2 together, then run the affected-data query.
3. M-1 and M-2 (same code block), M-3, M-4.
4. H-02 and H-03, with tax advice.
5. Production profile for the mirror, branch protection, restore rehearsal, remaining Medium and Low items.

## 10. Limits of this audit

- The core documents total about 2.4 MB. I read headings and targeted sections, not every line. The same applies to the nine prior reports and `docker/` documents.
- I did not load the guides under `skills/`; the method follows the audit dimensions in the brief.
- Code review concentrated on the schema, MFA and GST returns. Banking, invoicing, reporting and most of the web app were covered by their test suites and spot checks only.
- No application code was changed. The report is staged in the local clone, **not committed or pushed** (no git identity is configured).

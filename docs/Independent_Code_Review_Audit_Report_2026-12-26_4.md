# LedgerSG: Code Review and Audit Report

**Target:** `nordeim/ledgersg`, HEAD `6567e60b` (latest code commit `a3028826`, P309; later commits are session logs and audit reports). Schema v1.2.101.
**Live targets:** `https://ledgersg.jesspete.shop`, `https://ledgersg-api.jesspete.shop`
**Audit date:** 26 December 2026 (server clock)

Confidence labels: **Verified** = executed or observed. **Reasoned** = read from code, not executed. **Assumed** = relies on something not re-checked here.

## 1. Verdict

**Do not rely on the public mirror, and treat it as compromisable now.** The core engineering is strong: the tests pass and the accounting guards hold. But the live API signs tokens with a key published in the repository. I also found defects that earlier rounds do not appear to cover.

| Severity | Count | IDs |
|---|---:|---|
| Critical | 2 | C-01, C-02 |
| High | 6 | H-01 to H-06 |
| Medium | 7 | M-01 to M-07 |
| Low | 5 | L-01 to L-05 |

### Do these first

1. **Today:** take the mirror offline or put it behind Cloudflare Access. Rotate `SECRET_KEY`, revoke sessions and change the demo password.
2. Revoke the Docker Hub token that remains in git history.
3. Refuse access tokens that lack `tv` or `sid`, and add every published key to the production boot denylist.
4. Fix the reverse-charge ledger posting (H-02) and the bank balance display (H-03).
5. Rule on the InvoiceNow period basis and applicability (H-04, H-05) with a tax adviser.

## 2. Critical

### C-01. The live API signs JWTs with a key published in the repository (prior finding, still open)
- **Location:** `docker/run_z_sandbox_tests.sh:73` (fallback default for `Z_SANDBOX_SECRET_KEY`); the same literal also appears in many docs. `config/settings/base.py:391` binds `SIGNING_KEY` to the environment key before `development.py` overrides `SECRET_KEY`.
- **Evidence (Verified):** I logged in with the demo account and recomputed the HMAC of my own token offline. It **matched** the published literal. The development literal in `development.py` did not match.
- **Impact:** anyone who reads the repository and knows a user's UUID can mint a token for that user. Combined with H-01, no password or second factor is needed. I did **not** forge a token against the live service.
- **Fix:** remove the fallback (fail if unset), rotate the key, and add the literal to `_KNOWN_DEFAULT_KEYS`. `production.py` currently lists only two defaults and would accept this one: it is over 50 characters and lacks the `django-insecure` prefix.

### C-02. Credentials committed to public history (prior finding, partly addressed)
- **Evidence (Verified):** no Docker Hub token literal remains at HEAD, but two commits in history match the token pattern. Commits `ec4a81d2`, `75e6bd1e` and `73cea861` edited audit reports; earlier rounds state they removed Critical findings (**Assumed**: I did not read those diffs).
- **Unverifiable:** whether the token and the earlier refresh credential were revoked.
- **Fix:** revoke, inspect Docker Hub images and logs, and enable secret scanning with push protection.

## 3. High

### H-01. Tokens without a `tv` claim skip token-version and session revocation
- **Location:** `apps/core/authentication.py`, `get_user()`: `if tv is not None:` and `if tv is not None and sid is not None:`.
- **Evidence (Verified on a local stack, same code, development profile):** for an MFA-enabled account, a token with a wrong `tv` got 401. The same token with `tv` and `sid` **omitted** got 200 on `/auth/me/` and 201 on organisation creation. Step-up gated actions still demanded re-authentication.
- **Impact:** removes the revocation backstop. Such tokens survive logout. Only the `iat` cutoff and expiry apply, and a forger controls both. This turns C-01 into full account access.
- **Cause:** deliberate compatibility with old token formats, per the code comments.
- **Fix:** require both claims. Old access tokens expire within an hour, so compatibility is not needed. Add a regression test for a token missing each claim.

### H-02. Reverse-charge input tax is claimed on the F5 but expensed in the ledger
- **Location:** `journal/services/journal_service.py` (purchase tax split, about lines 590-720); `gst/services/return_service.py::generate_f5`.
- **Evidence (Verified live):** S$1,000 imported service on code `RS`, in a period with exempt supplies.
  - Journal: Dr 6310 `1,090.00`; Cr 2600 `90.00`; Cr 2100 `1,000.00`.
  - F5: apportioned input tax `84.60` added to Box 7 (total `264.60`).
  - Ledger GST Input Tax: `180.00`.
- **Impact:** the ledger and the return differ by S$84.60. Expenses are overstated, and the GST accounts will not clear when the net tax is paid. No apportionment journal exists in `journal/`, `banking/` or `reporting/`. `TX-RE` follows the same path (**Reasoned**).
- **Fix:** when the return is filed, post an adjustment moving the apportioned amount from expense to GST Input Tax, and reverse it on amendment. Add a test asserting that ledger GST balances equal Box 6 and Box 7.

### H-03. The Banking page shows the opening balance as the account balance
- **Location:** `apps/web/src/app/(dashboard)/banking/banking-client.tsx`, about line 256: `formatOpeningBalance(account.opening_balance)`.
- **Evidence (Verified live):** after a S$327 receipt, the card shows **S$ 0.00**; dashboard cash and ledger account 1100 show S$327.00.
- **Fix:** return a ledger-derived current balance from the API and show it. If the opening balance stays, label it as such.

### H-04. InvoiceNow period membership follows the F5 tax point (prior finding, open)
- **Location:** `peppol/services/coverage_service.py`, about lines 399-413 and 664.
- **Evidence (Verified live):** an invoice **issued 2 October** and paid on 28 September is listed in the **July-September** coverage ledger as overdue. The F5 treatment (Box 1 in Q3) is consistent with the time-of-supply rule; the problem is reusing it for transmission.
- **Regulatory basis (Assumed):** earlier rounds cite IRAS guidance that keys InvoiceNow to issue or posting date. I did not re-fetch it.
- **Fix:** add a separate `coverage_transaction_date`.

### H-05. No InvoiceNow applicability or exclusion model (prior finding, open)
- **Evidence (Verified live):** an organisation with `invoicenow_enabled=false` shows 8 of 8 documents `OVERDUE_NEVER_SUBMITTED`. These include the overseas reverse-charge bill (as `STANDARD_RATED`), a blocked-input purchase and an exempt supply.
- **Impact:** compliance figures may include entities and transactions outside the mandate (**Assumed** from earlier rounds' reading of IRAS phasing and exclusions).
- **Fix:** store the registration cohort and effective date, plus a per-transaction exclusion reason with an "unknown, review" state.

### H-06. The public mirror is a development deployment (prior finding, open)
- **Verified live:** `DEBUG = True` 404 pages list the URL configuration; `/admin/login/` returns 200; the web app runs the Next.js dev server with HMR; the refresh cookie is not `Secure`; `/health/` exposes audit counters and no build SHA; breach corpora are not loaded; the demo Owner has no MFA.
- **Fix:** deploy `config.settings.production` and a `next build` artifact.

## 4. Medium

| ID | Finding | Evidence | Fix |
|---|---|---|---|
| M-01 | **Tax invoice PDF prints "UEN: None"** (`invoice_pdf.html:123`; `quote_pdf.html:105` has the same pattern) | Verified live | Wrap in `{% if org.uen %}` |
| M-02 | **Tax invoice over S$1,000 can be issued with no supplier address.** The approval gate checks the customer's address only. IRAS requires the supplier's too | PDF Verified; gate Reasoned | Require the organisation address before approval |
| M-03 | **"Invoices overdue" includes supplier bills** and appears under Receivables. It read 9 with 6 unpaid sales invoices and 3 bills (`dashboard_service.py`) | Verified live and in code | Count sales only; show payables separately |
| M-04 | **Restore runbook drops both databases first**, has no `ON_ERROR_STOP` and re-adds constraints `NOT VALID` | Verified text | Restore into new database names, fail on error, then switch |
| M-05 | **Settlement cash evidence** queries bank accounts once per allocation and ignores opposite bank legs, so internal transfers can count as cash paid (`_journal_cash_magnitude`) | Reasoned | Net both sides; load account IDs once |
| M-06 | **`coverage_position()` is unbounded** | Reasoned | Paginate |
| M-07 | **`main` is unprotected**; a schema change that broke fresh bootstrap reached it before being reverted | Verified (GitHub API) | Require CI and review |

## 5. Low

- **L-01** API validation messages leak Python `ErrorDetail(...)` representations (line items, payment allocations). Verified live.
- **L-02** 20 foreign keys to `core.organisation` still `ON DELETE CASCADE`. Verified in the local catalog.
- **L-03** The test suite hard-codes port 5432 in places (only the host is configurable), and one test assumes `psql` is not in `/usr/bin`. Verified.
- **L-04** The CSP blocks the Cloudflare analytics beacon, producing a console error on every page. Verified.
- **L-05** One unlabeled form control on Settings (automated check). Verified; element not identified.

## 6. Critical component: `database_schema.sql`

**No regression found at HEAD.**

- Recent history: `c76a6b50` (v1.2.101), then `a475d0c4` added `GRANT SELECT ON core.app_user` before the role existed, then `4862665f` reverted it. `git diff c76a6b50 HEAD` on the file is empty. **Verified.**
- Fresh load on PostgreSQL 17.5 with `ON_ERROR_STOP=1` succeeds. **Verified.**
- 158 RLS policies. No `SECURITY DEFINER` function in the application schemas lacks a pinned `search_path`. **Verified.**
- Tables without RLS: `core.app_user`, `core.currency`, `coa.account_type`, `coa.account_sub_type` (identity or reference data).
- **Not tested:** upgrade of a populated older database, restore drill, and the live database's actual schema version.

## 7. MFA

Run end to end on a local stack. The mirror needs email verification for new accounts, and enrolling on the shared demo user would have locked you out.

| Check | Result |
|---|---|
| Arming MFA revokes the old access token | Pass |
| Login without a code is refused | Pass |
| Replay of the enrolment code and of a login code | Refused |
| Recovery code works once | Pass |
| Deactivation without step-up | 403 |
| Step-up for `filing` cannot authorise deactivation | Pass |
| Lockout after repeated wrong codes | Pass |
| New-format recovery code while locked | Accepted (documented design) |
| Token lacking `tv`/`sid` | **Fail (H-01)** |

The earlier silent single-factor fallback is fixed (`mfa_state_changed`). Passkey ceremonies were not exercised. Envelope keys in `development.py` are public, so sealed secrets on a development-profile host should be treated as readable (**Reasoned**).

## 8. GST returns

Scenario: a quarterly filer, July to September 2026.

| Box | Value (S$) | Check |
|---|---:|---|
| 1 | 11,300.05 | Includes S$1,000 reverse charge and the S$300 early-payment supply |
| 2 / 3 | 5,000 / 1,000 | Pass |
| 5 | 3,000 | Blocked (BL) purchase excluded |
| 14 | 1,000 | Pass |
| Apportionment | 94% of 90.00 = 84.60 | Arithmetic correct; ledger wrong (H-02) |

These controls **passed live**:
- Filing needs an IRAS reference.
- A filed return cannot be recomputed.
- Back-dating and voiding in a filed period are locked.
- A stale computation cannot be filed.
- A period that is still open cannot be filed.
- F7 request works with a 14-day due date.
- Missing quarterly periods are listed correctly.
- Cross-organisation access returns 404 or 403.

Limits:
- "FILED" is a local state. Nothing is sent to IRAS, and an obviously fake reference was accepted.
- Not exercised: F8, IGDS, bad-debt relief, foreign currency, monthly filers, F7 computation.

Also checked and **not** defects: the balance sheet balances (the UI adds `retained_earnings` to equity); a stored `<img onerror>` contact name did not execute in the pages visited and printed as text in the PDF; no mobile horizontal overflow at 375 px on six pages.

## 9. Earlier audit rounds

Sources: reports `2026-12-23_1` to `_7` and `2026-12-26_1`, `_2`. Findings are merged by root cause. I read section headings and the main High/Medium text, not all nine documents line by line. Individual Low and Informational items are not all reconciled.

| Prior finding (mainly reported in) | Status now | Basis |
|---|---|---|
| Docker PAT and refresh credential (23_4, 23_7, 26_x) | **Partly**: redacted at HEAD, still in history | Verified |
| Published keys and weak denylist (all rounds) | **Open** (C-01) | Verified live |
| Public mirror on development profile (all rounds) | **Open** (H-06) | Verified live |
| InvoiceNow period basis (all rounds) | **Open** (H-04) | Verified live |
| InvoiceNow cohorts and exclusions (23_1, 23_7, 26_x) | **Open** (H-05) | Verified live |
| Destructive restore procedure (23_1, 23_7, 26_x) | **Open** (M-04) | Verified text |
| npm high advisories (23_2 to 23_7) | **Resolved**: 0 vulnerabilities | Verified |
| Quarterly missing-period dates (23_6 R3-M01) | **Resolved** | Verified live |
| Factor-less filing without step-up (23_6 R3-M02) | **Resolved for production default** (`REQUIRE_FILING_MFA=True`); demo can still file on the mirror | Code Reasoned; mirror Verified |
| Early `GRANT` bootstrap break (23_1 M01) | **Resolved** | Verified |
| Rung scripts lacking pre-flight (23_4 M-02) | **Resolved**: 33 of 33 reference it. Census acceptance not re-checked | Verified |
| Settlement netting and N+1 (23_4, 23_7, 26_x) | **Open** (M-05) | Reasoned |
| Unpaginated coverage (23_4, 23_7, 26_x) | **Open** (M-06) | Reasoned |
| `main` unprotected (23_4, 23_7, 26_x) | **Open** (M-07) | Verified |
| Breach screening inert, health detail, no build SHA | **Open** (H-06) | Verified live |
| Organisation `CASCADE` keys (23_4 L-02, 26_2) | **Open** (L-02) | Verified |
| Turnover verdict not surfaced (23_7 L-03) | **Partly**: in Reports; dashboard shows a labelled rolling figure | Reasoned |
| Populated multi-rung upgrade parity (23_6, 23_7, 26_x) | **Not verified** | Not run |
| WebAuthn localhost defaults (23_1 M03) | **Not re-tested** | |
| Leftover audit data on demo (26_2 L-02) | **Open**, and this audit added to it (section 11) | Verified |

## 10. Test evidence

| Gate | Result |
|---|---|
| Backend pytest (Python 3.12, PostgreSQL 17.5, Redis) | 5,238 collected: **5,233 pass, 4 skipped, 1 environmental failure**, combined over reruns |
| Web `vitest` | **1,394 / 1,394** (169 files) |
| Web `tsc --noEmit`, `eslint`, `npm audit` | 0 errors, 0 errors, 0 vulnerabilities |
| Not run | Playwright suite (86), `ruff`/`mypy` as standalone gates, web production build of LedgerSG |

The first backend run had 103 failures caused by the audit harness (database encoding, roles, port, missing Pango). They cleared after correcting it.

The suite passing while H-02, H-03, M-01 and M-03 exist means it lacks ledger-to-return reconciliation and displayed-value assertions.

## 11. What the live testing changed (please clean up)

- New organisation **`ZZ-AUDIT-CR4 GST E2E (safe to delete)`** with contacts (one holds an inert HTML test string), invoices, bills, a bank account, a receipt and GST returns. Q3 was filed with the reference `ZZ-AUDIT-NOT-A-REAL-IRAS-ACK`, then marked amended, with an F7 draft.
- One unverified account `zz-audit-mfa-<timestamp>@example.com` was registered.
- Demo login sessions were created.
- No existing data was deleted or edited.

## 12. Coverage limits

- `AGENTS.md`, `CLAUDE.md`, `README.md`, the architecture document, `DEPLOYMENT.md` and the API guide total about 2 MB. I **sampled** them and relied on source code and execution; I did not read them in full.
- I did not load the repository's `skills/` instructions.
- This is a targeted review of GST, MFA, authentication, schema and the main user journeys, not a line-by-line review of the codebase. Peppol transmission, PDPA, retention, imports and reconciliation were not audited.
- Regulatory statements need confirmation by a Singapore tax professional.
- Nothing in the LedgerSG repository was modified, committed or pushed. No push credentials were set up for this work, and publishing C-01 and H-01 before they are fixed would raise the risk.

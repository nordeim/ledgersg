# LedgerSG — Independent Code Review & Regulatory Compliance Audit

| Item | Value |
|---|---|
| Repository | `https://github.com/nordeim/ledgersg` (cloned fresh) |
| Commit audited | `f94345db` (P118) |
| Audit mode | Mode C (Audit/Review) — findings only; **no repository code was modified** |
| Skills used (from `skills/skills-catalog.md`) | `code-review-and-audit` (pipeline + report format), `vulnerability-scanner` (OWASP 2025 lens), `verification-and-review-protocol` (evidence-before-claims) |
| Scope | Django/DRF backend (`apps/backend`), PostgreSQL schema v1.2.19, Next.js frontend (`apps/web`), CI/deploy config, docs claims |
| Regulatory lens | IRAS GST (F5 / tax invoice / InvoiceNow), IRAS 5-year record retention, PDPA, audit-trail expectations |

---

## 1. Executive summary

LedgerSG is an unusually well-engineered codebase for its class. Its core accounting controls — database-enforced journal immutability, a balance trigger, forced RLS on every tenant table, fail-closed boot checks, and a very large regression suite — held up under independent re-execution. The F5 reverse-charge box treatment matches IRAS's current published guidance.

The remaining risk is **statutory-record integrity beyond the journal** and **a few GST-engine gaps**. These are not covered by the existing 1,961-test suite because the suite verifies the application layer rather than the database or IRAS edge cases.

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| High | 2 | H-01, H-02 |
| Medium | 6 | M-01 … M-06 |
| Low | 6 | L-01 … L-06 |
| Informational | 3 | I-01 … I-03 |

**Headline findings**

1. **H-01 (regulatory).** The reverse-charge tax code `RS` claims 100 % of reverse-charge input tax in F5 Box 7. Reverse charge applies *only* to businesses that are not entitled to full input tax recovery. A real RC business will under-declare net GST (Box 8).
2. **H-02 (data integrity).** A **FILED GST return can be rewritten and deleted at SQL level**, and no DELETE audit row is written. I verified this by executing the SQL against the repo schema. Journal entries are DB-immutable; filed returns and approved tax invoices are protected only by application code.
3. Overall posture: no Critical issues, 0 known dependency CVEs (Python and npm), and the Bandit scan found no High-severity issues.

**Test result.** On the audited commit the backend suite gave **1,953 passed / 8 failed / 0 errors** (total 1,961, which matches the repo's own claim). All 8 failures come from this sandbox, not the code (see §2). No functional regression was found by the suite.

---

## 2. Method and verification ledger

Confidence labels: **Verified** (executed and observed) · **Reasoned** (code inspection, not executed) · **Assumed** · **Unverifiable**.

| # | Check | How | Result | Confidence |
|---|---|---|---|---|
| 1 | Read project docs | `AGENTS.md`, `CLAUDE.md`, `README.md`, `Project_Architecture_Document.md` (large sprint-note logs; read head and relevant sections, searched the rest) | Architecture: SQL-first PG schema, Django 6/DRF, RLS via `SET LOCAL`, Next.js 16 BFF-style auth | Verified (partial read, see §9) |
| 2 | Python 3.12 venv + `pip install -e ".[dev]"` | `uv` | Installed | Verified |
| 3 | Schema load | `database_schema.sql` v1.2.19 on **PostgreSQL 15.19** (version guard patched 16→15 in a temp copy; only change) | Loaded, exit 0. 36 base tables, 117 RLS policies | Verified |
| 4 | Full backend pytest | Real PG, real Redis (`redislite`), `weasyprint` stubbed (no libpango) | **1953 passed, 8 failed** | Verified |
| 5 | Triage of the 8 failures | Read tracebacks | 7 need real WeasyPrint/Pango (stub); 1 asserts PG ≥ 16 (sandbox is 15). **0 code defects** | Verified |
| 6 | Bandit (`apps common config`) | `bandit -r` | 0 High; 1 Medium (B608, documented false positive: only `%s` placeholders interpolated); 2 prod `assert` (L-03) | Verified |
| 7 | `pip-audit` on the resolved environment | pinned freeze | **No known vulnerabilities** | Verified |
| 8 | `npm audit` on `apps/web/package-lock.json` | lockfile | 0 vulnerabilities at all levels | Verified |
| 9 | RLS coverage query | `pg_class` / `pg_attribute` | Every table with an `org_id` column has RLS enabled **and forced** (0 exceptions) | Verified |
| 10 | Immutability probes | Trigger definitions + executed SQL probe via repo fixture | Journal header/lines DB-immutable; `gst.return` FILED row UPDATE/DELETE **succeeded** | Verified |
| 11 | IRAS cross-check | Web search of IRAS "Completing GST Return" page | Box 14 amount is also included in Boxes 1 and 5, output tax in Box 6, claimable input in Box 7 — **matches** `calculation_service.py` | Verified (external source) |
| 12 | Frontend lint / tsc / vitest / Playwright | — | **Not run** (see §9) | Unverifiable here |
| 13 | mypy, Docker stack, live Peppol/Storecove, real PDF rendering, PG 16/17 | — | **Not run** | Unverifiable here |

**Sandbox caveat.** I ran the tests as the `postgres` superuser, so FORCE RLS was inert for the app's own queries (the CI does the same). The RLS conclusions in row 9 come from catalog inspection, not from a non-superuser runtime test.

**Note on the repo's bundled `audit_runner`.** The skill's pipeline script was not used. Prior audit M-07 already flagged it as a "vacuous PASS", and the skill's own *Native CLI Fallback Protocol* says to run native tools instead. The native equivalents above were used.

---

## 3. Findings

### H-01 — High — Regulatory (IRAS GST F5): reverse-charge input tax claimed at 100 %
- **Location:** `gst.tax_code` row `RS` (`is_reverse_charge=t, is_claimable=t, is_residual_input_tax=f`); `apps/gst/services/calculation_service.py` `get_f5_box_amounts` (`tax_box == 7 and is_claimable`, then the `is_reverse_charge` branch).
- **Description:** For an `RS` line the engine adds the GST to Box 6 and also adds it **in full** to Box 7. The partial-exemption apportionment (P109) only handles the *residual* pool (`TX-RE`), never `RS`.
- **Evidence:** Verified query on the loaded schema: `RS|is_reverse_charge=t|is_claimable=t|is_residual=f`. IRAS states that reverse charge applies to businesses that are not entitled to full input tax, and that only the part allowed under input-tax recovery rules goes in Box 7. The code at `calculation_service.py` does `boxes["box6"] += gst_amount` with Box 7 already credited in full above it.
- **Impact:** An RC business (partially exempt, financial, investment-holding) that codes imported services as `RS` gets Box 7 = Box 6 on those lines and a Box 8 that is too low, so it underpays GST. The F5 is also an unsupervised filing, so this becomes a penalty and interest exposure for users.
- **Fix:** Split RC input tax into *attributable-taxable*, *attributable-exempt* and *residual* via an explicit attribution on the line or code. Feed the residual part into the existing standard-method apportionment. Default RC input tax to **not claimable until attributed**, and add a RED-first test: partially-exempt org, 70 % ratio, S$5,000 RC service → Box 6 = 450, Box 7 = 315.
- **Confidence:** Verified (data and code path) / Reasoned (end-to-end effect).

### H-02 — High — Data integrity: FILED GST returns and approved documents are not DB-immutable
- **Location:** `gst.return`, `invoicing.document`, `invoicing.document_line`, `journal.entry`; role grants for `ledgersg_app`.
- **Description:** The journal has `BEFORE UPDATE/DELETE` immutability triggers. No equivalent exists for the statutory records that the journal is derived from:
  - `gst.return` has audit triggers on INSERT and UPDATE only, **not DELETE**, and no mutation guard.
  - `invoicing.document` / `document_line` have only audit and `updated_at` triggers.
  - `ledgersg_app` holds `UPDATE, DELETE` on all of them (default privileges).
  - `journal.entry` has no `BEFORE DELETE` trigger (lines are protected, headers are not), and `ledgersg_app` holds `DELETE` on it.
- **Evidence (Verified):** a throwaway test using the repo's own `filed_return` fixture ran:
  `UPDATE gst.return SET box6_output_tax=1.00 … WHERE status='FILED'` → **1 row**, and `DELETE FROM gst.return WHERE id=…` → **1 row**. No exception was raised and no DELETE audit trigger exists. (Probe file removed after use.) The existing tests (`test_filed_return_immutability.py`) pass because they assert the *service-layer* refusal only.
- **Impact:** Any application bug, a future raw-SQL path, or a compromised app credential can silently alter or erase an IRAS-filed record or an issued tax invoice. Deleting a `gst.return` leaves no audit row. This weakens the IRAS 5-year record-keeping position and the integrity claim made in the README. RLS limits blast radius to one tenant but does not prevent it.
- **Fix:**
  1. Add `BEFORE UPDATE OR DELETE` triggers on `gst.return` rejecting any change to `FILED`/`AMENDED` rows (except the amendment transition), and on `document`/`document_line` rejecting changes to monetary, tax-code and number columns once status ≥ `APPROVED`.
  2. Add a `BEFORE DELETE` trigger on `journal.entry`.
  3. `REVOKE DELETE` on those tables from `ledgersg_app`; voiding stays a status change.
  4. Extend `audit.log_change` coverage to DELETE on `gst.return`.
  5. Add DB-level tests that run as `ledgersg_app`, not as a superuser.
- **Confidence:** Verified for `gst.return`; Reasoned for documents (trigger inventory) and `journal.entry` DELETE.

---

### M-01 — Medium — Tax-code catalogue: gaps and two sources of truth
- **Location:** `apps/gst/services/tax_code_service.py` (`IRAS_TAX_CODES`, 8 codes) vs the schema seed (13 current system codes).
- **Description (Verified by diff of DB vs service constant):**
  - `IM` (import GST) exists only in the Python seed, so it is created per org and is absent from the system rows.
  - `ZP`, `EP`, `OP`, `RS`, `TX-RE`, `TX-E` exist only as system rows.
  - `ES` differs (`is_gst_charged` is `f` in code, `t` in DB).
  - The reserved-code guard in `create_custom_tax_code` covers only the 8 Python codes, so an org can create a custom `RS` / `TX-RE` that shadows the system code.
- **Gaps (Reasoned):** no code for deemed supplies (`DS`, which feeds Box 6), no `ES33`/`ESN33` split (the repo's own Peppol mapper comments say `ES33` and `ESN33` are distinct), no `NG`, and no `ME` (Major Exporter Scheme). The exact IRAS code catalogue was not re-fetched, so the missing-code list is **Assumed** pending confirmation.
- **Impact:** Silent mis-coding for goods importers and for businesses with deemed supplies. Box 5 / Box 6 inconsistencies are possible depending on which source seeded the org.
- **Fix:** One authoritative seed (the SQL), generated into the Python constant or read from it. Add a parity test. Extend the reserved list to all system codes. Add `DS`, `ES33`/`ESN33`, `NG` and `ME` with F5 mappings and tests.

### M-02 — Medium — Functional gap: Bad Debt Relief, Tourist Refund and Pre-registration are manual-only
- **Location:** `box10/11/12` fields in `gst/serializers.py` and `return_service.py` (`OVERRIDABLE_BOX_FIELDS`).
- **Description (Reasoned, from grep):** only column plumbing and a manual override path exist. There is no BDR eligibility workflow (write-off, time and evidence conditions, recovery of relieved GST as Box 6 output tax). Manual overrides do require REVIEWED status, a reason and a computed-vs-filed delta log, which is a good compensating control.
- **Impact:** Users with doubtful debts must compute and enter Box 11 and the recovery side by hand. This is error-prone on a statutory return.
- **Fix:** A BDR module tied to payment allocations (eligibility check, relief posting, recovery reversal), or an explicit "not supported" disclosure in the UI and README.

### M-03 — Medium — Audit-trail coverage is partial and app-level emission is fail-open
- **Location:** DB triggers on 8 of 36 tables (`organisation`, `gst.return`, `journal.entry/line`, `contact`, `document`, `document_line`, `payment`); `AuditEventLog.emit` (never raises into the caller).
- **Description (Verified trigger inventory; Reasoned for the services):**
  - Chart-of-accounts edits, tax-code edits, fiscal year/period state, and organisation GST settings (prescribed offset, IGDS flag) have no audit trigger.
  - The services that handle them (`coa/services.py`, `tax_code_service.py`, `return_service.py`, `organisation_service.py`) contain no audit emission calls.
  - Where emission is app-level, failures are logged and swallowed.
- **Impact:** An auditor cannot reconstruct who changed an account type or a tax rate, or who closed a period. A lost audit event is invisible.
- **Fix:** Extend `audit.log_change` to `coa.account`, `gst.tax_code`, `core.fiscal_year/period`, `core.user_organisation`, `core.role`. For security-relevant emissions (role changes, filing), fail closed or enqueue and retry with an alert.

### M-04 — Medium — Superadmin bypass is broad, duplicated and unaudited
- **Location:** `common/middleware/tenant_context.py` (`is_superadmin` returns True for membership, then sets RLS org context for any org); the `org_role.get(permission) or is_superadmin` pattern repeated in `invoicing/views.py` (×5), `coa/views.py` (×2), `gst/views.py` (×2), `journal/views.py`, and `core/permissions.py`.
- **Description (Reasoned):** A superadmin can read and write any tenant, including filing GST and posting journals, with no break-glass step and no distinguishing audit marker. The check is hand-copied rather than centralised, which invites drift. `members.py` (`UserOrganisation.objects.get(user, org)`) would raise a 500 for a superadmin without a membership.
- **Impact:** Violates least privilege for a multi-tenant financial system and complicates PDPA access accountability.
- **Fix:** One `has_org_permission()` helper. Require an explicit, time-boxed, logged "support access" grant. Flag superadmin actions in `audit.event_log`. Consider removing write access for superadmin entirely.

### M-05 — Medium — Known database-role password shipped in the schema and compose defaults
- **Location:** `database_schema.sql` §15 (`CREATE ROLE ledgersg_app / ledgersg_owner … PASSWORD 'CHANGE_ME_IN_PRODUCTION'`); `docker-compose.yml` `POSTGRES_APP_PASSWORD: ${…:-CHANGE_ME_IN_PRODUCTION}`.
- **Description (Verified by reading):** The API container *requires* the real password (`:?`), but the DB side falls back to the published one, and the schema creates both login roles with it. The only production guard in code rejects a *superuser* role (`ledgersg.E095`), not a *known password*. A deployment that loads the schema without rotating leaves the roles reachable by anyone who can reach port 5432.
- **Fix:** Create the roles `NOLOGIN` in the schema and set passwords in the bootstrap script from required env vars (`:?`, no default). Add a deploy check that fails if `rolpassword` matches the placeholder.

### M-06 — Medium — Claims-truth gap: "no system Pango needed" is false for a fresh clone
- **Location:** `TESTING.md` §Prerequisites item 4; P115 pin; `apps/invoicing/services/document_service.py:24` (`from weasyprint import HTML`).
- **Description (Verified):** In an environment without libpango, **32 test modules fail at collection** (`OSError: cannot load library 'libpango…'`) because `weasyprint` is imported at module top level. After stubbing it, 7 more tests reach the `HTML(...)` call and fail. The doc claim ("no test reaches `write_pdf()`") is true but misleading, because the import itself needs the native library.
- **Impact:** The "hermetic fresh-clone" claim in the CLAIMS_REGISTRY is not true for a Pango-less host. This slows contributors and CI portability.
- **Fix:** Import WeasyPrint lazily inside the PDF function (also speeds app start-up), or document Pango as a hard prerequisite and correct the claim.

---

### L-01 — Low — UTC date used where Singapore date is required
- **Location:** `apps/peppol/tasks.py:344` (`due_date__lt=timezone.now().date()`), `apps/core/services/pdpa_service.py:463` (`today = timezone.now().date()`).
- **Description (Verified by reading):** With `USE_TZ=True` and `TIME_ZONE="Asia/Singapore"`, `timezone.now()` is UTC, so `.date()` is the UTC date. Between 00:00 and 08:00 SGT it is yesterday's date. The repo's own doctrine (comment at `gst/views.py:294`) forbids this.
- **Impact:** Overdue marking and the PDPA retention-floor check are off by up to 8 hours around midnight.
- **Fix:** `timezone.localdate()` at both sites, plus a test using a frozen clock at 01:00 SGT.

### L-02 — Low — F5 SQL falls back to the document-currency amount when the SGD base is exactly 0
- **Location:** `COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)` in `get_f5_box_amounts`.
- **Description (Reasoned):** A legitimately zero SGD base (a tiny foreign-currency line that rounds to 0.00 SGD) is reported at its foreign-currency face value. Almost always immaterial. The ambiguity exists because "unstamped" and "zero" share a representation.
- **Fix:** Distinguish with `base_line_amount IS NULL` once the legacy rows are backfilled.

### L-03 — Low — Two production `assert` statements
- **Location:** `apps/core/views/members.py:180` and `:208` (Bandit B101; the prior audit counted one).
- **Description:** Stripped under `python -O`. If removed, `get(user=None)` raises a 500 rather than a clean 401/403, so it still fails closed.
- **Fix:** Replace with an explicit `if actor_user is None: raise PermissionDenied`.

### L-04 — Low — Middleware authenticates the JWT without `is_active` / revocation checks
- **Location:** `TenantContextMiddleware._get_authenticated_user`.
- **Description (Reasoned):** It decodes the access token and loads the user without checking `is_active`. The DRF authenticator rejects such users afterwards, so there is no bypass. However, RLS context and the 300 s membership cache are consulted first, and access tokens stay valid until their 15-minute expiry after a session revocation.
- **Fix:** Reuse the DRF `JWTAuthentication.get_user` path (it checks `is_active`) so there is one authentication implementation.

### L-05 — Low — PII in debug logging
- **Location:** `tenant_context.py` (`logger.debug(f"Authenticated user: {user}")`) and similar f-string debug lines.
- **Description:** `AppUser.__str__` is likely the email address (**Assumed**, not checked). These lines are not emitted at the production root INFO level, but they are one logger-config change away from landing in log files.
- **Fix:** Log user IDs, use `%s` formatting, and drop the per-request debug lines.

### L-06 — Low — Documentation volume undermines discoverability and claim accuracy
- **Description (Verified):** the clone holds ~5,690 files, `README.md` is 438 KB, `AGENTS.md` 356 KB, `CLAUDE.md` 180 KB, and there are ~223 status/audit/remediation reports. The repo already has a drift gate and claims registry (P84, P118), which is a good mitigation, but the registry cannot cover bodies of text of this size. M-06 shows a live example of a registered claim that is wrong.
- **Fix:** Move per-sprint narrative into `CHANGELOG`/archive; keep one short `README` with a claims table linked to executable proofs.

---

### Informational
- **I-01 — GST rounding method.** GST is computed per line (HALF_UP, 2 dp) and summed. IRAS accepts a consistent method, and Box 6 is tracked from invoices, which the code does. Confirm the chosen method is disclosed on the invoice template and to users who import invoices from other systems.
- **I-02 — Refresh cookie** is `HttpOnly`, `SameSite=Lax`, path `/api/v1/auth/`. Acceptable. If web and API sit on sibling sub-domains (`app.` and `api.`), they are same-site, so Lax gives no cross-subdomain CSRF protection. The only reachable actions (refresh, logout) are low-impact.
- **I-03 — Runtime Python/PG.** The schema requires PG ≥ 16 and the project Python ≥ 3.12. Both are enforced (schema guard, `requires-python`). The audit sandbox needed workarounds (§2).

---

## 4. Regulatory compliance assessment (Singapore)

| Area | Assessment | Evidence / gap |
|---|---|---|
| **GST rate history** (7 % from 2007-07-01, 8 % from 2023-01-01, 9 % from 2024-01-01) | ✅ Compliant | Seeded effective-dated rows (Verified in DB) |
| **F5 Boxes 1–8, 13** | ✅ Logic sound; credit notes net; BCRS deposits excluded; VOID/DRAFT excluded; tax-point-date basis | Code reading + 1,953 passing tests |
| **F5 Box 14 reverse charge** (Boxes 1, 5, 6, 14 and Box 7) | ⚠️ Box mapping matches IRAS; **Box 7 over-claims** for RC businesses | H-01 |
| **F5 Boxes 9–12, 15–17, 19, 21** | ⚠️ Manual entry with REVIEWED-gate, reason and delta log; no automation | M-02 |
| **IGDS Boxes 18–21** | ✅ Gated to IGDS-approved orgs; derived boxes recomputed server-side | Code reading |
| **Partial exemption** (standard method, de-minimis) | ✅ Implemented for the residual pool; ❌ not for RC input tax | H-01 |
| **Tax code coverage** | ⚠️ Missing/duplicated codes | M-01 |
| **Tax invoice content** | ✅ "TAX INVOICE" label only for GST-registered orgs; supplier UEN + GST reg no.; customer name/address; credit note cites original invoice; FX total labelled | Template reading (not rendered, Pango unavailable) |
| **Sequential numbering** | ✅ Allocated at approval; a 4-way concurrent-approval test shows unique, contiguous numbers | Test passed |
| **Record retention (5 years)** | ⚠️ Retention floor enforced in the PDPA erase path (409 + `retention_until`); but filed returns/approved invoices are deletable at DB level | H-02 |
| **PDPA** (consent/masking/erasure/breach log) | ✅ PII-masking flag per role; erase fail-closed within the IRAS floor; breach-log table | Tests pass; ⚠️ L-01 date-line, M-04 superadmin access |
| **InvoiceNow / PINT-SG** | ⚠️ Mapping, XML hardening and state machine are tested offline; **live conformance with an Access Point (Storecove) was not verifiable here** | Unverifiable; the repo's own earlier audit lists it as open |
| **Audit trail** | ⚠️ Strong for journal/documents; gaps for COA, tax codes, periods | M-03 |

---

## 5. Security review (OWASP Top 10:2025 mapping)

| Category | Result |
|---|---|
| A01 Access control | Strong: org membership, RBAC flags, forced RLS everywhere (Verified). Weakness: broad superadmin bypass (M-04). |
| A02 Misconfiguration | Production guards for `SECRET_KEY` and for a superuser/BYPASSRLS DB role; HSTS, secure cookies. Known default DB password (M-05). |
| A03 Supply chain | `pip-audit` 0 CVEs, `npm audit` 0, lockfiles committed (Verified). Backend pins are exact. Frontend uses caret ranges but is lockfile-pinned. |
| A04 Cryptography | HS256 JWT with one shared `SECRET_KEY` (Django and JWT share the key; rotating one rotates both). AP-secret Fernet envelope. Acceptable. |
| A05 Injection | Parameterised SQL; the single Bandit B608 is a false positive (placeholders only). |
| A06 Insecure design | Journal is DB-immutable; other statutory records are not (H-02). |
| A07 Authentication | 15-min access / 7-day rotating, blacklisted refresh; 12-char minimum password; rate limits. Middleware auth duplication (L-04). |
| A08 Integrity | See H-02, M-03. |
| A09 Logging | Audit trigger design is good; coverage and fail-open emission (M-03); PII in debug lines (L-05). |
| A10 Exceptional conditions | Mostly fail-secure (RLS context failure raises; membership failure denies). Broad `except` blocks are annotated with reasons. |

---

## 6. Test and quality posture

- **Backend:** 1,953 / 1,961 pass here; the other 8 fail only because of this sandbox (Pango stub, PG 15). This reproduces the repo's headline count exactly (Verified).
- **Strength:** invariant suites (journal header immutability, GL↔F5 tie-out, parallel approval, query budgets), RED-first test culture.
- **Gap:** no test exercises the DB with the **non-superuser runtime role** for write-protection (H-02), and no test asserts parity between the SQL seed and the Python tax-code seed (M-01).
- **Not run by me:** vitest (~920), Playwright e2e (81), ESLint/tsc/mypy ratchet, mobile-nav audit. Treat the repo's own counts for these as **claims**, not evidence.

---

## 7. Prioritised remediation roadmap

| Order | Item | Effort | Notes |
|---|---|---|---|
| 1 | **H-02** DB immutability triggers + `REVOKE DELETE` + DELETE audit + runtime-role tests | M | Schema bump v1.2.20; additive and reversible |
| 2 | **H-01** RC input-tax attribution (default not-claimable until attributed) | M | RED-first test with the S$5,000 / 70 % example |
| 3 | **M-05** role-password hardening and boot/deploy check | S | |
| 4 | **M-01** single tax-code source + parity test + missing codes | M | Confirm catalogue against IRAS first |
| 5 | **M-03** audit coverage for COA / tax code / periods / roles | M | |
| 6 | **M-04** central permission helper + support-access grant | M | |
| 7 | **M-02** BDR workflow or explicit non-support disclosure | L / S | |
| 8 | **L-01 … L-05** quick fixes (`localdate`, asserts, middleware auth reuse, log hygiene) | S | |
| 9 | **M-06 / L-06** lazy WeasyPrint import; correct the claim; trim docs | S | |

---

## 8. What is done well

- Fail-closed design where it matters: RLS context failures raise, unverifiable membership denies, production refuses default or superuser configurations.
- A real SQL-first schema: `NUMERIC(19,4)`, double-entry balance trigger, full journal-header immutability with a tightly constrained reversal transition, SECURITY DEFINER audit writer, 117 forced-RLS policies.
- The F5 engine is more careful than most SMB accounting software: SGD base amounts, tax-point basis, credit-note netting, the Box 14 → 1/5/6/7 treatment, IGDS gating, and a review gate for manual overrides.
- Clean dependency and static-analysis results; tests that pin discovered defects (contextvar tenant leak, N+1 budgets, concurrency).

---

## 9. Limitations and honest scope statement

- **Docs reading.** The four mandated docs total ~1 MB of sprint-by-sprint narrative. I read the headings, the status/architecture sections and the parts relevant to each finding, and searched the rest. I did not read them line-by-line.
- **Environment deviations.** PG 15 (schema version guard patched in a temp copy only), Redis via `redislite`, `weasyprint` stubbed, tests run as a superuser. None of these changed any finding; each is stated in §2.
- **Not executed:** frontend test/lint/build, Playwright, mypy, Docker, live InvoiceNow, rendered PDFs. Findings about the frontend are therefore limited to a code grep and `npm audit`.
- **External facts.** The IRAS Box 14/Box 7 treatment was checked against IRAS's published "Completing GST Return" page via web search. The IRAS tax-code catalogue (M-01) was **not** re-verified, so the "missing codes" list is Assumed.
- **Possible false positives:** M-04 and L-04 are Reasoned from code, not exercised end-to-end.
- **Delivery:** nothing in the audited repository was modified, committed or pushed. Scratch artefacts (probe test, temp schema copy) were removed or left outside the repo.

### Reproduction commands
```bash
git clone https://github.com/nordeim/ledgersg.git && cd ledgersg/apps/backend
uv venv --python 3.12 && uv pip install -e ".[dev]"
createdb test_ledgersg_dev && psql -d test_ledgersg_dev -f database_schema.sql   # PG >= 16
DB_NAME=test_ledgersg_dev DB_USER=<owner> DB_PASSWORD=<pw> SECRET_KEY=<throwaway> pytest -q
bandit -r apps common config -x tests          # §2 row 6
pip-audit                                       # §2 row 7
(cd ../web && npm audit --package-lock-only)    # §2 row 8
# H-02 probe: UPDATE/DELETE a FILED row in gst.return as ledgersg_app
```

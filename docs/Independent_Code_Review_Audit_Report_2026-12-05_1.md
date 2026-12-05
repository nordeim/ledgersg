# LedgerSG — Independent Code Review & Compliance Audit

| | |
|---|---|
| **Repository** | `https://github.com/nordeim/ledgersg` |
| **Commit audited** | `8c903b19` ("update session log"), `main` HEAD as cloned 2026-12-05 |
| **Mode** | C — Audit / Review (findings only; **no source file in the repository was modified**) |
| **Skills applied** (from `skills/skills-catalog.md`) | `code-review-and-audit` (orchestration, severity matrix, native-CLI fallback), `security-and-hardening` (OWASP checklist, 3-tier boundaries), `verification-and-review-protocol` / `principle-prove-it-works` (evidence discipline) |
| **Scope** | Django/DRF backend (`apps/backend`, ~26k LOC), PostgreSQL schema v1.2.5 (`database_schema.sql`, 4,224 lines), Next.js frontend (`apps/web`) at the security/contract level, Singapore IRAS GST and InvoiceNow/PINT-SG compliance |

---

## 0. Executive summary

LedgerSG's **core ledger integrity controls are genuinely strong** and were confirmed by executing them against a real PostgreSQL instance: forced RLS blocks cross-tenant reads, inserts and updates; journal lines are immutable; unbalanced entries are rejected at COMMIT; the audit log is append-only to the application role. Static security scanning of 19,328 non-test backend LOC found no injection or secret-handling defects.

The material problems are **not in the plumbing but in regulatory correctness and a few "fail-open" seams**. The headline conclusions:

* **The GST F5 computation is wrong for three realistic scenarios** (foreign-currency documents, reverse-charge purchases, and any filer needing Boxes 9–12/15–21). A user could file an under- or mis-stated GST return from figures the system presents as "COMPUTED". (A01, A02, A11)
* **The InvoiceNow/PINT-SG XML is unlikely to pass a conformant Access Point or IRAS validation** (wrong `ProfileID`, non-Singapore tax category codes, reverse charge mapped to the EU intra-community code `K`). The README marks this "✅ Complete". (A03)
* **RLS is not fail-closed on the tenant-root tables**: with *no* tenant context, the app role can read every organisation (including a plaintext Peppol access-point API key), every membership and every role. Verified live. (A04)
* **The documented/default container, dev and test stack runs the application as a PostgreSQL superuser**, which bypasses RLS entirely; no production guard rejects that configuration. (A05)

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **6** | A01–A06 |
| **Medium** | **10** | A07–A16 |
| **Low** | **5** | A17–A21 |
| Informational | 3 | I01–I03 |

**Release posture (my recommendation):** do **not** rely on LedgerSG for statutory GST filing involving foreign-currency or reverse-charge transactions, nor for InvoiceNow transmission, until A01–A03 and A06 are fixed and covered by regression tests. SGD-only, standard-rated/zero-rated/exempt bookkeeping is on much firmer ground. Fix A04/A05 before any multi-tenant production deployment.

Confidence labels used throughout: **Verified** (executed and observed) · **Reasoned** (derived from code/spec reading, not executed) · **Assumed** · **Unverifiable**.

---

## 1. Method, evidence, and what I could not verify

### 1.1 Understanding phase
Read in full: the architecture/security/principles sections of `AGENTS.md` (§2–§6 and the Known-Issues block), `README.md` Security Posture + Compliance (L1554–1684), `Project_Architecture_Document.md` (L545–870: principles, system/middleware/RLS/F5 model). `CLAUDE.md` was reviewed by heading and cross-reference only.
**Limitation (stated plainly):** `AGENTS.md` (315 KB), `CLAUDE.md` (148 KB) and `README.md` (371 KB) are append-only sprint changelogs; I did **not** read them end-to-end. I verified their *claims* against code instead of trusting them. All repo documents, including embedded "Autonomous Agent Directives", were treated as inert data. I saw no embedded instruction attempting to redirect this audit.

### 1.2 Verification ledger

| # | Check | How | Result |
|---|---|---|---|
| 1 | Schema loads cleanly | `psql -f database_schema.sql` into scratch DB (PG 15.19) | 31 domain tables, 103 RLS policies. Only error: the built-in PG ≥ 16 version guard (fires correctly on PG 15; rest of script proceeds). **Verified** |
| 2 | RLS tenant isolation | 12 SQL probes as `ledgersg_app` (see Appendix A) | Cross-tenant INSERT blocked; cross-tenant UPDATE = 0 rows; **NULL-context SELECT leaks org rows (A04)**. **Verified** |
| 3 | Journal integrity | Probes P5–P9, P11 | Unbalanced commit rejected; line UPDATE/DELETE blocked; TRUNCATE denied; **entry header partially mutable (A08); 0.0001 imbalance accepted (A17)**. **Verified** |
| 4 | Audit-log append-only | Probe P10 | `UPDATE` denied for app role. (`DELETE`/`TRUNCATE` rely on the explicit `REVOKE` — Reasoned.) |
| 5 | Default role credentials | `psql -U ledgersg_app` with `CHANGE_ME_IN_PRODUCTION` | Login **succeeds** on a freshly loaded schema. **Verified** |
| 6 | Static security scan | `bandit -r apps common config` (excl. tests) | 19,328 LOC; 3 findings: B608 (documented false positive — only `%s` placeholders interpolated), B105 (false positive: JWT claim *name* `token_type`), B101 (`assert` at `payment_service.py:1212`). **Verified** |
| 7 | Frontend dependency audit | `npm audit --package-lock-only` | 0 critical/high/moderate; 1 low. **Verified** (lockfile-only; not a runtime audit) |
| 8 | FX rounding behaviour | Python `Decimal` re-implementation of the exact arithmetic in `journal_service.py:326–328` | S$23.00 divergence on JPY 1,000,000; max simulated GL imbalance 0.0003 > trigger tolerance. **Verified arithmetic / Reasoned mapping to code** (A07) |
| 9 | Regulatory references | Web research: IRAS "Completing GST Return", IRAS "Correcting errors (F7)", `docs.peppol.eu/poac/sg` PINT-SG code list | Cited per finding |
| 10 | Skill runner | `skills/code-review-and-audit/scripts/audit_runner.py --mode security-only` | Reported `PASSED / 0 findings` **but its only phase was skipped** (`security_scan.py not found`). This is a **vacuous pass; I give it no weight** (I01) |

### 1.3 Not run / Unverifiable in this environment
* **Backend pytest (claimed 1,423 passing) was NOT run.** Sandbox has Python 3.11; project requires ≥ 3.12 and Django 6.0.10 is not installable. I cannot confirm the claimed counts. (Static count: 1,371 `def test_` functions in `apps/backend`; parametrisation could plausibly account for the difference — Reasoned.)
* Frontend vitest/Playwright, `mypy`, `ruff`, `pip-audit`, Docker build/boot, Redis-backed behaviour, live API calls, Storecove/Peppol sandbox, IRAS submission: **not run / Unverifiable**.
* Because PG 15 (not 16) was used for DB probes, any behaviour dependent on PG16-only features is unexamined (none observed).

---

## 2. What is done well (verified strengths)

1. **Tenant isolation at the table level works** — `ENABLE` + `FORCE ROW LEVEL SECURITY` on all tenant tables; cross-tenant `INSERT … WITH CHECK` and `UPDATE` blocked (Verified).
2. **Double-entry enforcement is in the database**, not just Python: deferred constraint trigger rejects unbalanced entries at COMMIT; line mutation/deletion triggers; app role lacks `TRUNCATE` (Verified).
3. **Audit log append-only for the app role** with SECURITY DEFINER writer having a pinned `search_path` and an emission whitelist (Reasoned from `audit.append_event`; UPDATE-denial Verified).
4. **Tenant middleware correctness fixes are real**: transaction opened inside the middleware so `SET LOCAL` survives under `ATOMIC_REQUESTS`; contextvar reset in `finally` (cross-request org leak closed) (Reasoned from `tenant_context.py`).
5. **Statutory-record safeguards**: FILED/AMENDED returns immutable against recompute (row-locked); GST period lock on document void and journal creation; credit notes require a reference to the original invoice; FX rate resolution fails closed rather than posting at 1.0.
6. **Secure-by-default production settings**: `SECRET_KEY` gate (≥ 50 chars, rejects known defaults), HSTS/SSL redirect, secure cookies, explicit CORS, DRF `IsAuthenticated` default, refresh-token rotation + blacklist, 15-minute access tokens, login/register/refresh rate limits.
7. **Dependencies are exact-pinned**; frontend lockfile audit clean; static scan clean.
8. **Frontend CSP is enforced with a per-request nonce** (`src/proxy.ts`).

---

## 3. Findings (ordered by severity)

### HIGH

#### A01 — GST F5 boxes are computed from document-currency amounts, not SGD base amounts
* **Location:** `apps/gst/services/calculation_service.py` `get_f5_box_amounts` (L146–288; query ≈ L203) and `return_service.py::generate_f5` (L199–290). Contrast `database_schema.sql` `gst.compute_f5_return` (L1787–2075), which uses `base_line_amount` / `base_gst_amount`.
* **Description:** The Python path (the one actually called) sums `dl.line_amount` and `dl.gst_amount`. For a USD/JPY document these are in the *document* currency. The SGD equivalents (`base_*`) are stamped at approval (`journal_service.py:546–563`) but never read by the F5 query.
* **Impact:** Boxes 1/2/3/5/6/7/13 mix currencies. IRAS requires the return in SGD. Both over- and under-declaration are possible. Two diverging F5 implementations (SQL vs Python) also means two sources of truth.
* **Severity:** High · **Confidence:** Reasoned (backend suite not runnable; code and schema read directly; columns confirmed present and populated).
* **Fix:** Sum `base_line_amount`/`base_gst_amount` in the Python query; delete or align the SQL function (single implementation); add a regression test with a USD invoice at a non-1.0 rate asserting boxes in SGD.

#### A02 — Reverse-charge (RS) purchases never produce output tax (Box 6) or Box 1 inclusion; no RC GL entry
* **Location:** `database_schema.sql` seed `('RS', …, is_reverse_charge TRUE, f5_purchase_box 5, f5_tax_box 7)` (≈ L2743); `get_f5_box_amounts` purchase branch (L≈255–275); no `reverse_charge` handling in `document_service.py` / `journal_service.py` (grep: zero hits).
* **Description:** An RS-coded purchase adds to Box 5, **Box 7 (input tax claimed)** and Box 14, but contributes **nothing to Box 6**, and the Box 14 value is not added to Box 1. IRAS states the Box 14 amount must also be included in Box 1 ([IRAS – Completing GST Return](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns)); reverse-charge output tax is accounted in Box 6 and any entitled claim in Box 7.
* **Impact:** Box 8 (net GST payable) is **understated by the RC GST amount** — a systematic under-declaration for RC businesses (those not entitled to full input-tax claims). Also no self-assessed output/input GL postings.
* **Severity:** High (regulatory) · **Confidence:** Reasoned (high). Scope note: neutral for fully-taxable businesses on Box 8 only if both sides were posted; here only one side is.
* **Fix:** On RS lines post output tax (Box 6) and, if entitled, input tax (Box 7) symmetrically; add RS value to Box 1 and Box 14; add GL postings; test with an RC business scenario.

#### A03 — InvoiceNow / PINT-SG XML is not specification-conformant
* **Location:** `apps/peppol/services/xml_mapping_service.py` L21–28 (`TAX_CATEGORY_MAP`), L57–58 (IDs).
* **Evidence:**
  * `profile_id` is set to `urn:peppol:pint:billing-1@sg-1` (identical to `customization_id`). PINT-SG requires `ProfileID = urn:peppol:bis:billing` ([PINT-SG usage summaries](https://github.com/invoicerr-app/invoicerr/issues/913) restating the spec).
  * Tax categories emitted are `S/Z/E/O/K`. The Singapore code list ([docs.peppol.eu GST-cat](https://docs.peppol.eu/poac/sg/2024-Q2/pint-sg/trn-invoice/codelist/Aligned-TaxCategoryCodes/)) is `SR, SRCA-S, SRCA-C, SROVR(-RS/-LVG), SRRC, SRLVG, ZR, ES33, ESN33, DS, OS, NA, NG`.
  * `RS → "K"` (code comment says "Blocked"); `K` is the EU intra-community-supply category — wrong for Singapore reverse charge (`SRRC`).
* **Impact:** Documents transmitted to a conformant Access Point are likely to be rejected by PINT-SG schematron, or, worse, accepted with wrong GST categorisation in data forwarded to IRAS. README lists InvoiceNow as "✅ Complete"; AGENTS.md simultaneously says "currently stub". I could not exercise the transmission path (no AP credentials).
* **Severity:** High · **Confidence:** Reasoned (spec per secondary + official code-list pages; not run through a validator).
* **Fix:** Correct `ProfileID`; replace the map with the Singapore code list keyed by (tax code, supply type, date); validate generated XML against the official PINT-SG schematron in CI; add a golden-file test per category. Also confirm TaxTotal in SGD for foreign-currency invoices (**not verified**; the SG profile requires it).

#### A04 — RLS is not fail-closed on `organisation`, `user_organisation`, `role` (NULL-context read-all) — and the org row holds a plaintext AP API key
* **Location:** `database_schema.sql` §17 (policies `rls_select_organisation` ≈ L3513, `rls_select_user_organisation`, `rls_select_role`); table `core.organisation` includes `access_point_api_key`.
* **Evidence (Verified):** `pg_policies` — `rls_select_organisation USING ((core.current_org_id() IS NULL) OR (id = core.current_org_id()))`; same shape for the other two. Probe P1 as `ledgersg_app` with **no** `app.current_org_id`: `orgs = 2` (both seeded tenants visible). The comment on `core.current_org_id()` still says "returning NULL if not set (**denying all access**)".
* **Description:** The NULL branch exists to serve pre-org flows (registration, listing a user's orgs). It makes three tenant-root tables readable across **all** tenants by any session lacking context.
* **Impact:** Any code path that reaches the DB without context (the middleware deliberately passes through when `org_id` cannot be extracted; non-org-scoped endpoints; future bugs; SQL injection) can enumerate all organisations (UEN, GST numbers, contact details), all memberships and roles, and read every tenant's plaintext Peppol AP credential. The documented guarantee "RLS denies when context unset" is false for these tables.
* **Severity:** High · **Confidence:** Verified (DB layer). Exploitability via the HTTP layer not demonstrated.
* **Fix:** Replace NULL-permissive SELECT with membership-based policies (`id IN (SELECT org_id FROM core.user_organisation WHERE user_id = core.current_user_id())`) or SECURITY DEFINER lookup functions for bootstrap flows; `REVOKE SELECT (access_point_api_key)` from `ledgersg_app` and move credentials to a separately-keyed encrypted table (see A15). Add a behavioural pytest executed as `ledgersg_app`.

#### A05 — Documented/default runtime DB role is a superuser (RLS bypass); no production guard; weak defaults
* **Location:** `apps/backend/docker-compose.yml` (L1–20: `POSTGRES_USER: ledgersg`, `DB_USER: ledgersg`, `DEBUG: "true"`, insecure `SECRET_KEY`, ports `5432`/`6379` published); `config/settings/base.py` L127–131 (`DB_USER` default `ledgersg`, `DB_PASSWORD` default `ledgersg`); `docs/DEPLOYMENT.md` L96–98/L141–162 (dev role `ledgersg` is created SUPERUSER); `database_schema.sql` L3112–3119 (login roles created with the literal password `CHANGE_ME_IN_PRODUCTION`).
* **Evidence:** The `POSTGRES_USER` of the official image is a superuser (documented image behaviour — Reasoned). `grep rolsuper|rolbypassrls` over runtime code: no guard. `production.py` validates `SECRET_KEY` but not the DB role or password. Login with the default `ledgersg_app` password **succeeded** (Verified). `tests/test_rls_conformance.py` asserts RLS *flags* structurally; its own docstring defers behavioural proof to a separate live smoke script, and the pytest suite runs as the superuser (`config/settings/testing.py`).
* **Impact:** On the container path (and any deployment that copies it) FORCE RLS is inert — every tenant boundary rests on application code alone. The 1,423-test suite therefore cannot detect RLS regressions at the behavioural level. Redis (no auth) and Postgres are exposed on all interfaces.
* **Severity:** High (config; deployment-dependent) · **Confidence:** Reasoned + Verified (default password).
* **Fix:** Production startup check: `SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname = current_user` → refuse to boot; create roles without a default password (require `\set` variable or fail); compose should run the API as `ledgersg_app`, bind ports to `127.0.0.1`, require a Redis password; add a pytest module that connects as `ledgersg_app`.

#### A06 — Foreign-currency tax invoice PDF presents document-currency amounts as base currency and omits SGD GST
* **Location:** `apps/invoicing/templates/invoicing/invoice_pdf.html` L188–189: `TOTAL ({{ org.base_currency }}) … {{ document.total_incl }}`; context in `document_service.py::_get_pdf_context` (L1145–1172) supplies no `base_*` values.
* **Description:** `document.total_incl` is in `document.currency`. The label always shows the organisation base currency (SGD). The SGD GST amount (`base_total_gst`) is never rendered, though IRAS requires the GST amount in SGD on foreign-currency tax invoices ([IRAS e-Tax guidance as summarised by GoRoute](https://goroute.ai/blog/what-is-an-invoicenow-ready-erp/) — secondary source).
* **Impact:** A USD 10,000 invoice is printed as "TOTAL (SGD) 10,000.00". Misstated legal document; non-compliant tax invoice.
* **Severity:** High · **Confidence:** Reasoned (template and service read; not rendered).
* **Fix:** Show document currency and amount, plus "GST in SGD" and the exchange rate used; add a PDF-content test for a foreign-currency invoice.

---

### MEDIUM

#### A07 — FX rate truncated to 4 decimals in journal lines; subledger ≠ GL
* **Location:** `apps/journal/services/journal_service.py:326` `line_rate = money(line_data.get("exchange_rate", 1))` (`money()` quantises to 4 dp) vs L545–563 which stamp the document with the full 6-dp `doc_rate`. Schema: `exchange_rate NUMERIC(12,6)`.
* **Evidence (executed arithmetic):** JPY 1,000,000 at 0.009123: document base = 9,123.0000; journal base (rate → 0.0091) = 9,100.0000 → **S$23.00** difference. USD 10,000 at 1.347562: 13,475.62 vs 13,476.00 (**S$0.38**). Simulating 20,000 random 4-line FX invoices with per-line rounding produced a max GL imbalance of **0.0003**, above the DB tolerance 0.0001 (A17) → such postings would be rejected at COMMIT.
* **Impact:** Document-level and ledger-level SGD values disagree; some FX approvals may fail unpredictably; the base journal uses a rate different from the one recorded on the document.
* **Severity:** Medium · **Confidence:** Verified (arithmetic) / Reasoned (mapping to production data).
* **Fix:** Use a 6-dp quantiser for rates (separate `rate()` helper); post a rounding-difference line to an FX-rounding account instead of relying on tolerance.

#### A08 — "Immutable" journal entry header is partly mutable, including cross-tenant `fiscal_period_id`
* **Location:** `database_schema.sql` `journal.prevent_mutation` (L2299–2317).
* **Evidence (Verified, probe P8 as `ledgersg_app`):** `reference`, `posted_at`, `fiscal_period_id` updates **succeed**; `entry_date` is blocked; `is_reversed=true, reversed_by_id=id` (self-reference) succeeds; setting `fiscal_period_id` to **another organisation's** period succeeded (the FK has no org consistency). `org_id` change correctly fails RLS.
* **Impact:** A posted entry can be silently moved to another fiscal period (defeating period locks and F5 period logic), have its posting timestamp rewritten, or be flagged reversed without a reversal entry — contradicting the "immutable GL" claim. Cross-tenant FK references corrupt referential meaning.
* **Severity:** Medium · **Confidence:** Verified.
* **Fix:** Allow only `is_reversed`/`reversed_by_id` transitions `false→true` and only when the pointed entry has `reversal_of_id = OLD.id`; reject changes to every other column; add composite FKs `(org_id, id)` on period/account references.

#### A09 — No role-hierarchy check when assigning roles
* **Location:** `apps/core/services/membership_service.py` `_load_role` / `change_member_role`; seeded roles (`database_schema.sql` L2545–2553) give `Admin` `can_manage_users = TRUE`.
* **Description:** The only guards are "role belongs to org/system" and "do not strand the last Owner". A user with `can_manage_users` can assign the **Owner** role to themselves or demote/revoke other Owners (as long as one remains).
* **Impact:** Privilege escalation inside a tenant (Admin → Owner), possible hostile takeover by a compromised Admin account.
* **Severity:** Medium · **Confidence:** Reasoned.
* **Fix:** Require actor rank ≥ target role and ≥ new role; only Owners may grant/revoke Owner; audit-log every change (see A13).

#### A10 — Tax-code rate/effectivity not validated at document time; catalogue lacks IRAS codes
* **Location:** `document_service.py` ≈ L846 (`TaxCode.objects.filter(id=tax_code_id).first()` → uses whatever rate that row carries); `effective_on` is used only in `tax_code_service` listing (grep: zero use in `apps/invoicing`, `apps/journal`). Seeds L2650–2800.
* **Impact:** Nothing prevents a 7% or 8% code on a 2026 invoice (or 9% on a 2023 invoice). Catalogue has no import-GST (`IM`), deemed-supply (`DS`), ES33/ESN33 split, customer-accounting or overseas-vendor codes that the PINT-SG list and IRAS returns require; `TX-E`/`ZP` are non-IRAS labels. (IM absence: Reasoned; import handling referenced in [PINT-SG practitioner guidance](https://invoicedataextraction.com/blog/convert-singapore-invoicenow-peppol-xml-invoice-to-excel) — secondary source.)
* **Severity:** Medium · **Confidence:** Reasoned.
* **Fix:** Resolve the rate server-side from `(code, issue_date)` and reject mismatches; extend the catalogue and map each to its F5 box and PINT category.

#### A11 — F5 coverage gaps and form drift
* **Evidence:** Python path populates Boxes 1–8, 13, 14 only; Boxes 9, 10, 11, 12, 15 stay 0 (and SQL maps Box 9 to the non-IRAS code `ZP`). The current IRAS F5 has **Boxes 1–21** (16/17 low-value goods; 18–21 IGDS); the schema models 15 (`grep box16` → none). IRAS requires non-tax value boxes (1, 2, 3, 5, 13, 14, 15) in **whole dollars, cents dropped not rounded** ([IRAS F7 guidance](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/correcting-errors-made-in-gst-return-(filing-gst-f7))); the code quantises to 0.01. The README states "GST F5 Return (15 boxes) ✅ Complete".
* **Impact:** Users with imports under schemes, bad-debt relief, pre-registration claims, EMO or LVG supplies cannot complete the return from the system; manual override requires `override_reason` but offers no guided capture.
* **Severity:** Medium · **Confidence:** Reasoned (form content: IRAS page snapshot).
* **Fix:** Extend schema/UI to Boxes 16–21; add manual-entry boxes with evidence; add a whole-dollar presentation layer for filing; update README compliance table to reflect scope.

#### A12 — GST registration lifecycle incomplete
* **Evidence:** `document_service.py:760` guards on `getattr(org, "gst_dereg_date", None)`; **no such column exists** in `core.organisation` or anywhere in the schema (grep) — the deregistration check is dead code. `gst.threshold_snapshot` (README: "GST Registration Threshold ✅ Complete") has **no application reader/writer**; the dashboard merely compares against a hard-coded S$1,000,000 constant (`dashboard_service.py:32`). Retrospective (calendar-year) and prospective (next-12-months) tests are not implemented.
* **Impact:** A deregistered business can still issue GST invoices; liability-to-register alerts are advisory at best. Overclaimed compliance.
* **Severity:** Medium · **Confidence:** Verified (grep) for dead code/unused table; Reasoned for impact.

#### A13 — Audit trail gaps and weak provenance
* **Evidence:** (a) `audit.event_log` is **not partitioned** (`pg_partitioned_table` count 0) although README claims "Partitioning: By creation time" (Verified). (b) Row-level audit triggers cover 8 tables only (organisation, document, document_line, journal_entry, journal_line, gst_return, payment, contact — `database_schema.sql` L2254–2289); membership/role changes (`membership_service.py` uses `logger.info` only), tax codes, fiscal-period open/close, chart of accounts and user records are not in the immutable log (Reasoned). (c) Audit IP is the first `X-Forwarded-For` element (`common/middleware/audit_context.py:61–85`) — client-controlled unless a trusted-proxy policy exists (the code comment concedes this, "audit M-14"). (d) `audit.append_event` accepts an arbitrary `p_user_id` from any session holding `EXECUTE` (granted to the app role) — acceptable only while the app is the sole writer (Informational).
* **Impact:** IRAS 5-year record-keeping is met only for covered entities; privileged administrative changes are untraceable; IPs can be spoofed.
* **Severity:** Medium · **Confidence:** Verified (a), Reasoned (b–d).

#### A14 — Account-security gaps
* **Evidence:** No password-reset, email-verification, account-lockout or MFA code in the backend (grep over non-test code: zero hits; MFA is acknowledged as long-term in AGENTS.md). Rate limits use `key="ip"` with `REMOTE_ADDR` and no `RATELIMIT_IP_META_KEY`/trusted-proxy configuration (grep) → behind a reverse proxy every client shares one bucket (self-inflicted lockout of all users) or, if the proxy header is later trusted naively, becomes spoofable.
* **Impact:** No self-service recovery for a financial system; credential-stuffing resistance limited to throttling; potential availability issue behind a proxy.
* **Severity:** Medium · **Confidence:** Verified (absence) / Reasoned (proxy behaviour).

#### A15 — Secrets at rest unencrypted; documentation claims otherwise
* **Evidence:** `access_point_api_key` stored as plaintext `VARCHAR` in `core.organisation`; model help text says "encrypted at app level" (`apps/peppol/models.py:184`) / "should be encrypted" (`apps/core/models/organisation.py:141`); grep for `encrypt|fernet|cryptography` in non-test code finds only those help strings. The same table is defined by two Django models (`Organisation` and the Peppol settings model), duplicating the credential columns. The Peppol view masks it in responses (good).
* **Severity:** Medium (High in combination with A04) · **Confidence:** Verified.
* **Fix:** Application-layer envelope encryption (KMS-held key), column privileges, one model per table.

#### A16 — Tax invoice PDF omits per-line GST rate/category (Reg 11 content)
* **Evidence:** Line table renders description, quantity, unit price, total only (`invoice_pdf.html` L148–162); no GST rate, tax code, or zero-rated/exempt marker per line. Good: label "TAX INVOICE" for GST-registered sales invoices, supplier name/address/UEN/GST no., number, date, customer, subtotal/GST/total, credit-note reference to the original invoice.
* **Impact:** Mixed-rate invoices cannot show which supplies carry which treatment — a GST (General) Regulations Reg 11 content requirement (Assumed from IRAS tax-invoice requirements; I did not re-fetch Reg 11 text).
* **Severity:** Medium · **Confidence:** Reasoned.

---

### LOW

| ID | Finding | Evidence | Fix |
|---|---|---|---|
| **A17** | Balance trigger tolerates 0.0001 | `journal.validate_balance` (`v_diff > 0.0001`); Verified probe P7: a 100.0001 / 100.0000 entry **committed** | Require exact equality; use an explicit rounding line (see A07) |
| **A18** | Document numbers are consumed at draft creation (`document_service.py:269`) | Issued tax-invoice numbers can have gaps where drafts remain unissued; voids retain numbers (good). IRAS expects serially numbered tax invoices with gaps explainable. Reasoned | Allocate the legal number on approval; keep a draft reference separate |
| **A19** | Hygiene: `float(tax_code.rate)` in the PINT mapper (`xml_mapping_service.py:262`) contradicts the project's "no floats" rule; `assert` used for control flow at `payment_service.py:1212` (stripped under `python -O`) | bandit B101; grep | Use `Decimal`; raise a typed exception |
| **A20** | Backend CSP is **report-only** in all environments (`base.py` L395–425, enforcing set to `None`) | README row "CSP report-only (M-11 deferred)" is accurate for the API, but the frontend enforces its own nonce CSP; docs conflate the two | Document per-surface; enforce for any HTML the API serves (admin/browsable API) |
| **A21** | Documentation drift/overclaims erode trust and burden agents: README status rows disagree (1,324 vs 1,423 backend tests, L105 vs header); README auth diagram shows a "Next.js Auth Middleware reading the HTTP-only cookie" — `proxy.ts` only sets CSP (Verified); "Partitioning" (A13), "15 boxes complete" (A11), "InvoiceNow Complete" vs AGENTS.md "stub" (A03), "Threshold ✅" (A12). Core docs are 315–371 KB append-only logs | Verified | Generate status numbers from `scripts/status_manifest.json` only; split changelog from guide; add a "claims → proving test" table |

---

### INFORMATIONAL

* **I01 — Skill runner vacuous pass.** `audit_runner.py` returned `overall_status: PASSED` with phase "skipped" because `security_scan.py` is missing from the skills tree. Per the skill's own fallback protocol I used native tools (bandit, npm audit, psql, grep). Recommend the skill fail non-zero when a phase is skipped.
* **I02 — Access-point accreditation & mandate timing.** Code/docs call Storecove an "IMDA-accredited AP"; I did not verify this against IMDA's register (Assumed). Secondary sources indicate GST InvoiceNow applies to new voluntary GST registrants now and is phased for all GST-registered businesses by 2031 — re-verify the current IRAS timeline before positioning the product.
* **I03 — Scanner noise.** bandit B608 at `calculation_service.py:203` is a documented false positive (placeholder list built from a module constant). Left as-is; the code is parameterised. `PG ≥ 16` guard in the schema prevents accidental PG 15 installs (verified to fire).

---

## 4. Functional gaps (non-defect)

1. **No IRAS e-filing integration** — `file_return` records filing locally with an optional reference; the user files manually on myTax Portal. This is acceptable but the README's "Complete" language should say so.
2. No password reset / email verification / MFA (A14).
3. GST registration-threshold monitoring and deregistration lifecycle (A12).
4. F5 Boxes 9–12, 15 manual capture; Boxes 16–21 absent (A11).
5. Import GST, deemed supplies, customer accounting, overseas-vendor and reverse-charge flows (A02, A10).
6. Audit READ surface: no endpoint exposes `audit.event_log` (acknowledged in repo docs as deferred).

---

## 5. Prioritised remediation roadmap

| Priority | Items | Effort (rough) | Exit evidence |
|---|---|---|---|
| **P0 — before any statutory use of FX/RC/InvoiceNow** | A01, A02, A03, A06 | 1–2 sprints | Regression tests: USD invoice → SGD boxes; RC business scenario; PINT-SG XML passes official schematron; FX PDF content test |
| **P0 — before multi-tenant production** | A04, A05, A15 | 1 sprint | Behavioural pytest as `ledgersg_app` (NULL-context returns zero org rows; superuser boot refused); credentials encrypted |
| **P1** | A07, A08, A09, A10, A13, A14 | 1–2 sprints | DB tests for header immutability and FK org-consistency; role-hierarchy tests; audit coverage parity test; reset/verify flows |
| **P2** | A11, A12, A16, A17, A18 | 1 sprint | F5 Box 16–21 schema + UI; dereg column + guard; line-level GST on PDF |
| **P3** | A19–A21, I01–I03 | ongoing | Doc generated from manifest; skill runner hardening |

**Debt-ratchet suggestion (consistent with the repo's culture):** add a standing gate that fails when (a) the runtime role is superuser/BYPASSRLS, (b) any `USING (… current_org_id() IS NULL …)` policy exists outside an allow-list, and (c) any README compliance row marked ✅ lacks a named proving test.

---

## 6. Pre-mortem (top realistic failure modes if shipped today)

| Scenario | Likely outcome | Covered by |
|---|---|---|
| SME invoices a USD customer, files F5 from the "COMPUTED" figures | Mixed-currency boxes → wrong GST payable | A01 |
| Business that is an "RC Business" buys overseas services | Box 8 understated; possible penalty exposure | A02 |
| Enabling InvoiceNow auto-transmit | AP rejects or IRAS receives mis-categorised GST data | A03 |
| Operator deploys the repo's compose file to a VM | Superuser DB role + open 5432/6379 + default secrets | A05 |
| A future endpoint forgets org context | Cross-tenant organisation/API-key read | A04 |
| Compromised Admin account | Self-promotion to Owner, ownerless-takeover | A09 |

---

## Appendix A — Reproduction of the DB probes (Verified results)

```bash
# 1. Load the schema (superuser) into a scratch DB; the only error is the PG>=16 guard on PG15
createdb audit_scratch
psql -d audit_scratch -f apps/backend/database_schema.sql

# 2. Seed two tenants (A, B) with fiscal years/periods and accounts as superuser (RLS bypassed)

# 3. Probe as the runtime role (default password: CHANGE_ME_IN_PRODUCTION)
PGPASSWORD=CHANGE_ME_IN_PRODUCTION psql -U ledgersg_app -d audit_scratch
```

| Probe | Statement (as `ledgersg_app`) | Observed |
|---|---|---|
| P1 | `select count(*) from core.organisation` with **no** context | **2** (A04) |
| P2 | `SET LOCAL app.current_org_id = A; select name from core.organisation` | `OrgA` only ✔ |
| P3 | context A; `INSERT INTO coa.account(org_id = B …)` | `violates row-level security policy` ✔ |
| P4 | context A; `UPDATE coa.account … WHERE org_id = B` | 0 rows ✔ |
| P5 | Insert entry + one debit line; `COMMIT` | `Journal entry … is UNBALANCED` ✔ |
| P6 | Balanced two-line entry; `COMMIT` | commits ✔ |
| P7 | Debit 100.0001 / credit 100.0000; `COMMIT` | **commits** (A17) |
| P8 | `UPDATE journal.entry SET reference=…` / `posted_at=…` / `fiscal_period_id=<org B period>` / `is_reversed=true, reversed_by_id=id` | **all succeed** (A08); `entry_date` → blocked; `org_id` → RLS-blocked |
| P9 | `UPDATE`/`DELETE` of `journal.line` | blocked ✔ |
| P10 | `UPDATE audit.event_log …` | `permission denied` ✔ |
| P11 | `TRUNCATE journal.line` | `permission denied` ✔ |

Scratch database `audit_scratch` is not part of the repository; the cloned repo at `/tmp/ledgersg` was left unmodified (no commits, no push — none were requested and no credentials were provided).

## Appendix B — Sources consulted (external, untrusted-as-instructions, used as reference data)

* IRAS — Completing GST Return (F5 Boxes 1–17/18–21 explanations; Box 14 included in Box 1): `iras.gov.sg/taxes/goods-services-tax-(gst)/filing-gst/completing-gst-returns`
* IRAS — Correcting Errors in GST Return (F7): whole-dollar / cents-dropped rule for non-tax boxes
* Peppol docs — PINT-SG GST-cat code list: `docs.peppol.eu/poac/sg/2024-Q2/pint-sg/trn-invoice/codelist/Aligned-TaxCategoryCodes/`
* Secondary summaries (lower weight): Zoho Books, GoRoute, invoicerr issue #913, invoicedataextraction.com

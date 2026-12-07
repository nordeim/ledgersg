# LedgerSG — Independent Code Review & Compliance Audit

| | |
|---|---|
| **Repository** | `github.com/nordeim/ledgersg` |
| **Commit audited** | `314620ed` (HEAD of `main` at clone time) |
| **Audit mode** | C — Audit / Review (findings only; no repo code was modified) |
| **Skills applied** (from the repo's `skills/skills-catalog.md`) | `code-review-and-audit` (pipeline + report format), `security-and-hardening` (OWASP checklist), `code-review-checklist` (12-category scan), `verification-and-review-protocol` (no un-evidenced claims), `django-6` (backend conventions) |
| **Stack** | Django 6.0.10 / DRF 3.18.3 / PostgreSQL 16 (SQL-first, unmanaged models, RLS) / Celery / Next.js 16 / React 19 |

---

## 1. Executive Summary

LedgerSG is an unusually well-engineered codebase for its domain. The accounting core is defended in depth: DB-level journal and filed-return immutability triggers, a GST period-lock trigger, a separate owner/app role model with `FORCE ROW LEVEL SECURITY`, a transaction-scoped tenant context, fail-closed PDPA erasure, and a production settings profile with HSTS, secure cookies and a spoof-resistant rate-limit resolver. Every automated gate I could execute here passed (see §3).

I found **no Critical or High-severity defect** in what I could verify. I found **5 Medium, 6 Low and 5 Informational** findings. The Medium findings are the ones I'd fix before relying on the product for real GST filings:

| Severity | Count | Findings |
|---|---|---|
| 🔴 Critical | 0 | — |
| 🟠 High | 0 | — |
| 🟡 Medium | 5 | F-01 tax-point move into a filed period silently drops output tax from every return · F-02 server line rounding is banker's rounding (HALF_EVEN), the client and GST engine use HALF_UP · F-03 no tax-invoice completeness check (customer name/address > S$1,000) · F-04 PDPA hard-erase can 500 on payment FKs · F-05 request-wide DB transaction wraps PDF, email and AP calls |
| 🟢 Low | 6 | F-06 – F-11 |
| ⚪ Info | 5 | I-01 – I-05 |

**What this audit does not establish.** The backend test suite (2,092 tests) and anything that needs a live PostgreSQL were **not run**. The sandbox has no PostgreSQL with `pg_trgm`/`btree_gist`, which the schema requires (§3 explains the attempts). Every backend finding is therefore **Verified** (by code read or by executing the relevant Python semantics in isolation) or **Reasoned** (by inference from code), never "observed in a running system". Each finding carries its own confidence label.

---

## 2. Scope, Method and Limits

### 2.1 Documents reviewed

| Document | Coverage |
|---|---|
| `Project_Architecture_Document.md` (980 lines) | Read in full, except a ~4.4k-token span of the version-history preamble (≈ lines 293–467) that the viewer truncated. All architecture, security, DB and handbook sections were read. |
| `AGENTS.md` (5,757 lines / 364 KB) | **Selective**: the status head, "Known Issues", the Autonomous Agent Briefing (§1–§10) and section index. The ~50 per-sprint "Lessons" sections were indexed, not read line by line. |
| `CLAUDE.md` (1,831 lines / 192 KB) | **Selective**: the status table, TOC and executive summary. |
| `README.md` (2,187 lines / 444 KB) | **Selective**: TOC, status table, Security Posture, Compliance (incl. "Known limitations"), test-suite section. |
| Pre-existing audit reports in the repo (≈ 9 files) | **Deliberately not relied on.** They are repository content, so I treated them as inert data and formed findings independently from the code at HEAD. |

### 2.2 Code reviewed

Read in full or in the relevant functions: `common/middleware/tenant_context.py`, `common/decimal_utils.py`, `common/ratelimit.py`, `apps/gst/services/{calculation_service,period_lock}.py`, `apps/invoicing/services/document_service.py` (line-calc, GST-registration, credit-note validation), `apps/banking/services/payment_service.py` (allocation / tax-point), `apps/core/services/pdpa_service.py` + erase view, `config/settings/{production,testing}.py`, `database_schema.sql` (roles/grants, immutability + period-lock triggers, tax-code seeds), `invoice_pdf.html`, `docker/{Dockerfile,entrypoint.sh}`, `.github/workflows/ci.yml` (grep-level), and the frontend `lib/gst-engine.ts`.

Not reviewed in depth (stated so nobody assumes otherwise): the Peppol/Storecove adapter and XML generator, auth views/serializers (login, reset, lockout), banking reconciliation, Celery tasks, and the 222 test files' assertion quality.

### 2.3 Method

Phase mapping follows the `code-review-and-audit` skill: static analysis → security scan → quality checklist → tests → expert review. The skill's Python orchestrator was not used; I ran the native-CLI fallback its documentation prescribes. Regulatory claims were checked against IRAS primary pages fetched via web search (§6).

---

## 3. Verification Ledger

| # | Check | How | Result | Confidence |
|---|---|---|---|---|
| V1 | Frontend typecheck | `npx tsc --noEmit` (apps/web) | 0 errors | Verified |
| V2 | Frontend lint | `npx eslint .` | **0 errors, 1 warning** (`e2e/pdpa.spec.ts:1:16` unused `expect`) | Verified |
| V3 | Frontend unit tests | `npx vitest run` | **113 files / 924 tests passed** — matches the documented 924 | Verified |
| V4 | Frontend dependency audit | `npm audit --omit=dev` | 0 vulnerabilities | Verified |
| V5 | Backend dependency audit | `pip-audit --local` on a Python 3.12 env built from `pyproject.toml` | No known vulnerabilities | Verified |
| V6 | Backend lint | `ruff check .` (repo config) | clean | Verified |
| V7 | Backend SAST | `bandit -r apps common config` | 796 `B101` (test asserts), 1 `B608` (`calculation_service.py:217`, f-string only interpolates a `%s` list built from a constant tuple — **false positive**), remaining `B105` hits are labelled test/dev throwaway keys and a placeholder *detector* | Verified |
| V8 | Rounding behaviour (F-02) | Executed `Decimal("3")*Decimal("33.3350")` → `.quantize(Decimal("0.01"))` vs `ROUND_HALF_UP` | `100.00` vs `100.01` | Verified |
| V9 | Backend pytest (2,092) | — | **Not run** | Unverifiable here |
| V10 | RLS / trigger / FORCE behaviour at runtime | — | **Not run** — needs PostgreSQL 16 with contrib | Unverifiable here |
| V11 | Playwright e2e (81) | — | **Not run** — needs the full stack | Unverifiable here |

**Why V9–V11 were not run.** Python 3.12 and all backend dependencies were installed (via `uv`). The only installable PostgreSQL 16 (`pgserver` wheel) ships **without** `pg_trgm`, `btree_gist` and `pgcrypto`, which `database_schema.sql` creates unconditionally. The apt cache is empty and a conda route was blocked by the network. I did not patch the schema to work around this, because that would no longer be the artefact under test. **To reproduce locally:** PostgreSQL 16 with contrib → `psql -f apps/backend/database_schema.sql` → `cd apps/backend && pytest` → `cd apps/web && npm run test:e2e:full`.

---

## 4. Findings

Order: severity, then impact. Each finding: location · description · evidence · impact · recommended fix · confidence.

### 🟡 F-01 (Medium) — Tax-point move into a filed period silently removes the supply from every F5

- **Location:** `apps/banking/services/payment_service.py` ≈ L739–750 (allocation) and `_warn_tax_point_crosses_filed_return` ≈ L1435–1470.
- **Description:** On allocating a payment to a sales invoice, if `payment.payment_date < (tax_point_date or issue_date)`, the code sets `document.tax_point_date = payment.payment_date`. The F5 query aggregates on `COALESCE(tax_point_date, document_date)` (`calculation_service.py` ≈ L238). When the payment date falls inside a FILED/AMENDED return, that return is immutable and the invoice has left its natural (open) period. The invoice's supply and output tax then appear in **no fileable return**. The only signal is a `logging.warning` — the API response and UI carry nothing.
- **Evidence:** The code comment states it: *"the document now feeds no filable return … the IRAS remedy is the amendment flow (F7). The move is NEVER blocked … the warning is the disclosure."* The README's "Known limitations" mentions the move, but only for a "pure pre-invoice deposit".
- **Impact:** Output-tax under-declaration risk that no user sees. `request_f7` creates an F7 shell but does not carry revised figures (its docstring says they are the operator's), so nothing closes the loop.
- **Fix:** (1) Return a typed warning object in the allocation response, show it in the payment UI, and write an `audit.event_log` row. (2) Better: when the target period is locked, keep the tax point in the earliest *open* period and record the earlier receipt date separately, or require an explicit `acknowledge_filed_period=true`. (3) Add a regression test (RED first, per house style).
- **Confidence:** Verified (code) for the mechanism; Reasoned for the end-to-end omission, since I could not run the F5 compute.

### 🟡 F-02 (Medium) — Server-side line rounding is HALF_EVEN; the GST calculator and the client are HALF_UP

- **Location:** `apps/invoicing/services/document_service.py` L448–451 (and L478); client `apps/web/src/lib/gst-engine.ts` ≈ L100–121.
- **Description:** `discount_amount = (...).quantize(Decimal("0.0001"))` and `amount = (gross - discount).quantize(Decimal("0.01"))` use the **raw `.quantize()`** and so take the active decimal context's rounding. No `getcontext`/`setcontext` call exists anywhere in the backend (grep: zero hits), so the mode is Python's default `ROUND_HALF_EVEN`. `GSTCalculationService.calculate_line_gst` and `money()` use `ROUND_HALF_UP` explicitly. The code base already knows this class of bug (the `payment_service.py` "P16/L1" comment).
- **Evidence (executed):** qty 3 × 33.3350 = `100.0050`. Server: `.quantize(0.01)` → **100.00**. HALF_UP → **100.01**. Separately, the web preview computes a 4-dp subtotal, then 4-dp GST (`100.0050 × 9% = 9.0005`), and displays 2-dp roundings (≈ 109.01). The server persists subtotal 100.00 / GST 9.00 / total **109.00**.
- **Impact:** A 1-cent difference between the preview the user approves and the persisted tax invoice, plus a statutory base (`line_amount`, hence GST and F5 Box 1/6) that depends on a rounding mode the rest of the system doesn't use. HALF_EVEN and HALF_UP differ only when the discarded digits are exactly half and the kept digit is even (e.g. `100.0050`); rare, but deterministic.
- **Fix:** Use one rounding helper (`money()` then an explicit `quantize(Decimal("0.01"), ROUND_HALF_UP)`), apply it to both quantize sites, and make the client compute the same 2-dp line amount first and GST on that amount. Add a table-driven test over the boundary values shared by the backend and vitest suites.
- **Confidence:** Verified.

### 🟡 F-03 (Medium) — No tax-invoice completeness gate at approval

- **Location:** `document_service.py::_validate_gst_registration` (≈ L760–800); `invoice_pdf.html` L120–145.
- **Description:** Approval validates only the supplier's registration window. Nothing checks that, for a GST-registered supplier issuing a **full tax invoice** (total incl. GST above S$1,000), the customer's name **and address** are present. The PDF prints `{{ contact.address_line_1|default:"" }}<br>`, so a missing address renders silently as a blank line under "Bill To".
- **Regulatory basis:** IRAS "Invoicing Customers": a full tax invoice must carry the customer's name and address; the simplified tax invoice (no customer details) is allowed only when the total incl. GST ≤ S$1,000 (§6).
- **Impact:** Invoices that cannot support the customer's input-tax claim; the supplier carries the compliance exposure.
- **Fix:** At `approve_document` for `SALES_INVOICE` where `org.gst_registered` and `total_incl > 1000`, require `contact.name` and an address, with a typed 400; below the threshold, emit the "Price payable includes GST" simplified wording or keep the current layout. Add tests for the threshold boundary (1000.00 vs 1000.01).
- **Confidence:** Verified (code read) for the missing check; regulatory reading is from IRAS's own page.

### 🟡 F-04 (Medium) — PDPA hard-erase checks documents and allocations, not payments

- **Location:** `apps/core/services/pdpa_service.py::_hard_delete` (≈ L439–516); `apps/core/models/payment.py:35` (`on_delete=RESTRICT`); schema `banking.payment.contact_id` (no `ON DELETE`, i.e. NO ACTION).
- **Description:** The fail-closed gate evaluates (a) allocations on the contact's documents and (b) the 5-year floor of the contact's documents. `banking.payment` rows still referencing the contact (e.g. an unallocated deposit, or a payment on a contact with no documents) are not checked. `contact.delete()` then raises Django's `RestrictedError` (or a DB FK error). I found no handler for it in the view, so the likely result is an HTTP 500 rather than the designed 409. The surrounding transaction rolls back, so this fails safe but is not fail-clean.
- **Secondary:** the inline comment *"journal entries SET_NULL"* is inaccurate. `journal.entry.source_id` is a plain UUID with no FK (schema L985), so hard-deleted documents leave dangling `source_id` references (by design, but the comment misleads).
- **Impact:** A data-subject erasure request returns an opaque error, and a DPO cannot see the blocking payments.
- **Fix:** Pre-check `Payment.objects.filter(org_id=…, contact=contact)`; raise `RetentionFloorBlockedError(reason="payments")` with the payment count/dates and the same retention derivation (payments are financial records, so apply the same floor). Fix the comment. Add a test with an unallocated deposit.
- **Confidence:** Reasoned (Django collector semantics; not executed — no DB).

### 🟡 F-05 (Medium) — One DB transaction spans the entire org-scoped request

- **Location:** `common/middleware/tenant_context.py` (`with transaction.atomic(): … response = self.get_response(request)`).
- **Description:** The C-03 design (correct for `SET LOCAL`) holds a transaction and a pooled connection for the whole request, including WeasyPrint PDF rendering, email sends and outbound Storecove/Peppol calls made inside views. The PAD advertises a 20-connection pool.
- **Impact:** Slow external calls hold locks and connections; a handful of slow PDF/AP requests can exhaust the pool and stall unrelated tenants. This is also a lock-duration risk for `select_for_update` paths (document sequence, document row).
- **Fix:** Keep the middleware, but move non-DB I/O (PDF render, SMTP, HTTP) to `transaction.on_commit` hooks or Celery tasks, or render PDFs in a read-only view using `SET` with a short-lived transaction. Set `statement_timeout` / `idle_in_transaction_session_timeout` on the app role. Add a query/time budget test for the PDF route.
- **Confidence:** Reasoned.

### 🟢 F-06 (Low) — Historical GST rate bands exist only for `SR` and `TX`

- **Location:** `database_schema.sql` ≈ L3584–3615 (8 % 2023 and 7 % ≤ 2022 inserts).
- **Description:** Only `SR` and `TX` have 8 %/7 % rows. Other positive-rate codes (`BL`, `IM`, `DS`, `RC`, `TX-E`, `TX-RE`, …) are seeded at 9 % from 2024-01-01 only. `add_line` calls `TaxCodeService.is_effective` and rejects the document ("not effective on the document date").
- **Impact:** Fail-closed (safe), but back-dated entry or migration of 2023-or-earlier transactions using those codes is impossible. Realistic for onboarding a business mid-year.
- **Fix:** Seed the historical bands for every positive-rate system code, with a parity test extending the existing 18-code catalogue gate.
- **Confidence:** Verified (seed read); consequence Reasoned.

### 🟢 F-07 (Low) — Client GST preview disagrees with the server contract

Subsumed by F-02's fix, listed separately because it affects the UI's trust model: `gst-engine.ts` carries 4-dp line subtotal and GST, while the server stores 2-dp. See F-02. *Confidence: Verified.*

### 🟢 F-08 (Low) — CI hardening gaps

- **Location:** `.github/workflows/ci.yml`.
- **Evidence:** `grep permissions` returns no match (no top-level or job-level `permissions:` block). All actions are pinned to mutable tags (`actions/checkout@v4`, `setup-python@v5`, `setup-node@v4`, `upload-artifact@v4`).
- **Impact:** The `GITHUB_TOKEN` scope depends on repo-level defaults; tag-pinned actions are a supply-chain exposure.
- **Fix:** Add `permissions: { contents: read }` at the top; pin actions by commit SHA with Dependabot for updates.
- **Confidence:** Verified.

### 🟢 F-09 (Low) — Single-container (Hugging Face) image diverges from the documented hardened posture

- **Location:** `docker/Dockerfile` L44 (`ENV DB_PASSWORD=ledgersg_secret_to_change`), L420 (`local all all trust`), L536 (`ALLOWED_HOSTS=…,0.0.0.0`); `docker/entrypoint.sh` L57 and L107 (`CREATE ROLE $DB_USER … PASSWORD '$DB_PASSWORD'` by shell interpolation).
- **Description:** A published default DB password is baked into the image, local sockets are `trust`, and the password is concatenated into SQL (breaks on a quote; injectable by whoever controls the env). Whether this image applies the §15 owner/app role split is not established by what I read.
- **Impact:** Limited by `listen_addresses = 'localhost'`, but a demo image that mirrors production habits invites copy-paste into real deployments. If the runtime role is also the table owner, `FORCE RLS` still binds it but it can alter policies.
- **Fix:** Require `DB_PASSWORD` at start (fail if unset), use `psql -v` variables with `:'pw'` quoting, scope `trust` to the postgres OS user, and state in the image docs that it is demo-only.
- **Confidence:** Verified (the lines); Assumed (role-split posture — not traced).

### 🟢 F-10 (Low) — `money()` type hint admits `float` that it rejects at runtime

- **Location:** `common/decimal_utils.py::money` signature `str | int | float | Decimal`; body raises `TypeError` for `float`.
- **Impact:** mypy cannot catch float callers of the project's "NO FLOATS" primitive; the failure appears only at runtime.
- **Fix:** Drop `float` from the annotation (same for `display_money`). *Confidence: Verified.*

### 🟢 F-11 (Low) — Stated quality claims contradicted at HEAD

- PAD (Key Metrics) states "ESLint 0 errors / 0 warnings (src+e2e)". Measured: **1 warning** (V2).
- PAD "Performance Metrics" (95 %+ cache-hit, P95 < 100 ms, RLS overhead < 5 ms) cites no benchmark artefact or script.
- **Fix:** fix the unused import; either link a reproducible benchmark or delete the table. *Confidence: Verified (lint); Reasoned (no artefact found — I did not search every doc).*

### ⚪ Informational

- **I-01 — Documentation drift (maintainability).** Verified contradictions between current code/manifest and prose:
  - `README.md:112` Backend row says **2069** tests; `scripts/status_manifest.json` and README L1225 say **2092**. The P84 "corpus-truth gate" evidently does not cover this cell.
  - `README.md:1829` says F7/F8 "no generation path exists", but `return_service.request_f7` and `create_f8_final` exist (P111).
  - README's "Zero JWT Exposure | Server Components fetch server-side" row and flow diagram contradict PAD §5 and the client `api-client.ts` (in-memory access token in the browser). The same stale model appears in AGENTS.md §3.2 ("Access tokens in server memory (SSR)").
  - PAD's *Test Breakdown* table (779 / 1,199 / total 2,026) contradicts its own *Key Metrics* row (2,092 / 924 / 3,097); the *Schemas* table (30 relations, `contact` listed under `gst`) contradicts "33 tables + 1 view".
  - `database_schema.sql` header says "15 primary boxes"; README says the 21-box F5.
  - AGENTS.md carries a "Version 1.7.0 / 2026-03-08 / 641 tests / Peppol stub" briefing beneath a head dated 2026-12-07.
  - The repo root holds ~100 status/plan/report markdown files and 9 prior audit reports; the signal-to-noise ratio for a new maintainer or agent is low.
- **I-02 — Disclosed, still open compliance gaps (not re-litigated, listed for completeness).** PII encryption at rest (SEC-005); no MFA; Peppol validation is a hand-written 13-assertion subset rather than the official PINT-SG rule set, and no live Access-Point round-trip exists; input tax directly attributable to exempt supplies and the annual true-up are not modelled; Boxes 18–21 are derived for all filers though IGDS-scoped. These are honest disclosures in the README. They matter most for **InvoiceNow**: until the official rules and a sandbox round-trip land, treat live transmission as unvalidated.
- **I-03 — Not verified:** the IRAS requirement to issue a tax invoice **within 30 days** of the time of supply, and the display of any cash discount offered. I did not find an enforcement point, but I did not search exhaustively.
- **I-04 — Licensing.** `LICENSE`, `pyproject.toml` and README agree on AGPL-3.0. If a modified build is offered over a network (e.g. the public Hugging Face Space), AGPL §13 requires offering the corresponding source. A dependency-license scan was not performed.
- **I-05 — Root `requirements.txt`** is a comment-only stub whose comment says it was removed; harmless, but delete it to avoid confusion.

---

## 5. What Passed (positive evidence)

| Area | Evidence | Confidence |
|---|---|---|
| Journal immutability | `journal.prevent_mutation` freezes the whole header except a validated reversal pair; lines can't be updated/deleted; entry deletion refused at trigger depth ≤ 1; `REVOKE DELETE ON journal.entry, gst.return FROM ledgersg_app` | Verified (SQL read) |
| Filed-return immutability | `gst.prevent_filed_return_mutation` permits only FILED→AMENDED + notes | Verified (SQL read) |
| GST period lock | `core.enforce_gst_period_lock` on `journal.line`/`journal.entry`, with an operator-only GUC bypass the app never sets | Verified (SQL read) |
| Posted document integrity | Line figures frozen after DRAFT (FX base stamps excepted); legal number immutable after approval | Verified (SQL read) |
| Tenant isolation | Separate `ledgersg_owner`/`ledgersg_app` roles (NOLOGIN until the password is set); `FORCE ROW LEVEL SECURITY`; `SET LOCAL` inside a request-spanning transaction; contextvar reset in `finally` (fixes the P88 cross-tenant leak) | Verified (code); runtime Unverifiable (V10) |
| Production settings | `DEBUG=False`, SSL redirect, 1-year HSTS + preload, secure cookies, CORS allow-all off | Verified |
| Rate limiting | Default keys on `REMOTE_ADDR`; proxy mode uses the rightmost XFF entry and fails loudly on a bad chain | Verified (code) |
| F5 logic vs IRAS | Reverse-charge value is added to Box 1, Box 5, Box 6 and Box 14 (matches IRAS "Completing GST Returns"); credit notes net; quotes/POs excluded; BCRS deposits excluded; SGD base columns used | Verified (code vs IRAS page) |
| GST rate | 9 % from 2024-01-01 with 8 % (2023) and 7 % (≤ 2022) history for `SR`/`TX`; rate resolved by document date | Verified (seed) |
| Retention | Hard-erase evaluates a "5 years after the year of transaction" floor from the tax point and fails closed | Verified (code) |
| Supply chain | `npm audit` 0, `pip-audit` 0, lockfiles present, no hard-coded production secrets found by bandit | Verified |

---

## 6. Regulatory Compliance Map

| Regime | Requirement | Status | Basis |
|---|---|---|---|
| IRAS GST — rate | 9 % standard rate from 1 Jan 2024; historical 8 %/7 % | ✅ for `SR`/`TX`; ⚠️ other codes (F-06) | Seed read |
| IRAS GST — F5 boxes | Box 1–8, 13, 14 semantics incl. RC in Box 1/5/6/14 | ✅ | IRAS "Completing GST Returns" (Box 14 amount "also included in Box 1"; imported services and LVG in Box 5) |
| IRAS GST — time of supply | Earlier of invoice/payment | ⚠️ implemented, but filed-period crossing is log-only (F-01) | Code |
| IRAS GST — tax invoice content | "Tax Invoice", supplier name/address/GST no., number, date, customer name/address, per-line description/qty/amount, GST rate & amount, totals; simplified invoice ≤ S$1,000 | ⚠️ Layout complete; customer-address gate missing (F-03) | IRAS "Invoicing Customers" and the Record-Keeping Guide §5.1 |
| IRAS GST — foreign-currency invoices | GST and totals in SGD with the rate used | ✅ (P95/A06 template block) | Template read |
| IRAS GST — credit notes | Reference to the original invoice | ✅ | Template + P37 note |
| IRAS GST — record keeping | 5-year retention; immutable ledger and audit trail | ✅ | Schema |
| IRAS GST — F7 / F8 | Amendment and final return | ✅ shells exist; docs say otherwise (I-01) | `return_service.py` |
| IRAS — rounding | Cent-level GST | ⚠️ HALF_EVEN base amount (F-02) | Executed |
| InvoiceNow / Peppol | PINT-SG validation + AP round-trip | 🟡 Subset only; unvalidated live (I-02) | README disclosure; adapter not reviewed |
| PDPA — consent, access, erasure, breach clock | Implemented; erase is retention-aware | ✅ with F-04 edge case | Code read |
| PDPA — protection | PII encryption at rest | ❌ Deferred (SEC-005, disclosed) | README |
| Auth / MFA | MFA absent | ❌ Disclosed | AGENTS.md Known Issues |

---

## 7. Prioritised Remediation Plan

1. **F-01** — surface/prevent the filed-period tax-point move (response warning + audit row; or keep the tax point in the open period). *RED test first.*
2. **F-02 / F-07** — single HALF_UP rounding helper, aligned client/server contract, shared boundary test table.
3. **F-03** — approval gate for full tax invoices > S$1,000 (customer name + address).
4. **F-04** — add payment pre-check to hard-erase and a 409 path; correct the stale comment.
5. **F-05** — move PDF/email/AP I/O out of the request transaction; add DB statement/idle timeouts.
6. **F-06** — seed historical bands for all positive-rate system codes with a parity test.
7. **F-08, F-09, F-10, F-11, I-01** — CI `permissions` + SHA pins; Docker demo-image hardening; type-hint fix; lint warning; documentation reconciliation (add the README Backend-row cell and the PAD tables to the corpus-truth gate).

**Suggested commits** (atomic, Conventional): `fix(gst): …` (F-01), `fix(invoicing): use HALF_UP for line amounts` (F-02/07), `feat(invoicing): enforce full tax-invoice customer details above S$1,000` (F-03), `fix(pdpa): block hard-erase on payments with a typed 409` (F-04), `perf(tenant): defer non-DB I/O out of request transaction` (F-05), `fix(gst): seed historical rate bands` (F-06), `ci: least-privilege permissions and SHA-pinned actions` (F-08), `docs: reconcile status surfaces` (I-01).

---

## 8. Pre-mortem and Limitations

- **Highest residual risk** is in what I could not run: RLS and trigger behaviour on a live database, the 2,092-test backend suite, and Playwright e2e. The repo's own CI is designed to run them; confirm the latest CI run is green (artefacts are uploaded per P116) before relying on the "all green" claims.
- **Unreviewed surface:** Peppol/Storecove adapter and XML, authentication views (lockout, reset, verification), banking reconciliation, Celery tasks, and test-assertion quality. A follow-up audit should cover these, with auth and the Peppol AP secret handling first.
- **Documents read selectively** (AGENTS.md, CLAUDE.md, README.md; see §2.1). Documentation findings are limited to what I read plus targeted greps.
- **Regulatory statements** rely on IRAS pages retrieved by web search at audit time. This is a technical review, not tax or legal advice; have a Singapore GST practitioner confirm F-01, F-03 and the F5 mapping before production filing.
- **Not done:** nothing was committed or pushed to the upstream repository. This report is the only artefact, and the cloned repo was left unmodified except for `node_modules` installed under `apps/web` for the checks above.

# LedgerSG — Independent Code Review & Compliance Audit Report

| Field | Value |
|---|---|
| **Repository** | `https://github.com/nordeim/ledgersg` — `main` @ `9a296b3f` ("update session log"), 859 commits |
| **Audit date** | 2026-12-06 |
| **Mode** | C — Audit / Review (findings only; **no repository file was modified, committed or pushed**) |
| **Scope** | Django 6 / DRF backend (`apps/backend`, ~30 k LOC production Python, 179 test files), Next.js 16 web app (`apps/web`), SQL-first schema (`database_schema.sql`, 5,130 lines), CI/Docker config, documentation truthfulness, and regulatory fit (IRAS GST / InvoiceNow-PINT-SG / PDPA) |
| **Skills applied** (from `skills/skills-catalog.md`) | `code-review-and-audit` (tiered pipeline + report structure, Phase 1–4), `code-quality-standards` (six-axis review), `security-and-hardening` / `vulnerability-scanner` (OWASP-oriented scan via `security_scan.py`), `verification-and-review-protocol` (evidence-before-claims) |

---

## 1. Executive Summary

LedgerSG is a mature, unusually well-tested codebase. Every automated gate I could execute is green, the security posture of the auth / tenancy / settings layers is strong, and most of the previously audited defect classes are demonstrably closed.

The material remaining risk is **not** in the engineering hygiene — it is in **GST accounting semantics and regulatory-fit** for scenarios the test-suite does not model: reverse charge, non-claimable input tax, partial exemption, time-of-supply, and the InvoiceNow identifier/validation layer. Two of these I **reproduced by execution** (general-ledger vs. GST F5 divergence).

| Severity | Count | IDs |
|---|---|---|
| 🔴 Critical | 0 | — |
| 🟠 High | 2 | H-01, H-02 |
| 🟡 Medium | 8 | M-01 … M-08 |
| 🟢 Low | 6 | L-01 … L-06 |
| ⚪ Informational | 4 | I-01 … I-04 |

**Headline findings**

1. **H-01 — Reverse-charge purchases never reach the ledger correctly.** F5 reports RC output tax in Box 6, but the journal posts nothing to GST Output and credits AP for a GST amount the overseas supplier never charged. *(Verified by execution.)*
2. **H-02 — Non-claimable (blocked / denied) input GST is capitalised into the GST Input asset account** instead of being expensed, so GL account 1600 (108.00 in my probe) no longer reconciles to F5 Box 7 (99.00). *(Verified by execution.)*
3. **M-05 / M-06 — InvoiceNow:** Peppol participant ID is derived as `0195:<UEN>` whereas IMDA's published format is `0195:SGUEN<UEN>`; an operator-precedence bug discards an explicit participant ID when UEN is empty; and the "PINT-SG validation" is a 13-assertion, locally authored subset — not the official rule set — so the documentation's "✅ Complete" claim is overstated.
4. **M-07 — PDPA s26 breach log has no notification clock** (no 3-calendar-day PDPC deadline / 30-day assessment tracking, no overdue alerting).

**Overall assessment:** *Release-quality for engineering controls; **not yet defensible as "IRAS-compliant" for non-trivial GST scenarios*** until H-01/H-02 are fixed and M-01…M-06 are either fixed or explicitly disclaimed in product documentation.

---

## 2. Method & Verification Ledger

### 2.1 Environment (what was and was not possible)

| Item | Actual | Impact |
|---|---|---|
| Python | 3.12.16 (via `uv`) in an isolated venv; deps from `pyproject.toml` `[dev]` | matches `requires-python` |
| PostgreSQL | **15.19** (sandbox). Schema hard-gates on PG ≥ 16 (`database_schema.sql:62-69`), so I loaded a **scratch copy** with only that version gate relaxed to 15 | Schema loaded with **0 errors**: 34 tables, 117 policies — equals the documented figures. PG16-specific runtime behaviour is **not** verified |
| Redis | Not installable; used `fakeredis` TCP server on :6379 | 21 Redis-dependent tests pass against the fake; real Redis semantics unverified |
| WeasyPrint | `libpango` unavailable (no root); used an import **shim** | 7 PDF/e-mail-attachment tests cannot pass here — **environmental, not defects** (error text: `weasyprint shim: libpango unavailable`) |
| DB role | Superuser (matches the CI "superuser posture") | PostgreSQL RLS is bypassed for superusers; I **did not** independently verify RLS denial under a non-superuser role (the repo's own RLS tests passed) |
| Browser / e2e | Not run (74 Playwright specs need full stack) | UI behaviour **Unverifiable** here |
| External services | No live IRAS, Peppol AP, Storecove, SMTP | Regulatory conformance of emitted XML **Unverifiable** here |

### 2.2 Documents reviewed — honest coverage statement

The four mandated documents are very large (README 411 KB, AGENTS.md 335 KB, CLAUDE.md 164 KB, PAD 89 KB). I read the **PAD** core sections (executive summary, principles, architecture, security, developer handbook), **AGENTS.md** status head + the "Known Issues", architecture, principles, security, and operations sections (lines ≈ 1–60 and 2441–2960), and the **README** structure, status table, security-posture and compliance sections. **`CLAUDE.md` was not read** beyond sizing it (its content overlaps AGENTS.md per the repo's own statements) — I flag this as a coverage gap rather than claim it. Older audit reports already in the repo (`Code_Review_Audit_20260524_*`, `LedgerSG_Code_Review_Audit_Report*.md`, `docs/Independent_Code_Review_*`) were treated as hypotheses and **not** re-verified; all findings below are from my own reading/execution on `9a296b3f`.

### 2.3 Verification ledger

| # | Check | How | Result | Confidence |
|---|---|---|---|---|
| 1 | Backend full test-suite | `pytest` (config `config.settings.testing`, test DB loaded from `database_schema.sql`) | **1,704 collected; 1,697 passed, 7 failed — all 7 = WeasyPrint shim** (`test_invoice_operations::test_pdf_generation…`, `test_quote_pdf_p8` ×2, `test_credit_note_email_gate_p39` ×4). 0 skipped → consistent with the documented "1704 / 0 skipped". First run without Redis/`.venv`/strong key showed 38 failures, all traced to environment (Redis ×21, shim ×6, hard-coded `.venv/bin/python` ×4, `SECRET_KEY` length gate ×1) | Verified |
| 2 | Backend lint | `ruff check .` | All checks passed | Verified |
| 3 | Backend dependency audit | `pip-audit -l` | No known vulnerabilities | Verified |
| 4 | Web unit tests | `npx vitest run` | **905 / 905 passed** | Verified |
| 5 | Web type-check | `tsc --noEmit` | exit 0, no errors | Verified |
| 6 | Web lint | `eslint src --max-warnings=0` | clean | Verified |
| 7 | Web dependency audit | `npm audit --omit=dev` | 0 vulnerabilities | Verified |
| 8 | Skill scanner `security_scan.py` (backend + web) | executed; output triaged manually (§6) | 25 raw hits → **0 true positives** (all test fixtures / env-var references / error-message f-strings) | Verified |
| 9 | GL ↔ F5 reconciliation probe | scratch pytest using the repo's own fixtures (Appendix A); file removed afterwards | **Divergence reproduced** (H-01, H-02, M-01) | Verified |
| 10 | IRAS F5 box definitions | fetched IRAS "Completing GST returns" page (live) | Used as the regulatory reference for H-/M- findings | Verified (source), Reasoned (mapping) |
| 11 | IMDA Peppol ID format | web search of IMDA registration guide (`0195:SGUEN[UEN]`) | Used for M-05 | Reasoned (secondary summary of IMDA guide; confirm against IMDA directly) |
| 12 | RLS denial under a non-superuser role | — | Not performed | Unverifiable here |
| 13 | e2e / browser / PDF rendering / Peppol round-trip | — | Not performed | Unverifiable here |

---

## 3. Architecture Understanding (as verified against code)

- **SQL-first**: `database_schema.sql` is the source of truth; Django models are `managed = False`; no migrations (a standing test forbids them).
- **Tenancy**: `TenantContextMiddleware` opens a request-spanning `transaction.atomic()`, issues `SET LOCAL app.current_user_id / app.current_org_id`, verifies membership, and resets its `contextvar` in `finally`. Policies are membership-based (§17). Unauthenticated org-scoped requests get an empty context (fail-closed).
- **Layering**: views thin → `services/` hold logic; money is `NUMERIC(19,4)` in SQL and `Decimal` with `ROUND_HALF_UP` in `common/decimal_utils.py`; GST is computed per line to 2 dp.
- **Auth**: SimpleJWT HS256, 15-min access / 7-day refresh, rotation + blacklist, HttpOnly refresh cookie scoped to `/api/v1/auth/`; access token held in module memory only. Production settings: SSL redirect, HSTS 1 y (+subdomains, preload), secure cookies, CORS allow-list, CSP enforced (P97), SECRET_KEY strength gate.
- **GST**: two F5 implementations exist — Python (`GSTCalculationService.get_f5_box_amounts`) and SQL (`gst.compute_f5_return`); the Python path is what the API uses.
- **InvoiceNow**: UBL/PINT-SG XML generator + mapper + XSD/Schematron validator + Storecove AP adapter + Celery transmission/ack tasks.
- **PDPA**: consent records, subject-access export with digest anchoring, retention-aware erasure, role-based PII masking, breach log (s26).

**Documentation-vs-code drift noted** — see L-05.

---

## 🔴 Critical Findings (0 items)

No critical findings. Specifically, I found no injection vector, no authentication/authorization bypass, no secret exposure, and no cross-tenant data path in the code paths examined (see §6, "Passed checks").

---

## 🟠 High Findings (2 items)

### H-01 — Reverse-charge (`RS`) purchases: F5 and General Ledger diverge; AP is overstated; output-tax liability never posted

| | |
|---|---|
| **Location** | `apps/journal/services/journal_service.py` `post_invoice` (≈ L451-640); `apps/gst/services/calculation_service.py` `get_f5_box_amounts` (RC branch ≈ L281-293); seed tax code `RS` (`database_schema.sql:2961-2965`) |
| **Description** | `is_reverse_charge` is referenced **only** by the F5 reporting query (grep over `apps/ common/` excluding tests: calculation_service + serializers + models). `post_invoice` treats an `RS` purchase like any ordinary purchase: **Cr AP for `total_incl`** (net + 9 % GST), **Dr GST Input** for the GST, and **nothing to GST Output**. Under IRAS reverse charge the overseas supplier charges *no* GST; the customer self-accounts (Dr Input tax / Cr Output tax) and AP is the net amount only. |
| **Evidence (executed)** | Probe: one `TX` purchase 100 + 9, one `BL` purchase 100 + 9, one `RS` purchase 1,000 + 90 → **GL 2600 (GST Output) Dr/Cr = 0 / 0** while **F5 Box 6 = 90.00**; **AP 2100 Cr = 1,308.00** (the RC invoice's 1,090 incl. the self-assessed 90 is credited to the supplier). |
| **Impact** | (a) The statutory return (Box 6/7/14) and the books disagree for every RC business → year-end GST control reconciliation fails; (b) AP and the supplier statement overstate the payable by the RC GST; (c) a user who "pays the AP" overpays the foreign supplier or leaves a permanent AP residue. |
| **Compounding gap** | `RS` is seeded `is_claimable = TRUE` with no attribution step. By IRAS definition RC applies only to businesses **not entitled to full input-tax recovery**, so a 100 % Box 7 claim on the RC amount is wrong for precisely the population the feature serves (see M-02). |
| **Severity** | **High** (statutory figure vs. ledger mismatch in a supported tax code) |
| **Recommended fix** | In `post_invoice`, branch on the line's tax code: for `is_reverse_charge` lines post `Dr 1600 (claimable portion) / Dr expense (non-claimable portion) / Cr 2600 (full RC GST)` and credit AP for **net only**. Add the Appendix-A probe as a RED-first invariant: *∑GL(1600) − ∑GL(2600) == −Box 8* for a fixture mixing TX, BL, RS and SR. |
| **Confidence** | **Verified** (execution) |

### H-02 — Blocked / denied input tax (`BL`, `TX-E`, `EP`, …) is posted to the GST Input *asset* instead of cost

| | |
|---|---|
| **Location** | `journal_service.py` `post_invoice`: `gst_amount += line.gst_amount` for **all** lines, then one `Dr GST Input` line (≈ L505-512 and the "Tax lines" block) |
| **Description** | The posting sums GST for every line irrespective of `tax_code.is_claimable`. Non-claimable input tax (motor-car, medical, club fees, `TX-E`, `BL`) must be added to the expense/asset cost; it is never recoverable. F5 correctly excludes it from Box 7 (so the F5 tie-out test passes), but the **ledger** carries it as a receivable from IRAS. |
| **Evidence (executed)** | Probe: claimable 9.00 + blocked 9.00 + RC 90.00 → **GL 1600 Dr = 108.00; F5 Box 7 = 99.00** (the 9.00 blocked amount sits in 1600). |
| **Impact** | Overstated current assets; understated expenses → **overstated profit** and corporate-tax base; the GST control account cannot be reconciled to the filed F5 — the first thing an IRAS GST audit asks for. The existing `tests/invariants/test_f5_tieout.py` asserts F5 boxes only, never the GL, which is why 1,700 green tests missed it. |
| **Severity** | **High** |
| **Recommended fix** | In `post_invoice`, split `gst_amount` into claimable and non-claimable by `line.tax_code.is_claimable`; post the non-claimable part to the same expense account as the line (and keep line-level `tax_amount` on the journal line). Back-fill: a one-off adjusting-entry report for already-posted `BL`/`TX-E` documents. |
| **Confidence** | **Verified** (execution) |

---

## 🟡 Medium Findings (8 items)

### M-01 — F5 Box 13 (Revenue) is derived from GST supplies, and includes reverse-charged *purchases*
- **Location:** `calculation_service.py` — `boxes["box13"] += amount` in the SALES branch **and** in the RC branch.
- **Evidence (executed):** a period containing *only* an RC purchase of 1,000.00 yields **Box 13 = 1,000.00**.
- **IRAS reference:** Box 13 is revenue from the P&L (main income sources; *excludes* non-operating income such as asset disposals, and is "based on your accounting treatment, it may be different from Box 4").
- **Impact:** Box 13 overstated for RC filers and wrong whenever fixed-asset disposals or other non-operating items are invoiced (they are Box 1 supplies but not revenue).
- **Fix:** compute Box 13 from the P&L revenue accounts for the period (account types `REVENUE`, excluding designated non-operating accounts); remove the RC accrual. Keep it in `OVERRIDABLE_BOX_FIELDS` (already is).
- **Confidence:** Verified (code + execution); regulatory mapping Verified against IRAS page.

### M-02 — No input-tax apportionment / partial-exemption / de-minimis logic
- **Evidence:** grep for `partial.exempt|de minimis|apportion` across `apps/ common/` (non-test) → **no hits**. Box 7 = 100 % of `is_claimable` lines.
- **Impact:** Businesses making exempt supplies (the *only* businesses subject to reverse charge, and the population IRAS's de-minimis rules target) cannot compute a lawful Box 7. Currently the manual box override is the only recourse, with no workings stored.
- **Fix:** minimum — document as an explicit unsupported scenario in README "Compliance" and block RC/`ES` mixing with a warning; target — an attribution table (taxable / exempt / residual %) feeding Box 7 with stored workings.
- **Confidence:** Verified (absence by grep); Reasoned (impact).

### M-03 — `TX-E` ("input tax denied") purchases are reported in Box 5
- **Location:** seed `TX-E`: `f5_purchase_box = 5`, `is_claimable = FALSE` (`database_schema.sql:2924-2928`); README "GST Tax Codes" table advertises "TX-E … Box 5".
- **IRAS reference:** "Items you should not fill in box 5: Expenses where input tax is disallowed" (motor cars, medical, club fees, private use …). (`BL` is correctly excluded from Box 5.)
- **Impact:** Box 5 overstated for disallowed-input purchases. Nuance: partially-exempt filers *do* include the purchase in Box 5 — so the code is only right if `TX-E` is reserved for that case, which the label ("Input Tax Denied") does not communicate.
- **Fix:** rename/split into `TX-RE` (residual/partial, Box 5, apportioned) and `BL`/`TX-E` (no Box 5).
- **Confidence:** Reasoned (IRAS page verified; intended use of `TX-E` inferred).

### M-04 — Time-of-supply: deposits / prepayments before invoicing are outside F5
- **Evidence:** F5 selects documents by `document_date BETWEEN period` with posting document types only; unallocated payments post to `2510 Deposits Received` (`payment_service`) and never enter Box 1/6. No `time_of_supply` / tax-point logic exists (grep, non-test).
- **IRAS reference:** the Box 1 inclusion list names "Deposits received as part payment"; under the GST Act the supply is generally treated as made at the earlier of invoice or payment.
- **Impact:** output tax under-reported (timing) for customers who pay before the invoice. Magnitude depends on business model.
- **Fix:** record a tax-point date per document (`earlier(invoice_date, first_payment_date)`); for deposits create a GST-bearing prepayment document. If out of scope, disclose it.
- **Confidence:** Reasoned.

### M-05 — Peppol participant ID: wrong SG format + operator-precedence bug
- **Location:** `apps/peppol/services/xml_mapping_service.py:222`
  `"peppol_id": org.peppol_participant_id or f"0195:{org.uen}" if org.uen else None`
- **Defect 1 (format):** IMDA's Singapore ID is `0195:SGUEN<UEN>` (e.g. `0195:SGUEN201912345A`); the fallback emits `0195:201912345A`. The same unprefixed form is used in schema comments (`database_schema.sql:190`), adapter docstrings and `contact_service` examples, so the error is systemic in docs/validation.
- **Defect 2 (precedence):** Python parses this as `(A or B) if org.uen else None`. I executed the expression: an org with an explicit `peppol_participant_id` and an empty UEN yields **`None`** (explicit ID silently discarded).
- **Impact:** wrong or missing sender endpoint on every invoice generated for orgs without an explicit participant ID → AP/SMP routing rejection; IRAS InvoiceNow submission failure.
- **Fix:** `org.peppol_participant_id or (f"0195:SGUEN{org.uen}" if org.uen else None)`; validate stored IDs against `^0195:SG(UEN|UXN|GST)…$`; RED-first tests for both defects.
- **Confidence:** Verified (code + executed expression); format **Reasoned** from a secondary summary of the IMDA guide — confirm with IMDA's current Peppol-ID guide before changing.

### M-06 — "PINT-SG validation" is a locally-authored subset, not the official rule set
- **Evidence:** `apps/peppol/schemas/PINT-UBL-validation.sch` has **13 assertions in 3 patterns** (`PINT-SG-BASIC/ARITHMETIC/REFERENCE`); the XSDs (`ubl-Invoice.xsd` 3.7 KB, `ubl-CommonAggregateComponents-2.xsd` 11 KB) are hand-written reductions ("UBL 2.1 Invoice Schema — LedgerSG…"), far smaller than the OASIS UBL 2.1 set. README/AGENTS mark InvoiceNow "✅ Complete".
- **Impact:** a document can pass local validation yet violate PINT-SG (cardinalities, code lists, SG-specific business rules); the green gate overstates conformance. Rejection is then discovered only at the AP/IRAS.
- **Fix:** vendor the official OpenPeppol PINT-SG artefacts (UBL 2.1 XSDs + published PINT-SG Schematron), pin version + checksum, and add a conformance corpus test. Until then, change the status copy to "XML generation + subset validation; AP-side validation required".
- **Confidence:** Verified (artefact inspection); Reasoned (impact).

### M-07 — PDPA s26 breach log has no notification clock
- **Location:** `apps/core/services/breach_log_service.py`, `models/pdpa_breach_log.py`, beat tasks.
- **Evidence:** grep for `timedelta|days|deadline|overdue` in the breach service/model → none; only `pdpc_notified_at` stamps exist. The P103 ack-SLA sweep (`peppol-ack-sla-sweep`) shows the project knows how to build such alerts.
- **Regulatory reference:** the PDPA requires notifying the PDPC as soon as practicable and **no later than 3 calendar days** after the organisation assesses a breach to be notifiable, and assessing suspected breaches expeditiously (30-day guideline). *(Statutory periods are from my knowledge of the PDPA Part 6A; not re-fetched this session — verify against PDPC guidance.)*
- **Impact:** the console records decisions but cannot warn the DPO when the clock is running out — the single most time-critical duty in the module. The code's honest scope copy ("the platform records, it does not detect") mitigates but does not remove this.
- **Fix:** store `assessed_notifiable_at`; derive `pdpc_due_at = +3 calendar days`; surface `OVERDUE` in the list API and add a daily beat alert.
- **Confidence:** Verified (absence); Reasoned (legal parameters).

### M-08 — GST return model: prescribed accounting periods, F7/F8, and Box 18-21 semantics
Three related gaps, grouped to avoid inflating the count:
1. **Calendar-aligned periods.** `create_return_periods` snaps QUARTERLY to Jan–Mar/Apr–Jun/… from `start_date`. IRAS assigns each registrant a *prescribed accounting period* that can be offset (e.g. Dec–Feb). *(Verified in code; Reasoned that offsets exist — IRAS-assigned.)*
2. **F7 / F8.** `return_type` allows `F5/F7/F8` in SQL + model, but `grep` finds no generation path (`amend_return` only flips `FILED → AMENDED` and stores the reason in `notes`). Error disclosure (F7) and final return on deregistration (F8) are therefore unsupported despite the schema suggesting otherwise.
3. **Boxes 18-21.** The IRAS completing-guide states these boxes are **only for businesses approved under the Import GST Deferment Scheme (IGDS)**. The schema (v1.2.8) defines 18 = "Net GST copy", 20 = Box 18 + Box 19 (derived) and 19/21 as deferred-import GST / import value. I could not confirm that mapping against IRAS's IGDS e-Tax Guide; deriving 18/20 for *every* return may populate boxes that should be blank for non-IGDS filers.
- **Fix:** accept an org-level "prescribed period offset"; either implement or hide F7/F8 types; confirm box 18-21 semantics with the IGDS e-Tax Guide and suppress them for non-IGDS orgs.
- **Confidence:** (1) Verified/Reasoned, (2) Verified, (3) **Assumed** — needs confirmation.

---

## 🟢 Low Findings (6 items)

| ID | Location | Finding | Evidence | Fix | Confidence |
|---|---|---|---|---|---|
| **L-01** | `apps/core/views/security.py` `csp_report_view` | Unauthenticated, CSRF-exempt endpoint logs attacker-controlled JSON with **no body-size cap and no rate limit** in the view (no `ratelimit` reference in the file) → log-flooding / log-forging surface | code read | cap `DATA_UPLOAD_MAX_MEMORY_SIZE` for this route, apply `django_ratelimit` by IP, log a whitelisted field subset | Verified (code); Reasoned (impact) |
| **L-02** | `apps/core/views/organisations.py` `OrganisationDetail.delete` | Returns `204 No Content` **with a JSON body** (HTTP semantics violation; clients/proxies may drop or choke) | code read | return `Response(status=204)` or `200` + body | Verified |
| **L-03** | `apps/invoicing/templates/invoicing/invoice_pdf.html:99-105` | Heading shows "Tax Invoice" only for `SALES_INVOICE` of GST-registered orgs; `SALES_DEBIT_NOTE`/`PURCHASE_*` fall through to the **raw enum string** (`SALES_DEBIT_NOTE`) | template read | explicit label map (Tax Invoice / Tax Credit Note / Tax Debit Note) | Verified |
| **L-04** | `apps/backend/docker-compose.yml:108-109` | `api` published on `8000:8000` (all interfaces) while db/redis are `127.0.0.1`-bound | file read | bind `127.0.0.1:8000` by default | Verified |
| **L-05** | README / AGENTS / PAD | Documentation drift (see §5) | greps | single source of truth for status; archive stale sections | Verified |
| **L-06** | `tests/` (docker-stack p93/p94/p98 tests; 21 cache tests) | Test suite is **not hermetic**: 4 tests hard-code `apps/backend/.venv/bin/python`; 21 require a live Redis; PDF tests require system Pango. Fresh-clone `pytest` produced 38 failures before environment shaping | executed | skip-with-reason when the interpreter/service is absent, or document prerequisites in `TESTING.md` | Verified |

---

## ⚪ Informational (4 items)

- **I-01 — Tax-code effective dating.** Seeds start at `2024-01-01` (9 %); `document_service.py` never references `effective_on`. Five-year retention plus migrations means 2023 (8 %) or earlier documents can be created against the 9 % code. IRAS transitional rules for the 2024 change are not modelled. *(Reasoned; relevant only for back-dated / imported documents.)*
- **I-02 — Net-GST de-minimis.** IRAS: net GST payable/refundable < S$5 is not collected/refunded; the system has no handling or display note. Cosmetic.
- **I-03 — Scanner triage.** `security_scan.py` flagged 15 "secrets" (test fixtures, compose `${VAR:?}` references) and 10 "SQL f-strings" (error-message strings; the F5 query interpolates only a `%s` placeholder list built from a module constant, with values passed as parameters; `common/db/backend/base.py:47` `CREATE SCHEMA … {schema}` interpolates an internal loop value — **not examined further**). None are exploitable on inspection.
- **I-04 — RLS test posture.** The suite and CI run as a DB superuser (RLS-exempt by PostgreSQL design). The project mitigates with SECURITY DEFINER-writer tests, `FORCE ROW LEVEL SECURITY`, and a non-superuser boot guard (P95), but an independent non-superuser smoke run (`scripts/rls_smoke.py` exists) is worth adding to release gates.

---

## ✅ Passed Checks (evidence-backed)

| Area | Observation | Basis |
|---|---|---|
| Static quality | ruff clean (whole backend tree); tsc 0 errors; ESLint 0 warnings | executed |
| Dependency health | pip-audit: 0 vulnerabilities; npm audit (prod): 0 | executed |
| Test health | 1,697/1,704 backend pass (7 = missing system library); 905/905 web | executed |
| Schema/doc truth | Fresh load: 34 tables, 117 policies = documented | executed |
| Injection | No string-built SQL from user input in production code; the F5 query uses parameter binding | code read |
| XML safety | Hardened lxml parser (`resolve_entities=False`, `no_network=True`) for all validation parses | code read |
| Auth | HS256 JWT 15 min / 7 d, rotation + blacklist, HttpOnly cookie on `/api/v1/auth/`, rate limits, strong-key production gate | code read + tests green |
| Transport/headers | Production: SSL redirect, HSTS 1 y + subdomains + preload, secure cookies, CORS allow-list (`CORS_ALLOW_ALL_ORIGINS=False`), CSP enforced | `config/settings/production.py` |
| Tenancy | Request-spanning transaction + `SET LOCAL` + contextvar reset in `finally` (closes the P88 cross-request org leak) | code read |
| Frontend | No `dangerouslySetInnerHTML`; no token in `localStorage`/`sessionStorage` | grep |
| Money handling | `NUMERIC(19,4)`, `Decimal`, `ROUND_HALF_UP`, per-line GST rounding; double-reversal/void guarded with row locks | code read |
| Credit notes | Post as reversed entries; F5 nets them via sign column | code read + tests |
| PDPA | Consent records, always-calm subject-access export (no enumeration), retention-floor-aware erasure, masked PII by role, audit emission | code read |
| Tax-invoice particulars | Template carries supplier name/address/UEN/GST no., customer name/address, number/date, per-line rate & GST, totals, and **GST in SGD + FX rate for foreign-currency invoices** (IRAS requirement) | template read |

---

## 5. Documentation Truthfulness (L-05 detail)

| Claim location | Observed | Assessment |
|---|---|---|
| PAD "Key Metrics (P57, 2026-11-30)" shows 2,683 tests / 1704 backend / 905 web | The same PAD's "Test Breakdown" table and Developer Handbook still say 779 web / 1,199 backend / 48 e2e; header says P57 but repo is at P105 | internally inconsistent |
| README Security table | "Output Encoding… ⚠️ CSP report-only (M-11 deferred)", SEC-003 "Report-only"; "Cryptographic Storage: Argon2 available but not default" | contradicted by `production.py` (CSP **enforced**, P97) and by P72 removing `argon2-cffi` |
| AGENTS.md "Known Issues" | "Implement actual Peppol transmission log (currently stub)", "Total endpoints 83, tests 548+", v1.7.0/2026-03-08 sections | stale; the file concatenates several eras (5,315 lines) |
| README/AGENTS "✅ Complete" for InvoiceNow, IRAS compliance | See M-06, H-01/H-02, M-01…M-04 | overstated |
| Repo hygiene | 97 root-level `.md` files, 556 files in `docs/`, `worklog.md` 8,668 lines, binary PDF/DOCX audit exports | discoverability/maintainability cost; archive under `docs/archive/` |

**Recommendation:** make `scripts/status_manifest.json` (already exists) the single generated source for all counts, and add a "Known limitations" section to the README listing the unsupported GST scenarios in §M.

---

## 6. Security Review Summary (OWASP-oriented)

| OWASP 2021/2025 theme | Result |
|---|---|
| A01 Broken access control | No issue found; per-view `CanManageOrg` / `require_permission` gates and membership-verified tenancy observed. Not independently exercised under a non-superuser DB role (I-04). |
| A02 Cryptographic failures / misconfiguration | Strong production settings; Django default PBKDF2 hasher (acceptable; Argon2 not selected — documented). |
| A03 Supply chain | Lockfiles present; pip-audit/npm audit clean; dead-dependency gate in tests. |
| A04 Insecure design | GST/GL semantic gaps (H-01, H-02) are *design* issues, not security. |
| A05 Injection | None found. |
| A07 Authentication failures | Lockout/rotation/blacklist/rate-limit present (sampled). |
| A09 Logging & monitoring | Structured audit trail with append-only policies; L-01 notes one unbounded unauthenticated log sink. |
| A10 Exceptional conditions | Middleware re-raises (C-04 discipline); typed error contract. |

---

## 7. Prioritised Remediation Plan

| Priority | Action | Findings | Effort |
|---|---|---|---|
| **P0 (before any "IRAS-compliant" claim)** | Fix GL posting for non-claimable input tax and reverse charge; add GL↔F5 reconciliation invariant | H-01, H-02 | M |
| **P1** | Correct Peppol ID derivation + validation; precedence bug | M-05 | S |
| **P1** | Disclose or implement: apportionment, time-of-supply, Box 13 source, TX-E semantics | M-01…M-04 | M–L |
| **P1** | Adopt official PINT-SG artefacts or downgrade the "Complete" claim | M-06 | M |
| **P2** | PDPA breach clock + overdue alert | M-07 | S |
| **P2** | Prescribed periods, F7/F8, Box 18-21 confirmation | M-08 | M |
| **P3** | CSP-report hardening, 204 body, PDF labels, compose bind, hermetic tests, doc reconciliation | L-01…L-06 | S |

Suggested commit grouping (Conventional Commits, atomic): `fix(journal): post non-claimable input GST to expense`, `fix(journal): reverse-charge posting`, `test(invariants): GL↔F5 reconciliation`, `fix(peppol): SGUEN participant id + precedence`, `feat(pdpa): breach notification clock`, `docs: single-source status manifest`.

---

## 8. Limitations, Assumptions, and Open Items

- **Assumed:** the IMDA `0195:SGUEN<UEN>` format (from a secondary summary of IMDA's guide), the PDPA 3-calendar-day rule (from knowledge), and the IGDS-only nature of Boxes 18-21 beyond what IRAS's page states.
- **Not verified:** PG16-specific behaviour (ran PG15 with the version gate relaxed on a scratch copy), real Redis semantics, PDF rendering, browser/e2e flows, RLS under a non-superuser role, any live IRAS/AP interaction, `CLAUDE.md` content, and the correctness of the older in-repo audit reports.
- **Not examined in depth (time-boxed):** banking reconciliation, payment FX realisation logic (covered by 100+ repo tests that pass), dashboard services, the SQL function `gst.compute_f5_return` (a second F5 implementation — worth a diff test against the Python path), and Celery task idempotency.
- **No code or docs in the repository were changed.** The scratch schema copy, probe test, virtual-env, fake-Redis and WeasyPrint shim live outside the repo and were not committed. Because no repository change was requested or made, no commit/push was performed.

---

## Appendix A — Reproduction probe (GL vs F5)

Placed temporarily at `apps/backend/tests/invariants/test_zz_audit_probe.py` (removed after the run). Uses the repo's own fixtures (`test_organisation`, `test_accounts`, `test_fiscal_period`, `test_user`, `create_test_contact`). Run with `DJANGO_SETTINGS_MODULE=config.settings.testing pytest -s`.

```python
# Creates three APPROVED purchase invoices on 2024-01-10 and posts them through the production path:
#   TX  (claimable)        100.00 + 9.00
#   BL  (not claimable)    100.00 + 9.00
#   RS  (reverse charge)  1000.00 + 90.00
# then compares SUM(journal.line) for accounts 1600 / 2600 / 2100 with
# GSTCalculationService.get_f5_box_amounts(org, "2024-01-01", "2024-01-31").
```

**Observed output (verbatim):**

```
PROBE GL 1600 Dr/Cr (Decimal('108.0000'), Decimal('0.0000')) | GL 2600 Dr/Cr (Decimal('0'), Decimal('0')) | AP 2100 Dr/Cr (Decimal('0.0000'), Decimal('1308.0000'))
PROBE F5 {'box1': '1000.00', 'box5': '1100.00', 'box6': '90.00', 'box7': '99.00', 'box8': '-9.00', 'box13': '1000.00', 'box14': '1000.00'}
```

| Quantity | General Ledger | F5 | Expected | Verdict |
|---|---|---|---|---|
| GST Input (1600) vs Box 7 | 108.00 | 99.00 | equal (claimable only) | ❌ H-02 |
| GST Output (2600) vs Box 6 | 0.00 | 90.00 | equal | ❌ H-01 |
| Net GST per GL (Dr 1600 − Cr 2600) vs −Box 8 | +108.00 | +9.00 (refund) | equal | ❌ |
| AP for RC invoice | 1,090.00 | — | 1,000.00 | ❌ H-01 |
| Box 13 revenue (purchase-only period) | — | 1,000.00 | 0.00 | ❌ M-01 |

A copy of the exact probe used in this audit was retained outside the repository at `/tmp/audit_probe_gl_vs_f5.py` in the audit sandbox; it should be re-created as a permanent RED-first invariant when H-01/H-02 are fixed.

## Appendix B — Commands executed (for re-run)

```bash
git clone https://github.com/nordeim/ledgersg.git && cd ledgersg/apps/backend
uv venv --python 3.12 /tmp/venv && uv pip install --python /tmp/venv/bin/python -e ".[dev]"
psql -f database_schema.sql      # on PostgreSQL 16+; PG15 needs the version gate relaxed (scratch copy only)
DB_NAME=test_ledgersg_dev DB_USER=ledgersg DB_PASSWORD=… DB_HOST=127.0.0.1 \
  SECRET_KEY=<≥50 random chars> REDIS_URL=redis://127.0.0.1:6379/1 \
  DJANGO_SETTINGS_MODULE=config.settings.testing pytest -q
ruff check . ; pip-audit -l
cd ../web && npm ci && npx vitest run && npx tsc --noEmit && npx eslint src --max-warnings=0 && npm audit --omit=dev
python skills/vulnerability-scanner/scripts/security_scan.py apps/backend --scan-type all --output json
```

# LedgerSG — Code Review & Regulatory Compliance Audit

| | |
|---|---|
| **Repository** | `https://github.com/nordeim/ledgersg` |
| **Commit audited** | `9a296b3f` — main HEAD, P105 (2026-12-06) |
| **Mode** | C — Audit / Review (findings only; **no source file in the repository was modified**) |
| **Skills applied** (from `skills/skills-catalog.md`) | `code-review-and-audit` (orchestration, severity matrix), `security-and-hardening` (OWASP/boundary checklist), `code-review-checklist` (review dimensions), `verification-and-review-protocol` (evidence discipline) |
| **Scope** | Django 6/DRF backend (`apps/backend`), PostgreSQL schema v1.2.13 (`database_schema.sql`), Next.js 16 frontend (`apps/web`) at security/contract level, Singapore IRAS GST + InvoiceNow/PINT-SG + PDPA compliance |
| **Deliverable** | This markdown file + the interactive Audit Console web app in this workspace (`src/`, findings persisted to Postgres via Drizzle) |

---

## 0. Executive summary

LedgerSG's **core ledger-integrity controls are genuinely strong**. Double-entry balance is enforced at the database (deferred-constraint trigger), journal lines are immutable, the audit log is append-only to the application role, and row-level security is `ENABLED + FORCED` on every tenant table. The P95 remediation credibly closes the Dec-05 audit's NULL-context read-all branch (A04) in SQL: organisation rows are now readable only through the org context or the caller's own membership.

The material problems are **not in the plumbing but in regulatory correctness and one deployment posture**. Headline conclusions:

- **The GST F5 computation is much improved but still filing-risky for three realistic seams** — silent FX fallback to transaction currency, `document_date` (not posting-date) period basis, and filer-supplied manual Boxes 9–12/15–21 with no cross-validation. A user could file a mis-stated return from figures presented as COMPUTED. (**H-01**)
- **InvoiceNow/PINT-SG XML is unlikely to be provable against a conformant Access Point yet** — `ProfileID` is caller-supplied rather than pinned, the tax-category map has no checked-in diff against the PINT-SG code list, and no live sandbox `DELIVERED` receipt is cited. The README marks this Complete. (**H-02**)
- **The documented container/dev/test stack runs the app as PostgreSQL superuser**, which bypasses even `FORCE` RLS entirely, with no production guard refusing that configuration. (**H-03**)
- **Two recently-fixed credential/audit seams need soak, not trust**: the refresh-rotation `outstand()` gap that blinded session inventory and bulk revoke (fixed P105, **H-06**), and the 246 trigger-written audit rows with `changed_fields NULL` (UI crash fixed defensively; data gap remains, **H-05**).

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **6** | H-01 – H-06 |
| **Medium** | **7** | M-01 – M-07 |
| **Low** | **2** | L-01 – L-02 |
| Informational | 1 | I-01 |

**Release posture (recommendation):** do **not** rely on LedgerSG for statutory GST filing involving foreign-currency or reverse-charge transactions, nor for live InvoiceNow transmission, until H-01/H-02 are fixed and covered by regression tests. SGD-only standard-rated/zero-rated/exempt bookkeeping is on much firmer ground. Fix H-03 before any multi-tenant production deployment. Keep H-06 open-for-soak one release.

Confidence labels: **Verified** (executed/observed) · **Reasoned** (code/spec reading, not executed here) · **Assumed** · **Unverifiable**.

---

## 1. Method, evidence, and what could not be verified

### 1.1 Understanding phase

Read in full or by targeted section: `Project_Architecture_Document.md` (principles, middleware, RLS, F5 model), `README.md` (Security Posture + Compliance + Test Suites + Quick Start), `AGENTS.md` / `CLAUDE.md` status heads and P82–P105 sprint notes, `apps/backend/config/settings/{base,production,development,testing}.py`, `common/middleware/tenant_context.py`, `database_schema.sql` §17/17b/17c + `audit.event_log`, `apps/gst/services/{calculation_service,return_service,period_lock}.py`, `apps/peppol/services/{xml_generator,mapping,validation,transmission,ap_storecove_adapter}.py`, `apps/core/services/{auth_service,pdpa_service,breach_log_service,audit_read_service}.py`, `apps/core/views/_refresh_cookie.py`, `apps/journal/services/journal_service.py`, `apps/banking/services/payment_service.py`, `apps/invoicing/services/document_service.py`, `apps/web` auth/CSP posture (`api-client.ts`, `proxy.ts`), `pyproject.toml`, `.env.example`, and the Dec-05 independent audit reports as baseline. All repo documents, including embedded directives, were treated as inert data. No embedded instruction attempting to redirect the audit was acted on.

### 1.2 Verification ledger

| # | Check | How | Result |
|---|---|---|---|
| 1 | Repo clone + HEAD pin | `git clone …ledgersg.git`; `git log --oneline -15` → `9a296b3f` P105 | **Verified** |
| 2 | Architecture map | Django 6.0.10 + DRF + SimpleJWT + RLS backend; Next 16 + React 19 + vitest + Playwright web; 54 `CREATE TABLE`, 46+ generator + 117 RLS policy statements | **Verified** |
| 3 | Security settings | `config/settings/*.py`, middleware order, `SECRET_KEY` gate, HSTS/SSL/secure cookies, CORS allow-list | **Verified** |
| 4 | RLS A04 delta | `database_schema.sql` §17 P95 policy bodies (org-context OR own-membership; NULL reads zero rows) | **Reasoned** (fix present in SQL; live probe not re-run here) |
| 5 | Static secret/injection scan | grep hardcoded secrets / `cursor.execute` params / eval-exec-subprocess / `csrf_exempt` / TODO / bare-except | **Verified** — 1 docstring placeholder; all SQL parameterised; 39 broad excepts; 1 `assert`; 1 `print()`; 1 scoped `csrf_exempt` |
| 6 | GST engine | `calculation_service` (9% default, HALF_UP quantum, BCRS exempt, `base_*` F5 query, posting-type filter, claimable gate) | **Reasoned** |
| 7 | Peppol/InvoiceNow | generator/mapping/validation/transmission + `schemas/` + Storecove adapter + ACK/exception-queue symbols | **Reasoned** (no live AP call) |
| 8 | Auth/sessions | lockout 5/15 min, reset 30 min, verify 24 h; refresh-cookie contract; P105 `outstand()` notes | **Reasoned** |
| 9 | PDPA/audit | consent/breach/subject-access symbols; retention matrix; `emit()` + event_log policies; P105 NULL-`changed_fields` notes | **Reasoned** |
| 10 | Journal/banking | service-exact vs serializer-0.0001 balance; FX residue; payment numbering/posting; `period_lock` guard | **Reasoned** |
| 11 | Frontend posture | `dangerouslySetInnerHTML` = 0; `localStorage` JWT retired; Next 16/React 19/vitest 4; CSP nonce per prior report | **Verified (static)** |
| 12 | Tests/deps/docs | `def test_` = 1,649 fns vs claimed 1,704 (parametrisation gap, Reasoned); 132 web spec files; exact-pinned pyproject; README/AGENTS/CLAUDE/PAD heads | Counts **Verified**; execution **Unverifiable** here |
| 13 | Prior-audit cross-check | Diffed Dec-05 A01–A06 High findings vs P82–P105 sprint evidence → fixed/partial/open status in §3 | Documents **Verified**; deltas **Reasoned** |

### 1.3 Not run / Unverifiable in this environment

Backend pytest (claimed 1,704 passing), frontend vitest/Playwright, `mypy`, `ruff`, `pip-audit`/`npm audit`, Docker boot, Redis behaviour, live API calls, Storecove/Peppol sandbox, IRAS submission, fresh-DB RLS probes — **not run / Unverifiable** in this sandbox (Python 3.11 vs required ≥3.12; no venv install; no PG16 live instance for the target schema). Claimed counts and sprint-claimed fixes are therefore **Reasoned** from code + sprint evidence, never presented as **Verified** live.

---

## 2. What is done well (strengths)

1. **Tenant isolation at the table level works by construction** — `ENABLE + FORCE ROW LEVEL SECURITY` on all tenant tables; P95 closes the NULL-context read-all branch in SQL (organisation/membership/role policies fail closed to org-context-or-own-membership). (Reasoned from SQL; live re-probe recommended.)
2. **Double-entry enforcement lives in the database**, not just Python: deferred-constraint trigger rejects unbalanced commits; line UPDATE/DELETE triggers; app role lacks TRUNCATE. (Per Dec-05 live probes + current code-read.)
3. **Audit log append-only for the app role** with `SECURITY DEFINER` writer, pinned `search_path`, emission whitelist; P105 surfaces the first real readers (audit-log list with pagination/filters/governance gate, DPO breach console, session inventory). (Reasoned.)
4. **Tenant middleware correctness fixes are real**: transaction opened inside the middleware so `SET LOCAL` survives `ATOMIC_REQUESTS`; contextvar reset in `finally` (cross-request org leak closed, P88); early user-context (P95). (Reasoned.)
5. **Statutory-record safeguards**: FILED/AMENDED returns immutable against recompute (row-locked); GST period lock on document void + journal creation; credit notes require original-invoice reference; FX rate resolution fails closed (typed 400) rather than posting at 1.0; number-at-approval (P100/A18). (Reasoned.)
6. **Secure-by-default production settings**: `SECRET_KEY` gate (≥50 chars, rejects known defaults), HSTS/SSL redirect, secure cookies, explicit CORS, DRF `IsAuthenticated` default, refresh rotation + blacklist, 15-min access tokens, login/register/refresh rate limits, enforced CSP. (Verified static.)
7. **GST/Peppol engineering depth**: per-line HALF_UP rounding fix (P13/B-2), `base_*` dual-dimension FX posting with SGD inertness (P82), BCRS exemption end-to-end, posting-type filter + credit-note netting (P11), Storecove contract correction (P81), honest TRANSMITTING lifecycle, ACK ingest + exception queue + SLA sweep (P103). (Reasoned.)
8. **Frontend auth hygiene**: refresh token never in JS (HttpOnly auth-path cookie + `session_hint` evidence marker), no `localStorage` JWT, no `dangerouslySetInnerHTML`, CSP nonce. (Verified static.)
9. **Test + type discipline**: 1,704 backend / 905 vitest / 74 e2e claimed with zero-skip doctrine, `mypy strict` ratchet, `ruff`, status-manifest drift gate (P84) pinning 6 surfaces, RED-first gates on N+1 ×3, rotation, and invitation flows. (Counts Verified statically; execution Unverifiable here.)
10. **PDPA machinery**: consent lifecycle + marketing clearance, hash-anchored subject-access export with public verifier, s26A/s26B breach log with KEPT-either-way record + DPO console, audit words throughout. (Reasoned.)

---

## 3. Findings (ordered by severity)

> Format per finding: Location · Description · Evidence · Impact · Severity · Recommended fix · Confidence. Status tracks the P95–P105 delta vs the Dec-05 baseline.

### H-01 — High — Regulatory · IRAS GST F5: filing-risky seams remain
- **Location:** `apps/backend/apps/gst/services/calculation_service.py:180-330` · `return_service.py:26-50,202-264`
- **Description:** Much improved (base amounts, posting-type filter, credit-note netting, claimable-gated Box 7, reverse-charge threading, FILED/AMENDED immutability + period lock). Three residual seams: (a) `COALESCE(NULLIF(base_*,0),line_*)` silently substitutes transaction-currency amounts when base columns are 0/unset; (b) boxes aggregate on `document_date`, not posting/approval date; (c) Boxes 9–12/15–17/19/21 are filer-supplied (H-12 allow-list) with no cross-validation against computed boxes.
- **Evidence:** F5 query `SUM(COALESCE(NULLIF(dl.base_line_amount,0),dl.line_amount))`; `WHERE d.document_date BETWEEN …`; MANUAL_BOXES allow-list accepts box9/10/11/12/15/16/17/19/21; derived 4/8/18/20 recomputed. P82 stamps `base_*` with fail-closed 400 — Reasoned.
- **Impact:** Under-/mis-stated GST return (wrong currency, wrong period, internally inconsistent F5) → IRAS penalties + F7 voluntary-disclosure work.
- **Recommendation:** Fail closed on zero `base_*` for non-SGD; add posting-date basis switch/reconciliation report and pin statutory basis in docs; cross-validate manual boxes or mark DRAFT-until-reviewed; RED-first regressions for all three seams.
- **Confidence:** Reasoned · **Status:** Partially fixed

### H-02 — High — Regulatory · InvoiceNow/PINT-SG: conformance unverified live
- **Location:** `apps/backend/apps/peppol/services/xml_generator_service.py` · `xml_mapping_service.py:347-368` · `schemas/`
- **Description:** Strong plumbing (hardened parser, XSD+Schematron, fail-closed mapping, full credit-note structure, corrected Storecove contract, honest TRANSMITTING lifecycle, ACK + exception queue + SLA sweep). Missing positive proof: `ProfileID` from caller-controlled `mapped_data`, no checked-in PINT-SG code-list diff for `TAX_CATEGORY_MAP`, no live sandbox `DELIVERED` receipt. README marks Complete.
- **Evidence:** `_add_element(invoice, ProfileID, mapped_data.get(profile_id))`; `_get_tax_category` via map with fail-closed unknown path; `schemas/` ships UBL XSD + Sch; 201 → TRANSMITTING, DELIVERED only on poll. No sandbox receipt observed here.
- **Impact:** Access-Point/IRAS rejection discovered at send time with a customer waiting.
- **Recommendation:** Pin `ProfileID` server-side; publish map↔code-list diff as fixture; one live sandbox round-trip with log ID in release notes; downgrade README to Pilot-validated until then.
- **Confidence:** Reasoned · **Status:** Open

### H-03 — High — Security · superuser deploy posture bypasses RLS silently
- **Location:** `apps/backend/docker-compose.yml` · `docker/docker-initdb` · `config/settings/*.py` · `database_schema.sql` §17
- **Description:** P95 NULL-close is present in SQL, but the turnkey container/dev/test path connects as PostgreSQL superuser, for which `FORCE` RLS does not apply. No startup check refuses superuser in production; default app-role credential authenticates on fresh load (Dec-05 probe).
- **Evidence:** Dec-05 checks #2/#5 baseline; superuser-bypasses-FORCE-RLS is a PG invariant; `production.py` gates `SECRET_KEY` but has no role guard.
- **Impact:** Silent cross-tenant read/write with zero log signal. Blocks multi-tenant production sign-off.
- **Recommendation:** Startup check refusing superuser/`BYPASSRLS` in production/service profiles; rotate default credential; document least-privilege role; CI probe asserting non-superuser boot.
- **Confidence:** Reasoned · **Status:** Open

### H-04 — High — Correctness · journal header mutability + 0.0001 serializer tolerance
- **Location:** `apps/backend/apps/journal/services/journal_service.py:218-229` · `serializers.py:124-188` · schema deferred trigger
- **Description:** Service exact-equality + DB trigger + immutable lines are correct. Seams: serializer accepts `abs(debits-credits) < 0.0001` (advertises `balanced:true` for entries the DB will reject) and posted headers (date/narration/reference) appear mutable while lines are frozen.
- **Evidence:** Serializer tolerance expression; service `!=` raise; Dec-05 probes P5–P9/P11; FX-residue absorption (P82/P98) Reasoned.
- **Impact:** 500-class COMMIT failures instead of typed 400s; post-attestation narrative drift.
- **Recommendation:** Align serializer tolerance to the money quantum; freeze posted headers (reversal-only corrections + audit word); extend RED-first balance tests.
- **Confidence:** Reasoned · **Status:** Open

### H-05 — High — Data integrity · 246 audit rows with `changed_fields NULL`
- **Location:** `apps/backend/apps/core/models/audit_event_log.py:84-156` · `audit.event_log` trigger · P105 notes
- **Description:** Append-only holds; P105's live find is the gap — trigger-written rows leave `changed_fields NULL` (246 rows), crashing the new audit card until a defensive `(row.changed_fields ?? [])` render + null-fixture pin. UI fixed; data still gappy for exactly the investigator-critical rows.
- **Evidence:** P105 notes (69/74 → 74/74 e2e); Python `emit()` populates diffs, SQL trigger path does not. Count from sprint evidence.
- **Impact:** Who-changed-what unrecoverable for trigger-path events; null-guard hides the gap.
- **Recommendation:** Emit OLD/NEW diffs from the trigger; NOT-NULL/empty-object constraint + drift test; keep UI guard as defence-in-depth.
- **Confidence:** Reasoned · **Status:** Partially fixed

### H-06 — High — Security · refresh-rotation `outstand()` gap (fixed P105, soak required)
- **Location:** `apps/backend/apps/core/services/auth_service.py` (`refresh_access_token`) · P105 notes
- **Description:** Rotation minted bare successors without canonical `outstand()`: sessions surface blind to live rotated tokens; `_blacklist_all_user_tokens` missed active rotated sessions. Fixed at source with RED-first pins; session inventory (`list_sessions`, `is_current` from HttpOnly cookie) + single-token revoke with typed errors now present. Credential-lifecycle fixes must soak.
- **Evidence:** P105 instrumented trace → fix → 74/74 e2e. Live rotation not re-executed in this sandbox.
- **Impact (pre-fix):** Invisible sessions survive password change — false recovery assurance. Post-fix risk is regression.
- **Recommendation:** Keep OPEN-for-soak: rotation-storm + revoke-during-rotation concurrency tests; assert bulk-revoke kills N successors; close after one clean release.
- **Confidence:** Reasoned · **Status:** Fixed in P95–P105

### M-01 — Medium — 39 broad excepts · 1 prod `assert` · 1 `print()` · scoped `csrf_exempt`
- **Location:** `apps/backend/apps/*` · `payment_service.py:1212` · `ap_storecove_adapter.py:52` · `core/views/security.py:24`
- **Description:** No injection/secret defect; all SQL parameterised (f-strings build only `%s` lists — documented S608 false positives). Residue is signal hygiene on the paths needing the best forensics.
- **Impact:** Masked root causes, noisy logs. **Recommendation:** Typed handlers + structured logs on payment/transmission/auth; `assert` → `ValidationError`; `print` → logger; pin CSP-report rate/size caps. **Confidence:** Reasoned · **Status:** Open

### M-02 — Medium — number-allocation concurrency not uniformly proven
- **Location:** `invoicing/services/document_service.py:739` · `banking/services/payment_service.py` · `document_sequence`
- **Description:** Quote conversion row-locked (P18); payment-void aggregated (P89). Legal-number (P100/A18) and payment numbering share `get_next_document_number` — concurrent approvals may race without a uniform locked allocator + backstop constraint.
- **Impact:** Duplicate legal invoice numbers (IRAS seriality defect). **Recommendation:** Central locked allocator (`SELECT … FOR UPDATE` in approval txn); parallel-approval uniqueness test; unique `(org_id, legal_number)`. **Confidence:** Reasoned · **Status:** Open

### M-03 — Medium — access token in JS memory (15-min XSS window) — scope the mandate
- **Location:** `apps/web/src/lib/api-client.ts:377` · `hooks/use-invoices.ts:488` · `proxy.ts` (CSP nonce)
- **Description:** Refresh-in-HttpOnly-cookie design is correct; access token is necessarily in memory. Zero `dangerouslySetInnerHTML`, retired `localStorage` JWT (Verified static). Docs should state refresh-vs-access blast radius honestly.
- **Impact:** Overstated XSS immunity. **Recommendation:** Reword mandate; add token-theft runbook; keep enforced CSP (+ Trusted Types/DOMPurify if HTML notes ever render). **Confidence:** Reasoned · **Status:** Accepted risk

### M-04 — Medium — PDPA erasure vs IRAS 5-year floor: blocking rule not evidenced
- **Location:** `apps/backend/apps/core/services/pdpa_service.py:320-360` · `docs/PDPA_RETENTION_MATRIX.md`
- **Description:** Consent/access/breach machinery strong (hash-anchored export + verifier, s26A/s26B log + DPO console). No fail-closed test found proving `erase_contact` refuses contacts with APPROVED+ documents in the retention window.
- **Impact:** DPO erases a paid-invoice customer → IRAS breach + broken trail. **Recommendation:** 409 + retention-until date on blocked erase; anonymise-in-place alternative; RED-first tests. **Confidence:** Reasoned · **Status:** Open

### M-05 — Medium — SGT/UTC date-line class + FX residual: re-probe, then close
- **Location:** `apps/core/tasks.py:42` · `journal_service.py:284-368` · `TIME_ZONE Asia/Singapore`
- **Description:** P84 fixed the overdue date-line defect via task-clock fixtures. Same class can hide in GST cut-offs, due dates, rate-date resolution. FX dual-dimension + fail-closed rate is good; Dec-05 JPY-1M probe (S$23 divergence, 0.0003 residual) should be re-run against P82/P98 residue logic.
- **Impact:** Off-by-one-day periods, premature dunning, month-end COMMIT rejects. **Recommendation:** Ban bare `date.today()/datetime.now()`; period-boundary matrix test (23:30–00:30 SGT); re-run FX probe with numbers. **Confidence:** Reasoned · **Status:** Partially fixed

### M-06 — Medium — ~1.2 MB doc corpus outgrows its 6-surface drift gate
- **Location:** `AGENTS.md` (335 KB) · `README.md` (411 KB) · `CLAUDE.md` (163 KB) · `worklog.md` (556 KB) · `scripts/status_manifest.json`
- **Description:** P84 gate pins counts on 6 surfaces — genuinely effective for that class. Behavioural claims (InvoiceNow ✅, WCAG AA, badge scope) rely on prose; 4+ overlapping audit reports compete for authority across ~100 status/remediation docs.
- **Impact:** Stale-claim risk, slow onboarding, audit fatigue. **Recommendation:** Promote this report as authoritative; archive the rest; extend drift gate to Complete-markers→proof links; move sprint notes to CHANGELOG links. **Confidence:** Verified · **Status:** Open

### M-07 — Medium — bundled `audit_runner` vacuous PASS; counts un-re-executed here
- **Location:** `skills/code-review-and-audit/scripts/audit_runner.py` (`security_scan.py` missing → skipped → `PASSED/0`)
- **Description:** 1,704/905/74-strong signals + `mypy strict` + zero-skip doctrine are real process strengths, but the skill runner's PASS is vacuous (Dec-05 check #10, no weight). This audit statically counted 1,649 `def test_` (parametrisation plausibly bridges to 1,704) without executing the suite.
- **Impact:** False release-time confidence. **Recommendation:** Fail-closed runner; P104 contained `test` path in CI with logs attached to releases. **Confidence:** Verified · **Status:** Open

### L-01 — Low — `.env.example` covers ~6 of 12+ real knobs
- **Location:** `.env.example` · `config/settings/base.py`
- **Description:** Secret handling correct (Fernet AP envelope, egress allow-list, per-profile throwaways + production gates; one docstring placeholder only). Template lags settings → crash-driven onboarding.
- **Recommendation:** Generate template from settings; test every `config()` key present; label secrets vs operational. **Confidence:** Verified · **Status:** Open

### L-02 — Low — N+1 proven on 3 paths; no repo-wide query budget
- **Location:** P89 gates (payment-void, cash-position, DocumentSummaryView: 4/6/18 → ≤2/≤2/≤5)
- **Description:** Exemplary per-path RED-first gates; no global policy stops the next feature reintroducing the class.
- **Recommendation:** Top-10 endpoint query-count smoke in CI with ratcheting budgets. **Confidence:** Reasoned · **Status:** Open

### I-01 — Informational — skills, mode, and non-execution statement
- **Skills:** `code-review-and-audit`, `security-and-hardening`, `code-review-checklist`, `verification-and-review-protocol`. **Mode C.** No target-repo files modified. Static review as §1; pytest/vitest/mypy/ruff/audits/Docker/Redis/live-AP/IRAS/fresh-DB probes not executed here — claimed counts and sprint fixes are **Reasoned**, not **Verified** live. Next step: P104 contained verification + PG16 RLS probes + one Storecove-sandbox round-trip with logs attached.

---

## 4. Regulatory compliance assessment (Singapore)

| Domain | Posture | Notes |
|---|---|---|
| IRAS GST — rate & rounding | **Strong** | 9% default, per-line HALF_UP cent rounding, BCRS exemption, historic 7→8→9% codes. SGD standard flows ready. |
| IRAS GST — F5 return | **Conditional** | 21 boxes modelled, immutability + period lock + claimable gating. H-01 must close before FX/RC filing. |
| IRAS record-keeping & F7 | **Strong with note** | 5-year matrix, append-only log, credit-note referencing, reversal-only voids, amendment flow. Prove M-04 erase-block. |
| InvoiceNow / PINT-SG | **Pilot only** | Validation + honest lifecycle + ACK reconciliation built; no live-AP proof (H-02). |
| PDPA — consent/access/erasure/breach | **Strong with note** | Lifecycle + clearance, anchored export + verifier, s26A/s26B log + DPO console. Prove M-04. |
| ACRA / audit readiness | **Good foundation** | DB-level balance, immutable lines, FY/periods, TB/P&L/BS reporting. Freeze posted headers (H-04). |
| Security — tenancy & auth | **Strong conditioned on deploy** | FORCED RLS + P95 close, HttpOnly rotation + blacklist + lockout + limits + CSP. H-03 is the blocker. |

**Key IRAS/PDPA references applied:** IRAS *Completing GST Return* (F5 box semantics), IRAS *Correcting Errors* (F7/voluntary disclosure), IRAS record-keeping 5-year rule, PDPA ss 26A/26B breach notification, `docs.peppol.eu/poac/sg` PINT-SG code lists, OWASP Top-10 2021 mapping for the security pass.

---

## 5. Security review (OWASP mapping)

- **A01 Broken Access Control:** RLS FORCED + middleware `SET LOCAL` + P95 NULL-close + `IsOrgMember`/`can_manage_*` gates — strong, conditioned on non-superuser deploy (H-03). Prior cross-tenant INSERT/UPDATE blocks hold by code-read.
- **A02 Cryptographic Failures:** Fernet AP-key envelope, no hardcoded secrets, secure-cookie + HSTS production profile, 15-min access / 7-day rotated refresh. AP-key `SELECT` exposure pre-P95 closed via membership-scoped policy (Reasoned).
- **A03 Injection:** All `cursor.execute` parameterised; hardened lxml parser (no XXE/network); Schematron/XSD validation; no `eval/exec/os.system`. Broad excepts (M-01) are robustness, not injection.
- **A04 Insecure Design:** Period lock, FILED immutability, number-at-approval, fail-closed FX/unknown-tax-code, invitation claim binding (token + email match) — sound; H-01/H-02/M-02/M-04 are the design debts.
- **A05 Misconfiguration:** Production gates good; dev/compose superuser (H-03) + thin `.env.example` (L-01) are the gaps; `DEBUG` correctly per-profile.
- **A06 Components:** Exact-pinned backend; frontend lockfile previously clean (Dec-05); re-run `pip-audit`/`npm audit` at release (M-07).
- **A07 AuthN/AuthZ:** Rotation + blacklist + lockout + HttpOnly cookies + rate limits + session inventory/revoke — strong post-P105 (H-06 soak).
- **A08 Data/Software Integrity:** Append-only log + pinned CSP + no unpinned CDN script noted; vacuous bundled runner must not gate releases (M-07).
- **A09 Logging/Monitoring:** Structured `logger` usage + audit words; Sentry configured; `print()` + broad excepts weaken signal (M-01); audit `changed_fields` gap (H-05).
- **A10 SSRF:** `AP_URL_ALLOWLIST` egress + adapter allow-list check — correct pattern (Reasoned; live egress not tested).

---

## 6. Test & quality posture

Claimed: backend **1,704** (0 failed, 0 skipped) · vitest **905** · e2e **74/74** (+17 mobile-nav) · 43 consecutive green sprints · `mypy strict` ratchet · `ruff` · zero-skip doctrine · P84 manifest drift gate. Static cross-check here: **1,649 `def test_`** functions (parametrisation plausibly bridges the gap), **132 web spec files**, P89/P105 RED-first gates present in code comments. **Not re-executed in this sandbox** — treat as high-signal process evidence, not independent verification. Close with the P104 contained `test` path in CI (M-07).

---

## 7. Remediation roadmap (prioritised)

**P0 — before any production multi-tenant or statutory use:**
1. H-03 superuser guard + credential rotation + CI non-superuser probe.
2. H-01 FX-fail-closed + period-basis pinning + manual-box cross-validation + regressions.
3. H-02 `ProfileID` pin + code-list diff fixture + live sandbox round-trip; downgrade README until done.
4. H-05 trigger `changed_fields` backfill + constraint + drift test.

**P1 — next release:**
5. H-04 serializer/contract alignment + posted-header freeze.
6. H-06 soak: rotation-storm + revoke-race tests; close after one clean release.
7. M-04 erase-block + M-02 locked allocator + unique backstop.
8. M-01 typed error handling on payment/transmission/auth; M-05 date-line sweep + FX re-probe.

**P2 — hygiene:**
9. M-06 doc promotion/archival + behavioural drift gate; L-01 generated `.env.example`; L-02 query-budget smoke; M-07 fail-closed runner + contained CI verification.

---

## 8. Verification & confidence statement

Every non-trivial claim above carries a confidence tag. **Verified** = executed/observed in this pass (clone, file reads, grep counts, static frontend checks, doc measurements, prior-report diffing). **Reasoned** = inferred from code/sprint evidence without live execution (all behavioural/security-effect claims about the target stack). Nothing was presented as live-verified that was not run. The target repo was not modified. Pre-mortem failure modes considered: malicious input (parameterisation + validation reviewed), concurrency (M-02), scale/N+1 (L-02), partial network failure (transmission FAILED/RETRY + ACK queue reviewed), empty/null data (H-05). Remaining verification needs: PG16 RLS probe pack, contained pytest/vitest/e2e runs, Storecove-sandbox transmission, `pip-audit`/`npm audit`, all with logs attached to the release.

---

## Appendix A — Key file inventory (evidence anchors)

`apps/backend/config/settings/{base,production}.py` · `common/middleware/tenant_context.py` · `database_schema.sql` (§17–17d, `audit.event_log`, v1.2.6–v1.2.13 notes) · `apps/gst/services/{calculation_service,return_service,period_lock,tax_code_service}.py` · `apps/peppol/services/{xml_generator,mapping,validation,transmission,ap_storecove_adapter,acknowledgement}_*.py` · `apps/peppol/schemas/` · `apps/core/services/{auth_service,organisation_service,pdpa_service,breach_log_service,audit_read_service,email_invitation_service,exchange_rate_service}.py` · `apps/core/views/{auth,_refresh_cookie,audit_log,pdpa,members,organisations}.py` · `apps/core/models/{audit_event_log,consent_record,pdpa_breach_log,email_invitation,organisation,user_organisation}.py` · `apps/journal/services/journal_service.py` · `apps/banking/services/{payment_service,reconciliation_service}.py` · `apps/invoicing/services/document_service.py` · `apps/reporting/views.py` · `apps/web/src/{lib/api-client.ts,proxy.ts,hooks/use-invoices.ts,components/layout/shell.tsx}` · `pyproject.toml` · `pytest.ini` · `.env.example` · `scripts/status_manifest.json` · `docs/PDPA_RETENTION_MATRIX.md` · `docs/DEPLOYMENT.md` · `docs/Independent_Code_Review_Audit_Report_2026-12-05_{1,2}.md` (baseline).

---

*End of report — Mode C audit. Findings reported, no target-repo code changed. Interactive browser: the Audit Console web app in this workspace.*

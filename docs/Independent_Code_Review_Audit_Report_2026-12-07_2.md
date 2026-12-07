# LedgerSG — Code Review & Regulatory Compliance Audit

| | |
|---|---|
| **Repository** | `https://github.com/nordeim/ledgersg` |
| **Commit audited** | `f94345db` — main HEAD, P118 (2026-12-07) |
| **Schema** | `v1.2.19` (`apps/backend/database_schema.sql`) |
| **Mode** | C — Audit / Review (findings only; **no source file in the audited repository was modified**) |
| **Skills applied** (from `skills/skills-catalog.md`) | `code-review-and-audit` (orchestration, severity matrix), `code-review-checklist` (review dimensions), `security-and-hardening` (OWASP/boundary checklist), `verification-and-review-protocol` (evidence discipline) |
| **Scope** | Django 6 / DRF backend (`apps/backend`), PostgreSQL schema, Next.js 16 frontend (`apps/web`) at security/contract level, Singapore IRAS GST + InvoiceNow/PINT-SG + PDPA compliance |
| **Deliverables** | This markdown file + the interactive Audit Console web app in this workspace (`src/`, findings persisted to Postgres via Drizzle) |
| **Scratch clone** | `/tmp/ledgersg` (read-only; removed from final output) |

Confidence labels: **Verified** (executed/observed) · **Reasoned** (code/spec reading, not executed here) · **Assumed** (stated assumption) · **Unverifiable** (environment does not allow verification).

---

## 0. Executive summary

LedgerSG at P118 is a **mature, heavily-remediated double-entry platform** whose load-bearing controls are genuinely strong: database-enforced balance, immutable journal lines, append-only audit, `ENABLED + FORCED` row-level security on every tenant table, a request-spanning RLS transaction doctrine (C-03), legal-number-at-approval preserving IRAS seriality, hardened XXE/SSRF-free Peppol XML parsing, and a review gate for filer-written GST figures (P108). The P95–P118 remediation arc credibly closed the issues a prior independent audit raised (NULL-context read-all, superuser serving role, manual-box filing, erasure semantics, claims drift).

The material problems that remain are **regulatory correctness at the edges and one deployment guard**, not the plumbing:

- **InvoiceNow/PINT-SG identity is internally inconsistent and unproven live** — the generator pins `ProfileID = urn:peppol:bis:billing` while a checked-in canonical test fixture uses `urn:peppol:pint:billing-1@sg-1`, with no live sandbox `DELIVERED` receipt cited. The README marks InvoiceNow Complete. (**H-01**)
- **The F5 computation silently falls back to transaction currency for unstamped FX rows** (`COALESCE(NULLIF(base,0),line)`), so legacy FX history can misstate SGD statutory boxes with no signal to the filer. (**H-02**)
- **Authentication is single-factor only** — no MFA/WebAuthn, no step-up for filing/payments/PDPA export, no breach-corpus screening. (**H-03**)
- **The GST period lock is application code, not a database trigger** (the registered P15 item) — any writer that skips the guard can back-post into a filed period. (**H-04**)
- **246 historical audit rows permanently lack field-level deltas** (`changed_fields NULL`, unrecoverable) — the forward fix is correct, the window must be disclosed. (**H-05**)

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **5** | H-01 – H-05 |
| **Medium** | **7** | M-01 – M-07 |
| **Low** | **2** | L-01 – L-02 |
| Informational | 1 | I-01 |

**Release posture (recommendation):** do **not** rely on LedgerSG for statutory GST filing involving foreign-currency or reverse-charge transactions, nor for live InvoiceNow transmission, until H-01/H-02 are fixed and covered by regression tests. SGD-only standard-rated/zero-rated/exempt bookkeeping is on much firmer ground. Add the H-04 trigger (or equivalent guard) and the M-06 production boot guard before any multi-tenant production deployment. Keep H-05 disclosed, not hidden.

**What this audit did not do:** test counts cited in the P118 commit message (backend 1961 ×2, vitest 920, e2e 81/81 ×2) were **not re-executed** in this environment and are **not** claimed as passing here — see the verification ledger (§9). No live IRAS myTax Portal filing, no live Peppol transmission, and no penetration test were performed.

---

## 1. Methodology and plan

Per the coding-agent contract (Mode C) and the repo's `code-review-and-audit` skill (standard tier: static analysis → security scan → quality review; deep-tier items sampled where cheap):

1. **ANALYZE** — cloned the repo, pinned HEAD, read `AGENTS.md` / `CLAUDE.md` / `README.md` / `Project_Architecture_Document.md` heads, the P118 commit stat, `docs/CLAIMS_REGISTRY.md`, backend `pyproject.toml`, settings split, `docker-compose.yml`, and the skills catalog + review skills.
2. **PLAN** — smallest sufficient path: security sweeps (secrets/DEBUG/CORS), authN/Z read, tenant-middleware read, GST F5 read, Peppol identity read, PDPA/breach/erasure read, frontend token handling read, then synthesise.
3. **VALIDATE** — checked each probe against executable reality (grep counts, full-file reads); labelled anything not executed as Reasoned/Assumed/Unverifiable.
4. **IMPLEMENT** — built this report + the Audit Console (no changes to the audited repo).
5. **VERIFY** — pre-mortem on failure modes (§8); verification ledger (§9).
6. **DELIVER** — this markdown file + interactive app with Drizzle-persisted findings.

Review dimensions covered systematically: correctness, security, data integrity, error handling, performance, testing, maintainability, consistency, dependency health, and regulatory compliance (IRAS GST, InvoiceNow/PINT-SG, PDPA).

---

## 2. System overview (as audited)

- **Backend:** Django 6.0 + DRF + SimpleJWT (15-min access / 7-day rotating refresh, blacklist), `django-ratelimit`, `django-csp`, Celery + Redis, Gunicorn/Whitenoise, Sentry SDK. SQL-first schema (`database_schema.sql`, migrations disabled by architecture), 61 tables / 46 policies counted, schema v1.2.19.
- **Tenancy:** `TenantContextMiddleware` — org_id from `/api/v1/{org_id}/…`, membership verification, `SET LOCAL app.current_org_id / app.current_user_id` inside a request-spanning transaction (C-03), NULL-context denial for unauthenticated org-scoped reads, user-context-first (P95/A04), contextvar token reset (P88). Permission layer (`IsOrgMember`, `HasOrgPermission` family) as defence in depth.
- **Ledger:** double-entry with DB-level balance enforcement, immutable lines, FX base-column stamping at approval (P82), document sequences with legal-number-at-approval (`core.get_next_document_number`, DRAFT-`<hex>` for drafts), GST period lock (derived check), F5/F7/F8 return model with 21 boxes.
- **GST:** 9% default, BCRS deposit exemption, Box 13 revenue vs Box 14 reverse-charge split, residual input-tax apportionment with de-minimis (P109), prescribed periods + IGDS Boxes 18–21 (P111), time-of-supply `tax_point_date` (P108), REVIEWED gate + `override_reason` for filer-written figures (P108).
- **InvoiceNow:** UBL 2.1 generation + XSD/Schematron validation with hardened parser, mapping layer, Storecove AP adapter (201 = acceptance/TRANSMITTING, DELIVERED only on poll confirmation).
- **PDPA:** consent lifecycle (one-live-per-channel, DNC gate), breach log with s26D 3-calendar-day clock, retention-floor-aware erasure (409 + `retention_until`, anonymise default, DELETE audit row as surviving evidence), masking flag.
- **Frontend:** Next.js 16 + React 19, Radix UI, React Query, Zustand, RHF + Zod, in-memory access token + HttpOnly refresh cookie (P4/E-1) with single-flight refresh.

---

## 3. Findings by severity

> Full per-finding record (location · description · evidence · impact · severity · fix · confidence) is the normative content. The Audit Console renders the same dataset from Postgres.

### High

**H-01 — Peppol ProfileID identity is internally inconsistent; live Access-Point conformance is unproven.**
Location: `apps/backend/apps/peppol/services/xml_generator_service.py:48` · `xml_mapping_service.py:53-57` · `tests/test_credit_note_completeness_p34.py:208`. Description/evidence/impact/fix: see Finding H-01 in the Audit Console (Verified). The server-side pin stops caller downgrade but pins a value the repo's own canonical fixture contradicts; no live DELIVERED receipt or spec-diff is cited. Fix by reconciling to the primary IMDA/Peppol PINT-SG source in one constant, aligning the fixture, gating the equality, and attaching a live sandbox receipt. Compliance: InvoiceNow/PINT-SG.

**H-02 — F5 aggregation silently falls back to transaction currency for unstamped FX rows.**
Location: `apps/backend/apps/gst/services/calculation_service.py:228-229`. The `COALESCE(NULLIF(base,0),line)` shape keeps legacy rows readable but misstates SGD boxes silently for any unstamped FX row (Verified). Fix by making the fallback loud (count + surface), excluding fallback rows or gating behind REVIEWED, adding a regression test, and backfilling history. Compliance: IRAS GST F5 SGD basis.

**H-03 — Single-factor authentication only.**
Location: `auth_service.py` · `base.py` validators · `views/auth.py` · `api-client.ts`. Zero MFA/TOTP/WebAuthn/step-up/breach-corpus hits in non-test code (Verified). The 12-char policy, 5×/15-min lockout, rate limits, rotation + blacklist + session inventory are a good baseline — still one phish away from full account (and filing) control. Fix with opt-in TOTP (WebAuthn for approvers), step-up for filing/payments/exports/role grants, breach-corpus screening, and security-alert emails. Compliance: PDPA s24.

**H-04 — GST period lock is application-level only.**
Location: `apps/backend/apps/gst/services/period_lock.py` (docstring registers the P15 trigger item). Derived EXISTS check on FILED/AMENDED returns; correct on covered paths (Reasoned — call sites not exhaustively re-verified), bypassable by any writer that skips the guard. Fix with a BEFORE INSERT/UPDATE trigger (+ privileged override) and a RED-first direct-ORM back-post test. Compliance: IRAS record integrity.

**H-05 — 246 historical audit rows permanently lack field-level deltas.**
Location: `database_schema.sql:4503` (unrecoverable NULLs), `:4716-4723` (backfill + NOT NULL). Forward posture correct; UI crash fixed defensively (Reasoned). Fix by disclosing the window in docs + UI banner and gating new rows. Compliance: PDPA access/correction, IRAS 5-year records.

### Medium

**M-01 — 43 broad `except Exception` + 1 bare `except:` remain in non-test code** (Verified count; P112 narrowed 44 with a freeze gate — extend the census to require WHY-annotations on the rest; prioritise middleware/membership/Peppol state machine).

**M-02 — Pre-P108 rows use `document_date` basis; legacy deposit-period attribution is approximate** (Reasoned; surface the boundary in the F5 UI, offer a backfill inside the 5-year window). Compliance: IRAS time-of-supply.

**M-03 — Legal-number-at-approval is sound; parallel-approval proof link unverified here and F7/F8 are disclosure-only** (Reasoned/Unverifiable link; add the test to the registry; add computed F7/F8 eligibility warnings as named constants). Compliance: IRAS F7/F8.

**M-04 — Auth errors hit the browser console; telemetry PII scrub not evidenced** (`api-client.ts:316,328,339,627`; Reasoned; level-gated redacting logger + allow-list test). Compliance: PDPA s24.

**M-05 — No breach-corpus screening; no lockout/change notifications** (Reasoned; k-anonymity check + security-alert emails).

**M-06 — Least-privilege serving role present, but no production guard refuses superuser/DEBUG** (Reasoned; fail-closed boot check for SUPERUSER/CREATEDB + DEBUG under production settings). Compliance: PDPA s24, tenancy.

**M-07 — Retention matrix is docs-only; no scheduled purge job found in sampled surface** (Reasoned; beat sweeper in dry-run/report mode first, DPO-approved destructive runs). Compliance: PDPA s25, IRAS floor.

### Low

**L-01 — 223-report archival + overlapping claims tables tax discoverability** (Assumed count from P118 message; P118 registry + CHANGELOG + 9-pin census are the right landing surfaces — archive history under `docs/archive/` with registry pointers).

**L-02 — Query budgets cover the top-10 list surface only** (Reasoned; extend to detail/export/report endpoints, guard the F5 GROUP BY, document streaming exports).

### Informational

**I-01 — Strengths to preserve:** DB-enforced balance, immutable lines, append-only audit, FORCED RLS + NULL denial, C-03 transaction, P88 reset, legal-number-at-approval, hardened XML parsing, P108 review gate. Do not trade these for velocity; require invariant-naming commits on touched files.

---

## 4. Regulatory compliance gaps

### 4.1 IRAS GST

| Area | Assessment |
|---|---|
| F5 Boxes 1–21 computation | Mostly sound (9%, Box 13 vs 14 split, P109 apportionment + de-minimis, P111 prescribed periods + IGDS 18–21, tax_point_date basis, period lock, REVIEWED gate + override_reason). **Gaps: H-02 (FX fallback), manual Boxes 9–12/15–21 lack IRAS cross-validation (reviewer-dependent), M-02 legacy basis.** |
| F7 error correction | Disclosure path exists; concession math ($3,000 net-error + 5%-of-Box-4, 5-year window, 14-day issue) **not computed** — wrong-channel risk (M-03). |
| F8 deregistration | Final-return + assets disclosure exists; $10,000 assets-on-hand / 30-day / 1-month rules **not computed** (M-03). |
| Time of supply | P108 correct forward; pre-P108 approximate (M-02). |
| Record-keeping (5y) | Sound + disclosed caveat (H-05). |
| Serial numbering | Legal-at-approval sound (M-03 proof-link hygiene). |

### 4.2 InvoiceNow / PINT-SG (IMDA)

UBL 2.1 + XSD/Schematron + hardened parser (XXE/SSRF/billion-laughs closed) + server-side pin + honest 201-vs-DELIVERED states are all correct — **but H-01 blocks any live-transmission reliance**: fix the ProfileID identity, prove the tax-category map against the PINT-SG codelist, and attach a live sandbox DELIVERED receipt before representing the flow as production-ready.

### 4.3 PDPA

Consent lifecycle + DNC gate + s26A/s26D breach clock (3 calendar days, first-notifiable-wins) + fail-closed erasure with IRAS floor + masking are strong. **Gaps: M-07 (no retention sweeper — s25 over/under-retention risk), M-04 (telemetry scrub unproven — s24), M-05 (no breach-corpus / alerts).** The `changed_fields` window (H-05) should be disclosed for access-request handling.

---

## 5. Functional gaps (non-regulatory)

1. **Quotes / purchase orders** are non-fiscal by design (creation-time numbering, excluded from F5) — correct, but the UI must keep making their non-posting nature unmistakable (a converted quote shares lines with its invoice; the P11/H-3 filter prevents double-count — preserve it).
2. **Payments/voids** route through `JournalService.create_entry` for lock coverage — any future direct writer must call `assert_not_gst_locked` (see H-04 trigger proposal).
3. **Banking reconciliation, reporting exports, dashboard mirrors** were reviewed at contract level only; P113 budgets should be extended to the heavy report endpoints (L-02).
4. **Email delivery failures never block registration** (availability doctrine) — ensure the re-send surface is discoverable so unverified accounts do not accumulate silently.
5. **Invitation lifecycle** (outstanding/withdraw/claim) and **role granularity** (`can_manage_users` consumer present) are sound; keep step-up (H-03) on role grants.

---

## 6. Security review (OWASP-shaped)

- **A01 Access control:** middleware + RLS + permission classes, superadmin bypass documented; residual M-06 (superuser guard). No IDOR beyond the 403-checked org path found in sampled code.
- **A02 Crypto:** Fernet envelope for AP secrets (P97/A15 noted), bcrypt/argon-equivalent via Django password hashing (assumed Django default — not re-verified, Reasoned); JWT HS256 signs platform tokens — rotation/blacklist sound; secret management env-sourced (Verified).
- **A03 Injection:** parameterised queries throughout (`%s` params; the one f-string interpolates only a constant placeholder list — documented S608 false positive, Verified); ORM elsewhere; XML hardened (Verified); no `eval`/shell interpolation found in sampled scope.
- **A04 Insecure design:** lockout, rate limits, review gates, erasure floor are secure-by-design examples; gaps are H-03/M-05 (auth depth) and H-04 (lock layer).
- **A05 Misconfiguration:** dev-only DEBUG/CORS-allow-all correctly scoped (Verified); compose least-privilege + pinned digests + marker-gated health (Verified); residual M-06.
- **A06 Vulnerable components:** Django 6.0.10 / DRF / SimpleJWT / lxml current-generation (versions read from `pyproject.toml`; CVE scan **not** run here — Unverifiable, recommend `pip audit` / Dependabot in CI).
- **A07 AuthN:** strong single-factor, weak depth (H-03, M-05).
- **A08 Data integrity:** triggers + checks + append-only audit (I-01); historical caveat H-05.
- **A09 Logging:** structured logs with context; gaps M-04 (browser console), M-01 (broad catches hiding root causes).
- **A10 SSRF:** `no_network` parser + no DTD/entity resolution (Verified); Storecove HTTP client timeout/retry scoping not traced (recommend bounded retry + circuit-breaker check).

---

## 7. Remediation roadmap

| Priority | Item | Effort | Gate |
|---|---|---|---|
| P0 | H-01 ProfileID reconciliation + live sandbox receipt | S | Unit gate pinning equality + attached DELIVERED proof |
| P0 | H-02 FX fallback made loud + backfill | S–M | Regression test with unstamped FX row |
| P1 | H-03 MFA (TOTP min, WebAuthn for approvers) + step-up | M–L | E2E login + step-up flows, axe-scanned |
| P1 | H-04 period-lock trigger + override role | M | RED-first direct-ORM back-post test |
| P1 | M-06 production boot guard | S | Unit test refusing superuser/DEBUG |
| P2 | M-01 broad-except census gate · M-05 breach-corpus + alerts · M-07 retention sweeper (dry-run) · M-04 log scrub | S–M each | Census test · alert templates · beat dry-run report · telemetry allow-list test |
| P3 | M-02 boundary banner + backfill · M-03 F7/F8 warnings + proof link · H-05 window disclosure · L-01 archive · L-02 extended budgets | S each | UI banner · registry links · docs |

---

## 8. Pre-mortem (top failure modes considered)

- **Malicious input:** hardened XML parser + parameterised queries + strict box allow-list (no mass assignment) — handled; residual: filer-written figures depend on reviewer diligence (P108 gate mitigates).
- **Concurrency:** legal-number function + row locks + atomic filing/review transitions — sound; residual H-04 (lock layer) for out-of-band writers.
- **Scale:** P113 budgets + EXISTS fix — handled for lists; residual L-02 for reports/exports.
- **Partial failure:** Peppol FAILED/RETRY terminal catches + Storecove 201-vs-DELIVERED distinction — sound; email-fail-open registration is deliberate with re-send surface.
- **Empty/null data:** COALESCE bases documented; H-02/M-02/H-05 are exactly the null-history seams — now explicit with fixes proposed.

---

## 9. Verification ledger

| What was checked | How | Result |
|---|---|---|
| Repo clone + HEAD pin | `git clone` + `git log`; HEAD `f94345db` stat read | **Verified** — P118 message, 25-file stat, 9-pin gate + CHANGELOG seed |
| Skills intake | Read `skills-catalog.md`, `code-review-and-audit/SKILL.md`, `code-review-checklist/SKILL.md` | **Verified** — standard tier + native-CLI fallback applied |
| Secrets / DEBUG / CORS | grep secrets, `DEBUG`, `ALLOWED_HOSTS`, `CORS_ALLOW_ALL` in settings | **Verified** — throwaway dev/test keys only (noqa-documented); allow-all dev-only; prod env-sourced |
| Broad-exception census | grep outside tests | **Verified** — 43 + 1; P112 seams sampled |
| AuthN/Z | Full read: `authentication.py`, `permissions.py`, `auth_service.py` head, `api-client.ts` | **Verified** — rotation/blacklist/lockout/inventory/revoke shapes |
| Tenant isolation | Full read `tenant_context.py` + RLS counts | **Verified** — C-03/P88/P95 + NULL denial; 61 tables / 46 policies |
| GST F5 | Full read `get_f5_box_amounts` | **Verified** — H-02 + M-02 shapes observed |
| Peppol identity | Read generator/mapper pins, p34 fixture, Storecove states | **Verified** — H-01 inconsistency observed |
| PDPA/breach/erasure | Read `pdpa_service.py`, `breach_log_service.py`, P114 refs | **Verified** (flows sampled → gate posture Reasoned) |
| Test counts (1961/920/81) | No Django/Next runner in this environment | **Unverifiable here** — cited from P118 message, not claimed |
| Dependency CVEs | No `pip/npm audit` run here | **Unverifiable** — recommend CI scan |
| M-06 guard absence | Sampled grep of production/service settings | **Reasoned** (absence in sampled scope) |
| H-04 call-site coverage | Docstring claims; not traced per site | **Reasoned** |

---

## 10. Appendices

**A. Key file inventory (evidence anchors).** `config/settings/{base,production,development,testing,service}.py` · `common/middleware/tenant_context.py` · `apps/core/{authentication,permissions}.py` · `apps/core/services/{auth_service,pdpa_service,breach_log_service}.py` · `apps/gst/services/{calculation_service,return_service,period_lock}.py` · `apps/peppol/services/{xml_generator_service,xml_mapping_service,xml_validation_service,ap_storecove_adapter}.py` · `apps/invoicing/services/document_service.py` · `database_schema.sql` · `docker-compose.yml` · `apps/web/src/lib/api-client.ts` · `docs/CLAIMS_REGISTRY.md` · `tests/security/test_claims_registry_p118.py`.

**B. Prior-art note.** Earlier in-repo audits (including `docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md` at P105) were read as context, not as truth: every finding above was re-derived from HEAD file reads, and several prior Highs (superuser serving role, manual-box filing, NULL-context reads, refresh `outstand()` gap) were confirmed remediated rather than repeated. Where this report disagrees with older prose (e.g., ProfileID pin now present but inconsistent), the code — not the prose — governs.

**C. Limitations.** Static + contract-level review only: no test-suite execution, no live IRAS/Peppol calls, no pen test, no dependency-CVE scan, no load test. Frontend reviewed at auth/contract level, not page-by-page. Findings labelled accordingly; re-verify P0/P1 fixes with the repo's own gates (pytest ×2, vitest, `tsc`, ruff, mypy, e2e:full ×2, rls_smoke, corpus, Docker static gates) before release.

**D. Audit Console.** The interactive companion in this workspace renders this report's dataset (severity filters, compliance matrix, verification ledger) with rows persisted to Postgres via Drizzle (`audit_reports`, `audit_findings`) and served through `/api/report` + `/api/findings`, falling back to the bundled dataset when the database is unreachable.

---

*Generated 2026-12-07 · Mode C · Commit `f94345db` · Schema `v1.2.19` · Findings: 0 Critical / 5 High / 7 Medium / 2 Low / 1 Informational.*

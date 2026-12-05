# LedgerSG — Independent Code Review & Audit Report

**Date:** 2026-12-05 · **Mode C — Audit / Review** (findings reported; no code changed in the target repo)
**Target:** `github.com/nordeim/ledgersg` @ main, cloned 2026-12-05 (5,277 files)
**Method:** `code-review-and-audit` deep-review posture + `verification-and-review-protocol` confidence labels
**Deliverable:** this file (canonical narrative) + the interactive audit console serving it from Postgres

> **Reading guide.** Every non-trivial claim carries a confidence tag — **Verified** (read directly in code),
> **Reasoned** (inference from code structure), **Assumed** (stated assumption), **Unverifiable** (environment
> cannot check it). §1 lists exactly what was executed and what was not. Nothing in this report was
> executed as a running system.

---

## 0. Executive Summary

LedgerSG is a double-entry accounting platform for Singapore SMBs (Django 6 + DRF backend, Next.js 16 +
React 19 frontend, SQL-first Postgres with row-level security, Peppol/InvoiceNow e-invoicing, IRAS GST F5
modelling). Since the 2026-11-21 comprehensive audit, the project has run an intense P57–P94 remediation
program, and **at code level that program has closed every Critical finding from the prior audit**:

| Prior Critical | This audit's verdict | Confidence |
|---|---|---|
| C-01 GST F5 pipeline non-functional | Return service (550 lines) + 15-box `NUMERIC(19,4)` model present | Reasoned (not executed) |
| C-02 Void does not reverse the ledger | Reversal postings with row locks + GST/fiscal guards, both documents and payments | Verified |
| C-03 RLS `SET LOCAL` discarded before views | Request-spanning transaction opened in middleware, NULL-deny default | Verified |
| C-04 `wrap_response` commits partial state | Unknown exceptions re-raised so `ATOMIC_REQUESTS` rolls back | Verified |

**No new Critical finding was verified in this pass.** The residual risk sits one tier down and is
structurally different from November: it is no longer "the ledger is wrong" but "prove the edges" —
historical GST rates, Access-Point secret handling, CSV bounds, IRAS acknowledgment matching, and PDPA
depth. Three **High**, eight **Medium**, five **Low**, ten remediation proofs, and three Informational
notes follow, ordered strictly by severity per the reporting contract.

**Bottom line:** fit for a controlled pilot with named conditions (§9), not for an unconditional
production claim — because the headline test counts (1,199 + 779 + 48) could not be executed in this
environment and are labelled **Unverifiable** rather than accepted on trust (§1.4, I-01).

### Findings by severity

| Severity | Count | Codes |
|---|---|---|
| Critical | 0 | — |
| High | 3 | H-01 historical GST rates · H-02 AP credentials/SSRF · H-03 CSV bounds |
| Medium | 8 | M-01 SECRET_KEY default · M-02 close postings · M-03 PDPA · M-04 FX-to-GL · M-05 sequence atomicity · M-06 schema duplication · M-07 retention matrix · M-08 IRAS ack matching |
| Low | 5 | L-01 image pin · L-02 testing CORS · L-03 tracked-env closed · L-04 E2E creds · L-05 dev rate limits |
| Remediation proofs | 10 | R-01…R-10 (prior C/H closures with evidence) |
| Informational | 3 | I-01 test claims · I-02 doc corpus · I-03 supply chain |

### Scorecard (six-axis, 0–5)

| Axis | Score | Rationale |
|---|---|---|
| Correctness | 4 | Invariants, reversals, F5 model verified in code; historical-rate/close/FX postings need proof |
| Security | 4 | RLS + JWT + CSP + rate-limit posture verified; H-02/H-03 keep it from 5 |
| Compliance readiness | 3 | GST + PINT-SG validity strong; InvoiceNow ops half and PDPA are the gaps |
| Reliability | 3 | Locks, idempotent DDL, retries present; unbounded import + unproven ack-matching |
| Maintainability | 3 | Service-layer discipline + standing gates are real; 4,224-line schema + 500-doc corpus are the tax |
| Verification | 3 | Deep static evidence; no suite executed here — behaviour confidence is Reasoned |

---

## 1. Scope, Method & Verification Ledger

### 1.1 Review surface

- `apps/backend` — 339 Python files: `apps/{core,coa,journal,invoicing,banking,gst,peppol,reporting}`, `common/`
  (middleware, decimal utils, tenant context), `config/settings/{base,production,development,testing,service}.py`
- `apps/web` — 236 TS/TSX files, 17 routes (`src/app`), `src/lib/api-client.ts`, `src/proxy.ts`, `next.config.ts`
- `apps/backend/database_schema.sql` — 4,224 lines, 7 schemas (`core, coa, gst, journal, invoicing, banking, audit`)
- Governance docs (structural survey): `Project_Architecture_Document.md`, `CLAUDE.md`, `AGENTS.md`,
  `README.md`, `AGENT_BRIEF.md`, `Project_Summary.md`, prior audit `LedgerSG_Code_Review_Audit_Report_2026-11-21.md`
- Skills applied: `code-review-and-audit` (orchestration, native-CLI fallback since the skill's Python
  runners are not vendored into this environment), `test-audit` lens for suite-value assessment,
  `verification-and-review-protocol` confidence vocabulary
- External grounding (2026-12-05): IRAS GST InvoiceNow Requirement phases; IRAS GST rate-change history
  (7% → 8% 1 Jan 2023 → 9% 1 Jan 2024, Budget 2022)

### 1.2 What was actually executed (evidence, not assertion)

| # | Check | Method | Result |
|---|---|---|---|
| V-01 | Monetary precision | `grep NUMERIC` across schema + header read | All money `NUMERIC(19,4)` — **Verified** |
| V-02 | Void reversals | Full read `void_document` + payment `void` | Reversals + locks + guards — **Verified** |
| V-03 | RLS context lifetime | Full read `tenant_context.py` + `ATOMIC_REQUESTS` check | Request transaction, NULL-deny — **Verified** |
| V-04 | `wrap_response` semantics | Full read `common/views.py` | Re-raise confirmed — **Verified** |
| V-05 | SECRET_KEY posture | `grep SECRET_KEY` across all settings | Prod/service gates; base default remains — **Verified** |
| V-06 | Rate limiting | Read base/dev/testing + `ratelimits.py` | Default-on; dev relaxed; testing off — **Verified** |
| V-07 | GST rate history vs resolver | Read `tax_code` DDL + `calculation_service.py` | History modelled; resolver not observed — **Reasoned** |
| V-08 | Peppol fail-closed | Read `xml_validation_service.py` + schemas listing | Closed on all paths — **Verified** |
| V-09 | Token storage | `grep localStorage` in web + read `_refresh_cookie.py` | Memory-only + HttpOnly rotation — **Verified** |
| V-10 | CSP nonces | Full read `proxy.ts` + config comments | Per-request nonce, single-sourced — **Verified** |
| V-11 | Fiscal close auth | `grep permission_classes fiscal.py` | `CanManageOrg` on close — **Verified** |
| V-12 | GST mass assignment | `grep validated_data` in `gst/views.py` | Serializers throughout — **Verified** |
| V-13 | Tracked secrets | `git ls-files` filtered | Only `.env.example` templates — **Verified** |
| V-14 | Suites / live behaviour | No target runtime in environment | **Unverifiable** — stated, not assumed |

### 1.3 What was explicitly NOT done

No pytest/vitest/Playwright execution, no live server/Redis/Celery/Storecove calls, no dependency audit
execution, no mutation of the target repo. Behavioural claims therefore cap at **Reasoned**.

### 1.4 Confidence vocabulary

**Verified** = read directly. **Reasoned** = inference from structure. **Assumed** = flagged assumption.
**Unverifiable** = environment cannot check. Each finding carries one tag; absence of evidence is stated
as absence, never as proof.

---

## 2. Architecture As Built

```
Browser (Next.js 16 / React 19, 17 routes)
  │  access token: api-client module memory only (never localStorage)
  │  refresh: HttpOnly cookie + session_hint marker, rotation + blacklist
  ▼
Django 6 + DRF — Security → CORS → CSP → TenantContext (opens request TX, SET LOCAL org/user)
  → AuditContext → thin views → services/ (atomic transactions) → Postgres RLS
  Celery + Beat (transmission, sweeps) · Redis (cache, membership, rate limit)
Postgres SQL-first: database_schema.sql is the truth; Django models unmanaged;
  7 schemas · ~29 tables + view · 38 CREATE POLICY occurrences (idempotent DROP+CREATE) ·
  audit.event_log append-only (UPDATE(FALSE)/DELETE(FALSE), 5-year comment)
Domain: double-entry journal · GST F5/F7/F8 box model · PINT-SG XSD + Schematron (fail-closed) ·
  Storecove AP adapter · multi-currency (base_currency per org, NUMERIC(12,6) FX)
```

Divergences from older design docs are now mostly self-documenting (P-code comments at each fix site;
archived briefs bannered at P92). The honest residual divergences are the findings below.

---

## 3. High Findings

### H-01 — Historical GST rate resolution is not demonstrated on the reviewed path
- **Location:** `apps/backend/apps/gst/services/calculation_service.py:22`; `gst.tax_code(effective_from/to)`
- **Confidence:** Reasoned · **Status:** Open
- **Description:** The calculator takes the rate as a parameter defaulting to `Decimal("0.09")`; the schema
  models full history (`UNIQUE(org_id, code, effective_from)`). No `(code, date) → rate` lookup was observed
  connecting the two. Singapore's 7% → 8% (1 Jan 2023) → 9% (1 Jan 2024) transition plus IRAS spanning-supply
  and 9/109-correction rules make this a correctness issue for back-dated/amended/straddling transactions.
- **Evidence:** `calculation_service.py` lines 1–120 read; `tax_code` DDL read; resolver search negative on
  reviewed surface; IRAS rate history confirmed at iras.gov.sg.
- **Impact:** Wrong output tax on historical documents; F5 restatement; penalties for under-accounting.
- **Fix:** One `resolve_rate(code, date)` seam on every calculation/return path + RED-first tests (2023 8%
  invoice, straddling supply, amended return) + documented transitional treatment.

### H-02 — Peppol Access-Point credentials and configurable AP URL need hardening proof
- **Location:** `apps/peppol/services/ap_storecove_adapter.py`; `gst.organisation_peppol_settings`
- **Confidence:** Reasoned · **Status:** Open
- **Description:** Transmission, retry, and per-org settings are wired, but at-rest protection of AP
  credentials and allow-listing of the configurable AP endpoint (SSRF surface) were not evidenced. The IRAS
  GST InvoiceNow Requirement is already live (new voluntary registrants from 1 Nov 2025; all new voluntary
  from 1 Apr 2026; existing registrants 2028–2031; non-compliance can cost voluntary registration) — this is
  now a compliance-critical security surface.
- **Evidence:** `urls.py`/`views.py`/`transmission_service.py` method inventory read; IRAS phase table
  confirmed via IRAS e-Tax guide + FAQ (Oct 2026). Credential/URL code not observed — absence stated as such.
- **Impact:** Credential disclosure, SSRF, failed IRAS submissions risking registration revocation.
- **Fix:** Envelope-encrypted secrets, AP base-URL allow-list, per-attempt idempotency logging, forged-URL
  rejection test.

### H-03 — Bank-statement CSV import reads the whole file into memory with no observed bound
- **Location:** `apps/backend/apps/banking/services/reconciliation_service.py:147`
- **Confidence:** Reasoned · **Status:** Open
- **Description:** `import_csv` does `csv_file.read()` into memory before parsing; no size/row cap, streaming,
  or duplicate contract observed. Adversarial or merely large uploads threaten worker memory; unclear dedupe
  threatens reconciliation integrity.
- **Evidence:** `import_csv` head read (`raw_bytes = csv_file.read()` → `DictReader` over full string);
  bound-related grep over `banking/services` negative.
- **Impact:** Worker OOM; duplicate bank transactions.
- **Fix:** Max size + max rows, chunked streaming parse, `(account, date, amount, reference)` hash dedupe with
  explicit duplicates report, 100k-row bound test.

---

## 4. Medium Findings

**M-01 — Insecure SECRET_KEY default in base settings (Mitigated, Verified).**
`base.py:23` defaults to `django-insecure-change-in-production`; production/service refuse weak keys
(`production.py:24-36`, `service.py:52`). Contained, but the default should not exist: fail fast without it
and add a CI check for weak defaults.

**M-02 — Fiscal-close journal effect untraced (Open, Assumed).** Role gating fixed (`CanManageOrg` on
close/reopen, verified in `fiscal.py`); whether close posts retained-earnings/P&L-reset journals or flips
flags was not traced. Fix: publish the close contract + full-FY golden test.

**M-03 — No dedicated PDPA surface evidenced (Open, Reasoned).** Repo-wide search: two hits (a masking
test, bank-account serializer). No consent/DNC records, subject access-correction export, masking policy, or
PII retention schedule — while contacts hold names, emails, addresses, UENs. Fix: PDPA workstream (inventory,
consent, DNC seam, export/erase, role masking, retention matrix vs the 5-year IRAS floor).

**M-04 — Realised FX computed but GL posting untraced (Open, Assumed).** `fx_gain_loss` is computed on
allocation (`payment_service.py:190-222`, verified — the old "never computed" gap is closed at row level);
posting of realised differences to P&L exchange accounts was not traced. Fix: pin with a two-currency
golden test.

**M-05 — Document-sequence atomicity likely but unproven here (Open, Assumed).** `select_for_update` at 8+
sites is the right pattern (verified); the increment path itself was not traced. Duplicates (unacceptable)
vs gaps (acceptable) must be settled. Fix: single-statement `UPDATE … RETURNING` or lock-ordered increment +
concurrency stress test.

**M-06 — Schema repeats policy sections: maintainability drag, not a live bug (Open, Verified).**
Correction to the prior framing: repeats are `DROP IF EXISTS + CREATE` (idempotent — read at §3690-3735),
so re-application is safe. The cost is drift between the generator (§2412) and hand repeats across 4,224
lines / 38 policy occurrences. Fix: single-source DDL with a generator-drift test.

**M-07 — Audit retention enforced for event_log; platform-wide matrix missing (Mitigated, Verified).**
Append-only policies + scoped INSERT check + DEFINER writer + retention-safe Peppol evidence all read in
DDL/comments. Remaining: per-table retention/erasure schedule and tamper-evidence beyond RLS (hash-anchored
exports).

**M-08 — IRAS acknowledgment reconciliation not evidenced (Open, Reasoned).** Lifecycle + retry + overdue
sweep exist (methods + P83 tests by inventory); matching IRAS submission references/accepts/rejects into an
exception queue was not observed. Fix: ack ingestion + reference field + SLA alerts — the operational half
of the mandate.

---

## 5. Low Findings

- **L-01 (Open, Verified):** `FROM python:3.12-slim` floats at patch level (`apps/backend/Dockerfile:20`)
  while Python deps are exactly pinned. Pin by digest; sign/attest.
- **L-02 (Open, Verified):** Testing profile sets `CORS_ALLOW_ALL_ORIGINS` with credentials
  (`testing.py:135-138`). Contained, but a mis-booted host inherits it — use an explicit localhost list.
- **L-03 (Remediated, Verified):** Prior ".env tracked" no longer reproduces — `git ls-files` shows only
  `.env.example` templates. Rotate anything ever committed; add pre-commit secret scan.
- **L-04 (Open, Reasoned):** Playwright-only `E2E_DEMO_EMAIL/PASSWORD/API_URL` trio deserves per-run
  generated credentials with teardown expiry.
- **L-05 (Open, Verified):** Dev rate limits materially relaxed (register 5/hr → 120/hr). Correct for
  velocity; bind dev settings to loopback and label load-test profiles.

---

## 6. Remediation Proofs (prior audit closures with evidence)

| Code | Prior | Proof this pass | Confidence |
|---|---|---|---|
| R-01 | C-01 F5 pipeline | 550-line return service + 15-box model + F5/F7/F8 flows | Reasoned |
| R-02 | C-02 void reversals | Full read of both void paths with locks/guards | Verified |
| R-03 | C-03 RLS lifetime | Full read of middleware + atomicity ordering | Verified |
| R-04 | C-04 partial commits | Full read of `wrap_response` re-raise | Verified |
| R-05 | H-03 money ceilings | `NUMERIC(19,4)` everywhere Evidenced | Verified |
| R-06 | H-01/H-02 statements | `base_currency` resolution + journal-backed trial balance | Reasoned |
| R-07 | H-05 refresh lifecycle | HttpOnly rotation + blacklist + memory-only frontend | Reasoned |
| R-08 | H-10 fail-open validation | Fail-closed branches + Schematron collection read | Verified |
| R-09 | M-11 absent CSP | Per-request nonce proxy read in full | Verified |
| R-10 | H-09/H-11/H-12 fields/roles/mass-assignment | Serializer + permission greps | Verified |

---

## 7. Regulatory & Compliance Matrix

| Code | Requirement | Status | Notes |
|---|---|---|---|
| IRAS-GST-01 | 9% on supplies ≥ 1 Jan 2024 | Satisfied | Default verified; history is H-01 |
| IRAS-GST-02 | Historical rates + transitional rules | Partial | Modelled, resolver unproven (H-01) |
| IRAS-GST-03 | F5 boxes 1–15 per IRAS convention | Partial | Model + service present; tie-out run not observed |
| IRAS-GST-04 | F7 corrections, F8 final returns | Partial | Types + amend flows exist; workflow not E2E-evidenced |
| IRAS-GST-05 | Tax-invoice particulars | Partial | Serializer fields verified; PDF snapshot needed |
| IRAS-GST-06 | 5-year record retention | Satisfied | Policy-enforced for event_log + Peppol evidence |
| IRAS-INV-01 | InvoiceNow-Ready submission path | Partial | Lifecycle wired; H-02 + M-08 required |
| IRAS-VN-02 | PINT-SG validity, fail-closed | Satisfied | Verified (R-08) |
| IRAS-INV-03 | Accredited-AP operations | Partial | Adapter present; hardening unproven (H-02) |
| PDPA-01 | Consent / purpose / DNC | Gap | M-03 |
| PDPA-02 | Access / correction / masking | Gap | M-03 |
| PDPA-03 | Retention limitation / breach readiness | Gap | M-03, M-07 |

Regulatory grounding: IRAS GST InvoiceNow Requirement phases (1 Nov 2025 new voluntary · 1 Apr 2026 all new
voluntary · 2028–2031 existing by turnover band; InvoiceNow-Ready Solutions via IMDA-accredited Access
Points; revocation risk for non-compliant voluntary registrants) and GST rate history (8% 1 Jan 2023, 9%
1 Jan 2024) confirmed against iras.gov.sg publications on 2026-12-05.

---

## 8. Security Review (OWASP 2025 lens)

- **Access control:** RLS + middleware membership checks + `CanManageOrg` on sensitive ops — strong,
  verified at seams. Residual: M-05 sequencing, L-02 testing CORS.
- **Cryptographic failures:** JWT via HttpOnly rotation; SECRET_KEY gates in prod — good. Residual: M-01
  default, H-02 at-rest AP secrets unproven.
- **Injection:** Serializers throughout GST; date params validated to 400s; `SET LOCAL` uses driver
  parameters via UUID path. No concatenation sink observed on reviewed surface — **Reasoned** clean.
- **Insecure design:** Void/close/allocation guards are genuinely well-designed (locks, TOCTOU comments).
  Residual: H-01 rate seam, M-02/M-04 posting proofs.
- **Misconfiguration:** Prod CORS/CSRF/session posture env-driven; dev/testing intentionally or knowingly
  relaxed (L-02, L-05). No live `.env` tracked (L-03 closed).
- **Vulnerable components:** Exact backend pins; current-gen frontend; axe-core present. Advisory-closure
  claims not re-executed — **Unverifiable** here, I-03.
- **Auth failures:** Stolen-refresh replay detection test recommended (R-07); per-run E2E creds (L-04).
- **Integrity failures:** Unpinned base image (L-01); unsigned artifacts.
- **Availability:** H-03 unbounded import is the concrete DoS vector found.
- **Logging:** Append-only audit + context middleware; PII in logs not audited — fold into M-03.

---

## 9. Remediation Roadmap

**P0 (0–30 days):** `resolve_rate(code, date)` + historical tests (H-01) · AP secret encryption + URL
allow-list + rejection test (H-02) · bounded streaming CSV import + dedupe (H-03) · IRAS ack ingestion +
exception queue (M-08).
**P1 (30–90 days):** PDPA workstream (M-03) · close-posting contract + FY golden test (M-02) · FX-to-GL
golden test (M-04) · sequence concurrency proof (M-05) · executed F5/F7/F8 evidence file (IRAS-GST-03/04).
**P2 (90+ days):** Remove SECRET_KEY default (M-01) · single-source RLS DDL test (M-06) · digest-pinned
signed images (L-01) · corpus gates to CI failure (I-02).

---

## 10. Claims vs. Reality (documentation integrity)

- **Test counts (1,199 + 779 + 48):** structurally plausible (186 backend test files; named invariant suites
  for every fixed Critical) but **not executed here — Unverifiable** (I-01). The project earns credit for
  making its claims checkable (standing gates, probe scripts) rather than for the numbers themselves.
- **"Production ready" language:** partially earned at code level (defense-in-depth verified at seams) and
  premature as a blanket claim while H-01/H-02/H-03 and PDPA are open. Recommend "pilot-ready with
  conditions (§9)" until P0 closes with executed evidence.
- **Stale-brief failure mode:** the March-2026 briefs presented-as-current problem was itself fixed at P92
  (archive banners + corpus gate). This is the rarest finding in this report: a documentation-integrity
  issue the project already remediated, verified by reading the banner.

---

## 11. Test & Verification Assessment

Static coverage mapping is strong: every closed Critical has a named invariant/security test by filename
(`test_rls_conformance`, `test_rls_transaction_isolation`, `test_audit_log_insert_policy_p64`,
`test_f5_tieout`, `test_immutability_contract`, `test_atomic_rollback`, transmission lifecycle, overdue
sweep). What is missing in *this* environment is execution. The `test-audit` lens adds: the suite's value
is concentrated and non-duplicative by name (RLS ×2 complementary layers, audit ×2 faces, F5 tie-out +
schema conformance); the risk is vacuous-greens (P66/P67 history shows the project hunts these with
standing gates — keep them). Required: attach the full gate log (pytest + vitest + tsc + Playwright with
fresh-DB first-run probe) to the next compliance file.

---

## 12. Reproduction Appendix (how to re-verify every Verified claim)

```bash
git clone https://github.com/nordeim/ledgersg.git && cd ledgersg
grep -n "NUMERIC(19,4)" apps/backend/database_schema.sql | head        # V-01
sed -n '1010,1100p' apps/backend/apps/invoicing/services/document_service.py  # V-02a
sed -n '412,480p' apps/backend/apps/banking/services/payment_service.py       # V-02b
sed -n '1,120p' apps/backend/common/middleware/tenant_context.py       # V-03
sed -n '1,90p' apps/backend/common/views.py                            # V-04
grep -rn "SECRET_KEY" apps/backend/config/settings/*.py               # V-05
grep -rn "RATELIMIT_ENABLE\|_RATELIMIT_IP" apps/backend/config/settings/*.py   # V-06
sed -n '1,120p' apps/backend/apps/gst/services/calculation_service.py # V-07
grep -n "is_valid\|failed-assert\|fail" apps/backend/apps/peppol/services/xml_validation_service.py  # V-08
grep -rn "localStorage\|sessionStorage" apps/web/src/lib/*.ts         # V-09
cat apps/web/src/proxy.ts                                             # V-10
grep -n "permission_classes" apps/backend/apps/core/views/fiscal.py   # V-11
grep -n "validated_data" apps/backend/apps/gst/views.py               # V-12
git ls-files | grep -iE "(^|/)\.env(\.|$) |secret"                    # V-13 (remove spaces)
```

---

## 13. Handoff — Verified vs Reasoned vs Assumed vs Unverifiable

- **Verified (13):** V-01…V-06, V-08…V-13 — re-runnable via §12.
- **Reasoned (8):** H-01 (resolver absence), H-02 (credential/SSRF absence), H-03 (bound absence), M-03
  (PDPA absence), M-08 (ack absence), R-01/R-06/R-07 (runtime behaviour of present code), I-03.
- **Assumed (3):** M-02 (close postings), M-04 (FX postings), M-05 (sequence increment) — scoped
  non-trace statements, each with a named proof to replace the assumption.
- **Unverifiable (1 + Crus):** I-01 full-suite execution; any claim requiring a live stack.
- **Deferred debt:** P0/P1/P2 per §9. No scratch files were left in the target repo (nothing was written
  there). Commit grouping advice: one commit per roadmap item, each with its RED test first per the
  project's TDD rule.

*End of report — LedgerSG audit 2026-12-05. Zero Critical findings verified; three High and eight Medium
findings open with concrete fixes; ten prior-audit closures evidenced; PDPA and InvoiceNow-ops are the
compliance workstreams that decide the production claim.*

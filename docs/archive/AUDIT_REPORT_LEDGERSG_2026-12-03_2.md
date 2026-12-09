---
audit_id: LEDGERSG-AUDIT-2026-12-03
repo: https://github.com/nordeim/ledgersg
branch: main
commit: 78a7c2c
commit_date: 2026-12-03
code_baseline: P80 (canonical-marker backfill + sandbox runbook)
auditor_mode: Audit (static source verification + external spec cross-check)
runtime_execution: false
findings: {high: 3, medium: 5, low: 6, info: 2}
verdict: "Strong production-grade SGD accounting core; InvoiceNow AP boundary not production-ready; multi-currency posting correctness hazard; systemic documentation drift; claim-precision issues."
docs_reviewed: [AGENTS.md, CLAUDE.md, README.md, Project_Architecture_Document.md,
  ledgersg_SKILL.md, API_CLI_Usage_Guide.md, docs/DEPLOYMENT.md,
  docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md]
---

# LedgerSG Codebase Review & Audit — 2026-12-03

## 0. Scope & method
- Full read of the 8 governing documents; recursive tree inventory (5,173 blobs, ~176 MB).
- Source verification of: config/settings/*, config/celery.py + __init__.py,
  common/middleware/tenant_context.py, database_schema.sql (v1.2.4),
  apps/peppol/services/* + tasks.py, apps/gst/services/return_service.py,
  apps/journal/services/journal_service.py, apps/banking/services/payment_service.py,
  apps/invoicing/services/document_service.py, apps/core/views/auth.py + _refresh_cookie.py,
  apps/web/src/lib/api-client.ts, apps/web/package.json, apps/backend/pyproject.toml,
  .github/workflows/ci.yml, docker-compose.yml, .env.example, scripts/.mypy_baseline,
  substrate tooling (reset_substrate.py / gc_probe_orgs.py / compact_demo_substrate.py).
- External cross-check: Storecove OpenAPI v2.0.1 (api.apis.guru) + independent
  Storecove v2 client (rossaddison/storecove-client, Aug 2026).
- Confidence labels: VERIFIED (read in source), SPEC-VERIFIED (external contract),
  REGISTERED (repo's own docs admit it), UNVERIFIED-RUNTIME (needs live credentials/host).

## 1. Architecture (validated understanding)
- **SQL-First**: `database_schema.sql` v1.2.4 is the sole schema authority; all Django
  models `managed=False`; migrations machinery deleted (P71 gate forbids it).
  7 domain schemas (core/coa/gst/journal/invoicing/banking/audit) + public framework
  tables; 30 domain tables; 130 NUMERIC(19,4) columns; RLS ENABLE+FORCE on 19 tenant
  tables via a 4-policy dynamic loop + static policies (~99 live per DEPLOYMENT §4);
  audit trail via `audit.log_change` triggers + `audit.append_event` SECURITY DEFINER
  writer (v1.2.4 §19 — direct INSERT denied).
- **Service layer**: views deserialize → service (atomic, business rules) → serialize.
  Posting engine: credit notes reverse direction (P11/C-1); control accounts resolved
  fail-closed (AR 1200 / AP 2100 / GST-in 1600 / GST-out 2600); BCRS deposit lines
  excluded from GST and F5 (`is_bcrs_deposit`).
- **Multi-tenancy**: `TenantContextMiddleware` verifies membership, then
  `SET LOCAL app.current_org_id/user_id` inside a request-spanning transaction (C-03);
  RLS helper `core.current_org_id()` reads the GUC.
- **Auth**: SimpleJWT; access token in api-client module memory; refresh token as
  HttpOnly cookie (Path=/api/v1/auth/, SameSite=Lax, Secure=!DEBUG) + JS-readable
  `session_hint` evidence gate; rotation+blacklist; single-flight refresh-first cold
  reload (P56); rate limits as settings knobs (login 10/min IP, register 5/hour).
- **Async**: Celery app imported in config/__init__ (P38); Redis broker; beat uses
  django-celery-beat DatabaseScheduler (tasks must be seeded as PeriodicTask rows).
- **Peppol**: mapper → type-aware UBL generator → XSD (three-namespace) + Schematron
  (BR-SG-06/07, BR-CO-10..17) validation → StorecoveAdapter → transmission log.
- **Frontend**: Next.js 16 (standalone only), React 19.2.3, TanStack Query v5,
  Zustand, Zod v4, Tailwind v4 ("Illuminated Carbon" tokens), server-side pagination
  (?limit/&offset, page identity in queryKey), 14 e2e spec files / 53 tests.
- **Quality gates**: pytest (1286P/0S at P80) + vitest (795/97 files) + e2e 53;
  mechanical-lint ratchet, mypy ratchet (pin 823), coverage ratchets, pip-audit
  (fresh-venv scope), bandit, npm audit; 22 tests/security standing gates incl.
  AST-walk no-dead-code/skip/migration/settings gates; substrate reset trilogy.

## 2. Claims that HELD UP (verified)
| Claim | Evidence |
|---|---|
| SQL-first, no migrations | schema v1.2.4; P71 gate file present; common/migrations absent |
| NUMERIC(19,4), no floats | 130 columns; common/decimal_utils.money() HALF_UP 4dp |
| RLS on every tenant table | dynamic 4-policy loop + FORCE; rls_smoke 13-step script |
| Credit notes post reversed entries | journal_service.post_invoice direction flip by type |
| BCRS deposits out of GST/F5 | is_bcrs_deposit threaded line→GST calc→F5; schema comment |
| HttpOnly refresh + evidence gate | _refresh_cookie.py; api-client.ts tryRefreshToken single-flight |
| Production settings boot | production.py SECRET_KEY gate, builtin Redis cache, LOG_DIR knob |
| CI runs real backend suite | ci.yml backend-tests: PG16+Redis7 services + schema init + pytest |
| Scoped pip-audit (P72f3) | security-scan: setup-python 3.12 + fresh .audit-venv + pinned tools |
| Root requirements.txt retired | file is a comment-only pointer to pyproject (P9/S-4 holds) |
| AGPL-3.0 LICENSE present | LICENSE tracked; badge truthful |

## 3. Findings

### F-01 · HIGH · SPEC-VERIFIED · Storecove adapter payload incompatible with real API
- Claim contradicted: README "InvoiceNow/Peppol transmission ✅ Complete (Phases 1-4)";
  repo description "InvoiceNow/Peppol ready". README roadmap itself lists
  "InvoiceNow Transmission: Finalize Peppol XML transmission logic (Phase 5)" OPEN.
- Evidence: `apps/backend/apps/peppol/services/ap_storecove_adapter.py::_prepare_payload`
  emits `{"document":{"type":"Invoice","format":"UBL","content":<raw XML>,"encoding":"UTF-8"},
  "recipient":{"scheme":"0195","id":...},"sender":{"client_id":...}}`.
  Storecove OpenAPI v2.0.1 `DocumentSubmission` requires:
  `document` = SendableDocument{`documentType` (required), `rawDocumentData`{`document`
  = **base64-encoded** XML (required)}}, **`legalEntityId` (mandatory unless receiveGuid)**,
  `routing`{`eIdentifiers`:[{scheme,id}]}, optional `idempotencyGuid` (dup → 422).
  Mismatches: wrong document field names; raw XML not base64; missing legalEntityId;
  missing routing; invented recipient/sender; no idempotency key.
- Masking: all tests mock HTTP; demo org carries no Peppol settings (P38 note);
  no live-AP integration test exists.
- Impact: every real transmission would 400/422 at the AP; "DELIVERED" never achievable
  against production Storecove. Runtime UNVERIFIED (no credentials) — contract mismatch
  is spec-certain.
- Fix (P81): rewrite payload to DocumentSubmission; add `legal_entity_id` to
  OrganisationPeppolSettings (replace client_id); base64 rawDocumentData; routing from
  contact peppol_id (scheme-aware); idempotencyGuid = transmission log id; contract
  tests pinned to recorded spec fixtures; optional Storecove test-environment probe.

### F-02 · HIGH · VERIFIED · Premature DELIVERED + unscheduled status polling
- Evidence: `ap_adapter_base.py::TransmissionResult.success()` sets status=DELIVERED;
  `transmission_service.py::_update_log_with_result` writes DELIVERED on HTTP 201
  (AP acceptance ≠ network delivery). `tasks.py::check_transmission_status_task`
  exists but no code seeds a PeriodicTask; `config/celery.py` defines no beat_schedule;
  DatabaseScheduler means nothing polls unless an operator creates rows.
- Impact: recipient-side REJECTED/FAILED never reflected; IRAS 5-year "delivery
  evidence" semantics overstated; cleanup task also unscheduled.
- Fix: introduce TRANSMITTING-after-acceptance state; poll/webhook to DELIVERED;
  seed PeriodicTask (status poll, cleanup, overdue marking) via bootstrap/migration SQL.

### F-03 · HIGH · VERIFIED · Credit notes declared "Invoice" at AP boundary
- Evidence: `_prepare_payload` hardcodes `"type":"Invoice"` and scheme "0195" for ALL
  documents; transmission_service routes SALES_CREDIT_NOTE XML through the same
  `adapter.send_invoice`. The P34/P38 type-truth class survives at the adapter seam.
- Fix: type-aware documentType + scheme parsing from the full peppol_id.

### F-04 · MEDIUM · VERIFIED · Foreign-currency documents post unconverted
- Evidence: `journal_service.post_invoice` posts `line.line_amount`/`invoice.total_incl`
  with ZERO currency/exchange references; `document_service` has 0 `base_currency`/
  `exchange_rate` refs; schema `invoicing.document_line.base_*` columns DEFAULT 0 and
  are never written; `payment_service.create_received` sets `fx_gain_loss=0.0000`
  (user-supplied rate, no table lookup, no realized gain/loss); no revaluation anywhere.
- Impact: a USD invoice in an SGD org mixes currencies in trial balance/P&L/BS.
  ISO-4217 validation + Peppol currency threading make non-SGD documents first-class,
  so this is a correctness hazard, not merely the roadmap's "Enhanced FX support".
- Fix (P82): either gate documents to org base_currency until FX lands, or thread
  base_* amounts + rate source + realized FX gain/loss + period-end revaluation.

### F-05 · MEDIUM · VERIFIED · CI never runs the live e2e suite
- Evidence: ci.yml `e2e-tests` runs `npx playwright test` with NO E2E_API_URL
  (15 no-backend tests; 38 gated skip — "CI shape 15P/38S"); `test:e2e:full` (53)
  is local-only; README roadmap "E2E Automation … into CI/CD" OPEN. Stale comment
  says "11 no-backend specs" (now 15).
- Impact: API↔UI contract regressions only caught on dev hosts.
- Fix (P83): CI job with PG+Redis services, schema load, bootstrap substrate,
  E2E_API_URL, --workers=1; keep the no-backend subset as the fast lane.

### F-06 · MEDIUM · VERIFIED · Systemic documentation drift (headers current, bodies stale)
- README badge `tests-2127 passing` (=1279+795+53, P78-era) vs P80 reality
  1286+795+53 = **2134**; README "Test Suites" intro **2,096** (1257+786+53);
  Backend Suite table row **1270**; expected-output comment **1279**;
  CLAUDE.md status table **1199 tests** + "Latest Milestone: P40" under a
  v2.78.0/2026-12-01 header; PAD Developer Handbook **1199/5S + 779/92**;
  ledgersg_SKILL.md §4 **1199/5S**; DEPLOYMENT §7 comment **1279**.
- The repo's own doctrine ("truth gates", P69 badge recomputation, P80 runbook gate)
  is applied only to the sandbox runbook — not the status corpus.
- Fix (P84): a standing corpus-truth gate pinning every test-count line/badge to the
  measured suite (single generated status block injected into all 8 docs).

### F-07 · MEDIUM · VERIFIED+REGISTERED · RLS trust boundary + revocation window
- Evidence: `core.current_org_id()` reads caller-settable `app.current_org_id`;
  P67 note registers that a self-set GUC under ledgersg_app exposes any org's rows
  (reviewed architectural limit). Middleware caches POSITIVE membership 300s;
  comment registers the B-9 deferral: revoked member keeps access up to 5 minutes.
- README differentiator "Database-enforced isolation ✅ vs Application-layer only ⚠️"
  overstates: RLS defends against app query bugs, NOT a compromised app role.
- Fix: reword the claim; add membership-cache invalidation on revoke/role change;
  long-term per-table SECURITY DEFINER read functions (already scoped in P67 note).

### F-08 · MEDIUM · VERIFIED · Claim precision (AAA / 100% / Production Ready / typing)
- Evidence: README badge **WCAG AAA** vs `globals.css` header **"Compliance: WCAG AA
  (token pairs verified >= 4.5:1)"**; "security-100%" badge (unfalsifiable);
  pyproject classifier **"Development Status :: 4 - Beta"**; `scripts/.mypy_baseline`
  = **823** tolerated strict-mode errors (current 822); ruff production 148 / tests 73
  registered debt; coverage floors ~73/62/70/73.
- Fix: badge AA (or fund AAA audit), scope the security claim to the closed finding
  register, decide Beta vs Production classifier, publish the debt registers in README.

### F-09 · LOW · VERIFIED · "Zero JWT exposure" wording vs implementation
- PAD rule: "Browser JavaScript must NEVER have access to JWT tokens." Implementation:
  access token lives in JS memory by design; login/refresh response BODIES carry the
  token pair (incl. refresh) for API clients — browser JS receives them.
- Fix: reword to "no persistent token storage; refresh never handled by JS"; optionally
  omit refresh from the body when the cookie is set (capability header).

### F-10 · LOW · VERIFIED · OVERDUE status unreachable
- STATUS_TRANSITIONS defines OVERDUE→[PAID,VOID] but APPROVED lists no OVERDUE and no
  task marks overdue; dashboard computes overdue dynamically. Dead state-machine branch.
- Fix: seed a daily overdue-marking PeriodicTask or retire the enum branch.

### F-11 · LOW · VERIFIED · README Quick Start fails on a truly fresh host
- Quick Start runs `psql -U ledgersg -d ledgersg_dev -f database_schema.sql` before any
  role/DB creation; schema needs superuser (CREATE ROLE in DO blocks — sandbox skill §0).
  Redis install omitted. DEPLOYMENT §3–§5 and the sandbox runbook are correct.
- Fix: sequence the Quick Start through DEPLOYMENT §3–§4 (or link the runbook skill).

### F-12 · LOW · VERIFIED (invoice form scope) · BCRS has no UI affordance
- `is_bcrs_deposit` fully supported API-side (line create, GST engine, F5 exclusion,
  quote conversion) but `invoice-form.tsx` contains zero BCRS references.
  "BCRS deposit handling ✅ Complete" is backend-complete only.
- Fix: per-line BCRS toggle (S$0.10 deposit, GST-exempt) + vitest/e2e gates.

### F-13 · LOW · VERIFIED · Repo hygiene / contributor friction
- 5,173 blobs / ~176 MB: **599 screenshot PNGs**, **624 SKILL.md files** (349 top-level
  + 267 nested, unrelated to product runtime), 440 docs/*.md, 97 root *.md (March-era
  remediation artifacts), docker/ holds 13 HuggingFace-space dockerfile MD variants,
  60+ per-session screenshot scripts. GitHub language stats read "HTML".
- Fix: archive branch for history docs, git-lfs for screenshots, skills catalog as a
  submodule/separate repo, prune docker/ experiments.

### F-14 · LOW · VERIFIED · Stale roadmap items
- "CI/CD: Automate manual DB initialization" unchecked though backend-tests already
  loads the schema; "Session Persistence Fix" wording conflates test-auth with the
  shipped P4 persistence.

### F-15 · INFO · VERIFIED · Weak AP probes + no idempotency
- `authenticate()` treats 404 as "auth likely valid"; `validate_connection` accepts any
  <500; Celery retry after TIMEOUT can duplicate a real submission (Storecove supports
  idempotencyGuid; duplicates → 422). Fold into P81.

### F-16 · INFO · VERIFIED · Version-metadata drift
- README "Frontend v0.4.0" vs package.json `0.1.0`; CLAUDE "Backend v0.7.2 / DB v1.2.2"
  vs pyproject `1.0.0` / schema v1.2.4. Single-source the version table.

## 4. Recommended sprint sequence (RED-first, matches repo doctrine)
1. **P81 — Storecove contract truth** (F-01/02/03/15): payload rewrite + lifecycle +
   seeded beat tasks + spec-pinned contract tests; live test-env probe if credentials.
2. **P82 — Document FX posting basis** (F-04): base_* threading or base-currency guard.
3. **P83 — Live e2e in CI** (F-05).
4. **P84 — Corpus truth gate** (F-06/14/16): generated status block + standing gate.
5. **P85 — Claim precision + revocation invalidation + OVERDUE** (F-07/08/09/10).
6. **P86 — Hygiene** (F-11/12/13): Quick Start, BCRS UI, archive/LFS/submodule.

## 5. Reproduction / verification commands
```bash
git clone https://github.com/nordeim/ledgersg.git && cd ledgersg && git checkout 78a7c2c
grep -n "_prepare_payload" -A 25 apps/backend/apps/peppol/services/ap_storecove_adapter.py
grep -n "DELIVERED" apps/backend/apps/peppol/services/ap_adapter_base.py
grep -n "base_currency\|exchange_rate" apps/backend/apps/journal/services/journal_service.py  # 0 hits
grep -n "2127\|2,096\|1270 passing\|1279 passed" README.md
grep -n "WCAG" apps/web/src/app/globals.css README.md | head
cat scripts/.mypy_baseline   # 823
grep -n "E2E_API_URL" .github/workflows/ci.yml  # absent in e2e job
```

## 6. Limits
Static analysis + external spec verification only; no live Storecove credentials, no
runtime host. F-01's runtime failure is inferred from the spec (high confidence);
all other findings are direct source observations. Test counts cited are the repo's
own P80 claims cross-checked against doc bodies, not re-executed suites.

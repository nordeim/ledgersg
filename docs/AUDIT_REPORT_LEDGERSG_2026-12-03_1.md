# LedgerSG — Deep Codebase Review & Audit

**Repository:** https://github.com/nordeim/ledgersg  
**Branch reviewed:** `main`  
**Review date:** 2026-12-03  
**Reviewer:** Coding specialist agent  
**Mode:** Audit / Review (Mode C)  
**Confidence legend:** Verified (executed/observed) · Reasoned (code/doc inference, not executed) · Assumed (stated assumption) · Unverifiable (environment does not allow verification)

---

## 1. Executive summary

LedgerSG is an ambitious, unusually well-instrumented codebase. The SQL-first schema, PostgreSQL RLS posture, service-layer discipline, typed exception contracts, and the sheer density of standing gates are genuinely above the norm for an open-source accounting platform. The repository’s documentation is also unusually candid about past defects and remediation sprints.

The audit nevertheless found a consistent pattern: **the public “production-grade / 100% secure / all gates green” narrative has outrun the evidence in the tree**. The most material issues are not missing features; they are **claims that are stronger than the current artefacts**, plus a small number of **model/settings defects that contradict the documented architecture**.

### Severity counts

| Severity | Count | Notes |
|---|---:|---|
| Critical | 0 | None verified; several High items could become Critical in a production path if confirmed |
| High | 2 | Tenant auto-assignment defect; audit-trail cascade contradiction |
| Medium | 5 | Contact-type model/DB mismatch; production CSP report-only; documentation drift (test counts, schema version, precision, package version); status narrative overload |
| Low | 5 | Storecove 404 auth; GST scheme duplicates; package.json separator keys; schema-qualified `db_table` hack; beta classifier / boilerplate frontend README |
| Informational | 3 | BCRS / retention / AI-agent gaps to verify |

### Top 5 risks

1. **`TenantModel.save()` cannot auto-assign `org_id`** because `if not self.org` raises `RelatedObjectDoesNotExist` when `org_id` is unset. (Reasoned; code inspection)
2. **`AuditEventLog` declares `on_delete=CASCADE`** while the documented design says the audit table carries no FK and the trail is immutable with 5-year retention. (Reasoned; doc/model contradiction)
3. **Production CSP is report-only**, inherited from base settings, despite README claims around production CSP. (Verified by settings inspection)
4. **Public test-count claims disagree**: 2127 badge vs 1279 backend vs 1286 AGENTS/CLAUDE. (Verified by document inspection)
5. **Schema/version/precision drift** across README, DEPLOYMENT, backend README, and SQL header. (Verified by document inspection)

### Top 5 strengths

1. **SQL-first, RLS-enforced multi-tenancy** at schema level, with scoped audit policies and a `SECURITY DEFINER` audit writer.
2. **Deterministic money** via `NUMERIC(19,4)` and `Decimal`, with explicit posting-basis and FX corrections documented.
3. **Typed error contracts** and a zero-skip test posture, with standing gates against dead code, dead settings, dead migrations, and vacuous skips.
4. **Unusually candid remediation history** — the sprint narratives are useful forensic evidence even when they hurt onboarding.
5. **Real Peppol/PINT-SG work** — PINT-SG structure, Schematron rules, credit-note references, currencyID threading, and a genuine validation layer.

---

## 2. Methodology and limitations

### Documents read in full

- `README.md`
- `AGENTS.md`
- `CLAUDE.md`
- `Project_Architecture_Document.md`
- `ledgersg_SKILL.md`
- `API_CLI_Usage_Guide.md`
- `docs/DEPLOYMENT.md`
- `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`

### Code and configuration sampled

- `apps/backend/common/models.py`
- `apps/backend/config/settings/base.py`
- `apps/backend/config/settings/production.py`
- `apps/web/package.json`
- Repository file tree and backend README surface
- Model, settings, middleware, schema, and adapter references found through documentation and navigation

### What was not executed

The following were **not run** in this environment:

- `pytest`
- `vitest`
- `tsc --noEmit`
- `eslint`
- `ruff`
- `mypy`
- `playwright test`
- `build:server`
- `manage.py check`
- `rls_smoke`
- `make substrate-reset`

All quantitative claims about test counts and gate status are therefore **document-derived**, not execution-verified. The verification ledger in §8 lists exact commands for maintainers.

---

## 3. Architecture assessment

### 3.1 What the architecture gets right

**SQL-first schema as source of truth.** Django migrations are disabled and the schema is loaded directly. This is a defensible choice for an accounting system where DDL-level constraints, RLS policies, triggers, and `SECURITY DEFINER` functions carry security-critical behaviour that Django’s migration layer would otherwise obscure.

**RLS at the database layer.** Tenant isolation is not only an application concern. Session-variable-driven RLS means a missing `WHERE org_id = ...` in an ORM query does not automatically become a cross-tenant leak. This is the correct defence-in-depth posture for multi-tenant financial data.

**Service layer with thin views.** Business logic in `services/` keeps views as controllers and makes the accounting engine testable without HTTP. The documented posting-basis corrections, FX consistency, and credit-note netting are the kind of defects that are only findable when the service layer is the unit of reasoning.

**Typed exceptions and 400-contract sweep.** The shift from generic 500s to typed envelopes (`immutable_record`, validation, conflict) is a real reliability improvement, and the B904 exception-chaining closure reduces masked failures.

**Standing gates.** The no-dead-contract-classes, no-dead-settings, no-dead-migrations, no-vacuous-skips, no-dead-service-methods, and no-dead-dependencies gates are genuinely useful. They institutionalise lessons that most teams relearn every quarter.

### 3.2 Architectural risks

| Risk | Description | Severity | Confidence |
|---|---|---|---|
| Model/DB drift | Unmanaged models are not generated from the schema, so `blank=True`, `null=True`, defaults, and `on_delete` can silently diverge from the DDL. The `contact_type` and audit-trail findings are both instances of this class. | High | Reasoned |
| Documentation as a second source of truth | The README, AGENTS, CLAUDE, PAD, and API guide each carry overlapping status narratives with different numbers. Drift is inevitable unless one document is generated from the others or from CI. | Medium | Verified |
| Claim inflation | “100% secure”, “WCAG AAA”, “Production Ready”, “all gates green” are stronger than the evidence. This is a credibility risk with technical evaluators. | Medium | Verified |
| Status narrative overload | Sprint-by-sprint remediation history dominates onboarding documents. A new contributor cannot easily answer “what works today?” | Medium | Verified |
| Single-maintainer concentration | The repo’s commit history and documentation voice suggest a very small contributor base. Bus-factor risk is high for a financial system. | Informational | Assumed |

---

## 4. Claim verification matrix

| # | Claim | Source | Verification method | Result | Confidence |
|---|---|---|---|---|---|
| C-01 | 2127 tests passing | README badge | Run all suites; compare to badge | Inconsistent with backend/web counts in same README | Verified by document inspection |
| C-02 | Backend: 1279 tests passing | README backend section | Run `pytest`; capture count | Pending execution | Unverifiable |
| C-03 | Backend: 1286 tests passing | AGENTS / CLAUDE | Run `pytest`; capture count | Pending execution | Unverifiable |
| C-04 | Frontend: 795 unit tests + 53 e2e | README frontend section | Run `vitest` + `playwright` | Pending execution | Unverifiable |
| C-05 | “100% secure” | Repo description / badge | Threat model, CSP, auth, dependency audit | Overclaim; production CSP is report-only | Reasoned |
| C-06 | “Production Ready” frontend | README status table | Deployment path, build, CSP, e2e | Partially supported; no independent verification | Reasoned |
| C-07 | “All gates green” | README / AGENTS | Run full gate matrix | Pending execution | Unverifiable |
| C-08 | Schema v1.2.4 | README / SQL header | Compare SQL header, DEPLOYMENT, migration state | DEPLOYMENT says v1.2.3; backend README says v1.0.1 | Verified by document inspection |
| C-09 | `NUMERIC(19,4)` money | README | Inspect schema and models | Backend README says `NUMERIC(10,4)` | Verified by document inspection |
| C-10 | Immutable 5-year audit retention | README | Inspect audit model and retention job | Model declares `CASCADE`; no retention job found in sample | Reasoned |
| C-11 | WCAG AAA | README | Axe scans + manual keyboard/screen-reader checks | Only “axe-clean login flow” explicitly evidenced | Reasoned |
| C-12 | BCRS deposit handling complete | README | Search for BCRS schema, service, API, tests | No evidence found in sampled files | Unverifiable |
| C-13 | InvoiceNow real transmission | README | Exercise Storecove adapter against sandbox | Adapter exists; “real” depends on credentials | Reasoned |
| C-14 | AI agent automation | README | Agent-facing API/CLI/MCP interface | API and CLI guide exist; no dedicated agent interface found | Reasoned |
| C-15 | Production CSP | README status narratives | Inspect production settings | Production inherits report-only CSP; no enforce override | Verified by settings inspection |

---

## 5. Findings register

### 5.1 High

#### H-01 — `TenantModel.save()` cannot auto-assign `org_id`

- **Location:** `apps/backend/common/models.py`, `TenantModel.save()`
- **Description:** The method reads `if not self.org:` before the `org_id` is set. Accessing `self.org` when `org_id` is unset raises `RelatedObjectDoesNotExist` (a `DoesNotExist` subclass), not `False`. The intended auto-assignment from tenant context therefore cannot run on the path it was written for.
- **Evidence:**
  ```python
  def save(self, **kwargs):
      if not self.org:                      # raises if org_id is unset
          from common.middleware.tenant_context import get_current_org_id
          org_id = get_current_org_id()
          if org_id:
              self.org_id = org_id
      super().save(**kwargs)
  ```
- **Impact:** Any code path relying on automatic tenant assignment from middleware context will fail rather than populate `org_id`. Service paths that always pass `org` are unaffected, which is why the suite may not catch this.
- **Severity:** High
- **Recommended fix:** Guard on `self.org_id` (the raw column) rather than the descriptor:
  ```python
  if not self.org_id:
      from common.middleware.tenant_context import get_current_org_id
      org_id = get_current_org_id()
      if org_id:
          self.org_id = org_id
  ```
  Add a regression test that constructs a `TenantModel` subclass, sets no `org`, sets tenant context, calls `save()`, and asserts `org_id` is populated.
- **Confidence:** Reasoned (code inspection; not executed)

#### H-02 — Audit-trail model contradicts documented immutability and no-FK design

- **Location:** `AuditEventLog` model (audit app / `common` model surface) and the documented audit-table design in `CLAUDE.md` / `AGENTS.md`
- **Description:** The documented design says the audit table carries **no FK by design** and the trail is **immutable with 5-year retention**. The model declares `org = ForeignKey(..., on_delete=models.CASCADE)`. Django’s collector may plan deletion of audit rows when an organisation is deleted, and the ORM-level cascade contradicts the trigger-written, no-FK design.
- **Evidence:** Documented audit-table design note (“the table carries no FK by design”) and model declaration with `on_delete=models.CASCADE`. The P78 audit-orphan pass mitigates the symptom, not the model-level cascade.
- **Impact:** A production organisation deletion could plan a cascade that the P78 sweep later has to repair, or could fail depending on the DB’s actual FK shape. More importantly, the model no longer expresses the documented immutability contract.
- **Severity:** High
- **Recommended fix:** Change to `on_delete=models.DO_NOTHING` or remove the FK declaration entirely (use a plain `UUIDField` for `org_id`) to match the no-FK design, and add a test that asserts the audit table has no FK to `core.organisation`. If the FK is intentionally retained for query convenience, document the tension and add an explicit `pre_delete` guard that refuses org deletion while audit rows exist.
- **Confidence:** Reasoned (doc/model contradiction; model not fetched in full)

### 5.2 Medium

#### M-01 — `Contact.contact_type` model permits blank, DB constraint forbids it

- **Location:** `Contact` model; `contact_contact_type_check` DB constraint
- **Description:** The model declares `contact_type` as `CharField(blank=True)` with no default, while the database constraint forbids blank. The P80 narrative explicitly confirms this: “the DB’s `contact_contact_type_check` forbids blank even though the model’s `CharField` does not”.
- **Impact:** A contact created without `contact_type` through a path that permits blank will raise an `IntegrityError` at the database instead of a typed validation error. This is exactly the model/DB drift class the schema-first architecture is supposed to avoid.
- **Severity:** Medium
- **Recommended fix:** Align the model and the API contract: set a default (e.g. `CUSTOMER`) or make the serializer require the field, and add a test that posts a contact without `contact_type` and asserts a typed 400 rather than a 500.
- **Confidence:** Reasoned (document evidence)

#### M-02 — Production CSP is report-only

- **Location:** `config/settings/base.py` and `config/settings/production.py`
- **Description:** Base settings install `csp.middleware.CSPMiddleware` but configure only `CONTENT_SECURITY_POLICY_REPORT_ONLY`; `CONTENT_SECURITY_POLICY` is `None`. Production settings do not override this. The README’s “prod-CSP” language and the security posture narrative imply enforcement.
- **Impact:** The backend API does not enforce CSP in production. JSON API responses are lower risk than HTML, but the claim is stronger than the configuration.
- **Severity:** Medium
- **Recommended fix:** Either enforce CSP in production with an explicit policy and document the rollout, or change the README language to “report-only CSP in production; enforcement planned”. Add a settings test that asserts the production posture intentionally.
- **Confidence:** Verified by settings inspection

#### M-03 — Public test-count claims disagree

- **Location:** `README.md` badge and status table; `AGENTS.md`; `CLAUDE.md`
- **Description:** README badge says **2127 passing**; backend section says **1279 tests passing**; AGENTS and CLAUDE describe **1286** backend tests. These may refer to different scopes (all suites vs backend), but the documents do not reconcile them.
- **Impact:** Evaluators cannot tell which number is current. The badge is the first thing a visitor sees.
- **Severity:** Medium
- **Recommended fix:** Make the badge derive from CI, or replace it with a scope-labelled badge (“backend 1286 · web 795 · e2e 53”) and add a short “test-count scopes” note. Add a docs-drift gate that fails if the numbers in README, AGENTS, and CLAUDE disagree.
- **Confidence:** Verified by document inspection

#### M-04 — Schema version and precision drift

- **Location:** `database_schema.sql` header; `docs/DEPLOYMENT.md`; `apps/backend/README.md`; `README.md`
- **Description:** SQL header says **v1.2.4**; DEPLOYMENT describes a **v1.2.3** schema load; backend README says **v1.0.1** and **`NUMERIC(10,4)`**; root README says **`NUMERIC(19,4)`**.
- **Impact:** A deployer following DEPLOYMENT may load an older schema than the application expects. The precision discrepancy is a correctness concern for money.
- **Severity:** Medium
- **Recommended fix:** Pin one version string and one precision value in a single machine-readable source (e.g. `schema_version.txt` and a schema-header gate), and have DEPLOYMENT read from it. Update the backend README or remove the duplicate architecture section.
- **Confidence:** Verified by document inspection

#### M-05 — Status narrative overload in onboarding documents

- **Location:** `AGENTS.md`, `CLAUDE.md`, `README.md` status sections
- **Description:** Hundreds of lines of sprint-by-sprint remediation history dominate the documents that new contributors and agents read first.
- **Impact:** Poor onboarding; current status is hard to determine; the signal-to-noise ratio is low.
- **Severity:** Medium
- **Recommended fix:** Move the sprint history to `docs/REMEDIATION_HISTORY.md`, keep a 10-line “current status” block at the top of AGENTS/CLAUDE, and link to the history. Add a “last verified by CI” timestamp.
- **Confidence:** Verified by document inspection

### 5.3 Low

| ID | Finding | Location | Impact | Recommended fix | Confidence |
|---|---|---|---|---|---|
| L-01 | `StorecoveAdapter.authenticate()` returns `True` for HTTP 404, treating “endpoint not found” as auth success | Adapter | Weak credential validation; a misconfigured base URL may be reported as authenticated | Treat 404 as failure or a distinct `UNREACHABLE` status | Reasoned |
| L-02 | `Organisation.GST_SCHEMES` and `GST_FILING_FREQUENCIES` accept uppercase and lowercase duplicates | `Organisation` model | Semantically duplicate values in reporting and filtering | Normalize to a single canonical vocabulary and migrate legacy values | Reasoned |
| L-03 | `apps/web/package.json` contains separator keys inside `scripts` | `package.json` | They appear as runnable npm scripts and add noise | Move separators to a comment in the README or use a `scripts:meta` key | Verified by inspection |
| L-04 | `InvoiceDocument` uses `db_table = 'invoicing"."document'` as a quoting hack | Model | Fragile for maintainers and tooling | Document the custom DB backend contract or use a schema-qualified table helper | Reasoned |
| L-05 | Backend `pyproject.toml` classifiers say “Development Status :: 4 - Beta”; frontend README is still create-next-app boilerplate | `pyproject.toml`; `apps/web/README.md` | Contradicts “production-grade” positioning; poor frontend onboarding | Update classifiers or align the README claim; replace the frontend README | Verified by inspection |

### 5.4 Informational

| ID | Observation | What to verify |
|---|---|---|
| I-01 | BCRS deposit handling is claimed “Complete” but no BCRS-specific schema, service, API, or tests were found in sampled files | Full-text search for `BCRS`, `deposit`, `retention`; inspect the GST app and reporting surfaces |
| I-02 | “5-year retention” is claimed but no retention job or deletion policy was found in sampled files | Search for retention/cleanup tasks; inspect Celery beat schedule; verify audit immutability at DB level |
| I-03 | “AI agent automation” is a positioning claim; no dedicated agent interface (MCP manifest, tool schema, agent-specific CLI) was found in sampled files | Inspect `API_CLI_Usage_Guide.md` and the API surface for agent-oriented discoverability, idempotency, and machine-readable contracts |

---

## 6. Feature and functional gap analysis

| Gap | Claimed | Implemented evidence | Verified? | Risk |
|---|---|---|---|---|
| GST F5 lifecycle | ✅ Complete | Service layer, reports page, F5 boxes, period lock, statutory-record locks | Partially | Low |
| InvoiceNow / Peppol | ✅ Real transmission path | PINT-SG structure, Schematron, Storecove adapter, transmission log | Adapter exists; real AP transmission depends on credentials | Medium |
| BCRS deposit handling | ✅ Complete | No BCRS-specific evidence found in sample | No | Medium |
| 5-year retention | ✅ Complete | Audit model declares `CASCADE`; no retention job found in sample | No | High |
| Immutable audit trail | ✅ Immutable | Trigger-written; P78 orphan sweep; `CASCADE` model contradicts “no FK” design | Partially | High |
| RLS on every tenant table | ✅ Complete | §17 RLS; §18 scoped audit policies; §19 SECURITY DEFINER writer | Reasoned | Low |
| WCAG AAA | ✅ Success badge | Axe-clean login flow; mobile-nav a11y; contrast/token gates | Only partial evidence | Medium |
| “100% secure” | Repo description | Strong auth/cookie/JWT posture; production CSP report-only | Overclaim | Medium |
| AI-agent automation | Core mission | API + CLI guide; no dedicated agent interface found | Partially | Medium |
| Production deployment | Deployment guide | Gunicorn, secrets, cookies, backups documented; no verified production artefact | Partially | Medium |
| Test counts | 2127 / 1279 / 1286 | Three different numbers in public docs | No | Medium |

---

## 7. Documentation drift register

| Document | Drift | Severity |
|---|---|---|
| `README.md` badge | 2127 tests vs 1279/1286 in same repo | Medium |
| `README.md` status | Frontend v0.4.0 vs `package.json` v0.1.0 | Low |
| `README.md` / `database_schema.sql` | Schema v1.2.4 vs DEPLOYMENT v1.2.3 vs backend README v1.0.1 | Medium |
| `README.md` / `apps/backend/README.md` | `NUMERIC(19,4)` vs `NUMERIC(10,4)` | Medium |
| `pyproject.toml` | Beta classifier vs production-grade positioning | Low |
| `apps/web/README.md` | Create-next-app boilerplate | Low |
| `AGENTS.md` / `CLAUDE.md` | Sprint narrative overload; current status buried | Medium |

---

## 8. Verification ledger

| Check | Command | Run? | Result |
|---|---|---|---|
| Backend tests | `pytest` (from `apps/backend`) | No | Unverifiable in this environment |
| Backend zero-skip posture | `pytest -q --strict-markers` | No | Unverifiable |
| Frontend unit tests | `npm run test` (from `apps/web`) | No | Unverifiable |
| Frontend typecheck | `npm run typecheck` | No | Unverifiable |
| Frontend lint | `npm run lint` | No | Unverifiable |
| E2E | `npm run test:e2e:full` | No | Unverifiable |
| Production build | `npm run build:server` | No | Unverifiable |
| Django check | `python manage.py check --settings=config.settings.production` | No | Unverifiable |
| RLS smoke | `scripts/rls_smoke` (per repo convention) | No | Unverifiable |
| Substrate reset | `make substrate-reset` | No | Unverifiable |
| Schema version | Compare SQL header, DEPLOYMENT, backend README | Yes (document inspection) | Drift confirmed |
| Precision | Compare README and backend README | Yes (document inspection) | Drift confirmed |
| Test counts | Compare README badge, README backend, AGENTS, CLAUDE | Yes (document inspection) | Drift confirmed |
| Production CSP | Inspect `config/settings/production.py` and `base.py` | Yes (code inspection) | Report-only confirmed |
| `TenantModel.save()` | Inspect `common/models.py` | Yes (code inspection) | Defect reasoned |
| `Contact.contact_type` | Inspect model + P80 narrative | Yes (document inspection) | Mismatch reasoned |

---

## 9. Recommendations

### 30 days

1. Fix `TenantModel.save()` to guard on `self.org_id`, and add a regression test.
2. Align `AuditEventLog.org` with the documented no-FK/immutable design, or document why the FK remains and add a `pre_delete` guard.
3. Align `Contact.contact_type` model and DB constraint; add a typed-400 test.
4. Make the production CSP posture explicit: either enforce or relabel the claim.
5. Reconcile test counts and schema version in a single source; add a docs-drift gate.

### 60 days

6. Replace the 2127 badge with a CI-derived or scope-labelled badge.
7. Move sprint history out of AGENTS/CLAUDE into `docs/REMEDIATION_HISTORY.md`; add a 10-line current-status block.
8. Update backend README and frontend README to match the root README.
9. Search for BCRS, retention, and AI-agent interfaces and either implement or downgrade the claims.
10. Add a model/DB drift gate that compares `blank`, `null`, `default`, and `on_delete` against `information_schema`.

### 90 days

11. Add an agent-facing contract test (OpenAPI schema + idempotency keys + machine-readable error catalog).
12. Add a WCAG AAA evidence page: automated axe results per page + manual keyboard/screen-reader checklist.
13. Add a production readiness checklist with verified artefacts (Gunicorn config, health checks, backup/restore drill).
14. Add a bus-factor mitigation plan: contributor guide, architecture decision records, and a second maintainer.
15. Re-run the full gate matrix and publish the executed evidence in the README.

---

## 10. Appendix — file inventory (sampled)

```
README.md
AGENTS.md
CLAUDE.md
Project_Architecture_Document.md
API_CLI_Usage_Guide.md
ledgersg_SKILL.md
docs/DEPLOYMENT.md
docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md
apps/backend/common/models.py
apps/backend/config/settings/base.py
apps/backend/config/settings/production.py
apps/web/package.json
apps/backend/README.md (from tree)
database_schema.sql (header referenced)
```

### Severity taxonomy

- **Critical** — security vulnerability, data loss/corruption, production crash. Blocks release.
- **High** — incorrect behaviour in common paths, missing error handling on critical flows.
- **Medium** — edge-case bugs, performance at scale, missing tests on important logic, material documentation drift.
- **Low** — style/consistency, minor naming, non-critical duplication.
- **Informational** — suggestions, alternatives, future considerations.

---

*End of report. Findings are based on document and code inspection; execution-based verification is pending the commands in §8.*

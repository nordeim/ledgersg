# REMEDIATION PLAN — P182 (2026-12-11, session 375)

## H-02's statutory redesign — the registration monitor's IRAS-basis repair (the P181 forward register's own registered head: "H-02's statutory redesign (the calendar-year retrospective basis + the strict `>` threshold + the capital-asset exclusion + evidenced forecasts; a product ADR first)") + the mandated re-validation batch (the audit pair's landed P179 state, the mobile-nav verdict, the vitest/playwright config review, the owner's `a905fcf5` session-log update against the static gates) — the FIRST schema rung since P178 (v1.2.47 → v1.2.48, ADDITIVE-ONLY: two nullable columns on `gst.threshold_snapshot`, NO new tables, NO new policies — the census 129/39/34 holds), the FIRST API contract change since P178 (the guide moves 3.96.0 → 3.97.0: the turnover-status payload's statutory redefinition + the third registered policy key)

| Item | Value |
|---|---|
| Input | The owner's continuation cycle (refresh → docs → env → audit → mobile-nav → the vitest/playwright config review → the audit pair's standing register → the remediation plan → TDD execution → screenshots → .env.example → the docs/Docker batch → worklog → commit + push). The workspace pulled to `a905fcf5` (the owner's session-log update carrying `docs/session_374.md` — the raw log of the owner's own P181 session over the pushed `801bb73d`) |
| Base | `a905fcf5` (HEAD at pull; the session-374 log commit over the pushed P181 state) |
| Doctrine | The P10/M-13 honest-ratchet doctrine and the P65/CFG-M1 floor(measured) convention. The P160 gate-honesty doctrine: a fragile gate is REGISTERED, never silently avoided. The P155 refusal-to-invent doctrine: the platform never invents an operator's own statutory expectation — the evidenced forecast is the operator's declaration, never the platform's extrapolation. The ADR-first contract (the P181 register's own wording: "a product ADR first") — the statutory basis is a PRODUCT decision, minuted before the code |
| Standing gate at base | The full matrix is green at base (re-verified this session by code read + execution: the five P179 audit seams re-read at HEAD — `auth_service.py:239` the `webauthn_required` gate; `mfa_service.py:92,101` the `set_config(..., true)` pair; `return_service.py:70` `NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}`; `filing_reminder_service.py:103` `accepted_at__isnull=False`; `calculation_service.py:83` the ROUND_HALF_UP; the environment SURVIVED — PG 17.12 rootless :5432 (129 policies, dev DB live), Redis :6379, backend :8000 healthy, app-role :8001, web :3000). The hooks tier stands at its P181 repair (72.64/61.21/70.00/72.34 against floors 58/51/49/57) — this cycle touches NO hook file and adds NO frontend hook; the tier cannot dip from this cycle's changes |
| The decision (the open question this cycle answers) | **THE ADR-BASIS REDESIGN, the DDL vocabulary UNCHANGED** — the monitor's four-level vocabulary (NONE/WATCH/WARNING/CRITICAL — the DDL's own CHECK) stays; the LEVELS' DRIVERS change to the statutory basis: CRITICAL = the completed CALENDAR YEAR's taxable turnover strictly `>` S$1m (the IRAS retrospective test — 1 Jan–31 Dec, application within 30 days of the year's end, the window closing 30 January); WARNING = the operator-DECLARED, evidenced next-12-month forecast strictly `>` S$1m (the IRAS prospective test — the P155 trailing ×4 annualisation is RETIRED from the statutory band, kept as disclosed run-rate information only); WATCH = either the rolling run-rate or the declared forecast `>=` 80% (the audit's own notify band — a courtesy notification, never a statutory determination); NONE otherwise. The capital-asset exclusion rides the existing COA: sales lines posted to FIXED_ASSET-sub-typed GL accounts are excluded from the REGISTRATION turnover (they remain in the F5 boxes — the return's own statute is a different basis) |

---

## 0. The mandated review batch (this cycle's re-validation, all verified by code read or execution at `a905fcf5`)

1. **The audit pair's standing state** — both 2026-12-11 reports' actionable P179 waves landed; the five key seams re-read this session (the list above). The register is unchanged and H-02 is its head: `turnover_monitor_service.py` uses a rolling 365-day window with `>=` triggers and a trailing-90-day ×4 annualisation as the prospective WARNING driver; IRAS uses calendar-year retrospective liability, a strict "more than S$1m" threshold, and a supported next-12-month forecast; capital-asset sales are excluded from registration turnover and the monitor reuses Box 1 + Box 2 without the distinction (audit report 2, H-02, Authority: the IRAS "Do I need to register for GST" page — the rules re-cross-verified this session through the audit's own verified citation set).
2. **The vitest + playwright configs** — reviewed at the pulled HEAD (`apps/web/vitest.config.ts`, `apps/web/playwright.config.ts`): both wired; the coverage ratchet's floors (whole-suite 74/63/71/74; hooks 58/51/49/57; the per-glob tiers) UNCHANGED this cycle — the cycle's frontend work is the banner suite's premise update + the new statutory copy rows, all under the existing include rules.
3. **The mobile navigation menu** — the verdict runner (`scripts/mobile-nav-audit.js`) + the translate probe; verdict #154 recorded by execution this session (17/17 + the mid-flight translate samples — no TailwindCSS v4 bug; the report `docs/Tailwind-V4-Validation-Report.md` + the `nextjs16-tailwind4`/`tailwind-patterns` skills stand).
4. **The owner's `a905fcf5` batch** — the session-374 log; the static gates re-run green at it (the docs-index family census at the new doc; the count-parity gate agrees with the manifest at 3063/1231/86).
5. **The `.env.example` trio** — re-verified by the sweep gate inside the verification matrix (this cycle adds NO env surface; zero drift expected at the 31 backend + 1 web reads).

**The cycle's live find (H-02, validated at source this session):** `compute_turnover` builds `rolling_start = as_of - 365 days` and fires CRITICAL at `retrospective_pct >= 100.00` — an exactly-S$1,000,000 rolling window triggers the statutory liability alert (IRAS's test is "more than"), a mid-year rolling crossing fires CRITICAL (IRAS's retrospective test is the completed calendar year), a S$1.2m sale of office equipment (a capital asset) fires CRITICAL (IRAS excludes capital-asset sales from registration turnover), and the prospective WARNING rides a trailing-90-day ×4 extrapolation the platform invented (IRAS's prospective test is the operator's own evidenced expectation). All four defects confirmed by code read at the service (`turnover_monitor_service.py:63-99` the constants and the level matrix; `:130-135` the rolling + prospective reads).

---

## 1. The ADR (the product decision, minuted FIRST)

### `docs/ADR-P182-registration-monitor-statutory-basis.md`

The decision record for the registration monitor's statutory basis, modeled on the repo's own ADR precedent (`docs/ADR-P154-myTax-submission-integration.md`):

- **The retrospective test** — the completed CALENDAR YEAR (1 Jan–31 Dec) preceding `as_of`; the taxable turnover is the Box 1 + Box 2 basis (standard-rated + zero-rated supplies — the F5 compute's own audited aggregation) MINUS the capital-asset sales; the trigger is strictly `>` S$1,000,000 (exactly S$1m does NOT trigger); the application deadline is 30 days after the calendar year's end — the window closes **30 January** of the following year (the CRITICAL alert carries the date; an `as_of` past it carries the overdue state).
- **The capital-asset exclusion** — a sales document line whose GL account rides the `FIXED_ASSET` account sub-type (`coa.account_sub_type.code = 'FIXED_ASSET'`, the seeded vocabulary — 1510 Office Equipment / 1520 Furniture & Fittings / 1530 Computer Equipment) is a capital-asset sale: excluded from the REGISTRATION turnover, NOT from the F5 boxes (the return's own statute — GST remains due on a standard-rated capital-asset sale; the exclusion is registration-specific). The exclusion applies to BOTH the statutory CY read AND the rolling run-rate (a one-off equipment sale must not inflate the run-rate either); credit notes against capital-asset lines net identically through the existing sign column.
- **The prospective test** — the operator's own DECLARED expectation: a 12-month forecast amount + a REQUIRED evidence basis (the signed-contracts class of IRAS evidence), declared through the P157 policy surface (PUT `/api/v1/{org_id}/settings/policies/gst_registration_forecast/`, CanManageOrg-gated, validator-registry-checked, the §11a DB audit trigger landing the change row — the declaration is evidence). The trailing-90-day ×4 annualisation is RETIRED from the WARNING band (the refusal-to-invent doctrine) and survives ONLY as disclosed run-rate information in the payload. The WARNING trigger is strictly `>` S$1m and only while `as_of` falls within the declaration's effective window.
- **The rolling run-rate** — informational only: it drives the WATCH notify band (`>=` 80%) and nothing else.
- **The snapshot evidence** — `gst.threshold_snapshot` gains two ADDITIVE columns (`statutory_cy_revenue NUMERIC(12,4) NOT NULL DEFAULT 0`, `forecast_amount NUMERIC(12,4)` nullable) via schema rung v1.2.48; `rolling_12m_revenue` keeps its true name (the run-rate), `threshold_pct` is redefined to the statutory CY pct (its own column comment "the retrospective basis" stays TRUE — the calendar year IS the retrospective basis now).
- **The reverse-charge / overseas-vendor regimes** — explicitly OUT OF SCOPE (the audit's "assess separately" note is registered in the forward register, not implemented: the monitor's target class is the domestic unregistered SMB).

## 2. The legs (TDD — the RED evidence is the audit's own H-02 repro list run against the CURRENT service; every leg's GREEN is the new module's measured rows)

### Leg A — the schema rung v1.2.48 (ADDITIVE-ONLY, both databases)

- `database_schema.sql`: the `gst.threshold_snapshot` CREATE TABLE gains the two columns + the table/column comments move to the statutory basis; the header version 1.2.47 → 1.2.48.
- The idempotent live-DB application (the P120/P178 convention, DEPLOYMENT.md's upgrade matrix row): `ALTER TABLE gst.threshold_snapshot ADD COLUMN IF NOT EXISTS statutory_cy_revenue NUMERIC(12,4) NOT NULL DEFAULT 0, ADD COLUMN IF NOT EXISTS forecast_amount NUMERIC(12,4;` — on BOTH databases (dev + test).
- The version-pin family re-pin (`scripts/p182_repin_version_family.py`, modeled on `scripts/p178_repin_version_family.py`): the 31 test files' live pins 1.2.47 → 1.2.48.
- The census: UNCHANGED (no new tables/policies — 129/39/34 holds; the P120 precedent: "ONE new column, NO new tables, NO new policies").

### Leg B — the model + the conformance gate

- `apps/core/models/threshold_snapshot.py`: `statutory_cy_revenue` + `forecast_amount` (nullable) fields; the docstring moves to the statutory basis.
- `tests/invariants/test_schema_conformance.py` agreement (the gate that catches model↔DDL drift — the new fields must agree with the DDL exactly).

### Leg C — the service redesign (`turnover_monitor_service.py`)

- `_registration_turnover(org_id, start, end)` — the registration-basis read: ONE SQL query modeled on the F5 compute's own line query (the same tax-point COALESCE, the same posting-types/status/sign/BCRS guards, joined to `coa.account` → `coa.account_sub_type`), returning the Box1+Box2 taxable total AND the FIXED_ASSET-sub-typed sales amount (the exclusion, netted through the same sign column). The F5/F7 compute itself is UNTOUCHED (its own statute).
- `compute_turnover(org_id, as_of)`:
  - `basis_year = as_of.year - 1` (the completed calendar year — flips at the year boundary);
  - the statutory read over `[basis_year-01-01, basis_year-12-31]`: `statutory_cy_taxable` (capital-asset-excluded) + `capital_assets_excluded` (the disclosure);
  - the rolling read over `[as_of - 365, as_of]` (capital-asset-excluded — the run-rate must not ride a one-off equipment sale);
  - the forecast read through the P157 seam (`get_policy(org, "gst_registration_forecast")` — effective window covers `as_of`, the amount, the basis note, `declared_at`);
  - the levels: CRITICAL `statutory > threshold` (strict) + `application_deadline = date(basis_year + 1, 1, 30)` + `overdue` when `as_of` is past it; WARNING `forecast present and > threshold` (strict); WATCH `rolling >= 80% or forecast >= 80%` (inclusive — the audit's own notify band); NONE otherwise;
  - the payload: the P155 keys KEPT (`as_of`, `rolling_12m_taxable`, `prospective_annualized` + `prospective_basis` — now disclosed as the informational run-rate, `threshold`, `monitored`, `alert_level`, `latest_snapshot`), the pcts REDEFINED (`retrospective_pct` = the statutory CY pct — the column comment's own "retrospective basis"; `prospective_pct` = the declared-forecast pct, `0.00` when none), the NEW keys (`statutory_basis`, `basis_year`, `statutory_cy_taxable`, `capital_assets_excluded`, `rolling_pct`, `forecast` — nullable `{amount, pct, basis, declared_at, effective_from, effective_to}`, `application_deadline` — nullable, `overdue`).
- `record_snapshot` — the upsert now writes `statutory_cy_revenue` + `forecast_amount` (NULL when no forecast drove the level) alongside `rolling_12m_revenue` (the run-rate, its own true name) and `threshold_pct` (the statutory pct).
- `record_all_org_snapshots` — UNCHANGED (the P174 definer-function sweep; the p174/p177 seam tests keep their own pins).

### Leg D — the forecast declaration key (the P157 registry's third key)

- `org_policy_service.py`: `FORECAST_KEY = "gst_registration_forecast"` + `_validate_forecast` — the value shape `{"forecast_12m_amount": "1500000.00" (a positive money string, NUMERIC(12,4)-capacity-checked), "basis": "the evidence description — REQUIRED, 8–200 chars (IRAS's signed-contracts class; the refusal-to-invent doctrine's own gate)", "effective_from": "YYYY-MM-DD", "effective_to": "YYYY-MM-DD" (the 12-month expectation window: `effective_to > effective_from`, the span capped at 366 days)}`; the server stamps `declared_at` (UTC now) into the cleaned value; `POLICY_VALIDATORS` + `_POLICY_DESCRIPTIONS` gain the key (the PUT surface, the list view, the unknown-key catalogue row all pick it up — the P157 surface's own contract).
- The declaration rides the §11a DB audit trigger (the change row is the evidence trail — the mutability is honest because the trail is immutable).

### Leg E — the views (`apps/gst/views.py`)

- The turnover-status GET + the snapshot POST response bodies ride the new payload (additive keys + the redefined pcts — the API guide's 3.97.0 addendum records both).

### Leg F — the tests (the audit's own regression list, TDD-first)

- **NEW `apps/backend/tests/gst/test_turnover_monitor_statutory_p182.py`** (riding the p155 module's own fixtures + `_stamped_sale` helper + a new `_fixed_asset_sale` helper that posts the line against a FIXED_ASSET-sub-typed account):
  1. exactly S$1,000,000.00 completed-CY → **NOT CRITICAL** (the strict `>` — IRAS's own wording);
  2. S$1,000,000.01 → CRITICAL + `application_deadline` = 30 Jan of the following year;
  3. the basis flip at the year boundary — `as_of` 2026-12-31 → basis 2025; `as_of` 2027-01-01 → basis 2026 (the completed-CY window is the FULL year 1 Jan–31 Dec);
  4. a capital-asset-only crossing — a S$1.2m equipment sale (FIXED_ASSET account) in the CY → NOT CRITICAL; `capital_assets_excluded` discloses 1,200,000.00; the F5 box compute STILL carries the sale in Box 1 (the exclusion is registration-specific);
  5. the mixed case — S$700k trade + S$600k capital asset → statutory 700k → NOT CRITICAL;
  6. the mid-year rolling crossing WITHOUT forecast evidence — rolling 1.2m, CY 300k → the level is WATCH (the notify band), NEVER CRITICAL/WARNING (the statutory levels are evidence-based only);
  7. the declared forecast with no trailing sales — forecast S$1.5m evidenced + effective → WARNING with `prospective_pct` 150.00 even at zero turnover;
  8. the expired forecast — `effective_to` before `as_of` → the forecast is ignored → NONE;
  9. the declaration validator — the typed refusals (missing basis, non-money amount, inverted window, the 366-day cap, the unknown-key catalogue row);
  10. the snapshot upsert — `statutory_cy_revenue` + `forecast_amount` written; the same-day re-record is still an UPDATE;
  11. the DDL gate — the two columns exist at the pinned v1.2.48 (the information_schema read, the repin family's own pin convention);
  12. the level matrix rows — the strict/inclusive boundaries (100.00% statutory NOT CRITICAL; forecast exactly 1,000,000 NOT WARNING; rolling exactly 80.00 WATCH).
- **`test_turnover_monitor_p155.py` — the premise update, NOT a deletion:** the module's own rows that pinned the retired drivers flip to the new contract with the P182 supersession note (the rolling-CRITICAL row → the rolling is WATCH-band information; the run-rate-WARNING row → the WARNING is forecast-driven; the snapshot row → the new columns). The module's own truths that HOLD (the Box1+Box2 basis, the credit-note netting, the registered-org information-only posture, the upsert, the audit trigger, the sweep's definer seam, the view gates) keep their rows — the suite's purpose (statutory correctness) is preserved, its premise is replaced.

### Leg G — the frontend leg (the banner's statutory copy — the vitest surface)

- `use-reports.ts`: the `TurnoverStatus` interface gains the new keys (additive — `statutory_cy_taxable`, `basis_year`, `capital_assets_excluded`, `rolling_pct`, `forecast`, `application_deadline`, `overdue`, `statutory_basis`); `useTurnoverStatus` UNCHANGED (the URL, the queryKey, the enabled gate all ride).
- `reports-client.tsx` — the banner copy: CRITICAL → the calendar-year basis + the statutory pct + the application deadline (`apply by {application_deadline}` — the 1–30 January window, the overdue state disclosed when past); WARNING → the declared-forecast basis (`your declared 12-month forecast {pct}% — the evidence basis on record`); WATCH → the run-rate notify band (`{rolling_pct}% of the S$1M threshold on the trailing 12 months`). The tailwind classes stay (the verified v4 usage — no new utility seams).
- `turnover-banner.test.tsx` — the three premise rows flip with the P182 note + the new rows (the deadline display, the forecast display, the capital-asset disclosure at WATCH-level copy). The suite rides the existing mock seam (the `useTurnoverStatus` mock's data shape gains the new keys).

## 3. The deliverables batch (the owner's mandated extras)

1. **Vitest + Playwright suites/configs** — reviewed and verified aligned (zero threshold changes; the suites are the work: the banner suite's premise rows + the p182 module + the e2e:full re-run on the remediated tree).
2. **Screenshots** — the canonical 9-page set for the session (`scripts/capture-screenshots-session.js 375` + `scripts/verify-screenshots-session.py 375`), slots 2053–2061 under `docs/screenshots/`.
3. **`.env.example`** — the trio re-verified by the zero-drift sweep gate (this cycle adds no env surface).
4. **`docs/DEPLOYMENT.md`** — §7's expected vitest count moves in-step; the §16 P182 row; the v1.2.48 upgrade-matrix row (the idempotent ALTER, both databases); the fresh-host step-by-step guide re-verified.
5. **`API_CLI_Usage_Guide.md`** — **3.96.0 → 3.97.0** (the first contract change since P178): the turnover-status payload's statutory redefinition + the new policy key's PUT contract (the P181 no-change convention ends — this cycle changes REAL surface).
6. **`docs/ledgersg_poster.html`** — the counts re-aligned (the badge total with the new rows).
7. **`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`** — §8's counts + the session's own lessons.
8. **The backend Docker four files + the `docker/` z-sandbox family** — re-verified green by the static gates; the expected-totals rows move in-step with the measured counts (the count-parity doctrine); the z-sandbox README/SKILL schema-version pins move to v1.2.48 (the volumes note: the rung is ADDITIVE — a fresh re-initdb carries it; the README's re-initdb guidance row).
9. **The docs batch** — README (the badge/suites surfaces), CLAUDE's Frontend row, PAD's Test Coverage row, AGENTS's twins, CHANGELOG 3.99.15, the corpus bump script (`scripts/bump_status_corpus_p182.py`), the manifest, worklog + `docs/session_375.md`.

## 4. Forward register (registered, not executed)

H-03/AUD-06's Box-13 GL sourcing (the P181 register's #2 — the Box-13 operating-revenue GL basis) · M-01 (the audit-emit criticality decision) · M-02+M-03 (the rotation/reseal runbook + the ceremony serialization) · M-05 (the reminder outbox) · M-06 (the 4dp summary rounding context) · M-07 (the bounded corpus reader) · M-08 (the F8 retained-asset schedule) · AUD-08 (the deactivate factor requirement) · AUD-13 (the compliance-wording product copy) · the mypy tests remainder · the reverse-charge/overseas-vendor registration regimes (the ADR's own out-of-scope note) · the hooks-tier thin siblings (use-reports 51.42%, use-policies 62.96%, use-toast 53.84%).

## 5. The cycle's TODO list (execution order)

- [x] 0. Refresh (git pull to `a905fcf5`), the mandated doc reviews (session_373, the P181 plan, the worklog, session_374)
- [x] 0a. Environment verified SURVIVED (PG 17.12 · Redis · both backends · the web dev server; no setup leg re-run)
- [x] 0b. The baseline: the five P179 seams re-read; the configs reviewed; the audit pair's register read; H-02 validated at source (the four defects confirmed by code read)
- [x] 0c. The mobile-nav verdict #154 + the translate probe (by execution)
- [x] 0d. The static gates at base (the docs-index family, the count-parity family — 25 + 68 rows)
- [x] Leg A — the ADR (`docs/ADR-P182-registration-monitor-statutory-basis.md`)
- [x] Leg B — the schema rung v1.2.48 (DDL + the idempotent ALTER on both DBs + the repin family script) + the model + the conformance gate
- [x] Leg C — the service redesign (RED first: the audit's H-02 repro list against the CURRENT service)
- [x] Leg D — the forecast declaration key (the validator + the registry)
- [x] Leg E — the views' payload
- [x] Leg F — the p182 module (the audit's 12-row regression list) + the p155 premise update
- [x] Leg G — the frontend leg (the type + the banner copy + the suite rows)
- [x] The gate proof: pytest ×2 measured · vitest + coverage gate GREEN (floors UNCHANGED) · tsc/eslint · ruff ×3 · mypy · rls_smoke · mobile-nav verdict #154 POST-change · e2e:full 86/86 · the static gates + the corpus/parity/docs-index/env families
- [x] The deliverables batch (§3, items 1–9)
- [x] worklog + session_375 + the corpus bump + the final commit + the SSH-wrapper push (main only, the key destroyed after)

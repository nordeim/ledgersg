# REMEDIATION PLAN — 2027-01-02 — P347

> **Wave:** P347 (session 699) — the orphan-closure and suite-addition wave
> **Baseline:** `main` @ `416e9ffa` (2027-01-02, the owner's session_698 record) · schema rung **v1.2.109 holds** (no schema-file edit this wave — the FK-parity fix below is MODEL-side truth alignment, not a DDL change) · CHANGELOG 3.167.0 → **3.168.0**
> **Consumes:** the five orphan rows the P346 sweep left undispositioned (12-29_2 M-01b + L-03b, 2027-01-01_1 N-02, 12-31_2 M-05 + C-01b) + the fresh P341–P346 audit baseline + the AUDIT_INDEX consumption-map gap (the empty "Consumed by" cells for the 2026-12-30 / 2026-12-31 / 2027-01-01 report families)

## 0. Standing exclusions (the owner's standing instructions, unchanged)

- The dev/demo posture of the z_sandbox mirror (`https://ledgersg.jesspete.shop`, `https://ledgersg-api.jesspete.shop` — DEBUG on, dev secrets, the demo password, the report-only CSP, cookies without `Secure`) is intentional; dev-status and demo-credential rows in audit reports are not remediated.
- The z-mirror rebuild (z-mirror 镜像重建) is the owner's; this wave acts only on the mirror's observed behaviour. The owner's five z-sandbox commits (`43599d29`→`0cc26c03` — the up/down/verify wrapper family) are RE-VALIDATED, never rewritten.
- The Django 6.1 upgrade is skipped.
- `skills/` is excluded from code checking, testing and compilation (review methodology only).
- The v1.2.110 rung family and the tax-owner / accounting-owner rulings (P345 §4 rows 7–8, P346 §4 rows 8–10) stay REGISTERED.

## 1. What this wave set out to do

1. Establish the fresh audit baseline over the last waves' product surface (P341–P346: `membership_service.py`, `mfa_service.py`, `gst/serializers.py`, `compact_demo_substrate.py`, `reset_substrate.py`) — no regression found; all five diffs re-read and carried as sound.
2. Close the five orphan rows test-first where they are engineering rows: the exception-reporter secret masking (12-31_2 C-01b's code-level half), the FK-action parity defect (12-31_2 M-05 — a REAL divergence the sweep confirmed: six model FKs declare `CASCADE` where the DDL declares bare `NO ACTION`), the recovery replay tolerance scoping (2027-01-01_1 N-02), and the vitest `act(...)` warnings (12-29_2 L-03b).
3. Propagate the P346 harness-truth lesson to the sibling harness: `audit_zero_filing.py` still exits 0 on failure and crashes with a raw `KeyError` when the demo credentials are missing — both closed test-first.
4. Add to the vitest and playwright suites (the owner's ask): the web's `TaxCode` surface finally consumes the two statutory flags the P346 API work exposed (`is_reverse_charge`, `is_residual_input_tax`) — the invoice line row renders the reverse-charge / residual hints (the P86 BCRS pattern), with vitest unit rows and a backend-gated playwright spec; the vitest coverage ratchet and the playwright config's set documentation move with the measured truth.
5. Re-prove the standing loop: the three audit scripts live against the mirror, the mobile navigation on the deployed app, the full suites, the corpus re-pin.
6. Fill the AUDIT_INDEX consumption map (PLAN_MAP entries for the 2026-12-30 / 2026-12-31 / 2027-01-01 report families — their rows' "Consumed by" cells have been empty because no map entry existed for their dates, not because no wave consumed them: P336/P340 did, and P347 closes their remaining orphans).

## 2. The validation ledger

Every row was verified at HEAD `416e9ffa` before planning. "Verified" = executed or observed; "Reasoned" = read at source.

| Source | Row | Verdict at HEAD | Disposition |
|---|---|---|---|
| 12-31_2 C-01b | No `DEFAULT_EXCEPTION_REPORTER_FILTER` anywhere in project code; the default `SafeExceptionReporterFilter` masks only `API\|AUTH\|TOKEN\|KEY\|SECRET\|PASS\|SIGNATURE\|HTTP_COOKIE`, so a DEBUG technical-500 settings frame renders `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` / `CACHES…LOCATION` verbatim — including the embedded Redis password | Verified at source + against Django 6.0.11's `debug.py` (`base.py:431-432,605`; `development.py:25 DEBUG=True`) | **FIXED test-first** (Wave B1) — a `MaskingReporterFilter` extending the hidden-settings class (REDIS, CELERY, DSN, AMQP, BROKER, LOCATION, `_URL` join the masked keys; over-masking is the fail-closed direction) wired in `base.py` so every tier inherits it |
| 12-31_2 M-05 | Six model FKs declare `CASCADE` where the DDL declares bare `NO ACTION`: `document_line.account_id` / `tax_code_id`, `journal.entry fiscal_year_id` / `fiscal_period_id` / `posted_by`, `journal.line account_id` (`models/invoice_line.py:27,38`; `journal_entry.py:41-46,67`; `journal_line.py:33`; DDL `:1527,:1540,:1183,:1184,:1193,:1223`). Two more sites match (`consent_record.contact`, `reminder_delivery.return_obj` — CASCADE both sides). A Django collector over the six sites would plan child deletions the DDL never sanctioned (the P81 audit-event-log class, six sites later) | Verified at source, both sides | **FIXED test-first** (Wave B2) — the six sites mirror the DDL as `DO_NOTHING` (the house precedent: `audit_event_log.py:40-50`, `settlement_allocation.py:128`, `uen_claim.py:152`); a live-constraint parity gate reads `pg_constraint.confdeltype` for all eight columns and pins the model↔DDL mirror |
| 2027-01-01_1 N-02 | The recovery replay's `n_db` regex (`database ".*" already exists`, `z_sandbox_pg_complete_database_recovery.py:467`) tolerates a pre-existing database of ANY name; the rewritten dump creates only the renamed pair (the `_rewrite` step's own 2-marker assertion), so any other name means the wrong dump or the wrong cluster — and the comment's promised scope is not what the code does | Verified at source (the replay + rewrite functions read in full) | **FIXED test-first** (Wave B3) — the tolerated "already exists" class is scoped to the two `{TEST_DB,DEV_DB}{RESTORE_SUFFIX}` names; any other database name lands in `n_other` and fails the phase loudly |
| 12-29_2 L-03b | Three vitest files emit React `act(...)` stderr warnings: `f7-f8-dialogs-p319.test.tsx`, `step-up-retry-feedback-p328.test.tsx`, `step-up-retry-enrolment-p329.test.tsx` (`apps/web/src/app/(dashboard)/reports/__tests__/`) | Verified live this wave (the warnings reproduced; root cause diagnosed per file — see the session log) | **FIXED** (Wave C) — the escaping updates are wrapped/awaited per the house idiom; the three files keep their assertions unchanged (a warning cleanup, not a test change) |
| 12-29_2 M-01b | Historical finding-deletion commits remain in git history (the append-only audit-governance ask) | Verified (the commits are in history) | **REGISTERED — owner-side** (the P86 third rail: a history rewrite on a live public `main`; never to be done from a wave) |
| 12-30_1 L-03b / 12-31_2 L-05 | `_cors_allows` case-sensitive netloc compare | Dispositioned **BY DESIGN** at P346 (the P335 parity contract) | Closed (carried) |
| The live-harness lesson (P346 Wave A) applied to the sibling | `audit_zero_filing.py` exits 0 on failure (observed live this wave: a 2-failure run exited 0) and crashes with a raw `KeyError: 'E2E_DEMO_EMAIL'` when the credentials are absent | Verified live (both defects reproduced against the mirror) | **FIXED test-first** (Wave B4) — `sys.exit(1)` on any failed row + a typed missing-credential guard naming both env vars; the 20/20 live pass re-proven after the fix |
| P346 §4 row 7 | F-05 — the mirror's fresh-org chart (65 accounts in any state, no 2510, vs 102 seeded locally) | No new owner feedback | **REGISTERED — mirror-side** (unchanged) |
| P346 §4 rows 8–10 | GSTA-01/02/03/06/07 statutory rows; F-04/GSTA-04/05/08 coverage observability; MFAA-01/02/04/05/06/07 design rows | Unchanged (no owner rulings received) | **REGISTERED** (unchanged) |
| P346 §4 row 12 | Deployment posture F-06…F-12 (the mirror's env) | Unchanged | **REGISTERED — operator-side** (unchanged) |
| The five z-sandbox commits | The owner's up/down/verify wrapper family (`docker/z-dev-sandbox.sh`, `down-z-dev-sandbox.sh`, `z-dev-sandbox-verify.sh` + env + companion docs) — the verify harness asserts rung v1.2.109, the 48/158 census per DB, the §8a/§K psql contract, the redis forwarder, and the 10/10 sanity check | Reasoned (every diff read) | **RE-VALIDATED, unchanged** (Wave D) — the wave's counts and the refresh summary align with it; no file of the family is edited |
| `.env.example` | Zero drift vs the booted `.env` (only the host-specific `DB_HOST`) | Verified (byte-diff) | UNCHANGED — already tracked in git; the "working `.env.example`" ask is satisfied by the zero-drift proof, no edit needed |
| AUDIT_INDEX consumption map | The 2026-12-30_1.._4, 2026-12-31_1/_2 and 2027-01-01_1 rows carry EMPTY "Consumed by" cells because `PLAN_MAP` has no entries for those dates (P336/P340 consumed most of their rows; P347 closes the remaining orphans) | Verified (the builder + the index read) | **FIXED** (Wave E) — PLAN_MAP entries for the three date families; the index regenerated; the provenance literal moves to P347 |

## 3. Waves

### Wave A — the audit baseline (DONE, Verified)

- The P341–P346 product diffs re-read: `membership_service.py` (the keyword-only `actor` seam — sound), `mfa_service.py` (the `surrogatepass` comparator — sound), `gst/serializers.py` (the additive flags — sound), the substrate scripts (carried from the P343/P344 audits). No regression found.
- The three audit scripts live against the mirror: the browser probe **8/8, zero page errors** (the 9 captured events are Cloudflare-beacon console noise + the expected post-logout 401s); the zero-filing harness **20/20** (after its two harness defects surfaced — see B4); the live API harness re-run recorded with the final gates.
- The mobile navigation on the deployed app at 390×844: **12/12, zero page errors** — the standing no-Tailwind-v4-bug verdict holds (the tenth consecutive sprint).
- The five orphan rows verified at HEAD (§2).

### Wave B — the backend orphan closures (TDD)

- **B1 — the exception-reporter mask (12-31_2 C-01b):** `config/settings/reporter_filter.py::MaskingReporterFilter` (subclassing `SafeExceptionReporterFilter`, the hidden-settings class extended with `REDIS|CELERY|DSN|AMQP|BROKER|LOCATION|_URL|CSRF`) + `DEFAULT_EXCEPTION_REPORTER_FILTER` wired in `base.py` (every tier inherits). Gate: `tests/security/test_exception_reporter_masks_secrets_p347.py` (4 rows: the setting resolves to the class; `CELERY_BROKER_URL`/`CELERY_RESULT_BACKEND` with an embedded password mask to the substitute; the `CACHES` dict's `LOCATION` masks inside the walk; a harmless setting stays visible).
- **B2 — the FK-action parity (12-31_2 M-05):** the six divergent sites become `on_delete=models.DO_NOTHING` (the DDL's bare `NO ACTION` mirrored; the P81 comment pattern); the two matching CASCADE sites stay. Gate: `tests/security/test_fk_action_parity_p347.py` (8 parametrized rows reading the LIVE `pg_constraint.confdeltype` for the eight columns and pinning the model↔DDL mirror — `a→DO_NOTHING`, `c→CASCADE`, `r→PROTECT`, `n→SET_NULL`).
- **B3 — the recovery tolerance scope (2027-01-01_1 N-02):** `docs/z_sandbox_pg_complete_database_recovery.py::_replay_fresh` — the `n_db` count keyed to the two renamed-pair names only; the comment rewritten to the truthful scope. Gate: `tests/security/test_recovery_tolerance_scope_p347.py` (3 rows: the scoped pattern is present; the unscoped `".*"` pattern is absent; the regex behaviour proven against sample replay logs — a pair name tolerated, a third name counted as unexpected).
- **B4 — the zero-filing harness truth (the P346 lesson propagated):** `apps/web/audit_zero_filing.py` — `sys.exit(1)` when any row fails; a typed guard naming `E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD` (exit 2 with the remedy) instead of the raw `KeyError`. Gate: `tests/security/test_zero_filing_harness_contract_p347.py` (3 source-pin rows, the P346 harness-gate pattern).
- **B5 — M-01b:** REGISTERED owner-side (§2) — documented, never executed from a wave.

### Wave C — the vitest + playwright suite additions (TDD)

- `src/hooks/use-tax-codes.ts` — `ResolvedTaxCode` carries `is_reverse_charge` and `is_residual_input_tax`; the queryFn maps them from the API row (the P346 flags); `FALLBACK_TAX_CODES` sets them truthfully (RS is reverse charge; the static sales list has no residual code).
- `src/components/invoice/invoice-line-row.tsx` — the P86 BCRS pattern extended: when the selected code's resolved row is reverse charge / residual input tax, the tax-code cell renders the statutory hint (an `aria-describedby`-wired `<p>`, the BCRS "GST-exempt" hint's shape) — "Reverse charge — the recipient self-assesses GST" / "Residual input tax — rides the apportionment recovery". No engine change: the preview keeps using the resolved rate.
- Vitest gate: the line-row test file extended (5 rows: the RC hint renders for an RS server row; no RC hint for SR; the residual hint for a TX-RE server row; the fallback flags RS as reverse charge; the hint is wired to the select's describedby).
- Playwright gate: `e2e/tax-code-flags.spec.ts` (2 backend-gated rows: selecting RS on a new invoice line shows the reverse-charge hint; switching to SR clears it).
- **The config files (the owner's ask):** `vitest.config.ts` — the coverage ratchet bumps to the measured floor after the new rows (the never-lower doctrine); `playwright.config.ts` — the set-selection header's counts and the spec-family documentation move with the truth (96 = the new total). No threshold is lowered anywhere.
- The `act(...)` warnings cleanup (12-29_2 L-03b): the three files' escaping updates wrapped/awaited per the house idiom — zero warnings, the assertions unchanged.

### Wave D — the Docker families (statically validated)

- The backend family (`apps/backend/docker-compose.yml`, `docker-initdb/*`, `backend_api_service_docker.sh`, `tests/check_docker_health.py`): re-validated against the current contracts — the LOGIN arm is already handled (`03-app-role.sh` does `ALTER ROLE ledgersg_app WITH LOGIN PASSWORD`), the census pair 48/158 is pinned in `02-test-db.sh` and `check_docker_health.py`, the compose contract is pinned by `test_backend_docker_compose_truth_p336.py`. No functional change without a daemon to validate it (no Docker daemon in this sandbox — the standing limit).
- The z-sandbox family: the owner's five commits re-validated (the up/down/verify wrapper family; the verify harness's own gates assert rung v1.2.109, the census, the psql contract, the 10/10 sanity check — all consistent with the wave's figures); `docker/z_sandbox_last_refresh_summary.md` carries the P347 refresh row; the README/env docs are checked for alignment with the new scripts.

### Wave E — corpus re-pin + documents + delivery

- `scripts/status_manifest.json` → P347 / session_699 / the observed figures; the six CURRENT-status surfaces regenerated; CHANGELOG 3.168.0; the version cells (AGENTS/PAD 3.168.0, CLAUDE 2.229.0, ledgersg_SKILL 2.118.0); `docs/session_699.md`; `worklog.md`; the AUDIT_INDEX PLAN_MAP entries + the provenance literal (P347); the poster; the DEPLOYMENT / API-guide addenda (the tax-code hints join the API guide's frontend-consumer note; the dev-sandbox skill addendum records the wave's lessons); `docker/z_sandbox_last_refresh_summary.md`.
- Screenshots of the LOCAL dev server running the remediated codebase under `docs/screenshots/` (login, dashboard, desktop band, reports, the invoice form with the reverse-charge hint visible, the mobile nav open).
- The full gates: backend zero-skip, vitest, tsc/eslint, ruff/mypy, the corpus gates, the live e2e (the new spec included), the three audit scripts live.
- Commit on `main` + push via the SSH wrapper (the key stays outside the repo and is shredded after).

## 4. ToDo

| # | Item | Status |
|---|---|---|
| 1 | Wave A — the audit baseline (the P341–P346 surface, the three scripts live, the mobile nav, the five orphans) | DONE (§2) |
| 2 | Wave B1 — the exception-reporter mask + gate (4 rows) | DONE |
| 3 | Wave B2 — the FK-action parity fix + the live-constraint gate (8 rows) | DONE |
| 4 | Wave B3 — the recovery tolerance scope + gate (3 rows) | DONE |
| 5 | Wave B4 — the zero-filing harness truth + gate (3 rows) | DONE |
| 6 | Wave B5 — M-01b registered owner-side | DONE (registered) |
| 7 | Wave C — the tax-code flags in the web (type + fallback + hints), vitest rows (5), the e2e spec (2), the act() cleanup, the config updates | DONE |
| 8 | Wave D — the Docker families re-validated; the refresh summary row | DONE |
| 9 | Wave E — the corpus re-pin, the documents, the screenshots, the commit + push | DONE |
| 10 | F-05 — the mirror's fresh-org chart | REGISTERED — mirror-side (unchanged) |
| 11 | GSTA-01/02/03/06/07; F-04/GSTA-04/05/08; MFAA-01/02/04–07 | REGISTERED — owner rulings (unchanged) |
| 12 | The deployment posture F-06…F-12 | REGISTERED — operator-side (unchanged) |
| 13 | The v1.2.110 rung family (incl. M-05's schema-side twin — `compute_f5_return`'s SQL twin) | REGISTERED — owner release decision (unchanged) |
| 14 | A live Docker boot of either family | OUT OF SCOPE (no daemon in this sandbox) |

## 5. Gates recorded this wave

Recorded in `docs/session_699.md` (the **Gates** paragraph): the backend zero-skip run on the frozen tree, the vitest run, the live e2e run (the new spec included), ruff/mypy, the corpus gates after the re-pin, the three audit scripts against the mirror, and the mobile-nav 12/12.

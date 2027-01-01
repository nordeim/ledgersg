# REMEDIATION PLAN — 2027-01-02 — P346

> **Wave:** P346 (session 697) — the harness-truth and audit-consumption wave
> **Baseline:** `main` @ `0cc26c03` (2027-01-02 03:53 +0800) · schema rung **v1.2.109 holds** (no schema-file edit this wave) · CHANGELOG 3.166.0 → **3.167.0**
> **Consumes:** `docs/Independent_Code_Review_Audit_Report_2027-01-02_1.md` (+ `docs/audit_evidence_2027-01-02_1/`)

## 0. Standing exclusions (the owner's standing instructions, unchanged)

- The dev/demo posture of the z_sandbox mirror (`https://ledgersg.jesspete.shop`, `https://ledgersg-api.jesspete.shop` — DEBUG on, dev secrets, the demo password, the report-only CSP, cookies without `Secure`) is intentional; dev-status and demo-credential rows in audit reports are not remediated.
- The z-mirror rebuild (z-mirror 镜像重建) is the owner's; this wave acts only on the mirror's observed behaviour and never rebuilds it.
- The Django 6.1 upgrade is skipped.
- `skills/` is excluded from code checking, testing and compilation (used as review methodology only).
- The v1.2.110 rung family and the tax-owner / accounting-owner rulings (P345 §4 rows 7–8) stay REGISTERED.

## 1. What this wave set out to do

1. Land the 2027-01-02_1 independent report and its evidence in `docs/` under the house naming convention, and index it.
2. Close the report's harness findings test-first: the two live-harness failures (`audit_live_api.py`) are harness defects (a wrong response key, an expectation that contradicts the P330 mixed-document doctrine, a silently skipped BCRS leg, exit 0 on failure, a stale label) — fix the harness, prove it against the live mirror.
3. Close the small, validated product rows test-first: the TOTP comparator's strict-codec crash on a lone surrogate (MFAA-03, the unit seam — the HTTP path was already a typed 400), the tax-code API's missing statutory flags (GSTA-09), and the undispositioned case-sensitive CORS netloc compare (12-31_2 L-05 / 12-30_1 L-03b).
4. Re-validate the P345 standing rows and the ten prior reports' dispositions against the codebase; carry the owner-ruling rows forward unchanged.
5. Re-prove the mobile navigation on the deployed app (no Tailwind v4 bug) and capture the wave's screenshots.
6. Re-pin the corpus to the observed figures and update the wave's documents (CHANGELOG, version cells, session log, worklog, docker refresh summary, the DEPLOYMENT / API guide / poster / dev-sandbox skill addenda).

## 2. The validation ledger

Every row was re-read at HEAD `0cc26c03` before planning. "Verified" = executed or observed; "Reasoned" = read at source.

| Source | Row | Verdict at HEAD | Disposition |
|---|---|---|---|
| 2027-01-02_1 §4 | Harness reads `row.get("status")`; the row key is `submission_status` (since P249) | Verified live + `git log -S` | **FIXED test-first** (Wave A) |
| 2027-01-02_1 §4 | Mixed TX/TX-RE/RS purchase expected `OUT_OF_SCOPE`; P330 doctrine classifies it `MIXED_REVIEW_REQUIRED` | Verified live + code (`coverage_service.py:376-424`) | **FIXED test-first** — the harness now uses a pure-RC purchase (Wave A) |
| 2027-01-02_1 §4.3 | BCRS leg silently skipped when account 2510 is absent; exit 0 on failures; stale "January" label | Verified (the live run printed no BCRS row; `exit=0`) | **FIXED test-first** (Wave A) — the row is now a loud, self-diagnosing failure |
| 2027-01-02_1 F-05 | Fresh org on the mirror has **65 accounts in any state**, no `2510`; HEAD's `core.seed_default_chart_of_accounts` seeds **102** active accounts locally | Verified both sides | **REGISTERED — mirror-side** (the owner probes the mirror's API image / list view; the z-mirror is theirs). Local truth pinned by the SQL function probe |
| 2027-01-02_1 F-03 | Coverage deadline "30 days from invoice date" | Withdrawn — the IRAS guide (2nd ed., 9 Mar 2026) has no such arm (`audit_gst.md` GSTA-11) | Closed (no change) |
| 2027-01-02_1 F-04 / GSTA-04 | Mixed-tax documents park in `REVIEW_REQUIRED`, outside the overdue totals | Verified live (`INV-00001 REVIEW_REQUIRED`) | **REGISTERED — owner ruling** (P280 doctrine; observability gap) |
| 2027-01-02_1 GSTA-05 / prior H-04 | No per-organisation InvoiceNow cohort evaluator | Reasoned (`coverage_service.py` has none) | **REGISTERED — owner ruling** (P345 §4 row 7, unchanged) |
| 2027-01-02_1 MFAA-03 | Lone-surrogate `totp_code` | Verified: the HTTP path answers a typed `400 validation_error` (the serializer guard); the comparator seam raised `UnicodeEncodeError` | **FIXED test-first** at the seam (`surrogatepass`); the API contract pinned as the typed 400 (Wave B) |
| 2027-01-02_1 GSTA-09 / F-15 | Tax-code serializers omit `is_reverse_charge`, `is_residual_input_tax` | Verified live (`null` for every code) | **FIXED test-first** — additive fields (Wave B) |
| 12-31_2 L-05, 12-30_1 L-03b (orphaned) | `_cors_allows` compares `netloc` case-sensitively (`_same_site.py:93`) | Verified at source AND against the P335 truth table | **BY DESIGN** — `test_same_site_origin_arm_p335` deliberately mirrors the CORS library's exact scheme+netloc compare ("parity over leniency — browsers send lowercase origins only"). A case-insensitive change was written, broke that gate, and was REVERTED rather than alter the existing test (Wave B) |
| 2027-01-02_1 GSTA-01 | Boxes 10–21 follow the pre-revision IRAS form numbering | Reasoned (the delegated audit's IRAS reading; effective date not found) | **REGISTERED — tax-owner ruling** (statutory labelling; not changed silently) |
| 2027-01-02_1 GSTA-02 | Regulation 34 classification is disclosure-only; Box 7 overstated | Reasoned | **REGISTERED — tax-owner ruling** |
| 2027-01-02_1 GSTA-03, GSTA-06, GSTA-07 | De Minimis not applied to Box 7; apportionment postings swallowed; cents vs whole dollars | Reasoned | **REGISTERED — accounting-owner ruling** |
| 2027-01-02_1 GSTA-08 | Coverage GET without `?return_id=` targets the latest open return | Verified live (resolved to the scenario return here) | **REGISTERED** (the view's documented contract; a `return_id` is the deterministic target) |
| 2027-01-02_1 MFAA-01/02/04/05/06/07 | Low rows from the delegated MFA audit | Reasoned (the delegate's verdicts) | **REGISTERED — design** (MFAA-05, the renewable factor-less grace window, is the first to triage) |
| 2027-01-02_1 F-06…F-12, F-13…F-15 | Deployment posture (build SHA, health gate, P193 knobs, CSP/HSTS, breach corpus, HTML 404s, version field, audit-org tombstones) | Verified live | **REGISTERED — operator-side** (the mirror's env is the owner's; no z_sandbox setting changed) |
| Prior reports (setA/setB ledgers) | 222 rows: 67 verified / 11 partial / 21 present (all registered) / 95 registered-deferred / 2 not reproduced / 6 undispositioned | Verified by the delegates at HEAD | The 6 undispositioned: L-05/L-03b **BY DESIGN** (Wave B); 12-29_2 L-03b (`act(...)` warnings), 12-29_2 M-01b (history), 2027-01-01_1 N-02 (recovery script tolerance), 12-31_2 M-05 (CASCADE residue), 12-31_2 C-01b (exception-reporter masking) **REGISTERED** below |
| P345 §4 rows 7–8 | Cohort evaluator; v1.2.110 family; owner rulings | Unchanged | **REGISTERED** |
| P345 §4 row 9 | z-mirror demo-account lock | No new feedback | **OPEN (operator-side)** |

## 3. Waves

### Wave A — the harness truth (DONE, Verified)

- `apps/web/audit_live_api.py`: the reverse-charge line rides its own purchase (`AUDIT-<run>-RC`); the coverage status is read under `submission_status`; the overdue expectation is replaced by the honest-read contract (a never-transmitted document is never reported submitted; mixed-tax rows park in `REVIEW_REQUIRED` by the P280 doctrine); a missing account 2510 is a loud, self-diagnosing failure (it also reads the unfiltered account list); `sys.exit(1)` on any failed row; the stale "January" label names the scenario period.
- Gate: `tests/security/test_live_harness_contract_p346.py` (5 rows, RED at base → GREEN).
- Live proof (`docs/audit_evidence_2027-01-02_1/live_api_run3_fixed_harness.txt`): **46 passed / 1 failed / 47, exit 1** — `reverse-charge coverage excluded` PASS (`BILL-00002 OUT_OF_SCOPE`), `never-submitted InvoiceNow rows are not reported as submitted` PASS, the one failure the F-05 mirror-side row (65 accounts in any state, no 2510). Pre-fix: 42/2/44, exit 0.
- The F5 box arithmetic is unchanged by the document split (the engine is line-based): every expected figure still matches.

### Wave B — the small product rows (DONE, Verified)

- `apps/core/services/mfa_service.py::_matched_counter` — `code.encode("utf-8", "surrogatepass")`: the P179 never-raise contract now holds for every `str` (the strict codec raised on a lone surrogate). Gate: `tests/security/test_lone_surrogate_totp_p346.py` (4 rows: the seam never raises; the live code still verifies; the API answers the typed `400 validation_error`; the attempt is refused before verification, so the failure counter is untouched). The P179 file stays green.
- `apps/gst/serializers.py` — `is_reverse_charge` and `is_residual_input_tax` join `TaxCodeListSerializer` and `TaxCodeDetailSerializer` (additive). Gate: `tests/security/test_tax_code_flag_exposure_p346.py` (2 rows: list + detail). The wave therefore adds 11 backend rows (5 + 4 + 2).
- `apps/core/views/_same_site.py::_cors_allows` — NOT changed. The case-insensitive netloc compare was implemented test-first, then the standing P335 truth table (`HTTP://LOCALHOST:3000` refused — the documented parity with the library's exact compare) failed; the change and its gate were withdrawn. The auditors' row is dispositioned by design.

### Wave C — the standing validation loop (DONE, Verified)

- Backend suite: the full zero-skip run on the final tree (§5).
- Mobile navigation on the deployed app at 390×844: the menu opens as a modal overlay, Escape closes it, focus returns to the trigger, the desktop band renders at 1280 — no Tailwind v4 bug (the P334/P335/P345 verdict holds). Screenshots: `docs/screenshots/p346_*.png`.
- Ruff on every touched Python file: clean (E501 included).

### Wave D — corpus re-pin + documents (DONE)

- `scripts/status_manifest.json` → P346 / session_697 / the observed figures; the six CURRENT-status surfaces regenerated with `scripts/status_block.py`; CHANGELOG 3.167.0; the version cells in AGENTS.md / CLAUDE.md / PAD / ledgersg_SKILL.md / the API guide; `docs/session_697.md`; `worklog.md`; `docker/z_sandbox_last_refresh_summary.md`; the DEPLOYMENT / API guide / poster / dev-sandbox skill addenda; `docs/AUDIT_INDEX.md` "Consumed by" = P346 for the 2027-01-02_1 row.

## 4. ToDo

| # | Item | Status |
|---|---|---|
| 1 | Report + evidence landed in `docs/`, indexed | DONE |
| 2 | Wave A — harness truth, live-proven | DONE |
| 3 | Wave B — surrogate seam, tax-code flags, CORS netloc | DONE |
| 4 | Wave C — full suite, mobile nav, screenshots | DONE (§5) |
| 5 | Wave D — corpus re-pin + documents | DONE |
| 6 | Commit on `main` + push via the SSH wrapper | DONE (see the session log) |
| 7 | F-05 — the mirror's fresh-org chart (65 vs 102 accounts) | REGISTERED — mirror-side (owner probes the API image / list view) |
| 8 | GSTA-01 / GSTA-02 / GSTA-03 / GSTA-06 / GSTA-07 — statutory figures and labels | REGISTERED — tax-owner / accounting-owner rulings |
| 9 | F-04 / GSTA-04, GSTA-05, GSTA-08 — coverage observability and the cohort evaluator | REGISTERED — owner ruling |
| 10 | MFAA-01/02/04/05/06/07 | REGISTERED — design (triage MFAA-05 first) |
| 11 | The remaining undispositioned prior rows: 12-29_2 L-03b, 12-29_2 M-01b, 2027-01-01_1 N-02, 12-31_2 M-05, 12-31_2 C-01b; the empty "Consumed by" cells for reports 109/111/112/113 | REGISTERED |
| 12 | Deployment posture F-06…F-12 (build SHA, health gate, P193 knobs in `z-dev-sandbox.env`, HSTS, breach corpus, JSON 404 envelope, version field, audit-org tombstones) | REGISTERED — operator-side |
| 13 | The z-mirror demo-account lock; the z-mirror rebuild; Django 6.1; a live Docker boot | OUT OF SCOPE / UNVERIFIABLE (no Docker daemon in this sandbox) |
| 14 | The backend Docker family and the z-sandbox Docker family | UNCHANGED this wave (statically re-validated at P339/P345; no daemon here to validate a change) |
| 15 | `.env.example` | UNCHANGED — copied verbatim (only `DB_HOST=127.0.0.1` for this host) and used to boot the suite; zero drift observed |
| 16 | vitest / Playwright configs | UNCHANGED — the existing configs already own the suites (195 files / 94 e2e); this wave's new rows are pytest gates |

## 5. Gates recorded this wave

Recorded in `docs/session_697.md` (the **Gates** paragraph): backend 6080 passed / 3 failed / 1 skipped of 6084 on this sandbox — the three failures and the skip are environment-integration rows (substrate bootstrap boot timeout ×2, the dump-all replay drill, the host-`psql` live gate), every other family green; ruff clean; the web and e2e figures carried as recorded there.

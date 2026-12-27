# REMEDIATION PLAN 2026-12-27 — P312 (the P311 register re-validated + the 12-23 family's actionable residue)

The wave's inputs: (a) the **P311 plan's own §0 register re-validated at HEAD
`1a1d16ad` this session** — every row personally re-verified at source (the
H-1 guard executed first-hand: it raises; the M-1/L-2 skip lanes read at
`return_service.py:2626-2646` + `apportionment_service.py:150-215`; the
org-FK targets at `database_schema.sql:1067/1789`; the 29 hard-coded port
sites censused; the break-glass Textarea read at
`settings/components/break-glass-card.tsx:147-152`), (b) the standing
**2026-12-23 audit family's still-present validated residue** (the
consolidated validation's STILL-PRESENT list — every row source-verified
this session: the coverage GET unpaginated at `peppol/views.py` GET; the
empty/degraded dashboard key gap; the isdigit family; the audit-corpus
literal residue in `Independent_Code_Review_Audit_Report_2026-12-23_3.md:117,586`),
and (c) the 2026-12-26 five-report set — fully consumed by P310 (re-verified
at the register's grain).

**P311 was plan-only — no wave item executed.** This wave executes the
re-validated P311 register (its Waves A-F) plus the two repo-side
12-23-family rows the register folded into "the next wave" (the coverage
pagination and the corpus literal scrub). The standing scope instructions
apply: **z-mirror rebuild stays owner-side (no upstream feedback — untouched);
Django 6.1 stays skipped; the dev/demo mirror posture family stays IGNORED
by design** (the z_sandbox dev env per the owner's standing instruction);
the focus is functionality, code quality, correctness and robustness via
rigorous audit of the recent remediation waves (P307-P310 changesets) —
this plan establishes the baseline for the registered items.

## §0 The verified findings (re-validated at HEAD this session)

| # | Finding (source-verified this session) | Verdict | Disposition |
|---|---|---|---|
| **H-1** `scripts/apply_p310_rung.py`'s twin-source guard aborts on every invocation — `_RUNG_DDL` carries the NOTICE split over two adjacent SQL literals (`:59-61`) while the schema §13 v1.2.102 block carries ONE literal (`database_schema.sql:13996`); the guard normalizes only hyphen/em-dash. **Executed first-hand this session: GUARD-RAISES at HEAD.** The live DBs are not stale (the rung landed via the pre-guard DDL path); the SCRIPT is dead-on-arrival for existing databases — the exact migration path it exists for. | **Confirmed (executed)** | **Wave A** |
| **M-1** the filing seam's apportionment posting is silently skipped in reachable lanes: posting runs AFTER `gst_return.save()` (`return_service.py:2614→2626`), dated `timezone.localdate()` (`apportionment_service.py:205-207`), rides `assert_not_gst_locked` — early filing / out-of-order filing / no-open-fiscal-period / degenerate pool all swallowed by `except Exception` (`:2634-2646`) → Box 7 carries the apportioned figure with NO 1600 re-class, nothing operator-visible. | **Confirmed (read at source; lanes traced)** | **Wave B** |
| **L-2** no savepoint around the posting inside the outer atomic — a DB error poisons the outer transaction → the filing 500s (`TransactionManagementError`). | **Confirmed (read at source)** | **Wave B** |
| **org-FK family** `gst.threshold_snapshot` (`database_schema.sql:1067`) + `banking.bank_transaction` (`:1789`) org FKs still CASCADE — the statutory-evidence class (the p286 `journal.entry` + p294 `banking.payment` RESTRICT precedents; census HOLDS 48/158 — FK-action moves are census-blind). The remaining 18 CASCADE sites stay registered (operational/config class). | **Confirmed (read at source)** | **Wave C** |
| **M-04 (r4)** the restore runbook drops both databases first, replays without `ON_ERROR_STOP`, re-adds ~18 pytest-residue FKs `NOT VALID`. | **Confirmed (read at source)** | **Wave D** |
| **L-03 (r4)** 29 hard-coded `port=5432` literals across 17 test files (only host+bin seamed via `tests/_pg_seams.py`); the p294 PATH site assumes psql is not in `/usr/bin`. | **Confirmed (censused)** | **Wave D** |
| **L-05 (r4)** the unlabeled Settings form control — the break-glass Textarea (`settings/components/break-glass-card.tsx:147-152`), placeholder-only, no label/aria-label/id. | **Confirmed (read at source)** | **Wave D** |
| **L-1** `_get_empty_dashboard()`/`_get_degraded_dashboard()` lack `bills_overdue` (`dashboard_service.py:261-291`) while the healthy payload carries it (`:216`) and the web zod schema requires it. | **Confirmed (read at source)** | **Wave D** |
| **L-3** `_field_error_summary` leaves the list-of-dicts nested shape falling to the generic "Validation failed" toast (`common/exceptions.py:349-378`). | **Confirmed (read at source)** | **Wave D** |
| **loose isdigit()** 4 sites: `peppol/serializers.py:52`, `peppol/models.py:280`, `coa/serializers.py:126` + `:171` — Unicode digits pass `isdigit()` and store verbatim. | **Confirmed (read at source)** | **Wave D** |
| **parse-guard lane** `test_no_unseamed_host_literals_pr4.py:261-270` catches `SyntaxError` only — a non-UTF-8 tests file raises `UnicodeDecodeError` and crashes the gate run. | **Confirmed (read at source)** | **Wave D** |
| **M-03 (r1-3)** populated multi-rung upgrade parity is not a gate: `schema_parity_check.py` is fresh-vs-live only; no populated replay drill exists. | **Confirmed (read at source)** | **Wave E** |
| **coverage GET unbounded (12-23 family M-04/M3/CON-M3)** `InvoiceNowCoverageView.get` returns `coverage_position(...)` whole — the full `rows` list unpaginated (`peppol/views.py:345-426`; `coverage_service.py:1566+`) while the sibling log view paginates (`parse_limit_offset` at `:82`). | **Confirmed (read at source this session)** | **Wave D** |
| **audit-corpus literal residue (12-23 _3 H-04 leg)** the dev `SECRET_KEY` literal still reproduced verbatim in `Independent_Code_Review_Audit_Report_2026-12-23_3.md:117,586` (2 hits). | **Confirmed (grep'd)** | **Wave D (the corpus scrub row)** |
| **CI advisory lane (12-23 family)** the web audit lane is `|| true` at `.github/workflows/ci.yml:716`; `make schema-parity` + npm-audit-high not wired. | **Confirmed (read at source)** | **Wave E (the wiring row; statically validated)** |
| **I-3 (fresh-eyes)** no `assertNumQueries` pin on the bank-list budget-neutrality claim. | **Confirmed** | **Wave D (D9)** |
| journal.entry org-FK RESTRICT (R5-L-01) + gst_payable label (R5-L-03) | **Already-fixed (P286/P287)** | **Obsolete — dropped** |
| **A2** status-blind membership; **rule 4's** shape narrowness; **t3** the e111 stub coupling | Confirmed | **Stays REGISTERED / Wave D stretch (t3)** |

The mirror dev-status family stays IGNORED by design; owner-side rows (branch
protection, credential rotation, session revocation, z-mirror rebuild)
stay registered owner-side; the tax-owner ruling family (InvoiceNow period
basis/cohort/exclusion model — the 12-23 family's ruling-bound core), FIN-01,
OPS-01, BCRS, and Django 6.1 stay registered untouched.

## §1 The waves (TDD RED-first)

### Wave A — the rung appliers' own truth (H-1)

`apply_p310_rung.py`'s `_RUNG_DDL` NOTICE joins into the single-literal form
(the schema file's own §13 block byte-for-byte modulo the guard's documented
hyphen normalization) — the twin-source guard then PASSES at HEAD. The guard
sweep: every `scripts/apply_p*_rung.py` guard executed at HEAD (the chain is
the Wave E drill's own spine). TDD:
`tests/security/test_rung_applier_guards_p312.py` — RED at HEAD (the p310
guard raises), GREEN after the literal join; the family row asserts every
guard in the chain imports + passes against the schema file (no DB
dependency — pure file comparisons). The stamp-call argv form restored (the
`--rung-version` ARGV the stamper actually reads — the `temp/apply_p310_rung.py`
reference's own finding; `temp/` deleted after the reference lands).

### Wave B — the apportionment posting's honest lanes (M-1 + L-2)

The posting restructure at the filing seam: the posting moves ABOVE
`gst_return.save()` (same transaction — the pair lands or dies together, but
the lock query no longer sees the row being filed), and the entry date
chooses from the candidates `[today, period_end]` — the first candidate
with an open fiscal period AND no OTHER filed return covering it. The
residual skip lanes (no candidate qualifies / the degenerate pool) become
operator-visible: the filing_declaration carries the typed skip reason +
the log. The savepoint: the posting runs inside its own
`transaction.atomic()` within the swallow so DB-level failures roll back to
a savepoint and the filing transaction stays usable (L-2). The amend seam
mirrors the same disclosure honesty. TDD rows b1-b4 (early filing → the
journal POSTS dated period_end; degenerate pool → the declaration discloses;
DB-error simulation → the filing survives; amend reversal skip → the
disclosure). Controls: the happy-path posting + the P310 reconciliation
gate stay green (the standing invariant).

### Wave C — THE RUNG v1.2.103 (the statutory-evidence org-FK RESTRICT continuation)

`gst.threshold_snapshot` + `banking.bank_transaction` org FKs CASCADE →
RESTRICT — the ADR-P182 turnover evidence and the banking evidence class.
The schema file's FK lines + the §13 rung block v1.2.103 + the VERSION
CHANGELOG row + `scripts/apply_p311_rung.py` (the p310 shape WITH the
Wave-A discipline: the single-literal guard from birth) + the docker-initdb +
health-contract mirrors in-step. THE RUNG applied to both DBs. The version
banners re-pinned 1.2.102 → 1.2.103 across the test tree + the corpus cells.

### Wave D — the robustness truths (+ the 12-23 family's actionable residue)

- **D1 — the restore runbook's fail-closed rewrite (M-04)**: restore into
  FRESH names, the replay with `-v ON_ERROR_STOP=1` + the role-exists
  allow-list, the verification pass, then the switch-and-drop; the NOT
  VALID re-attach becomes the typed, named residue lane.
- **D2 — the port seam (L-03)**: `pg_test_port()` in `tests/_pg_seams.py`
  (`TEST_PG_PORT`, the empty-knob fallback doctrine); the 29 sites
  re-pointed; the p294 PATH site points at a guaranteed-empty dir.
- **D3 — the break-glass Textarea label (L-05)**: the visible label + id;
  a vitest a11y pin over the Settings tree.
- **D4 — the isdigit hardening**: the shared `is_ascii_digit` helper at the
  4 sites + typed refusals + RED characterization rows (Arabic-Indic digits
  refuse).
- **D5 — the parse-guard widening**: `except (SyntaxError,
  UnicodeDecodeError)` + the synthetic binary-file RED pin.
- **D6 — the empty/degraded dashboard key parity (L-1)**:
  `_get_empty_dashboard()` gains `"bills_overdue": 0`.
- **D7 — the `_field_error_summary` list-of-dicts branch (L-3)**: the
  `value[0]-is-a-dict` lane walks to the leaf.
- **D8 (stretch) — the t3 decoupling**: the e111 stub's header row derives
  from the schema file's own `Version:` header.
- **D9 — the `assertNumQueries` pin** on the bank-list budget-neutrality
  claim (I-3).
- **D10 — the coverage GET pagination (the 12-23 M-04/M3/CON-M3 row)**: the
  additive `?limit=&offset=` contract (the P26/BE-M4 envelope precedent —
  absent the knobs the envelope stays byte-identical) on
  `InvoiceNowCoverageView.get`'s rows list.
- **D11 — the audit-corpus literal scrub**: the dev `SECRET_KEY` literal in
  `Independent_Code_Review_Audit_Report_2026-12-23_3.md:117,586` redacted
  (the P298 `[REDACTED-P298]` precedent).

### Wave E — the populated-upgrade parity drill (M-03 + the CI wiring row)

`scripts/populated_upgrade_parity.py`: materialize a populated v1.2.89
volume in a scratch DB (the v1.2.89 schema extracted from git history +
representative statutory rows), replay the applier chain `apply_p244 →
apply_p310` IN ORDER, then the normalized catalog comparison against the
fresh v1.2.102 load + the app-role negative probes. Typed exit 0/1. The CI
wiring: the `populated-upgrade` job in `.github/workflows/ci.yml`
(path-filtered; statically validated — GitHub Actions cannot run here).
The drill EXECUTED live this session as the wave's own evidence.

### Wave F — the corpus + the deliverables

The 5-shot screenshot set under `docs/screenshots/` (three desktop 1280×720
+ the mobile pair 375×812, PIL-verified md5-unique, the nav-open shot
DOM-verified); the `.env.example` zero-drift sweep + the working
`.env.example` delivered; the vitest + playwright definitive runs; the
corpus re-pin AFTER the definitive runs (the manifest counts re-measured,
the version cells 3.133.0 (AGENTS/PAD) + ledgersg_SKILL 2.87.0 + CLAUDE
2.197.0, CHANGELOG 3.133.0, the poster cells + sprint label P310 → P311
(the executed-wave label) + plan links, the docker family rows, DEPLOYMENT's
expect line + the §13 ladder row v1.2.103, TESTING.md, the dev-sandbox
SKILL header figures, the API guide's addendum, worklog + session_632);
the deliverables this session's own mandate adds: DEPLOYMENT.md's
fresh-host step-by-step guide, the API_CLI_Usage_Guide.md alignment review,
the poster alignment, the sandbox SKILL update, the backend Docker
family's contained-deployment improvement (docker-compose.yml +
docker-initdb/02-test-db.sh + backend_api_service_docker.sh +
tests/check_docker_health.py), the docker/ z-dev-sandbox family refresh,
README/AGENTS/CLAUDE's alternative-deployment rows, and the worklog entry.

## §2 The gate matrix (the definitive runs)

pytest (bare, the pytest.ini addopts) — the measured count **zero-skip**;
vitest re-measured (the a11y pin); e2e 86/86; tsc 0; eslint 0; `make lint`
×3 0; `make lint-mypy` 0/0 + the tests ratchet re-measured; warnings 0/0;
census **48/158 both DBs** (the FK-action move is census-blind; the v1.2.103
banner verified via the rung stamp); `make schema-parity` PARITY ×11;
rls_smoke 17/17; the populated-upgrade drill PARITY; the corpus pin series
green post-re-pin; screenshots PIL-verified; badge recomputed; the 78th
consecutive mobile-nav no-Tailwind-v4-bug proof POST-change (11/11 at
375×812 through the real UI login — verified pre-change this session too).

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. The apportionment posting restructure moves the posting above the status
   save (the self-lock dies by ordering); the date candidates
   `[today, period_end]` with the self-exemption by ordering; the disclosure
   lane as the backstop — the never-silently-skip doctrine over the P310
   best-effort swallow.
2. The rung scope is exactly the two statutory-evidence tables; the remaining
   18 CASCADE sites stay registered.
3. The restore runbook's primary path becomes restore-into-fresh-names; the
   drop-then-replay stays the documented last-resort fallback only.
4. A2 stays registered (ruling-bound); rule 4 stays registered; the t3
   decoupling is Wave D stretch.
5. The drill's population is representative-not-complete; the 18-scenario
   expansion stays REGISTERED as the CI-lane follow-up.
6. Django 6.1 stays skipped; z-mirror stays owner-side; the dev/demo posture
   warnings stay ignored by design.
7. The InvoiceNow statutory-model family (period basis, cohorts/exclusions —
   the 12-23 family's ruling-bound core) stays registered tax-owner-bound
   this wave (same disposition as the 2026-12-26 reports' H-03/H-04 rows);
   the repo-side `coverage_transaction_date`/cohort implementation waits
   for the tax-owner ruling — NOT silently dropped.
8. The corpus re-pin label uses P311 (the executed wave's own name — the
   plan's own convention) with this P312 document carried as the executed
   record.

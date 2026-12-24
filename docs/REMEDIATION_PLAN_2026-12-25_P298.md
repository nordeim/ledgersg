# REMEDIATION PLAN — P298 (2026-12-25, session 601→602): the audit corpus's own convergence — the validated actionable set + the owner-mandated deliverable wave

The wave's shape: a **no-rung wave** (v1.2.101 HOLDS; every code fix is
service/test/script/doc level — the P293/P296/P297 precedent). The inputs
are the seven new independent audit reports
(`docs/Independent_Code_Review_Audit_Report_2026-12-23_{1..7}.md`, all
landing after `89281be6`), every row re-validated at HEAD `c45a818d`
before planning — plus the owner's standing deliverable mandates.

## §0 The validation pass (every row re-checked at HEAD before planning)

### The seven-report deduplicated register (the actionable/advisory split)

The seven reports converge on **one deduplicated finding registry**
(report `_3` §1's table is the canonical form). Validated against the
codebase at HEAD this session:

| ID | The finding | This session's validation at source/live | Disposition |
|---|---|---|---|
| H1 dev-posture | the public mirror serves `development.py` + Turbopack + admin + health detail | **Ignored by instruction** (the z_sandbox dev/demo env is intentional; the dev-mirror posture family stays REGISTERED) | registered, no action |
| H2 published keys | the dev profile's literals; the production denylist gaps | the dev literals are the intentional dev env (ignored per instruction); the production-side denylist refinement (the runner default + the envelope-key value denylist) is owner-ruling-bound (a production-profile design wave) | registered |
| H3 InvoiceNow period basis | `COALESCE(tax_point_date, issue_date)` membership | **Confirmed at source** (`coverage_service.py:409-415/684-690`); the tax-owner ruling family — a statutory model change, never blind-fixed | registered (standing owner row) |
| H4 applicability/exclusions/`ME` | cohorts + `NOT_REQUIRED`/`EXCLUDED` absent; `ME→ZR` at :250; RC purchases read STANDARD_RATED (the SR-branch-before-OVR order) | **Confirmed at source** (the same statutory family — ADR-level) | registered |
| H5 `pg_dumpall` restore | the §20/Appendix C replay is not a reliable revert (report `_4` executed the mixed-state oracle: 0 DROP statements; post-snapshot rows survive) | **Confirmed at source** (`z_sandbox_mirror_deployment_and_test_execution_procedure.md:651-691+`) | **ACTIONABLE — Wave F** (the runbook rewrite) |
| H6/H-03 npm advisories | `es-toolkit 1.44.0` (prod, via recharts; GHSA-mc5p-3gj7-h877, patched 1.53.1) + `parse5 8.0.0` (dev, via jsdom; GHSA-wp8c-jm64-5g84, patched 8.1.1) | **Reproduced live** (`npm audit` → 2 high, exactly the two advisories) | **ACTIONABLE — Wave A** |
| M1 journal-cash netting | `_journal_cash_magnitude()` one-armed sum + N+1 | **Confirmed at source** (`return_service.py:5052-5080`) — the FIN-01 family: ruling-bound (the settlement owner's signed-net evidence model), stays HELD | registered (standing owner row) |
| M2 rung tooling | `apply_p243` era-stale census `{45/150,48/157}` vs the current 48/158; 12 scripts p228–p243 hardcode `/home/z` psql; p288/p294 lack the shared pre-flight | **Confirmed at source** (line 171 allow-list; the 12-script path census; p288/p294's inline gates) | **ACTIONABLE — Wave C** |
| M3 coverage pagination | `InvoiceNowCoverageView.get` unbounded | **Confirmed at source** — OPS-01: measurement-gated (the P278 graduation rule; 10k @ 3.67s vs the 60s ceiling), stays HELD | registered (standing owner row) |
| M4 threshold indicator | the dashboard card is rolling-basis | **Superseded by reports `_3`/`_4`/`_7`** — the statutory monitor EXISTS (ADR-P182, wired end-to-end); the residual is a surfacing choice (Low) | registered (Low residual) |
| M5 upgrade parity | the populated v1.2.89→v1.2.101 harness | the reports themselves **executed it green** (11-dimension byte-identical catalogs + identical negative probes + interruption convergence); the residual is the harness's absence as a mechanical gate | **ACTIONABLE — Wave H** (the fresh-vs-live parity make target; the full ladder harness registered as the follow-up) |
| M6 branch protection | `protected: false` | GitHub-settings-bound (the owner's) | registered (standing owner row) |
| M7 sid truthiness | `mfa_service.py:1027` `if not sid:` | **Confirmed benign-by-construction** (reports `_3`/`_6`/_7: fail-closed, `uuid4().hex` mints only) — the step-up sid alignment stays registered (owner-callable doctrinal) | registered |
| M8 health provenance | detail body + no build_sha on the mirror | the dev-mirror posture family (ignored by instruction — the `Z_SANDBOX_*` knobs are deliberately unset on the dev mirror) | registered |
| M9 WebAuthn external recipe | the minimal override list omits `Z_SANDBOX_WEBAUTHN_RP_ID`/`_ORIGIN` | **Confirmed at source** (`z_sandbox_auto-logout_fix.md:80-95` names three; the compose defaults are localhost at `:64-65`); the E099 boot guard exists in production settings only | **ACTIONABLE — Wave F** (the recipe's list + the doc's line-duplication repair) |
| R3-M01 quarterly missing-periods | `get_missing_filing_periods` one-month `period_end` for QUARTERLY; in-progress periods included; non-Jan registrations drop months; N+1 `.exists()` | **Confirmed at source** (`return_service.py:5163-5192`: `period_end` rides `_next_month(cursor)` — the cursor's OWN month; `(cursor.month-1)%step` anchors 1/4/7/10; `while cursor <= today`; the per-period `.exists()`); **reproduced live** (the audits' standalone execution); no quarterly test exists (`test_deadline_surface_p243.py:131,182` both MONTHLY) | **ACTIONABLE — Wave B** (the wave's one product-code bug) |
| R3-C01 PAT + the committed JWT | the `dckr_pat_…` at `procedure.md:711/713` + the refresh JWT at `z_sandbox_auto-logout_fix.md:38` | **Confirmed present at HEAD** (values not reproduced in any project doc) | **ACTIONABLE — Wave E** (redaction at HEAD + the revocation registered as the owner's immediate action) |
| R3-L02 credential doc drift | the docker docs name the older demo password; the live mirror credential rides `sanity_check.py:59` | **Confirmed at source** (all four cited lines) | **ACTIONABLE — Wave F** (both truths documented with provenance) |
| L-02 vitest warnings | 5× Radix `Missing Description` (banking) + the React unique-`key` warning (dashboard-truth) | **Reproduced live** (banking run: 5 warnings, 157/157 green; dashboard-truth: the warning + 7/7 green — the fixture's `compliance_alerts` entry lacks `id`, so `key={alert.id}` is undefined) | **ACTIONABLE — Wave D** |
| L-03 CASCADE family | 20 org-FK CASCADE tables | the org-FK family beyond banking.payment — the owner's retention ruling | registered (standing owner row) |
| H-04/R3-C02 corpus edits | the Critical rows were deleted from reports `_1`/`_5` without remediation; `_3` reproduces the dev `SECRET_KEY` literal in its plan half | The owner's own edits to the owner's records — **registered, not re-edited** (the project convention: the owner's records preserved verbatim; the REDACTION of live credentials in the OPERATIONAL docs is Wave E's scope — the audit reports' own quoted literals stay verbatim as the owner's records) | registered |

**The standing rows all HELD** (re-validated at HEAD): the tax-owner
ruling family (H3/H4), FIN-01 netting (M1), OPS-01 pagination (M3), the
bounded-batch row, BCRS disclosure, SB-I invariants, S-L2 advisory-lock,
the step-up sid alignment, the org-FK family beyond banking.payment, the
GitHub branch-protection rows, Django 6.1 (skipped per instruction), the
dev-mirror posture family (ignored by design), z-mirror rebuild (the
owner's, independent — this wave acts ONLY on the reported findings, not
on any rebuild), the P296/P297 registered info rows, and the mirror
web-container's settings-page/mfa-card setup failures (cause unknown —
no log; never blind-fixed).

### The environment (recovered this session, the §8a rebuild class)

The workspace was fully recycled: the repo re-cloned at `c45a818d`;
rootless PG 17 re-provisioned via `docs/setup_pg_z.sh` (both databases
re-loaded, census **48/158 both, v1.2.101 fresh-boot**); Redis 7.2.5
rebuilt from source; the backend venv (Django 6.0.11) + the web
node_modules + the matching chromium-1208 reinstalled; both dev servers
live (the demo login answered 200 after the substrate bootstrap +
compactor — the canonical substrate recovered clean).

## §1 The waves (RED → GREEN, every code change test-first)

### Wave A — the dependency-security triage (H6/H-03)

1. `cd apps/web && npm audit fix` — the lockfile moves `es-toolkit`
   ≥ 1.53.1 (the production chain via recharts) and `parse5` ≥ 8.1.1
   (the dev chain via jsdom); commit the lockfile.
2. The closure gates: `npm audit` → 0 high; `npm run typecheck`;
   `npm run lint`; the full vitest run (the definitive matrix below).
   Both advisories are transitive within parent-compatible ranges (the
   advisory records' own resolution), so no `package.json` change is
   expected — the lockfile alone carries the fix.

### Wave B — the quarterly missing-periods disclosure (R3-M01 — the wave's one product-code bug)

RED first (`tests/gst/test_missing_periods_quarterly_p298.py`):

- **b1 — the quarterly span**: a QUARTERLY registrant
  (`gst_reg_date=2026-01-01`) reads period rows
  `2026-01-01→2026-03-31` (three-month spans — never the one-month
  `2026-01-01→2026-01-31` the audits reproduced live).
- **b2 — the non-January registration**: a `2026-02-01` QUARTERLY
  registrant's FIRST period is `2026-02-01→2026-04-30` (the quarter
  cycle anchors on the registration month) — February and March are
  never silently dropped from the disclosure.
- **b3 — the in-progress exclusion**: a period whose `period_end` is
  ≥ today is NOT listed as missing (the not-yet-ended quarter is not a
  skipped statutory return — the audit's defect (a)).
- **b4 — the one-query shape**: the existing `period_start`s are
  fetched in ONE query (the bulk set — the N+1 `.exists()`-per-period
  class dies).
- The MONTHLY controls: the standing `test_g4`/`test_g6` pins stay
  green byte-unchanged (the monthly cadence is the already-correct
  shape; only the in-progress month's inclusion changes — the same
  defect-(a) class, honestly applied to both frequencies).

GREEN: `get_missing_filing_periods` rewritten — `period_start` steps
by `step` months from the registration month (the cycle anchor); the
`period_end` is the last day of `(cursor + step − 1)` months; the loop
emits only periods with `period_end < today`; the existing-row set is
one bulk `values_list("period_start")`. The API envelope
(`missing_periods`) and the view row stay additive-unchanged.

### Wave C — the rung-tooling era honesty (M2)

1. `scripts/apply_p243_rung.py` — the census allow-list gains the
   current era's pair: `{"45/150", "48/157", "48/158"}` (the in-step
   comment: 48/158 is the P285+ current-tree read — the same
   P259/P263 era-aware rationale that admitted 48/157; a current-DB
   re-run is the idempotent riders' no-op, never a false DRIFT). The
   `test_f1` pin (`test_migration_runner_p263.py`) stays green — the
   pair substring is preserved.
2. The 12 pre-P244 scripts (`apply_p228…p243`) — each carries
   `PSQL = "/home/z/…"` as a hard absolute: the family's
   `_resolve_psql()` fallback chain (PG_BIN → the sandbox rootless
   path-if-exists → `shutil.which("psql")`) replaces the literals (the
   portability contract the family already documents; the sandbox path
   stays a *conditional* fallback, never a hard dependency).
3. `apply_p288_rung.py` + `apply_p294_rung.py` — the inline
   `_pre_flight_gate` bodies become calls to the shared
   `scripts/_rung_pre_flight.py` module (the P295/Wave-F1 canonical
   shape; the inline gates were its verbatim source — behavior
   byte-preserved, the duplication dies). The standing typed tests
   (`test_retention_purge_recovery_p288.py`, `test_rung_v1_2_100_p294.py`
   — the d2c/d2d refusal shapes) stay green unchanged.
4. RED pins (in the p298 test file or the family's own): the allow-list
   covers 48/158 at source; every `apply_p*.py` resolves psql through
   the fallback chain (no bare `/home/z` absolute assignment).

### Wave D — the vitest warning class (L-02)

1. The four banking `DialogContent`s (`banking-client.tsx`: Receive
   Payment, Make Payment, Import Statement, Reconcile Transaction) gain
   `aria-describedby={undefined}` (the Radix contract for
   description-less content; the sr-only `DialogTitle`s stay — the
   accessible-name fix from P285/A5 is preserved).
2. `dashboard-truth.test.tsx`'s `compliance_alerts` fixture entry
   gains its `id` (`"alert-gst-filing-due"` — the API shape's own
   field; the `key={alert.id}` bind becomes real).
3. The pin: a source-level guard in the banking tests' own family
   (the DialogContent usages carry the attribute) — the warning's
   regression pin, the repo's guard-shape convention.

### Wave E — the secret hygiene (R3-C01 + the committed JWT)

1. `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md`
   :711/:713 — the `dckr_pat_…` literal is REDACTED (the placeholder
   `dckr_pat_<REVOKE-AND-ROTATE — see the register>`; the command
   shape preserved).
2. `docs/z_sandbox_auto-logout_fix.md:38` — the committed refresh JWT
   value is redacted (the capture's shape preserved — `refresh_token=
   [REDACTED-SESSION-CREDENTIAL]`).
3. **REGISTERED (the owner's immediate action)**: the PAT's revocation
   on Docker Hub + the session lineage's revocation + the git-history
   scrub decision (redaction at HEAD does not scrub history — the
   runbook's own §13 pitfall table gains the row). No z_sandbox dev
   env setting is touched (the credential VALUES are redacted from the
   repo's own docs; the dev env itself — passwords, env, compose —
   stays exactly as the owner left it).

### Wave F — the docs family (H5 + M9 + R3-L02 + L-04)

1. **The restore runbook** (`procedure.md` §20 + Appendix C): the
   plain `pg_dumpall` replay is replaced by the fail-closed recipe —
   restore into a CLEAN cluster or an explicit
   drop-database/recreate under `ON_ERROR_STOP=1`, the post-restore
   census verification (48/158 + the rung row), the off-host versioned
   backup posture, and the mixed-state warning (report `_4`'s executed
   oracle: a plain dump carries 0 DROP statements; post-snapshot rows
   survive the documented "revert").
2. **The WebAuthn recipe** (`z_sandbox_auto-logout_fix.md`): the
   minimal external-override list gains `Z_SANDBOX_WEBAUTHN_RP_ID` /
   `Z_SANDBOX_WEBAUTHN_ORIGIN` (five knobs — the E099 production boot
   guard then verifies them at cutover); the doc's mid-line duplication
   (the doubled-fragment editing artifact) is repaired; the example
   restart command carries all five.
3. **The credential provenance** (`docker/env_settings_explained.md`,
   `docker/readme_cloudflare_tunnel_config.md`): the demo-credential
   paragraphs name BOTH truths — the fresh-volume bootstrap default
   (`demo1234pass`, `bootstrap_demo_substrate_session40.sh`'s own
   default + the runner's probe) and the current mirror volume's live
   credential (`DemoPass123456!`, `sanity_check.py:59`) — with the
   provenance of each (a fresh z_sandbox volume answers the former; the
   standing mirror volume answers the latter).
4. **The runbook contradictions** (L-04): the Category I row and the
   verification table's grant row reconciled (the grant is ABSENT at
   HEAD — the reverted half wins; the belt-and-braces framing moved to
   the §13 history note); the mixed `0086835c`/`4862665f` baselines
   pinned to one current-HEAD form.

### Wave G — the owner-mandated deliverables (the standing instruction set)

1. **The mobile-nav probe** — the 11-point drawer contract at 375×812
   through the real UI login (the agent-browser lane; the 65th
   consecutive no-Tailwind-v4-bug proof).
2. **The screenshot set** — `docs/screenshots/` (login, dashboard,
   reports, mobile-dashboard, mobile-nav-open + the drawer contract
   probe inside the capture; PIL-verified).
3. **The `.env.example` sweep** — the corpus gates re-run (zero drift
   expected; the file stays the committed canonical surface).
4. **The vitest + playwright suites** — the configs verified
   established and green (the standing mandate is satisfied by the
   verified lanes, not by config churn: `vitest.config.ts` +
   `playwright.config.ts` run green at HEAD — the mandate's "modify"
   arm materializes only if a gap surfaces).
5. **`docs/DEPLOYMENT.md`** — the fresh-host step-by-step guide (from
   `git clone` through PG/Redis/venv/web/env/servers/substrate/both
   Docker alternatives + the Cloudflare Tunnel posture).
6. **`API_CLI_Usage_Guide.md`** — the P298 addendum (the quarterly
   missing-periods disclosure's corrected shape + the deadline
   envelope's semantics) + the standing alignment re-validation.
7. **`docs/ledgersg_poster.html`** — the counts/badges re-pinned.
8. **`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`** —
   this session's rebuild notes (the P298 section: the recycle's own
   recovery walk).
9. **The backend Docker quartet** (`apps/backend/docker-compose.yml`,
   `docker-initdb/02-test-db.sh`, `backend_api_service_docker.sh`,
   `tests/check_docker_health.py`) — verified aligned at 48/158
   (no-rung wave: no schema-mount change); the updates are the
   orchestration script's version/changelog bump (2.38.0, the P298
   notes) + the expect-line family; the compose stays the
   least-privilege contract (no new knob without a code seam).
10. **The `docker/` folder** — `docker-compose-z-dev-sandbox.yml`
    (expect-lines + the WebAuthn knob documentation), `README.md`,
    `z-sandbox-tests-execution_SKILL.md`, `run_z_sandbox_tests.sh`
    (the expect-line re-pins), `env_settings_explained.md` (the
    credential provenance), `z_sandbox_last_refresh_summary.md` (this
    refresh), `readme_cloudflare_tunnel_config.md` (the same drift).
11. **The records**: `worklog.md` + `docs/session_602.md` +
    `CHANGELOG.md` (3.120.0) + the corpus re-pin AFTER the definitive
    runs observe the counts (the manifest, README, AGENTS, CLAUDE,
    PAD, ledgersg_SKILL, the poster, the docker lines, DEPLOYMENT §7,
    the sandbox skills — the p233/g7 badge pin rides the manifest).

### Wave H — the mechanical parity gate (M5's residual)

`scripts/schema_parity_check.py` + the `make schema-parity` target: a
scratch database loaded fresh from `database_schema.sql` is diffed
against the LIVE dev DB across the normalized catalog dimensions
(columns/defaults, constraints + validation state, indexes' full
`indexdef`, triggers + full function bodies, RLS flags + full policy
expressions, role table grants, views, sequences) — exit 1 on drift,
the scratch dropped afterwards. The full v1.2.89→v1.2.101 populated
ladder harness (executed green by the audits' own validation) stays
REGISTERED as the CI-lane follow-up; this target is the mechanical
gate every future wave can ride.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — **5113 + the Wave-B/C/D
pins, zero skip, OBSERVED** (the final count printed by the definitive
run); vitest — **1392 holds + the guard pins** (169 files holds);
`tsc --noEmit` 0; `eslint` 0; `npm audit` **0 high** (the Wave-A
closure); `npm run test:e2e:full` 86 (the live lane); `make lint` ×3 +
`make lint-mypy` + `make lint-mypy-tests` + `make warnings-ratchet`;
census **48/158** (v1.2.101 HOLDS, no rung); the corpus drift gate
green AFTER the re-pin; `make schema-parity` green (Wave H's own
target); screenshots PIL-verified; the badge recomputed from the
observed trio.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The statutory family stays held** (H3/H4/M1/M3/L-03): every
   tax-owner-ruling-bound row is registered, never blind-fixed — the
   P285 window-rejection precedent. The audits' own frames agree
   ("Obtain tax-owner approval rather than silently changing filed
   evidence").
2. **The corpus-edit finding (H-04/R3-C02) is registered, not
   re-edited**: the owner's records stay verbatim (the project
   convention); Wave E redacts the LIVE credentials from the
   OPERATIONAL docs only.
3. **The quarterly fix anchors the cycle on the registration month**
   (the least-assumption shape; IRAS's staggered quarterly cycle
   assignment is itself a tax-owner fact the org model does not carry
   — the audit's own "should be configurable" note rides the register
   under the tax-owner family).
4. **The in-progress exclusion applies to BOTH frequencies** (defect
   (a)'s honest application — a not-yet-ended period is not a missing
   statutory return for monthly filers either; the standing g4/g6
   pins stay green under it).
5. **`npm audit fix` rides the lockfile only** (both transitive,
   in-range) — a `package.json`/overrides churn would be speculative.
6. **The mirror rebuild is untouched** (the owner's z-mirror runs
   independently; this wave acts only on the reported findings). The
   **Django 6.1 upgrade stays skipped** per instruction.
7. **The corpus re-pin AFTER the definitive run** (the P295/P296/P297
   doctrine): the counts are written only when observed.

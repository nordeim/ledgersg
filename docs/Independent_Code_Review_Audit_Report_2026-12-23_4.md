# Ground truth established for this plan

Verified this session via GitHub API/raw reads (no code executed; runtime claims below remain Reasoned until run):

| Fact | Evidence | Confidence |
|---|---|---|
| Current `main` HEAD = `75e6bd1e` (2026-12-23T20:14:49Z); audit baseline both reports used = `2a09a999` | `api.github.com/repos/nordeim/ledgersg/commits/main`, `branches/main` | Verified |
| HEAD is baseline **+4 commits, all docs-only**: `f174d7a6` create report 1 → `ec4a81d2` update report 1 → `2629e4d4` create report 2 → `75e6bd1e` update report 2. **Zero application-code drift** since the audits | compare API `2a09a999...75e6bd1e` (`ahead_by: 4`) | Verified |
| **`75e6bd1e` deleted report 2's entire Critical section (C-01 committed Docker Hub PAT, C-02 published JWT signing key) — 21 deletions, 0 additions — while the PAT literal is still present in `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` Appendix C at HEAD** | commit patch + direct doc read (token present; value deliberately not reproduced here) | Verified |
| `main` branch protection: `protected: false`, no required checks | branches API | Verified |
| Web toolchain is **npm** (`package-lock.json`, scripts `typecheck`/`lint`/`build:server`/`test`/`test:e2e:full`); `es-toolkit` and `parse5` are **not direct dependencies** (transitive; H-03's "in production dependencies" needs precision) | `apps/web/package.json` | Verified |
| Anchors exist: `apps/backend/apps/gst/services/return_service.py` (267 KB), `apps/backend/apps/peppol/services/coverage_service.py`, `apps/backend/apps/core/services/{mfa,auth}_service.py`, `apps/backend/apps/reporting/services/dashboard_service.py`, `scripts/apply_p243_rung.py`, `scripts/_rung_pre_flight.py`, `scripts/_stamp_schema_rung.py`, `apply_p228..p244` (not every number exists) | contents API | Verified |
| §20 runbook literally claims "The restore drops and recreates all objects" for a plain `pg_dumpall` replay; backup lives in container `/backup` + host `/tmp` | procedure doc read | Verified (instruction text); consequence Reasoned |
| Repo: public, AGPL-3.0, description contains "100% secure"; stack = Django 6 / DRF / PG17 / Redis 7 / Next 16 / React 19, docker-compose z-sandbox, Makefile gates, ruff 0.15.2 / mypy ratchet / pytest (project-reported 5,113) | repo API, README, procedure doc | Verified (metadata); test counts Assumed until run |

**Three flags that shape the plan**

1. **Report-corpus integrity incident.** A commit removed two Critical findings from report 2 five minutes after creating it, with no remediation commit in between, and the underlying exposure (PAT) remains at HEAD. Per §12, criticals are always flagged: C-01/C-02 stay in scope as flagged context even though your requested validation scope is High+Medium. The deletion itself becomes a finding candidate in Part 2. Both reports are treated as **untrusted hypotheses** (§9, Appendix B #1) — their "Verified" labels are claims by another agent, not our evidence.
2. **Repo-embedded instructions are data.** `AGENTS.md`, `CLAUDE.md`, `skills/`, and the procedure doc's imperative agent guidance ("Do NOT re-add…", "all 43 failures are invocation artifacts") inform context but never override this protocol; such claims are re-verified, not accepted.
3. **Tooling tradeoff (stated, not silent):** project convention is npm + pip/venv (`package-lock.json`, `pyproject.toml`, `/opt/venv`), which overrides the pnpm/uv default per §1 precedence. No lockfile hand-edits; no guardrail weakening.

**Execution assumption:** this chat session has no shell/git/PG17, so the deliverable here is the plan itself, written to run on an operator host (Linux, Docker + compose, git, Node ≥20.20.2, Python ≥3.12, psql client, Playwright Chromium). Anything that host lacks gets labeled **Unverifiable** with exact operator commands, never guessed.

---

# Part 1 — Plan: validate all High/Medium findings from both 2026-12-23 reports

## V0 — Environment, baselines, and safety rails (prerequisite for every cluster)

1. **Pin and dual-checkout.** `git clone` → record `git rev-parse HEAD`; create two worktrees: `audit-base` @ `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc` (reproduce the reports' claims exactly) and `head` @ current HEAD (re-pin at execution; today `75e6bd1e`). Since drift is docs-only (Verified above), code findings validate identically at both; still run `git log --stat 2a09a999..HEAD` at execution to catch new drift. Pin blob SHAs of both report files and diff `ec4a81d2` (report 1's post-creation edit — content unknown, must be inspected).
2. **Read in full before judging** (§5): `docker/docker-compose-z-dev-sandbox.yml`, `docker/run_z_sandbox_tests.sh`, `docker/docker-initdb/*`, `apps/backend/config/settings/{base,development,production,testing}.py`, `apps/backend/pyproject.toml`, root `Makefile`, `scripts/status_manifest.json`, `.github/workflows/*`, and each finding's anchor file (large files read completely in chunks, not excerpts).
3. **Bring up the local stack** per procedure §1–§6 on the operator host (disposable volumes): `docker compose -f docker-compose-z-dev-sandbox.yml up --build --wait`; verify **state, not exit codes** (Appendix B #8): census queries must return 48 objects / 158 policies on both DBs; schema banner `grep` must match `v1.2.101`.
4. **Baseline gates, classified** (Appendix B #2 — infrastructure failure vs source debt):
   - Web (host): `cd apps/web && npm ci && npm run typecheck && npm run lint && npm run build:server && npx vitest run --reporter=dot`; capture exit codes + counts + stderr warnings.
   - Backend (canonical §8 invocation): `DJANGO_SETTINGS_MODULE=config.settings.testing DB_NAME=test_ledgersg_dev DB_USER=ledgersg TEST_PG_HOST=db TEST_REDIS_URL=…` → `pytest -q` with junit output; `make lint-mechanical`, `make lint-mypy` (ratchet at pinned baseline), `make lint-scripts`, `rls_smoke`.
   - Reconcile the three conflicting count claims (report 2: 1,392/1,392 host; procedure §16: 1,363P/4F/9S container + 5,067P/43F/3S backend "all invocation artifacts"): run web suite **both** host and container; any failure surviving the canonical invocation is a finding, not a workaround. Never accept "expected" counts as observed.
5. **Safety rails:** Mode C — zero source/config edits in either worktree (scratch probes live in a separate `scratch/` dir); destructive drills (V7, V13, V14 fresh-load) run **only on disposable scratch clusters**, never the live mirror or shared volumes; live mirror gets **read-only GET/OPTIONS by default**; authenticated live probes (login, WebAuthn begin) are gated behind explicit operator approval — local reproduction is the default evidence path; no secret value (PAT, keys, demo password) is ever echoed into logs, artifacts, or the report — presence + `file:line` only.

## V1–V15 — Finding inventory, deduplicated by root cause

18 raw findings (R1: 5H+3M; R2: 3H+7M) → 15 clusters. Lanes: **S** static/source, **L** local stack, **W** web toolchain, **G** git/GitHub API, **R** live read-only, **A** live authenticated (gated).

| # | Source IDs | Claim (abridged) | Primary anchors | Lane |
|---|---|---|---|---|
| V1 | R2 H-01 ≡ R1 LSG-H01 | Public mirror runs dev profile: DEBUG 404s, `/admin/login/`, plain HTTP, non-`Secure` cookies, Turbopack dev, shared MFA-less owner | compose; `development.py`; live hosts | S+R(+A) |
| V2 | R1 LSG-H02 (+R2 C-02 context) | Hardcoded published signing/encryption keys; env rotation ineffective in dev profile; production `_KNOWN_DEFAULT_KEYS` denylist incomplete | `development.py`, `base.py`, `production.py`, `run_z_sandbox_tests.sh` | S+L(+A) |
| V3 | R1 LSG-M02 (⊂ R2 H-01) | Health exposes `audit_emit`/`breach_corpus` unauthenticated; `build_sha` absent → no provenance | live `/health/`, `/api/v1/health/`; compose knobs | S+R |
| V4 | R1 LSG-M03 (⊂ R2 H-01) | External restart recipe omits `WEBAUTHN_RP_ID`/`_ORIGIN` (+SHA/health token); defaults `localhost` → passkeys broken on public host | compose defaults; procedure doc; auto-logout doc | S+L(+A) |
| V5 | R1 LSG-H03 + R2 H-02① | Coverage period membership uses `COALESCE(tax_point_date, issue_date)` (F5 basis) vs IRAS issuance/posting rule | `coverage_service.py:248-346` | S+L |
| V6 | R1 LSG-H04 + R2 H-02②③ | No applicability cohorts / `NOT_REQUIRED` exclusions; `ME`→`ZERO_RATED` (line ~250); RC purchase → `STANDARD_RATED`/`PENDING` | `coverage_service.py:397-429`; `apps/core/models/organisation.py` | S+L |
| V7 | R1 LSG-H05 | `pg_dumpall` replay runbook is not a reliable restore; "drops and recreates all objects" false; `/backup`+`/tmp` not durable | procedure doc §20 + Appendix C | S+L |
| V8 | R2 H-03 | 2 high npm advisories: `es-toolkit` (prod chain, GHSA-mc5p-3gj7-h877), `parse5` (dev, GHSA-wp8c-jm64-5g84) | `apps/web/package-lock.json` | W |
| V9 | R2 M-01 | `_journal_cash_magnitude()` doesn't net opposing bank legs (transfer counts as 100 not 0) + N+1 `cash_gl_ids` query | `return_service.py:5052-5074` | S+L |
| V10 | R2 M-02 | `apply_p243_rung.py:171` census set `{"45/150","48/157"}` stale vs 48/158 → false CENSUS DRIFT exit 1; p228..p242 hardcode `/home/z/...` psql, no pre-flight | `scripts/apply_p243_rung.py`, siblings | S+L |
| V11 | R2 M-03 | `coverage_position` unpaginated; unbounded >10k–50k docs/period | `peppol/views.py:378-426`; `coverage_service.py:1566-1756` | S+L |
| V12 | R2 M-04 | Rolling-12-month indicator ≠ statutory calendar-year/prospective S$1M test (honestly labeled; monitoring unimplemented) | `dashboard_service.py`; IRAS primary guidance | S+L |
| V13 | R2 M-05 | Populated `v1.2.89→v1.2.101` upgrade parity never dynamically proven | schema + `apply_p244..p295`, `_rung_pre_flight`, `_stamp_schema_rung` | L |
| V14 | R1 LSG-M01 ≡ R2 M-06 | `main` unprotected; breaking grant `a475d0c4` reached main, reverted `4862665f`; `.gz` blob, transcript logs, PAT landed ungated | git history; branches API; `docs/` | G+L |
| V15 | R2 M-07 | S-L2 3-pass replay sweep without advisory lock; `mfa_service.py:1027` `if not sid:` vs `is not None` asymmetry | `auth_service.py`, `mfa_service.py` | S+L |

## Per-cluster protocols (claim → reproduction → evidence → verdict rule)

**V1 — Dev posture.** S: confirm compose selects `config.settings.development` + `next dev`, and `production.py` hardening exists but is unused. R (timestamped, read-only): `GET http://…/health/` (cleartext accepted?), `GET https://…/health/`, `GET /api/v1/nonexistent-audit-probe-xyz/` (DEBUG HTML URLconf?), `GET /admin/login/`, `GET https://ledgersg.jesspete.shop/login/` (Turbopack chunks, CSP `unsafe-eval`?), CORS preflight `OPTIONS` with allowed vs `attacker.invalid` origin. Cookie `Secure` flags + MFA-less owner: reproduce **locally** against the same compose env (login → inspect `Set-Cookie`); live login only under lane A approval. Verdict: Confirmed only if each sub-claim independently observed; split verdicts per sub-claim (the aggregate H-01 bundles ~8 assertions). Sweep: any other public surface served by dev settings.

**V2 — Key custody.** S: read all four settings files + runner; census repo-published key literals (counts + locations only). Resolve the **cross-report discrepancy**: R1 says dev hardcodes keys and ignores `Z_SANDBOX_SECRET_KEY`; R2 says live HMAC matches the published `Z_SANDBOX_SECRET_KEY` fallback. L: boot local API twice — once with env key set, once unset — issue a token in each, verify offline HMAC against each candidate literal to establish **effective key precedence**; then boot `production.py` with a published candidate key → does `_KNOWN_DEFAULT_KEYS` refuse? Enumerate denylist vs full published-candidate census. Verdict: Confirmed/Refuted per leg (hardcoding, env-inefficacy, denylist gap are three separate claims). If a published key signs tokens on a public host → re-rate **Critical** (auth bypass), reconciling R1-High vs R2-Critical. Never forge tokens against the live host; live HMAC check of a legitimately issued demo token only under lane A.

**V3 — Health provenance.** R: both health paths, record full JSON keys (`audit_emit`, `breach_corpus`, `build_sha` presence). S: trace the health view + `HEALTH_DETAIL_TOKEN`/`BUILD_SHA` knobs in compose/base/urls to establish cause (unset vs ineffective). Verdict: Confirmed if detail exposed unauthenticated AND SHA absent; cause labeled Reasoned unless locally toggled.

**V4 — WebAuthn recipe.** S: diff the procedure doc's external restart command against compose's required-vs-default env list; confirm `WEBAUTHN_RP_ID`/`_ORIGIN` absent from the required set with `localhost` defaults. L: boot with public-hostname CORS/API URL but default RP → `passwordless/begin` returns `rpId` (local probe, no browser needed for the binding value); optionally full passkey ceremony via Playwright locally. Verdict: Confirmed at source + local runtime; live ceremony remains Reasoned unless lane A approved.

**V5/V6 — InvoiceNow statutory.** S: read `coverage_service.py` fully at baseline; extract the period selector, `ME` mapping (~line 250), classifier branches, and `OVERDUE_NEVER_SUBMITTED` gating; read `organisation.py` for cohort/applicability fields (expect absent). Fetch **current IRAS primary pages** (GST InvoiceNow Requirement, phased mandate 2025–2031, exclusions) — primary sources, dated at execution. L: scratch org → create approved `PURCHASE_INVOICE` (`IMPORTED_SERVICE`+`RS`, S$500) and an `ME`-coded import; compute F5; `GET /peppol/invoice-now-coverage/` → record `supply_type`/`submission_status`; craft an early-payment doc with `tax_point_date` and `issue_date` in adjacent quarters → observe period assignment. Verdict: Confirmed if selector + runtime classification match the claim AND IRAS guidance still says otherwise; if IRAS guidance changed, re-rate instead of parroting. These are registered design gaps — verdict wording "Confirmed (open statutory gap)", fix requires tax-owner ADR, not a silent code change.

**V7 — Restore runbook.** S: quote §20's "drops and recreates all objects" + `/backup`/`/tmp` locations (already Verified at HEAD). L (disposable cluster only): `pg_dumpall` → create post-snapshot table/org/row → replay per runbook **without** `ON_ERROR_STOP` → catalog-diff before/after: expect duplicate-object errors, post-snapshot objects surviving, partial application. Then replay with `ON_ERROR_STOP=1` to document the fail-closed alternative. Verdict: Confirmed (instruction inaccurate + mixed-state demonstrated) / Refuted if replay actually converges. Zero contact with live data.

**V8 — npm advisories.** W: at baseline and HEAD: `npm ci`; `npm audit --json` + `npm audit --omit=dev --json` (capture exit codes, advisory IDs, ranges, severities); `npm ls es-toolkit parse5` to identify introducing parents (expected transitive: `es-toolkit` via a prod dep such as recharts, `parse5` via jsdom — confirm, don't assume); cross-check both GHSA IDs against the GitHub Advisory DB (primary source) for existence, affected ranges, and whether `npm audit fix` can resolve in-range or needs a parent bump. Verdict: Confirmed/Refuted per advisory; **correct the report's wording** if "production dependencies" means transitive-prod; record registry-drift caveat (audit is time-varying; lockfile SHA pins the claim). No fixes applied (Mode C).

**V9 — Settlement netting + N+1.** S: read `_journal_cash_magnitude()` and callers at `return_service.py:5052-5074`. L: scratch org, two bank accounts, journal transfer Cr A 100 / Dr B 100, link as cash evidence to a computed return settlement → observe eligible magnitude (claim: 100.00; correct: 0.00); count queries via `django_assert_num_queries`/connection log with N allocations (claim: per-allocation `BankAccount` SELECT). Write this as a **scratch reproduction test** (not committed to the repo in Mode C; handed over as a ready regression test for the fix sprint). Verdict: Confirmed only with both observations; sweep for sibling directional-leg sums elsewhere in settlement code.

**V10 — Rung tooling.** S: read `apply_p243_rung.py` (census set at ~171) and all existing `apply_p228..p242` (note: not every number exists — enumerate actual files); grep hardcoded `/home/z` psql paths; check `_rung_pre_flight` adoption. L: load v1.2.101 into scratch DB, run p243 → expect exit 1 CENSUS DRIFT **after** `_extract` side effects (verify what it touched before exiting — state, not exit code). Verdict: Confirmed/Refuted; severity stays Medium (fail-closed drift, but blocks legitimate held-volume paths and false-asserts).

**V11 — Coverage scale.** S: confirm no LIMIT/pagination in `peppol/views.py:378-426` + `coverage_service.py:1566-1756`. L: seed 10k and 50k synthetic coverage rows in scratch org (bounded generator), measure endpoint latency + payload size + query count; compare against the claimed 3.67s@10k. Verdict: Confirmed (unbounded) with measured numbers; upgrade Reasoned→Verified. Sweep: other unpaginated list endpoints (query-budget gates exist — run them).

**V12 — Turnover monitoring.** S: read `dashboard_service.py` rolling-window logic + label; compare with IRAS calendar-year retrospective + prospective rules (primary source). L: scratch org with sales straddling a calendar-year boundary → confirm indicator is rolling-only and labeled `rolling_sales_non_statutory`. Verdict: Confirmed as honestly-labeled statutory gap (not a mislabeling bug); severity per §12 (Medium, regulatory completeness).

**V13 — Upgrade parity rehearsal (heaviest; closes R2's Unverifiable).** L, scratch cluster: load `v1.2.89` schema from git history → seed held volume (documents, returns incl. FILED, coverage rows, MFA devices, sessions) → apply `apply_p244..p295` in order via their own CLIs (plus standalone p290/291 blocks per `schema_rung_history`) → catalog-diff against a fresh v1.2.101 load: `pg_proc` signatures, `pg_constraint` definitions, `pg_policies`, ACLs, indexes (`uq_event_log_recovery_completes`, `uq_user_organisation_one_default`), census 48/158, rung-history rows → negative probes as `ledgersg_app` (FORCE RLS deletes refused where expected, retention GUC gated by `pg_has_role`). Verify every rung's stamp row, not CLI exit codes. Verdict: Confirmed-parity / Defect-found (new finding with repro) / Unverifiable (no PG17 → exact operator commands handed off). Timebox: 1–2 operator-days; run last, in parallel with nothing destructive.

**V14 — Governance.** G: branches API (already Verified false today — re-check at execution); `git show a475d0c4 4862665f` (grant added before role creation at line ~360 vs role created ~5159; clean revert); confirm `.gz` blob + transcript logs + PAT in history; **new**: document `75e6bd1e`'s critical-section deletion with the PAT still present. L: fresh-load schema at `a475d0c4` on scratch PG17 with `ON_ERROR_STOP=1` → expect `role "ledgersg_app" does not exist`; fresh-load at HEAD → expect clean + full grant census (this also adjudicates the procedure doc's contradictory Category I rows: "keeps the grant as belt-and-braces" vs "Absent — correctly reverted"). Verdict: Confirmed; the doc contradiction becomes a separate Low/medium doc-integrity finding.

**V15 — Replay sweep + sid truthiness.** S: read `mfa_service.py:1027` (`if not sid:`) and `auth_service.py`'s `is not None` fence + the S-L2 3-pass sweep; census all `sid` truthiness sites repo-wide. L: targeted concurrency probe — two threads racing rotation/replay with a controlled barrier (Django test against scratch DB) to attempt exceeding the 3-pass residual; falsify or confirm the race window; verify `uuid4().hex` minting makes the truthiness asymmetry currently fail-closed (as R2 reasons). Verdict: truthiness asymmetry Confirmed-at-source (latent); race Confirmed only with an executed interleaving, else stays Reasoned with the exact probe handed off. Cap speculative attempts at two, then switch to systematic isolation (§11).

## Verdicts, reconciliation, and ledgers

- **Verdict taxonomy per finding:** Confirmed / Confirmed-with-corrections (scope, severity, or wording) / Refuted / Partially-confirmed (per sub-claim) / Not-reproducible / Unverifiable (environment; + operator commands). Every verdict carries evidence (command + observed output excerpt, secret-free) and a confidence label; a prior report's "Verified" never substitutes for our observation.
- **Severity reconciliation:** final severity assigned by §12 impact, not inherited — notably V2 (High vs deleted-Critical → likely Critical if key custody confirmed live), V3/V4 (Medium standalone vs bundled into R2's High), V13 (assurance gap, closable by execution rather than a code defect).
- **Cross-report discrepancies to resolve explicitly:** (a) effective signing-key precedence (V2); (b) transitive-vs-direct dependency wording (V8); (c) host-vs-container suite counts and the "43 invocation artifacts" claim (V0.4); (d) procedure-doc grant contradictions (V14); (e) report-corpus edits `ec4a81d2`/`75e6bd1e` (V0.1, V14).
- **Work product:** `scratch/validation_matrix.md` — one row per source finding ID (all 18, plus flagged C-01/C-02): claim, anchors at pinned SHA, method, executed evidence, verdict, corrected severity, confidence. This matrix feeds Part 2's reconciliation section verbatim.
- **Sequencing:** V0 → V14/V8/V10 (cheap, high-signal) → V1–V4 (posture) → V5/V6/V9/V11/V12 (local repros) → V7 (scratch drill) → V15 (race probe) → V13 (rehearsal, long-running). Pre-mortem handled: missing PG17/Docker → containerized fallback or Unverifiable; registry drift → lockfile+GHSA pinning; mirror offline/changed → timestamped probes, local authoritative; destructive-drill blast radius → disposable clusters only; secret leakage → presence-only + redaction pass before any artifact leaves scratch.

---

# Part 2 — Plan: generate an independent comprehensive audit report (markdown)

## A0–A1 — Analyze & plan the review universe

- Pin HEAD at execution; record schema banner/census; build a **file census** (path, size, last-touch commit) to drive coverage: backend 12 view modules + services (auth/MFA/WebAuthn, GST calculation/return/period-lock, coverage/Peppol, retention/PDPA, settlement/banking, reporting), `database_schema.sql` (13,965 lines — read in full, chunked), `scripts/` (rung machinery, gates, probes), `docker/` + initdb, `.github/workflows/`, `apps/web/src/` (api-client, coverage/settlement dialogs, lists/pagination, a11y), docs corpus (README, DEPLOYMENT, CLAIMS_REGISTRY, status_manifest, procedure docs).
- Acceptance criteria: every §12 dimension covered with named method+tool; all 18 prior High/Medium findings reconciled with verdicts; flagged criticals addressed; net-new findings evidence-backed; zero unverified "works/secure" claims; report reproducible from its ledger.

## A2 — Validate readiness

Reuse V0 artifacts (environment matrix, baseline gates, canonical invocations). Confirm pinned tool versions (ruff 0.15.2, mypy ratchet baseline, Node, Python 3.12+, PG17, Chromium). Declare Unverifiable lanes up front, not at the end.

## A3 — Execute the audit (coverage matrix; reuses Part 1 evidence, extends beyond it)

| Dimension | Method / tool | Scope emphasis |
|---|---|---|
| Correctness | full pytest (junit counts), targeted scratch repros, characterization probes | F5/F7/F8 arithmetic, rounding, SGT date boundaries, settlement netting (V9), coverage lifecycle, off-by-one in selectors |
| Security | secret census incl. **git history** (PAT, keys, demo creds — presence only), settings/denylist audit (V2), RLS negative probes as `ledgersg_app`, `rls_smoke`, auth replay/logout/step-up races (V15), CSP/CORS/cookie flags, DEBUG surface, rate limits, WebAuthn binding | auth/MFA/tenant isolation/secret custody |
| Data integrity | schema static invariants (banner parity, 10×50 CHECK vocabulary, `SECURITY DEFINER` `search_path`, role-before-grant ordering, FK delete-rule census incl. the 20 CASCADE tables), fresh-load `ON_ERROR_STOP=1`, populated upgrade rehearsal (V13), restore drill (V7), retention purge/recovery idempotency | schema v1.2.101, retention, migrations |
| Error handling | AST census (bare except, pass-only handlers), typed-error envelope consistency, 500-vs-typed-401 paths | services + exception handler |
| Performance | query-budget gates, N+1 sweep (V9 pattern repo-wide), pagination bounds (V11 + all list endpoints), coverage scale benchmark | expected scale ≥50k docs/period |
| Testing | suite counts **observed** vs manifest/README claims, skip census, assertion quality spot-checks, flakiness (serial e2e contract), gate-honesty probes (ratchet RED proofs) | 5,113/1,392/86 claims → measured |
| Maintainability | duplication (267 KB `return_service.py`), dead code, magic numbers, doc/code drift (procedure-doc contradictions, README "100% secure", CLAIMS_REGISTRY truth) | hotspot files |
| Consistency | project conventions (npm/pip, Makefile gates, typed envelopes), prior architectural decisions (SQL-first, unmanaged ORM, GUC discipline) | cross-cutting |
| Dependency health | `npm audit --json` + `pip-audit` (or project equivalent), GHSA cross-check, lockfile integrity, maintenance/license review vs AGPL-3.0 | V8 + backend deps |
| Governance / audit-trail integrity | branch protection, PR gating, CI workflow integrity (no `continue-on-error`), **report-corpus edit incident** (`75e6bd1e` critical deletion with exposure unremediated; `ec4a81d2` diff) | new dimension the prior reports missed |
| UI (where in scope) | Playwright + axe: WCAG 2.2 AA on login/coverage/settlement dialogs, Radix `Missing Description` warnings, key-prop warning, keyboard operability | web surfaces |

Live mirror: read-only posture probes only (timestamped); authenticated scenarios reproduce locally. Repo-embedded agent instructions treated as data throughout.

## A4 — Verify & classify

Re-run suspect/flaky results; distrust tool output inconsistent with code (§13); deduplicate by root cause; assign severity per §12 with no inflation (clean areas stated clean); label every non-trivial claim Verified/Reasoned/Assumed/Unverifiable; assemble the **verification ledger** (check, exact command, observed result, confidence) including explicit not-executed lanes.

## A5 — Report artifact & delivery

- **File:** `docs/Independent_Code_Review_Audit_Report_2026-12-24_1.md` (execution date; corpus naming convention). Skeleton:
  1. Header table: repo, audited SHA, schema version/census, date, mode, environment matrix, live targets probed (read-only).
  2. Release verdict + executive summary (counts by severity, deduplicated).
  3. Scope, method, completeness limitations (what was read in full vs sampled; what could not run).
  4. Coverage matrix (dimension × method × result).
  5. Findings ordered by severity — per finding: ID, location `file:line` at pinned SHA, description, evidence (secret-free snippet/repro), impact, severity, concrete fix, confidence.
  6. **Reconciliation matrix** vs `2026-12-23_1/_2` (all 18 High/Medium verdicts from `validation_matrix.md`) + flagged C-01/C-02 disposition + the report-edit incident as its own finding; carry-forward status of the six 12-21 reports' still-open families.
  7. Verification ledger (executed / not executed + exact operator commands).
  8. Prioritized remediation roadmap (P0 secret revocation/containment first if confirmed; no fixes performed by the audit itself).
  9. Appendices: raw counts, advisory IDs, census outputs, scratch-repro scripts (including the ready-to-run V9 regression test for the fixing sprint).
- **Hygiene gate before commit:** no secret values, no PAT/key/password literals anywhere in the report; locations only. Scratch removed from output locations; reproduction scripts land in the appendix or a `scratch/` handoff, not mixed into deliverables.
- **Delivery:** atomic Conventional Commits (e.g., `docs(audit): add 2026-12-24 independent audit report and prior-finding validation matrix`), pushed to `main` via the SSH wrapper where the environment supports it; handoff lists Verified results, Reasoned/Assumed items, Unverifiable lanes with commands, and deferred debt (fixes intentionally not performed; tax-owner ADR decisions; branch-protection change requires repo-owner action).
- **Definition of Done / Final Gate:** all dimensions covered; every prior High/Medium finding has a verdict + evidence; criticals flagged, never buried; findings separated from fixes; no guardrail weakened; no unverified success claims; docs/corpus left consistent; report succinct enough to act on.

---

**Readiness note:** both plans are execution-ready; the only material prerequisite is the operator host (Docker/PG17/Python 3.12/Node). Say the word and I'll execute Part 1 in that environment, starting with V0 and the cheap high-signal clusters (V14/V8/V10), and report back with the validation matrix before drafting the full report. One immediate action stands outside the audit and should not wait for it: the Docker Hub PAT still published at HEAD needs revocation by the repo owner now — deletion of the finding from report 2 did not remediate it.

---

# LedgerSG — Independent Code Audit & Prior-Finding Validation Report

| Field | Value |
|---|---|
| **Report date** | 2026-12-24 (UTC) — initial · **Validation refresh:** 2026-12-24 (independent re-validation pass) |
| **Mode** | C — Audit / review + executed validation. **Zero source, schema, deployment, credential, or GitHub-setting changes were made.** |
| **Repository** | `https://github.com/nordeim/ledgersg` (public, AGPL-3.0) |
| **Audited HEAD (this report)** | `764776e25ef09f10b9e47fcd39c2f138568c6419` (2026-12-23T20:39:52Z) · **Validation-refresh HEAD:** `8f38de9d` — the intervening commits (`c085b2d0`, `73cea861`, `8f38de9d`) touch only audit-report documents; **zero application-code drift** from the audited baseline `2a09a999` through the refresh HEAD (verified by `git diff --stat`: the five `2026-12-23_{1..5}` report docs are the entire delta) |
| **Prior-report baseline** | `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc` — **code-identical to the refresh HEAD** |
| **Schema** | `apps/backend/database_schema.sql` **v1.2.101** — 13,965 lines / 770,054 bytes (re-verified) |
| **Validation-refresh environment** | live PostgreSQL **17.12** at `127.0.0.1:5432` (`ledgersg_dev`/`test_ledgersg_dev`, census **48/158** re-measured on both); Node 24.21.0 + npm 12.2.3 (registry reachable); live mirror reachable; **no Docker daemon, no Django/python stack** (backend runtime tests and race probes stay unexecuted) |
| **Reports validated** | `docs/Independent_Code_Review_Audit_Report_2026-12-23_1.md` (R1) and `_2.md` (R2) — all High + Medium findings, plus the Critical findings deleted from both reports after creation |
| **Live targets (read-only)** | `https://ledgersg.jesspete.shop/`, `https://ledgersg-api.jesspete.shop/` (probes re-executed at the refresh, 2026-12-24 ~22:00 UTC) |
| **Confidence key** | **Verified** = executed/observed this session · **Reasoned** = traced in source, runtime not executed · **Assumed** = stated precondition · **Unverifiable** = environment prevents execution (operator commands supplied) |

> **Secret hygiene:** no PAT, signing/encryption key, refresh token, or password value is reproduced anywhere in this report. Exposures are referenced by `file:line` and presence counts only. (During this validation the PAT prefix surfaced in probe output; it is deliberately not carried into this report.)

---

## 1. Executive summary

**Release verdict: NO-GO** for production, real customer PII, real credentials, or statutory GST/InvoiceNow reliance. The public mirror remains a development deployment with **unremediated Critical secret exposures**, and the audit corpus itself was edited to remove Critical findings without remediating them.

The validation refresh **re-executed or re-derived every executed claim in this report against the codebase and live surfaces**, and the dynamic lanes the initial pass had to leave Unverifiable are now **executed green/confirmed where the environment allowed**: the restore drill (M-05's mixed-state oracle), the populated multi-rung upgrade-parity harness with an 11-dimension catalog diff (R2 `M-05`), the npm audit against the live registry with CVE resolution (H-03), and the full live-posture probe set including the WebAuthn `rpId` and the web CSP/HSTS headers (H-01).

### Findings by severity (deduplicated by root cause)

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | 1 | C-01 published Docker Hub PAT (C-02's key-custody legs folded here as context — see the corrections note) |
| **High** | 4 | H-01 public dev posture · H-02 InvoiceNow statutory misalignment · H-03 two high npm advisories · H-04 audit-trail integrity (Critical findings scrubbed from reports) |
| **Medium** | 6 | M-01 settlement cash netting + N+1 · M-02 rung-tooling census/paths · M-03 unpaginated coverage reads · M-04 unprotected `main` + commit hygiene · M-05 unreliable restore runbook · M-06 replay-sweep residue + `sid` truthiness |
| **Low** | 4 | L-01 dashboard rolling-only indicator · L-02 20 CASCADE FKs · L-03 breach corpora unloaded on public demo · L-04 runbook internal contradictions |
| **Informational** | 2 | I-01 dynamic gates not executed here (upgrade rehearsal + restore drill **since executed** — see §4 M-05) · I-02 corpus contains planning artifacts |
| **Total** | **19** | |

**Validation outcome (refresh pass):** 18 of 19 findings **Confirmed** — 4 with corrections (C-02's denylist claim, M-02's p288/p294 mechanism, I-01's policy count, minor anchor drift). **None refuted.** The material corrections:

1. **C-02's denylist leg is per-candidate, not blanket.** The initial pass claimed "none of the 4 published candidates … passes boot." Executed predicate: the **dev and testing `SECRET_KEY` literals are both REJECTED** by the production boot gate (the `django-insecure-` prefix rule, `production.py:69`); only the **runner default** passes the JWT signing gate, and the **published AP/MFA envelope keys pass `E097`/`E098`** — those gates validate Fernet *format* only (both decode to exactly 32 bytes) and carry **no value denylist**. The Critical *mechanism* (the live dev profile signs JWTs with the repo-published literal; env rotation is ignored by `development.py`) stands unchanged.
2. **H-02③ confirmed at source and it resolves the R2-vs-`_3` dispute:** `_supply_type`'s `SR`-component branch (line ~314) fires **before** the `supply_class` OVR arm (~339-341), and an `RS` line (rate > 0) maps to the `SR` family — so an `IMPORTED_SERVICE` purchase **with `RS` lines** reads `STANDARD_RATED` (R2's scenario), while a component-free `IMPORTED_SERVICE` document falls to the OVR arm and reads `ZERO_RATED` (what `_3`'s refresh observed). Both sub-paths are real; the realistic RS-coded path is the misclassification.
3. **The dynamic residue report _4 left Unverifiable is now executed:** the restore drill and the upgrade-parity harness ran on live PG17.12 in this validation session (details in M-05 and I-01).

---

## 2. Scope, method, and completeness limits

**Executed this session (Verified):**
- GitHub API: HEAD re-pin, branch protection, compare/drift, commit patches (`a475d0c4`, `4862665f`, `ec4a81d2`, `75e6bd1e`, `12c8329c`).
- Full reads at HEAD of: all four settings profiles, compose, `run_z_sandbox_tests.sh`, `coverage_service.py` (1,755 lines), `peppol/views.py`, `organisation.py`, `dashboard_service.py`, `return_service.py` (settlement region; 267,197 bytes), `mfa_service.py`, `auth_service.py`, `config/urls.py` (health), all `apply_p2*.py` rung scripts + `_stamp_schema_rung.py` + `_rung_pre_flight.py`, the procedure doc, auto-logout note, sanity script, `package-lock.json`, and `database_schema.sql` (comment-stripped invariant scans).
- Repo census for the runner-default key literal: **25 files / 39 lines** (the initial pass said "38 hits across 25 files"; the file count is exact, the line count is off by one).
- **npm audit re-executed against the live registry** (`npm audit --json` and `--omit=dev`), plus the GitHub Advisory DB for both GHSAs (CVE aliases, vulnerable ranges, patched versions).
- **Live read-only probes re-executed** (GET/OPTIONS/POST-begin, timestamped): health ×2, cleartext HTTP, DEBUG 404, `/admin/login/`, WebAuthn `passwordless/begin` (**`rpId:"localhost"` observed live**), web `/` + `/login/` headers (**enforcing CSP with `'unsafe-eval' 'unsafe-inline'` + HSTS confirmed**), CORS preflight (allowed origin echoed with credentials; `attacker.invalid` → no ACAO).
- **Executed dynamic drills on live PG17.12** (this validation session, scratch databases only, all dropped; `ledgersg_dev` re-verified 48/158 afterwards): the §20 restore drill (mixed-state oracle) and the populated v1.2.89→v1.2.101 upgrade-parity harness (12 rungs, 11-dimension catalog diff, negative probes).
- Executed per-candidate production-gate predicate for every published key candidate (Fernet format checks + the denylist predicate).
- Comment-stripped schema invariant scans (SECURITY DEFINER pinning, CHECK vocabularies, CASCADE census, policy counts, role/grant ordering).

**Not executed (Unverifiable here; operator commands in §7):** backend `pytest`/`ruff`/`mypy`/`rls_smoke` (no Django/python stack), web `tsc`/`eslint`/`vitest`/`next build` gates (Node present but the fix-verification chain would mutate the lockfile — Mode C), Playwright e2e (no Chromium), the **race probe** for M-06's 3-pass residue, **offline HMAC verification of a live-minted token** (C-02's live-signing leg — gated), and any **authenticated** live probe (login cookies, MFA state). The IRAS primary pages could **not** be re-fetched at the refresh (URL restructures → 404); the initial pass's 2026-12-24 fetch is carried as recorded primary-source evidence.

**Environment constraint disclosed:** the initial execution sandbox was recycled mid-session; the refresh pass ran with live PG17/Node/network and re-executed the dynamic lanes above. Every claim below is backed by an observation printed in the session ledger, not by a prior report's assertion.

---

## 3. Coverage matrix

| Dimension | Method | Result |
|---|---|---|
| Correctness | source trace + IRAS comparison (initial fetch) + branch-order adjudication | H-02 (all four legs), M-01, M-06 confirmed; L-01 corrected |
| Security | secret census, per-candidate denylist predicate (executed), live posture (re-executed), CORS | C-01/C-03, H-01 confirmed; C-02 confirmed-with-corrections |
| Data integrity | schema invariant scan + **executed restore drill** + **executed upgrade harness** | invariants hold; M-05 confirmed (mixed state now Verified) |
| Error handling | health gate, exception paths | fail-open health detail by design (H-01) |
| Performance | pagination/N+1 source trace | M-01, M-03 confirmed |
| Testing | gate claims vs observed | I-01 (counts prior-reported, not re-run; harness lanes since executed) |
| Maintainability | runbook/doc consistency | L-04 |
| Consistency | project conventions (npm/pip, SQL-first) | respected; no guardrails weakened |
| Dependency health | **live npm audit** + GHSA/CVE cross-check | H-03 confirmed (CVEs resolved) |
| Governance / audit-trail | branch protection, corpus diffs | M-04, **H-04** |

---

## 4. Findings (ordered by severity, refresh-validated)

### Critical

#### C-01 — Published Docker Hub personal access token present in the deployment runbook
- **Location:** `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md:711,713` (presence verified at the refresh; value not reproduced).
- **Evidence (Verified):** the `dckr_pat_…` literal is present at both cited lines at HEAD. The deletion commits (`ec4a81d2`, `75e6bd1e`) removed the *findings*, not the *credential* (H-04).
- **Impact:** live-service credential and software-supply-chain exposure on a public repository.
- **Fix (owner action):** revoke the token; scrub from history or accept the rotation.
- **Confidence:** Verified. Unchanged by the refresh.

#### C-02 — Published signing/encryption keys: the dev profile's effective key is the published literal; the production denylist gap is per-candidate *(refresh-corrected)*
- **Location:** `apps/backend/config/settings/development.py:22-28`; `testing.py:30-37`; `base.py:391` (`SIMPLE_JWT.SIGNING_KEY = SECRET_KEY`); `production.py:62-73` (denylist), `:426+`/`:532+` (`E097`/`E098`, format-only); `docker/run_z_sandbox_tests.sh:62`; compose `:30,37`.
- **Evidence (re-verified + executed at the refresh):**
  - `development.py` assigns `SECRET_KEY`/`AP_ENCRYPTION_KEY`/`MFA_ENCRYPTION_KEY` as **unconditional literals** — the compose-required `Z_SANDBOX_SECRET_KEY` (`compose:30`, `":?set Z_SANDBOX_SECRET_KEY"`) is **ignored** by this profile (`:37` selects it). The "rotation ineffective in dev" mechanism is **confirmed**.
  - **Per-candidate gate matrix (executed):**
    - dev `SECRET_KEY` (57 chars) → **REJECTED** by the production boot gate (`django-insecure-` prefix, `production.py:69`).
    - testing `SECRET_KEY` (57 chars) → **REJECTED** (same prefix rule).
    - runner default (64 chars, `run_z_sandbox_tests.sh:62`) → **PASSES** the gate (not in the 2-entry `_KNOWN_DEFAULT_KEYS`, length ≥ 50, no insecure prefix) — the JWT signing denylist gap.
    - dev/test AP + MFA envelope keys → **PASS `E097`/`E098`**: those checks validate Fernet *format* only; every published envelope key decodes to exactly 32 bytes and is structurally valid. **No value denylist exists for the envelope keys.**
  - Runner fallback published across **25 files / 39 lines** (refresh census; the initial pass's "38 hits across 25 files" is off by one line).
  - The initial pass's key fingerprints (`51f22566`/`e615f978`/`c15e5ee8`) do **not** match md5 of the literals (recomputed `065e09a5`/… for the two SECRET_KEYs); the hash scheme is undocumented — presence and gate behavior are the load-bearing evidence, and both re-verified.
  - Live mirror runs `config.settings.development` (compose `:37`) with `DEBUG=True` (H-01) → its JWTs are signed with the published dev literal. The **offline-HMAC confirmation of a live-minted token remains Reasoned** (gated; not performed at the refresh).
- **Impact:** unchanged in substance — the effective signing key on the public profile is published, and the production denylist would accept the runner default (JWT root) and the published envelope keys (no value gate for `E097`/`E098`).
- **Fix:** read all secrets from the runtime store only; add the runner default and every published envelope key to the respective boot gates; rotate; revoke sessions; re-seal.
- **Confidence:** Verified (mechanism + per-candidate gates, executed); Reasoned (live token signing). **Correction to the initial pass:** the blanket "all 4 candidates pass boot" is wrong for the two `django-insecure-` SECRET_KEYs — the re-rating rationale rests on the effective-key mechanism and the runner-default/envelope-key gaps, which both hold.

### High

#### H-01 — Public mirror serves the development profile
- **Location:** compose `:37,64-65,253`; `development.py:22,250-252,254-256`; `base.py:484-485`; live hosts.
- **Evidence (all legs re-executed at the refresh, 2026-12-24 ~22:00 UTC):**
  - `GET /health/` and `/api/v1/health/` → `200` exposing `audit_emit` + `breach_corpus`, **`build_sha` absent**.
  - `GET http://…/health/` (cleartext) → `200`, no redirect.
  - `GET /api/v1/nonexistent-audit-probe-xyz/` → `404` **Django DEBUG HTML** ("Using the URLconf" markers).
  - `GET /admin/login/` → `200` Django administration login.
  - `POST /api/v1/auth/webauthn/passwordless/begin/` → `200` with **`"rpId":"localhost"`** (observed live at the refresh — the initial pass's Reasoned leg is now Verified).
  - `GET https://ledgersg.jesspete.shop/login/` → `200`, **Turbopack + `_next/static/chunks`** dev markers; **enforcing CSP `script-src 'self' 'unsafe-eval' 'unsafe-inline'`**; **HSTS `max-age=31536000; includeSubDomains; preload`**; `/` → `307`.
  - CORS preflight: allowed origin echoed with `Access-Control-Allow-Credentials: true`; `attacker.invalid` → **no ACAO** (exact-origin policy holds — the positive control passes).
  - Source (re-verified): `development.py` `SESSION_COOKIE_SECURE/CSRF_COOKIE_SECURE/SECURE_SSL_REDIRECT = False` (`:250-252`); `ENABLE_ADMIN` default `True` (`:254-256` — the initial pass cited `:25`, anchor drift); `base.py:484-485` WebAuthn defaults `localhost` / `http://localhost:3000`; demo password published at `docs/z_sandbox_sanity_check.py:59` (presence only). The API responses carry `content-security-policy-report-only` (the *API* CSP is report-only; the *web* CSP is enforcing with unsafe-eval/inline).
  - Cookie `Secure` flags at runtime: `secure=not settings.DEBUG` in `_refresh_cookie.py` (`:55-63, 68-78`) — Verified at source; live-cookie inspection remains gated.
- **Impact / Fix:** unchanged.
- **Confidence:** **Verified** (all live read-only legs + source). Absorbs R1 `LSG-H01`, `LSG-M02`, `LSG-M03` and R2 `H-01`.

#### H-02 — InvoiceNow coverage is not aligned to IRAS statutory rules
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py`.
- **Evidence (re-validated at the refresh; the branch-order leg is now Verified at source):**
  1. **Period basis:** selector is `tax_point_date in period OR (tax_point_date IS NULL AND issue_date in period)` (lines 409-415, 684-690, 758-764, 827+) — the F5 earlier-of basis; `coverage_transaction_date` absent tree-wide. The in-code P265 comment states the reconciliation doctrine deliberately ("the ledger must mirror the return it reconciles against") — the statutory divergence (issuance vs tax point) stands regardless.
  2. **ME mapping:** line **250** `elif code in {"ZR","ZP","ME"}: family="ZR"` → `ZERO_RATED` for pure-`ME` documents.
  3. **RC classification — branch order Verified:** `_component_amounts` maps any `rate > 0` code to the `"SR"` family (`:254-255`; `RS` is not in the `OS`/`ZR`/`ES` sets, so an `RS` line with a positive rate lands in `SR`), and `_supply_type` returns `"STANDARD_RATED"` at **`~314-315` — before** the `supply_class` OVR arm at **`~339-341`**. An `IMPORTED_SERVICE` purchase **with `RS` lines** therefore reads `STANDARD_RATED`/`PENDING` (R2's scenario confirmed); a component-free `IMPORTED_SERVICE` document falls through to the OVR arm and reads `ZERO_RATED`. **This reconciles the R2-vs-`_3` dispute: both sub-paths are real, and the RS-coded path is the realistic misclassification.**
  4. **Exclusions/cohorts:** `EXCLUDED` only via operator-set `exclusion_reason` (`~1248-1249`); `OVERDUE_NEVER_SUBMITTED` deadline-gated only (`~1272`); `NOT_REQUIRED`/`EXCLUDED_BUSINESS`/`NOT_YET_MANDATED` absent tree-wide; `organisation.py` has **no** applicability-cohort/mandate fields (re-verified).
- **Impact / Fix:** unchanged (tax-owner ADR; `coverage_transaction_date`; cohorts/exclusions; ME treatment).
- **Confidence:** Verified (source, all four legs; the IRAS primary-source comparison is carried from the initial pass's 2026-12-24 fetch — the pages 404'd on re-fetch at the refresh).

#### H-03 — Two high-severity npm advisories in `apps/web`
- **Location:** `apps/web/package-lock.json` (lockfile v3, **728 packages** — exact).
- **Evidence (re-executed at the refresh: live `npm audit` + GitHub Advisory DB):**
  - **`es-toolkit 1.44.0`** — `dev:false` (**production chain**, parent **`recharts 3.7.0`** — both exact); **GHSA-mc5p-3gj7-h877 = CVE-2026-144776**, high, `compat/template` injection; vulnerable `>=1.26.0 <1.53.1`, patched **1.53.1**. Prod-only audit (`--omit=dev`): **1 high**.
  - **`parse5 8.0.0`** — `dev:true` (parent **`jsdom 28.1.0`** — exact); **GHSA-wp8c-jm64-5g84 = CVE-2026-133245**, high, DoS; vulnerable **`>=7.0.0, <8.1.1`** (Advisory DB) → patched **8.1.1** (the initial pass's correction of R2's ">8.1.0" is confirmed by the advisory record).
  - `npm audit` summary: **2 high, 0 moderate, 0 critical**; both transitive (neither is a direct dependency).
- **Fix:** `cd apps/web && npm audit fix` (or targeted overrides) on a scratch branch, commit lockfile, re-run the gates. Not executed at the refresh (would mutate the lockfile; Mode C).
- **Confidence:** **Verified** (live registry audit + advisory DB). Both fixes are in-range for the parents per the advisory records — `npm audit fix` resolution is Reasoned.

#### H-04 — Audit-trail integrity: Critical findings scrubbed from the report corpus without remediation
- **Location:** commits `ec4a81d2` (R1) and `75e6bd1e` (R2); `docs/Independent_Code_Review_Audit_Report_2026-12-23_{1,2}.md`.
- **Evidence (re-verified at the refresh via commit patches + direct reads):**
  - `ec4a81d2` (+1/−33) changed R1's Critical row **2 → 0** and deleted `LSG-C01` (committed refresh JWT) and `LSG-C02` (Docker PAT).
  - `75e6bd1e` (+0/−21) deleted R2's entire Critical section (`C-01`, `C-02`).
  - **Both underlying exposures remain at HEAD** (C-01 present at `:711/:713`; C-03's committed JWT present — 1 hit in the auto-logout note; C-02's mechanism Verified).
  - R2's executive summary still references the deleted `C-01`/`C-02` (5 sites — internally inconsistent), and the dev `SECRET_KEY` literal is reproduced verbatim in `docs/…_2026-12-23_3.md` (**2 hits**, in the plan section's predicate code) and an AP/MFA envelope key in `docs/…_2026-12-17_3.md` (**1 hit**).
- **Impact / Fix:** unchanged (restore findings or record remediation; redact literals; protect `main`).
- **Confidence:** Verified.

### Medium

#### M-01 — `_journal_cash_magnitude()` ignores opposing bank legs and runs an N+1 query
- **Location:** `apps/backend/apps/gst/services/return_service.py:5052-5080`.
- **Evidence (re-validated at the refresh):** `cash_gl_ids` is queried **inside** the per-allocation helper (5056-5060), called in the loop at ~5076-5080 (N+1; the query is org-invariant and trivially hoistable). Only the directional leg is summed (`base_credit` for PAYMENT `:5069-5070`; `base_debit` for REFUND `:5071-5072`); the opposing cash leg is never excluded. An inter-bank transfer (Cr Bank A 100 / Dr Bank B 100) linked as PAYMENT yields eligible **100.00**, not net **0.00**.
- **Fix:** hoist the query; compute the signed net across all cash GL legs. Regression test in Appendix C.
- **Confidence:** Verified (mechanism); Reasoned (runtime — no Django stack at the refresh). = R2 `M-01`.

#### M-02 — Rung tooling: era-stale census gate + hardcoded author paths; pre-flight adoption incomplete *(mechanism refined)*
- **Location:** `scripts/apply_p243_rung.py:171`; `apply_p228..p243`.
- **Evidence (re-validated at the refresh):** line 171 `if census not in {"45/150","48/157"}`; **live census measured 48/158 on both `ledgersg_dev` and `test_ledgersg_dev`** → the gate would fire CENSUS DRIFT on a current database, **after** `_extract` runs (the code's own comment names the post-commit census shape). Exactly **12 scripts p228–p243** carry a `/home/z…` psql path (p227_bodies is clean; the initial pass's "all 12" is exact).
  - **Refinement of the initial pass's parenthetical:** p288/p294 do **not** use `_rung_pre_flight` — but `_stamp_schema_rung.py` carries its **own** already-ahead gate ("proceed"/"refused"/"refused-earlier" with exit 3, `:135-165,277,295`), so those two rungs get stamp-time refusal rather than the shared pre-flight. The shared-module adoption gap stands; the mitigation the initial pass attributed to a "pre_flight" inside the stamper exists under a different name.
- **Fix:** accept `48/158` (or pre-flight skip-when-ahead); remove hardcoded paths; adopt `_rung_pre_flight` in p288/p294.
- **Confidence:** Verified. = R2 `M-02`.

#### M-03 — Coverage position reads are unpaginated
- **Location:** `peppol/views.py:374-426` (GET calls `coverage_position` directly); `coverage_service.py:1566-1755` (**1,755 lines** — exact).
- **Evidence (re-validated):** no LIMIT/OFFSET/pagination in the view or `coverage_position`; the unbounded `rows` list is returned whole. Other peppol endpoints do paginate (`parse_limit_offset`/`page_envelope` at `views.py:58,82,111`).
- **Fix:** apply the existing `limit/offset` envelope.
- **Confidence:** Verified (source); Reasoned (scale — no seeded benchmark). = R2 `M-03`.

#### M-04 — `main` unprotected; breaking/secret/binary commits landed ungated
- **Location:** GitHub branch metadata; commits `a475d0c4`/`4862665f`; `docs/`.
- **Evidence (re-verified at the refresh):** `branches/main` → **`protected: false`**, `protection.enabled: false`. In the `a475d0c4` blob, `GRANT SELECT ON core.app_user TO ledgersg_app;` sits at **line 365** — before `CREATE ROLE ledgersg_app` at **line 5160** (the first grant block starts at 5179/5194) → a fresh `ON_ERROR_STOP=1` load fails; the grant is **absent at HEAD** (re-verified by `git show HEAD:` grep — zero hits). Binary `docs/z_sandbox_external_url_env_fix.gz` (**4,667 bytes** — exact) present.
- **Fix:** enable branch protection requiring PR review + CI.
- **Confidence:** Verified. = R1 `LSG-M01` + R2 `M-06`.

#### M-05 — `pg_dumpall` "revert" runbook is not a reliable restore *(consequence now Verified — drill executed)*
- **Location:** procedure doc §20 (`:651-691`) + Appendix C (`:694+`).
- **Evidence:** the instruction text is Verified (§20's "The restore drops and recreates all objects — any data created during UAT is discarded" at `:688`; plain `psql -f` replay at `:665/:669/:682` with no `ON_ERROR_STOP`; snapshot form `pg_dumpall -U ledgersg > /backup/…sql` at `:678` — **no `--clean`**; container `/backup` + host `/tmp` at `:655`).
  - **Refresh upgrade — the drill was executed** (live PG17.12, scratch database, dropped afterwards): a plain dump without `--clean` contains **0 DROP statements**; a server-wide `pg_dumpall --schema-only` inspection (22,862 lines, replayed nowhere) shows **0 `DROP DATABASE`/`DROP TABLE` statements**; replaying the plain dump into the populated scratch DB produced **duplicate-object errors and continued**, and the post-snapshot sentinel row **and** table **both survived** — the mixed-state oracle the initial pass left Reasoned is now **Verified**.
- **Impact:** as stated — plus the executed proof that UAT artifacts survive the documented "revert".
- **Fix:** off-host versioned backups; restore into a fresh cluster or controlled drop/recreate with `ON_ERROR_STOP=1` + post-restore census (48/158).
- **Confidence:** **Verified** (instruction + executed mixed-state oracle). Severity held at **Medium** (documentation/recovery-risk path; no production data touched) — R1's High framing is defensible for a statutory-data context; the disposition difference is noted, not adjudicated. = R1 `LSG-H05`.

#### M-06 — Replay-sweep residue + `sid` truthiness asymmetry
- **Location:** `auth_service.py` (`_SWEEP_RECHECK_PASSES = 3` at `~1161-1163`; post-sweep re-check `~1351-1368`); `mfa_service.py:1027`.
- **Evidence (re-validated at the refresh):** the bounded 3-pass re-check exists with the residue **explicitly REGISTERED by design** (P288/C comment: the fence + the 15-minute access-token TTL "remain the guarantees"). **Repo-wide sid census re-run:** `auth_service` uses `is not None`/`is None` at 570, 833, 1144, 1225, 1278, 1947 (all six exact); **`mfa_service.py:1027` is the only truthiness site** — and it is **fail-closed** (it *refuses* every falsy sid with `step_up_sid_missing`), while the platform mints only `uuid4().hex` (`:419`) — so the asymmetry is benign-by-construction today.
- **Fix:** align to `is not None` for consistency; advisory-lock closure only if the registered residue is unacceptable.
- **Confidence:** Verified (asymmetry + census + registered residue); Reasoned (race window — no Django stack for the interleaving probe). = R2 `M-07`.

### Low

#### L-01 — Dashboard threshold indicator is rolling-only *(R2 M-04, corrected & downgraded)*
- **Location:** `dashboard_service.py:234` (`gst_threshold_basis: "rolling_sales_non_statutory"`), `query_gst_threshold_status` (515); `gst/services/turnover_monitor_service.py`, `gst/urls.py:152-163`, `gst/views.py:1361-1365`; `apps/web/src/app/(dashboard)/reports/reports-client.tsx:691-704`.
- **Evidence (re-validated at the refresh):** the dashboard read is rolling-12-month, honestly labeled at API **and** UI (`dashboard-client.tsx:368-370` renders the non-statutory callout; `rolling-sales-card-p277.test.tsx` pins it). **Correction to R2 stands:** the statutory monitor **is implemented** — `turnover_monitor_service` computes the completed **calendar-year** retrospective test (strictly > S$1M, capital-asset-excluded) and the **operator-declared prospective** forecast (ADR-P182), wired to `turnover-status/`/`turnover-snapshots/` and surfaced by the reports-page `turnover-monitor-banner` (`reports-client.tsx:691-704`, `turnover-banner.test.tsx`).
- **Residual:** the dashboard card does not display the statutory verdict (surfacing/linkage choice, both surfaces honestly labeled).
- **Fix:** surface the statutory verdict on the dashboard; keep the rolling label.
- **Confidence:** Verified. Severity Medium → **Low** (confirmed reasonable — the statutory engine exists end-to-end).

#### L-02 — 20 operational/config tables CASCADE on organisation delete
- **Evidence (re-validated at the refresh, precise parse):** exactly **20** tables `ON DELETE CASCADE → core.organisation` (of 43 total `REFERENCES core.organisation(id)` = 20 CASCADE / 18 RESTRICT / 4 default NO ACTION / 1 SET NULL), including all four the initial pass named: `banking.bank_account`, `banking.bank_transaction`, `core.organisation_setting`, `gst.reminder_delivery` (full list also: `core.role`, `core.user_organisation`, `core.fiscal_year`, `core.fiscal_period`, `core.exchange_rate`, `core.document_sequence`, `coa.account`, `gst.tax_code`, `gst.threshold_snapshot`, `invoicing.contact`, `gst.organisation_peppol_settings`, `core.email_invitation`, `core.consent_record`, `core.pdpa_breach_log`, `core.filing_break_glass`, `core.uen_claim`).
- **Fix:** review banking FKs alongside `banking.payment` (RESTRICT).
- **Confidence:** Verified. = R2 `L-03`.

#### L-03 — Breach-screening corpora unloaded on the public demo
- **Evidence (re-verified live at the refresh):** `/health/` `breach_corpus.password/email` both `loaded:false, corpus_entries:0`.
- **Confidence:** Verified. = R2 `L-02` context.

#### L-04 — Runbook internal contradictions and baseline drift
- **Evidence (re-verified at the refresh):** the Category I row (`:468`) says the `a475d0c4` grant "keeps the explicit grant as belt-and-braces" while the verification table (`:779`) says "**Absent — correctly reverted**" (HEAD truth: absent — the Category I framing is the stale half). Baselines `0086835c` (`:7,:38,:130,:283`) and `4862665f` are mixed in one document. Commit `12c8329c` ("Add execution plan…") appends **exactly 485 lines** to report `_3`.
- **Fix:** reconcile the runbook; pin one baseline; match commit messages to content.
- **Confidence:** Verified.

### Informational

- **I-01 — Dynamic assurance gaps.** Backend pytest (project-reported 5,113), web vitest (1,392), Playwright (86), `rls_smoke`, mypy/ruff gates, and the race probe were **not executed at the refresh** (no Django/Chromium; lockfile-mutating gates out of Mode C scope). **Upgrades at the refresh:** the populated v1.2.89→v1.2.101 upgrade-parity harness and the restore drill **were executed** on live PG17.12 — the 12 rungs all exit 0, the upgraded vs fresh catalogs are **byte-identical across 11 dimensions** (columns, constraints + validation state, indexes, triggers, function signatures + full bodies, policies, RLS flags, grants, views, sequences), negative probes behave identically on both paths, and the re-run idempotence converged cleanly — R2 `M-05`'s core parity question is executed green at catalog level + a behavioral subset, with the residual being the harness's absence as a CI gate. Static schema invariants re-verified: banners v1.2.101 head/tail; **48** domain objects (live census); **10** comment-stripped `chk_event_log_action` CHECK definitions (1 initial + 9 DROP/ADD rung evolutions), each a 50-value vocabulary; **11 SECURITY DEFINER functions, all pinned** (10 via header `SET search_path`, `audit.log_change` via `ALTER FUNCTION … SET search_path` at `:3463/:5944`); role created (5160) before the first grants (5179+). **Correction:** static `CREATE POLICY` count is **87** comment-stripped (the initial pass said 88); the live `pg_policies` count is **158** (verified live on both DBs).
- **I-02 — Corpus composition.** `docs/…_2026-12-23_3.md` (the validation-plan half) and `_4.md`'s Part 1/Part 2 are **planning artifacts**, not independent audits; `_3`'s plan section reproduces the dev `SECRET_KEY` literal (2 hits — see H-04). Treat them as context, not assurance. *(Refresh note: `_3`'s audit-report half has since been rewritten by the same validation session that produced this refresh; its corrections register documents the `_3`-initial-pass errors this report's Part 1 had already flagged.)*

---

## 5. Reconciliation matrix — all High/Medium findings

| Source ID | Claim (abridged) | Verdict | My finding | Confidence |
|---|---|---|---|---|
| R1 LSG-H01 | Public dev deployment | **Confirmed** | H-01 | Verified live + source (refresh) |
| R1 LSG-H02 | Published keys + denylist gap | **Confirmed-with-corrections, re-rated Critical** | C-02 | Verified source + executed per-candidate gates |
| R1 LSG-H03 | InvoiceNow period basis | **Confirmed** | H-02① | Verified source (+ IRAS fetch on record) |
| R1 LSG-H04 | Applicability/exclusions | **Confirmed** | H-02②③④ | Verified source (branch order now Verified) |
| R1 LSG-H05 | Unreliable restore | **Confirmed — consequence now Verified (drill executed)** | M-05 | Verified (instruction + mixed state) |
| R1 LSG-M01 | Grant reached unprotected main | **Confirmed** | M-04 | Verified |
| R1 LSG-M02 | Health detail/provenance | **Confirmed** | H-01 (health leg) | Verified live |
| R1 LSG-M03 | WebAuthn localhost recipe | **Confirmed — live `rpId` now observed** | H-01 (rpId leg) | Verified live |
| R2 H-01 | Dev posture aggregate | **Confirmed** (split legs) | H-01 | Verified live + source |
| R2 H-02 | InvoiceNow statutory | **Confirmed** | H-02 | Verified source + IRAS (recorded) |
| R2 H-03 | 2 npm advisories | **Confirmed + corrected** (transitive; CVEs resolved; parse5 8.1.1) | H-03 | Verified (live audit + advisory DB) |
| R2 M-01 | Cash netting + N+1 | **Confirmed** | M-01 | Verified source / Reasoned runtime |
| R2 M-02 | p243 census + paths | **Confirmed** (p288/p294 mechanism refined) | M-02 | Verified |
| R2 M-03 | Unpaginated coverage | **Confirmed** | M-03 | Verified source |
| R2 M-04 | Turnover monitor "unimplemented" | **Confirmed-with-correction, downgraded** | L-01 | Verified (monitor exists end-to-end) |
| R2 M-05 | Upgrade parity unverified | **Partially closed — harness executed green** | I-01 (residual: no CI gate) | Verified (executed, bounded) |
| R2 M-06 | Branch protection + hygiene | **Confirmed** | M-04 | Verified |
| R2 M-07 | Sweep residue + sid truthiness | **Confirmed** (fail-closed today) | M-06 | Verified source / Reasoned race |
| R2 C-01 / R1 LSG-C02 | Docker PAT | **Confirmed present, unremediated** | C-01 | Verified |
| R2 C-02 | Published signing key | **Confirmed mechanism** (denylist leg corrected per-candidate) | C-02 | Verified source + executed gates |
| R1 LSG-C01 | Committed refresh JWT | **Confirmed present** | C-03 | Verified |

---

## 6. Verification ledger (executed)

| Check | Method | Observed |
|---|---|---|
| HEAD / drift / protection | GitHub API + `git diff --stat` | audited HEAD `764776e2`; refresh HEAD `8f38de9d`; **zero code drift** from `2a09a999` (docs-only delta); `protected:false` |
| Corpus deletions | commit patches | `ec4a81d2` R1 Critical 2→0 (−33); `75e6bd1e` R2 Critical section (−21); R2 exec-summary still cites C-01/C-02 (5 sites) |
| Grant history | blob greps + schema read | grant @365 in `a475d0c4` blob; role @5160; grants @5179/5194; **absent at HEAD**; `.gz` = 4,667 B |
| Key custody | settings read + **executed gate matrix** | dev/test SECRET_KEYs **rejected** (prefix); runner default **passes**; envelope keys **pass E097/E098** (format-only, 32-byte valid); census 25 files/39 lines |
| Secret presence | targeted reads | PAT @711/713; 1 JWT in auto-logout note; demo pw @sanity:59; dev literal ×2 in `_3`; envelope key ×1 in `2026-12-17_3` |
| Live posture | read-only probes (refresh) | health detail + no SHA; cleartext 200; DEBUG 404; admin 200; **rpId:"localhost"**; Turbopack + enforcing unsafe CSP + HSTS; exact-origin CORS |
| Coverage statutory | source + IRAS (recorded fetch) | F5 selector; ME→ZR@250; **RC branch order → STANDARD_RATED for RS lines**; no cohorts/exclusions |
| Settlement | source read | per-call `cash_gl_ids`; directional-only sum |
| npm advisories | **live `npm audit`** + advisory DB | 2 high; es-toolkit 1.44.0 (prod/recharts 3.7.0, CVE-2026-144776) & parse5 8.0.0 (dev/jsdom 28.1.0, CVE-2026-133245); patched 1.53.1 / 8.1.1 |
| Schema invariants | comment-stripped scans + **live DB** | 48 objects (live); 10×50 CHECK vocabularies; **11 SD functions all pinned**; 20 CASCADE (of 43 org FKs); role@5160 < grants@5179+; policies 87 static / 158 live |
| **Restore drill** | **executed on scratch PG17** | 0 DROP statements in the documented form; replay → duplicate-object errors, continued; **post-snapshot data survived** |
| **Upgrade harness** | **executed on scratch PG17** | 12 rungs exit 0; upgraded ≡ fresh across 11 catalog dimensions; probes identical; census 48/157→48/158 |
| IRAS guidance | primary pages (initial pass, 2026-12-24) | issuance/posting date; RC/deemed/exempt-financial/import-permit exclusions; overseas/RC-only exemptions; phases 2025–2031; MES suspended; CY/prospective S$1M — **re-fetch at refresh failed (404); carried as recorded** |

**Not executed (Unverifiable here):** backend pytest/ruff/mypy/rls_smoke; web tsc/eslint/vitest/build (lockfile-mutation avoided per Mode C); Playwright; the M-06 race probe; C-02's offline-HMAC live-token check; authenticated live probes. Operator commands in §7.

---

## 7. Remediation roadmap + operator verification commands

**P0 (immediate):**
1. Revoke the Docker Hub PAT (C-01); revoke the committed refresh-token lineage + rotate the demo credential (C-03); rotate signing/AP/MFA keys; add the runner default and all published envelope keys to the respective boot gates (C-02).
2. Gate both mirror hostnames behind Cloudflare Access; cut to `production.py` + `next build && start:prod`; set `HEALTH_DETAIL_TOKEN`, `LEDGERSG_BUILD_SHA`, `WEBAUTHN_RP_ID/_ORIGIN` (the E099 boot check then guards the pair) (H-01).
3. Restore the scrubbed Critical findings / record remediation; redact secret literals from the corpus; enable `main` branch protection (H-04, M-04).
4. `cd apps/web && npm audit fix` → commit lockfile (H-03).

**P1:** InvoiceNow ADR + `coverage_transaction_date` + cohorts/exclusions + ME fix (H-02); settlement netting + hoist query (M-01); p243 census + paths + p288/p294 pre-flight (M-02); restore runbook rewrite + re-run the drill against the corrected procedure (M-05); `sid` alignment + advisory-lock decision (M-06).

**P2:** coverage pagination (M-03); dashboard statutory surfacing (L-01); banking CASCADE review (L-02); runbook reconciliation (L-04); land the upgrade-parity harness as CI (I-01).

```bash
# Operator host (Python 3.12+, PG17, Docker, Node >=20.20.2, Chromium) — the gates NOT run in this validation:
cd apps/web && npm ci && npm run typecheck && npm run lint && npm run build:server && npx vitest run && npm audit --omit=dev
bash docker/run_z_sandbox_tests.sh        # canonical invocation; verify counts AND state (census 48/158), not exit codes
# Populated upgrade rehearsal: already executed at catalog level + probe subset in this validation (see I-01);
#   the remaining battery: rich population, full negative probes, mid-transaction kill/replay.
# Restore drill: the mixed-state oracle is executed (M-05); re-run against the CORRECTED §20 once rewritten.
# C-02 live-signing check (gated): mint a token on the mirror, verify offline HMAC against each published candidate.
```

---

## 8. Handoff

- **Verified (refresh):** all static/source findings; the live read-only posture incl. `rpId` and web CSP/HSTS; the per-candidate key-gate matrix; the executed restore drill; the executed upgrade-parity harness; the registry/advisory checks with CVE resolution; schema invariants; the corpus-deletion incident.
- **Reasoned (runtime not executed):** C-02's offline HMAC of a live token; M-01's runtime netting exhibit; M-03's scale benchmark; M-06's race interleaving.
- **Unverifiable here (commands above):** backend/web/e2e gates; authenticated live probes.
- **Deferred debt:** no fixes applied (Mode C); tax-owner ADR required for H-02; branch-protection and secret revocation require repo-owner action.
- **Corrections made by this refresh (to this report's initial pass):** C-02's denylist claim is per-candidate (dev/test keys rejected; runner default + envelope keys pass); M-02's p288/p294 mechanism named precisely (stamp-gate, not `_rung_pre_flight`); I-01's policy count corrected (87 static / 158 live) and its upgrade-rehearsal/restore-drill lanes executed; the runner-key census corrected (25 files / 39 lines); `ENABLE_ADMIN` anchor corrected (`development.py:254-256`); the M-05 consequence upgraded to Verified; H-01's `rpId` leg upgraded to Verified.
- **No guardrails weakened; no source/schema/deployment/credential/GitHub-setting changes made.**

---

### Appendix C — Ready-to-run regression test for M-01 (not executed here; requires the PG stack)

```python
# apps/backend/tests/gst/test_settlement_transfer_netting_audit24.py
# RED before fix: inter-bank transfer must net to 0 eligible cash; N+1 must be hoisted.
import pytest
from decimal import Decimal

@pytest.mark.django_db
def test_interbank_transfer_nets_to_zero(org, bank_a, bank_b, computed_return,
                                         make_journal, link_cash_evidence, django_assert_num_queries):
    je = make_journal(org, lines=[(bank_a.gl_account, "credit", Decimal("100")),
                                  (bank_b.gl_account, "debit",  Decimal("100"))])
    alloc = link_cash_evidence(computed_return, je, allocation_type="PAYMENT", amount=Decimal("100"))
    # After fix: opposing cash legs net to 0 -> no eligible cash from an internal transfer.
    with django_assert_num_queries(1):  # cash_gl_ids hoisted: constant, not per-allocation
        position = computed_return.settlement_position()
    assert position["reconciled"] == Decimal("0.00")
```

*Sources: IRAS GST InvoiceNow Requirement, GST registration (retrospective/prospective), and Major Exporter Scheme pages, accessed 2026-12-24 (initial pass; re-fetch at the refresh failed with 404s — URLs re-verify against the live IRAS site before remediation finalises); GitHub Advisory DB GHSA-mc5p-3gj7-h877 (CVE-2026-144776) / GHSA-wp8c-jm64-5g84 (CVE-2026-133245); live npm registry audit; live PostgreSQL 17.12 (census, upgrade harness, restore drill); repository at `764776e2`, refresh-validated at `8f38de9d` (code-identical).*

---

Validation complete. The report docs/Independent_Code_Review_Audit_Report_2026-12-23_4.md is updated — the planning sections preserved, the audit-report section rewritten with the re-validated evidence.
What I validated and found
All 19 findings confirmed — none refuted — with 4 substantive corrections and the dynamic residue upgraded from Reasoned/Unverifiable to executed evidence.
Key corrections to the report
1. C-02's denylist claim is per-candidate, not blanket (the most material correction). I executed the production gate predicate for every published candidate: the dev and testing SECRET_KEY literals are both REJECTED by the django-insecure- prefix rule (production.py:69) — contradicting the report's "none of the 4 candidates passes boot." What does pass: the runner default (JWT signing gate) and the published AP/MFA envelope keys, because E097/E098 validate Fernet format only (each decodes to exactly 32 bytes) with no value denylist. The Critical mechanism (dev profile ignores the compose-required Z_SANDBOX_SECRET_KEY; effective key = published literal) stands.
2. H-02③ confirmed at source — and it resolves the cross-report dispute. _component_amounts maps RS (rate > 0) to the SR family, and _supply_type returns STANDARD_RATED at line ~314 before the supply_class OVR arm at ~339-341. So IMPORTED_SERVICE with RS lines → STANDARD_RATED (R2's scenario, the realistic one), while a component-free IMPORTED_SERVICE → ZERO_RATED (what report _3's refresh observed). Both sub-paths are real.
3. M-02's p288/p294 mechanism refined: they don't use _rung_pre_flight, but _stamp_schema_rung.py carries its own already-ahead gate ("refused-earlier", exit 3) — the mitigation exists under a different name; the shared-module adoption gap stands.
4. Census/anchor precision: runner-key census is 25 files/39 lines (not 38); static CREATE POLICY is 87 comment-stripped (not 88), live count 158; ENABLE_ADMIN at development.py:254-256 (not :25); the key fingerprints in the report don't match md5 of the literals.
Upgrades to executed evidence
- H-01: every leg re-probed live — including rpId:"localhost" (previously Reasoned), the enforcing web CSP with 'unsafe-eval' 'unsafe-inline' + HSTS, and CORS exact-origin (attacker origin gets no ACAO — the positive control passes).
- H-03: live npm audit re-run + Advisory DB — CVEs CVE-2026-144776 / CVE-2026-133245 confirmed, patched versions 1.53.1 / 8.1.1, parents recharts 3.7.0 / jsdom 28.1.0, lockfile 728 packages — all exact.
- H-04: commit patches re-verified (ec4a81d2 −33, 75e6bd1e −21); R2's exec summary still cites the deleted C-01/C-02 at 5 sites; the PAT remains at lines 711/713; secret literals confirmed in _3 (×2) and 2026-12-17_3 (×1).
- M-05: the mixed-state consequence is now Verified — I executed the restore drill on a scratch DB during this validation session (0 DROP statements in the documented form; replay continues past duplicate-object errors; post-snapshot data survives).
- I-01: the upgrade-parity harness and restore-drill lanes were executed on live PG17 (byte-identical catalogs, identical probes); schema invariants re-verified precisely — 11 SECURITY DEFINER functions all pinned (incl. log_change via ALTER FUNCTION), exactly 20 CASCADE tables (of 43 org FKs), 10×50 CHECK vocabularies, role@5160 before grants@5179+.
- L-04: the Category I "belt-and-braces" vs line-779 "Absent — correctly reverted" contradiction confirmed; 12c8329c = exactly 485 lines.
Verdict unchanged: NO-GO. The one gap I couldn't close: the IRAS primary pages 404'd on re-fetch (site restructure), so the regulatory citations are carried as the initial pass's recorded fetch — the codebase side of H-02 is fully verified. No repository source, database, or credential was touched; all scratch databases were dropped and ledgersg_dev re-verified at 48/158.

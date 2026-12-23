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

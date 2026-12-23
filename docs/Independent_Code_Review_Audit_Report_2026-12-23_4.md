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
| **Report date** | 2026-12-24 (UTC) |
| **Mode** | C — Audit / review + executed validation. **Zero source, schema, deployment, credential, or GitHub-setting changes were made.** |
| **Repository** | `https://github.com/nordeim/ledgersg` (public, AGPL-3.0) |
| **Audited HEAD** | `764776e25ef09f10b9e47fcd39c2f138568c6419` (2026-12-23T20:39:52Z) |
| **Prior-report baseline** | `2a09a9997f4d08798a26baa44d7386b4ebbbf3dc` — **code-identical to HEAD**: the 7 intervening commits touch only `docs/Independent_Code_Review_Audit_Report_2026-12-23_{1..4}.md` (Verified via compare API). All code findings therefore validate identically at both refs. |
| **Schema** | `apps/backend/database_schema.sql` **v1.2.101**, 13,965 lines / 770,054 bytes (Verified by direct read) |
| **Reports validated** | `docs/Independent_Code_Review_Audit_Report_2026-12-23_1.md` (R1) and `_2.md` (R2) — all 8 High + 10 Medium findings, plus the Critical findings deleted from both reports after creation |
| **Live targets (read-only)** | `https://ledgersg.jesspete.shop/`, `https://ledgersg-api.jesspete.shop/` |
| **Confidence key** | **Verified** = executed/observed this session · **Reasoned** = traced in source, runtime not executed · **Assumed** = stated precondition · **Unverifiable** = environment prevents execution (operator commands supplied) |

> **Secret hygiene:** no PAT, signing/encryption key, refresh token, or password value is reproduced anywhere in this report. Exposures are referenced by `file:line` and presence counts only.

---

## 1. Executive summary

**Release verdict: NO-GO** for production, real customer PII, real credentials, or statutory GST/InvoiceNow reliance. The public mirror remains a development deployment with **three unremediated Critical secret exposures**, and the audit corpus itself was edited to remove Critical findings without remediating them.

### Findings by severity (deduplicated by root cause)

| Severity | Count | IDs |
|---|---:|---|
| **Critical** | 1 | C-01 published signing/encryption keys + incomplete production denylist |
| **High** | 4 | H-01 public dev posture · H-02 InvoiceNow statutory misalignment · H-03 two high npm advisories · H-04 audit-trail integrity (Critical findings scrubbed from reports) |
| **Medium** | 6 | M-01 settlement cash netting + N+1 · M-02 rung-tooling census/paths · M-03 unpaginated coverage reads · M-04 unprotected `main` + commit hygiene · M-05 unreliable restore runbook · M-06 replay-sweep residue + `sid` truthiness |
| **Low** | 4 | L-01 dashboard rolling-only indicator · L-02 20 CASCADE FKs · L-03 breach corpora unloaded on public demo · L-04 runbook internal contradictions |
| **Informational** | 2 | I-01 dynamic gates not executed here · I-02 corpus now contains planning artifacts |
| **Total** | **19** | |

**Validation outcome for the 18 requested High/Medium findings:** 15 Confirmed (3 with corrections), 1 Confirmed-with-material-correction and downgraded (R2 M-04), 1 Unverifiable-dynamic (R2 M-05), 1 Confirmed-at-source with runtime Reasoned. **None refuted.** Two corrections matter: R2 H-03's dependency wording (transitive, not direct; parse5 patched at **8.1.1**) and R2 M-04's "unimplemented" claim (a statutory calendar-year/prospective monitor **does exist** — see L-01).

---

## 2. Scope, method, and completeness limits

**Executed this session (Verified):**
- GitHub API: HEAD re-pin, branch protection, compare/drift, commit patches (`a475d0c4`, `4862665f`, `ec4a81d2`, `75e6bd1e`, `12c8329c`).
- Full reads at HEAD of: all four settings profiles, compose, `run_z_sandbox_tests.sh`, `coverage_service.py` (1,755 lines), `peppol/views.py`, `organisation.py`, `dashboard_service.py`, `return_service.py` (settlement region), `mfa_service.py`, `auth_service.py`, `config/urls.py` (health), `gst/tasks.py`, all 32 `apply_p2*_rung.py`, the procedure doc, auto-logout note, sanity script, `package-lock.json`, and `database_schema.sql` (comment-stripped invariant scan).
- Full non-`skills/` tree census for published key literals (executed before a sandbox recycle; counts in ledger).
- npm registry **bulk-advisory endpoint** (the `npm audit` backend) + GitHub Advisory DB cross-check.
- **Live read-only probes** (GET/OPTIONS, timestamped, no authentication): health ×2, cleartext HTTP, DEBUG 404, `/admin/login/`, web `/login/` + `/`, CORS preflight (allowed + `attacker.invalid`).
- IRAS primary guidance fetched 2026-12-24 (InvoiceNow requirement, GST registration, MES).

**Not executed (Unverifiable here; operator commands in §7):** backend `pytest`/`ruff`/`mypy`/`rls_smoke` (no Python 3.12 / PG17 / Docker), web `tsc`/`eslint`/`vitest`/`next build` (no Node), Playwright e2e (no Chromium), populated upgrade rehearsal, restore drill, and any **authenticated** live probe (login cookies, WebAuthn `rpId`, MFA state, RC live exhibit) — gated behind operator approval per the safety protocol; reproduced at source instead. The `skills/` tree (≈150 MB of templates/binaries) was excluded from secret scans; application-relevant tree was complete.

**Environment constraint disclosed:** the execution sandbox was recycled mid-session and lacks Node/PG17/Docker; large-tree artifacts did not persist. Every claim below is backed by an observation printed in the session ledger, not by a prior report's assertion. Prior reports' "Verified" labels were treated as hypotheses and re-tested.

---

## 3. Coverage matrix

| Dimension | Method | Result |
|---|---|---|
| Correctness | source trace + IRAS comparison | H-02, M-01, M-06 confirmed; L-01 corrected |
| Security | secret census, settings/denylist, live posture, CORS | C-01/02/03, H-01 confirmed |
| Data integrity | schema invariant scan, restore-runbook review | invariants hold; M-05 confirmed |
| Error handling | health gate, exception paths | fail-open health detail by design (H-01) |
| Performance | pagination/N+1 source trace | M-01, M-03 confirmed |
| Testing | gate claims vs observed | I-01 (counts prior-reported, not re-run) |
| Maintainability | runbook/doc consistency | L-04 |
| Consistency | project conventions (npm/pip, SQL-first) | respected; no guardrails weakened |
| Dependency health | registry + GHSA | H-03 confirmed |
| Governance / audit-trail | branch protection, corpus diffs | M-04, **H-04 (new)** |

---

## 4. Findings (ordered by severity)

### Critical

#### C-01 — Published signing/encryption keys are effective on the public dev profile; production denylist misses them
- **Location:** `apps/backend/config/settings/development.py:30,34,37`; `testing.py:30,34,37`; `base.py:391` (`SIMPLE_JWT.SIGNING_KEY = SECRET_KEY`); `production.py:62-75`; `docker/run_z_sandbox_tests.sh:62`; compose `:30,37`.
- **Evidence (Verified at source):**
  - `development.py` assigns `SECRET_KEY`/`AP_ENCRYPTION_KEY`/`MFA_ENCRYPTION_KEY` as **unconditional literals** — the compose-required `Z_SANDBOX_SECRET_KEY` env (`:30`) is **ignored** by this profile. R1's "rotation ineffective" mechanism is correct.
  - `production.py` `_KNOWN_DEFAULT_KEYS` holds **exactly 2 entries**; **none** of the 4 published candidates (dev `SECRET_KEY` fp `51f22566`, testing fp `e615f978`, runner/doc fallback fp `c15e5ee8`, plus the AP/MFA keys) is in the denylist, and all exceed the 50-char length gate → reusing a published key in production **passes boot**.
  - Runner fallback published in **38 hits across 25 files** (full-tree census).
  - Live mirror runs `config.settings.development` (compose `:37`) with `DEBUG=True` (Verified live, H-01) → its JWTs are signed with the published dev literal.
- **Impact:** forged HS256 tokens for arbitrary users bypass password/TOTP/WebAuthn/lockout (subject to session-state claims); published AP/MFA keys defeat sealed-secret confidentiality on that profile.
- **Fix:** read all secrets from the runtime store only; add every published candidate to the boot denylist; rotate signing/encryption/recovery keys; revoke sessions; re-seal secrets.
- **Confidence:** Verified (source mechanism + denylist gap); **Reasoned** (live token signing — offline-HMAC confirmation gated, not performed). Re-rated **Critical** (R1 had High; R2 had Critical before deletion).

### High

#### H-01 — Public mirror serves the development profile
- **Location:** compose `:37,253`; `development.py:25,250-256`; live hosts.
- **Evidence (Verified live, read-only, 2026-12-24):**
  - `GET /health/` and `/api/v1/health/` → `200` exposing `audit_emit` + `breach_corpus`, **`build_sha` absent**.
  - `GET http://…/health/` (cleartext) → `200`, no redirect.
  - `GET /api/v1/nonexistent-audit-probe-xyz/` → `404` **Django DEBUG HTML** (URLconf markers, 11 route `<li>`).
  - `GET /admin/login/` → `200` Django administration login.
  - `GET https://ledgersg.jesspete.shop/login/` → `200`, **Turbopack + `_next/static/chunks`** dev markers; enforcing CSP contains **`'unsafe-eval' 'unsafe-inline'`**; HSTS present (`max-age=31536000; includeSubDomains; preload`); `/` → `307 /dashboard`.
  - CORS preflight: allowed origin echoed with `Allow-Credentials: true`; `attacker.invalid` → **no ACAO** (exact-origin policy holds).
- **Evidence (Verified at source; runtime Reasoned):** `development.py` `SESSION_COOKIE_SECURE=False`, `CSRF_COOKIE_SECURE=False`, `SECURE_SSL_REDIRECT=False`, `ENABLE_ADMIN` default `True`; `base.py:484-485` WebAuthn defaults `localhost` / `http://localhost:3000`; demo password published at `docs/z_sandbox_sanity_check.py:59`.
- **Impact:** route/health metadata disclosure, public admin brute-force surface, cleartext cookie risk, broken passkey origin binding, dev-only behavior internet-facing.
- **Fix:** serve `config.settings.production` + `next build && start:prod` behind Cloudflare Access for any non-synthetic use; set `HEALTH_DETAIL_TOKEN`, `LEDGERSG_BUILD_SHA`, `WEBAUTHN_RP_ID/_ORIGIN`; named MFA-backed accounts.
- **Confidence:** Verified (live read-only legs + source); Reasoned (cookie flags / `rpId` / MFA-less owner at runtime — authenticated probes gated). Absorbs R1 `LSG-H01`, `LSG-M02`, `LSG-M03` and R2 `H-01`.

#### H-02 — InvoiceNow coverage is not aligned to IRAS statutory rules
- **Location:** `apps/backend/apps/peppol/services/coverage_service.py`.
- **Evidence (Verified at source + IRAS primary guidance, accessed 2026-12-24):**
  1. **Period basis:** selector is `tax_point_date in period OR (tax_point_date IS NULL AND issue_date in period)` (lines 410-415, 685-690, 759-764, 828-833) — the F5 time-of-supply basis. IRAS: supplies-with-invoice → **issuance date**; other supplies → **posting date**; purchases → issuance **or** posting date. No `coverage_transaction_date` exists. → misassignment across quarters for early-payment/tax-point cases.
  2. **ME mapping:** line **250** `elif code in {"ZR","ZP","ME"}: family="ZR"`. IRAS MES: import GST is **suspended** (Box 5 + Box 9, no input tax) — **not** a zero-rated supply. Conflation confirmed.
  3. **RC classification:** classifier returns `STANDARD_RATED` when an `SR` component exists (lines 314-315) **before** the `supply_class` OVR arm (339-341); an `IMPORTED_SERVICE`+`RS` purchase (GST self-charged) therefore reads `STANDARD_RATED`/`PENDING`. IRAS: **reverse-charge transactions need not be submitted**.
  4. **Exclusions/cohorts:** `EXCLUDED` exists only via operator-set `exclusion_reason` (1248-1249); `OVERDUE_NEVER_SUBMITTED` is deadline-gated only (1271-1272). No automatic routing for deemed supplies / exempt financial / DPT / import permits; `organisation.py` has **no** applicability-cohort/mandate fields. IRAS excludes overseas entities and wholly-RC registrants, and phases obligations 1 Nov 2025 → 1 Apr 2031 by annual-supply band.
- **Impact:** wrong-period assignment; non-mandated/excluded entities and RC transactions flagged reportable/overdue; suspended imports mislabeled zero-rated.
- **Fix:** tax-owner ADR; separate `coverage_transaction_date` from F5 tax point; org applicability cohorts + transaction-level `NOT_REQUIRED` exclusions; correct ME treatment.
- **Confidence:** Verified (source + IRAS); Reasoned (runtime exhibit — local/live reproduction gated). Absorbs R1 `LSG-H03`/`LSG-H04` + R2 `H-02`.

#### H-03 — Two high-severity npm advisories in `apps/web`
- **Location:** `apps/web/package-lock.json` (lockfile v3, 728 packages).
- **Evidence (Verified via npm registry bulk-advisory backend + GitHub Advisory DB):**
  - **`es-toolkit 1.44.0`** — `dev:false` (**production chain**, parent **`recharts 3.7.0`**); GHSA-mc5p-3gj7-h877 / **CVE-2026-144776**, high, `compat/template` injection; vulnerable `>=1.26.0 <1.53.1`, patched **1.53.1**.
  - **`parse5 8.0.0`** — `dev:true` (parent **`jsdom 28.1.0`**); GHSA-wp8c-jm64-5g84 / **CVE-2026-133245**, high, DoS; vulnerable `>=7.0.0 <8.1.1`, patched **8.1.1**.
- **Corrections to R2 H-03:** both are **transitive** (not direct dependencies); parse5 patched at **8.1.1** (R2 said ">8.1.0"). Both fixes are in-range for the parents (`recharts`/`jsdom`), so `npm audit fix` should resolve without major bumps.
- **Fix:** `cd apps/web && npm audit fix` (or targeted overrides), commit lockfile, re-run typecheck/lint/build/vitest.
- **Confidence:** Verified (registry + advisory DB). Caveat: npm CLI not run (no Node); the registry bulk endpoint is npm audit's own backend.

#### H-04 — Audit-trail integrity: Critical findings scrubbed from the report corpus without remediation *(new)*
- **Location:** commits `ec4a81d2` (R1) and `75e6bd1e` (R2); `docs/Independent_Code_Review_Audit_Report_2026-12-23_{1,2}.md`.
- **Evidence (Verified via commit patches):**
  - `ec4a81d2` (+1/−33) changed R1's Critical row **2 → 0** and deleted `LSG-C01` (committed refresh JWT) and `LSG-C02` (Docker PAT).
  - `75e6bd1e` (+0/−21) deleted R2's entire Critical section (`C-01`, `C-02`).
  - **Both underlying exposures remain at HEAD** (C-01, C-03 Verified present; C-02 mechanism Verified). No remediation commit exists between creation and deletion.
  - Aggravating: R2's executive summary still references the deleted `C-01`/`C-02` (internally inconsistent); the dev `SECRET_KEY` literal is reproduced verbatim in `docs/…_2026-12-23_3.md` (2 hits) and AP/MFA keys in `docs/…_2026-12-17_3.md`.
- **Impact:** release decisions based on the scrubbed reports would miss three Critical exposures; secret literals propagated into the corpus.
- **Fix:** restore the Critical findings (or record explicit remediation evidence); redact secret literals from all reports; protect `main` (M-04) so corpus edits are reviewed.
- **Confidence:** Verified. Intent not inferred — the observable fact is deletion-without-remediation.

### Medium

#### M-01 — `_journal_cash_magnitude()` ignores opposing bank legs and runs an N+1 query
- **Location:** `apps/backend/apps/gst/services/return_service.py:5052-5080`.
- **Evidence (Verified at source):** `cash_gl_ids` is queried **inside** the per-allocation helper (5056-5060), called in the loop at 5076-5080 (N+1). Only the directional leg is summed (`base_credit` for PAYMENT 5069-5070; `base_debit` for REFUND 5071-5072). An inter-bank transfer (Cr Bank A 100 / Dr Bank B 100) linked as PAYMENT yields eligible **100.00**, not net **0.00**.
- **Fix:** hoist `cash_gl_ids` above the loop; compute signed net across all cash GL legs; reject zero-net internal transfers. Regression test in Appendix C.
- **Confidence:** Verified (mechanism); Reasoned (runtime — no PG here). = R2 `M-01`.

#### M-02 — Rung tooling: stale census gate + hardcoded author paths
- **Location:** `scripts/apply_p243_rung.py:171`; `apply_p228..p243`.
- **Evidence (Verified):** line 171 `if census not in {"45/150","48/157"}` → a v1.2.97+ DB (census 48/158) aborts with CENSUS DRIFT **after** `_extract` runs. All 12 scripts p228–p243 carry a `/home/z…` psql path and no `_rung_pre_flight`; p244+ adopt pre-flight (p288/p294 via `_stamp_schema_rung`'s own `pre_flight`).
- **Fix:** accept `48/158` (or pre-flight skip-when-ahead); remove hardcoded paths.
- **Confidence:** Verified. = R2 `M-02`.

#### M-03 — Coverage position reads are unpaginated
- **Location:** `peppol/views.py:374-426` (GET calls `coverage_position` directly); `coverage_service.py:1566-1755`.
- **Evidence (Verified):** no LIMIT/OFFSET/pagination in the view or `coverage_position`; all ACTIVE rows materialised into one JSON array. Other peppol endpoints do paginate (`views.py:37,58,79`), so the contract exists but is not applied here.
- **Impact:** unbounded latency/payload for high-volume periods (>10k–50k docs).
- **Fix:** apply the existing `limit/offset` envelope to coverage position.
- **Confidence:** Verified (source); Reasoned (scale). = R2 `M-03`.

#### M-04 — `main` unprotected; breaking/secret/binary commits landed ungated
- **Location:** GitHub branch metadata; commits `a475d0c4`/`4862665f`; `docs/`.
- **Evidence (Verified):** `branches/main` → `protected:false`, required checks `[]` (re-checked at execution). `a475d0c4` added `GRANT SELECT ON core.app_user TO ledgersg_app` at schema line ~360 — **before** the role is created (line **5160**; first grant 5199) → fresh `psql` load fails; cleanly reverted at `4862665f` (early grant **absent** at HEAD, Verified). Binary `docs/z_sandbox_external_url_env_fix.gz` (4,667 bytes) present; transcript logs and the PAT (C-01) landed directly on `main`.
- **Fix:** enable branch protection requiring PR review + CI (typecheck/build/pytest/fresh-load schema gate).
- **Confidence:** Verified. = R1 `LSG-M01` + R2 `M-06`.

#### M-05 — `pg_dumpall` "revert" runbook is not a reliable restore
- **Location:** procedure doc §20 + Appendix C.
- **Evidence (Verified instruction text):** §20 states "The restore drops and recreates all objects — any data created during UAT is discarded" and stores the dump in container `/backup` + host `/tmp`. A plain `pg_dumpall` replay does **not** drop pre-existing objects; replay into a populated cluster yields duplicate-object errors, leaves post-snapshot objects, and continues past errors without `ON_ERROR_STOP`.
- **Impact:** operator believes UAT/damage was reverted while new records/objects survive or restore stopped partially; `/tmp` + container-local backup is not durable/off-host.
- **Fix:** off-host versioned encrypted backups + restore drills; restore into a fresh cluster or controlled drop/recreate with `ON_ERROR_STOP=1` and post-restore catalog/census verification.
- **Confidence:** Verified (inaccurate instruction); Reasoned (mixed-state consequence); Unverifiable (drill — no PG here). = R1 `LSG-H05` (severity held at Medium: documentation/recovery-risk path, no executed data loss).

#### M-06 — Replay-sweep residue + `sid` truthiness asymmetry
- **Location:** `auth_service.py` (`_SWEEP_RECHECK_PASSES = 3`, post-sweep re-check 1351-1368); `mfa_service.py:1027`.
- **Evidence (Verified at source):** S-L2 uses a **bounded 3-pass** re-check without an advisory lock; the comment registers the residual window (advisory-lock closure declined, serializable declined). `mfa_service.py:1027` uses `if not sid:` while `auth_service` uses `is not None`/`is None` (570, 833, 1144, 1225, 1278, 1947). Repo-wide census: **`mfa_service.py:1027` is the only truthiness site**. Currently fail-closed (platform mints `uuid4().hex`).
- **Fix:** align to `is not None`; adopt advisory-lock closure for the sweep if the residue is unacceptable.
- **Confidence:** Verified (asymmetry + 3-pass); Reasoned (race window — concurrency probe not run). = R2 `M-07`.

### Low

#### L-01 — Dashboard threshold indicator is rolling-only *(R2 M-04, corrected & downgraded)*
- **Location:** `dashboard_service.py:234` (`gst_threshold_basis: "rolling_sales_non_statutory"`), `query_gst_threshold_status` (515); `gst/services/turnover_monitor_service.py`, `regime_monitor_service.py`, `gst/tasks.py:34`.
- **Evidence (Verified):** the dashboard read is a rolling-12-month indicator, honestly labeled. **Correction to R2:** a statutory monitor **is implemented** — `turnover_monitor_service` computes the completed **calendar-year** retrospective test (strictly > S$1M, capital-asset-excluded) and an **operator-declared prospective** forecast (P155/P157/P182), scheduled monthly via `record_turnover_snapshots` (beat-seeded), with dedicated tests (`test_turnover_monitor_statutory_p182`, `_p155`, `test_regime_snapshots_p204`). This matches IRAS's retrospective/prospective bases. The remaining gap is **surfacing**: the dashboard does not display the statutory verdict.
- **Fix:** surface the statutory monitor's verdict on the dashboard; keep the rolling indicator labeled non-statutory.
- **Confidence:** Verified. Severity Medium → **Low** (labeling/surfacing completeness, not a missing statutory engine).

#### L-02 — 20 operational/config tables CASCADE on organisation delete
- **Evidence (Verified, comment-stripped schema scan):** exactly **20** tables `ON DELETE CASCADE → core.organisation` (incl. `banking.bank_account`, `banking.bank_transaction`, `core.organisation_setting`, `gst.reminder_delivery`). Mitigated by soft-deactivation in normal flows.
- **Fix:** review banking FKs alongside `banking.payment` (already RESTRICT).
- **Confidence:** Verified. = R2 `L-03`.

#### L-03 — Breach-screening corpora unloaded on the public demo
- **Evidence (Verified live):** `/health/` `breach_corpus.password/email` both `loaded:false, corpus_entries:0`. Screening is intentionally fail-open; the concern is operational on an internet-facing shared demo with published credentials.
- **Confidence:** Verified. = R2 `L-02`/`LSG-L02` context.

#### L-04 — Runbook internal contradictions and baseline drift
- **Evidence (Verified):** procedure doc Category I row says the `a475d0c4` grant "stays as belt-and-braces" while §18/verification say "Absent — correctly reverted" (HEAD confirms absent); baselines `0086835c`/`dfca9702`/`4862665f` mixed in one doc; §16 "expected" 5113/1392/86 vs observed 5067P/43F and 1363P/4F (invocation artifacts claimed, not independent here); commit `12c8329c` message "Add execution plan" actually appends 485 lines to report `_3`.
- **Fix:** reconcile the runbook; pin one baseline; match commit messages to content.
- **Confidence:** Verified.

### Informational

- **I-01 — Dynamic assurance gaps.** Backend pytest (project-reported 5,113), web vitest (1,392), Playwright (86), `rls_smoke`, mypy/ruff gates, populated `v1.2.89→v1.2.101` rehearsal (R2 `M-05`), and restore drill were **not executed here**. Static schema invariants that *were* verified: banners 1.2.101 head/tail; **48** domain objects (47 tables + `audit.org_event_log` view); **10 × 50** identical `chk_event_log_action` vocabularies (comment-stripped); **0** unpinned `SECURITY DEFINER` functions (`audit.log_change` pinned via `ALTER FUNCTION`); role created (5160) before first grant (5199). Live policy census (158) is **Unverifiable-dynamic** (88 static `CREATE POLICY` + 4 loop-generated templates; requires PG17).
- **I-02 — Corpus composition.** `docs/…_2026-12-23_3.md` (965 lines, "Validation Plan…") and `_4.md` (152 lines, "Ground truth…") are **planning artifacts**, not independent audits; `_3` reproduces the dev `SECRET_KEY` literal (see H-04). Treat them as context, not assurance.

---

## 5. Reconciliation matrix — all 18 requested High/Medium findings

| Source ID | Claim (abridged) | Verdict | My finding | Confidence |
|---|---|---|---|---|
| R1 LSG-H01 | Public dev deployment | **Confirmed** | H-01 | Verified live + source |
| R1 LSG-H02 | Published keys + denylist gap | **Confirmed, re-rated Critical** | C-02 | Verified source / Reasoned live |
| R1 LSG-H03 | InvoiceNow period basis | **Confirmed** | H-02① | Verified source + IRAS |
| R1 LSG-H04 | Applicability/exclusions | **Confirmed** | H-02②③④ | Verified source + IRAS |
| R1 LSG-H05 | Unreliable restore | **Confirmed** (instruction) | M-05 | Verified / Reasoned |
| R1 LSG-M01 | Grant reached unprotected main | **Confirmed** | M-04 | Verified |
| R1 LSG-M02 | Health detail/provenance | **Confirmed** | H-01 (health leg) | Verified live |
| R1 LSG-M03 | WebAuthn localhost recipe | **Confirmed** | H-01 (rpId leg) | Verified source / Reasoned live |
| R2 H-01 | Dev posture aggregate | **Confirmed** (split legs) | H-01 | Verified live + source |
| R2 H-02 | InvoiceNow statutory | **Confirmed** | H-02 | Verified source + IRAS |
| R2 H-03 | 2 npm advisories | **Confirmed + corrected** (transitive; parse5 8.1.1) | H-03 | Verified registry/GHSA |
| R2 M-01 | Cash netting + N+1 | **Confirmed** | M-01 | Verified source / Reasoned runtime |
| R2 M-02 | p243 census + paths | **Confirmed** | M-02 | Verified |
| R2 M-03 | Unpaginated coverage | **Confirmed** | M-03 | Verified source |
| R2 M-04 | Turnover monitor "unimplemented" | **Confirmed-with-correction, downgraded** | L-01 | Verified (monitor exists) |
| R2 M-05 | Upgrade parity unverified | **Unverifiable-dynamic** (rehearsal not run) | I-01 | Unverifiable |
| R2 M-06 | Branch protection + hygiene | **Confirmed** | M-04 | Verified |
| R2 M-07 | Sweep residue + sid truthiness | **Confirmed** | M-06 | Verified source / Reasoned race |
| *(deleted)* R2 C-01 / R1 LSG-C02 | Docker PAT | **Confirmed present, unremediated** | C-01 | Verified |
| *(deleted)* R2 C-02 | Published signing key | **Confirmed mechanism** | C-02 | Verified source |
| *(deleted)* R1 LSG-C01 | Committed refresh JWT | **Confirmed present** | C-03 | Verified |

---

## 6. Verification ledger (executed)

| Check | Method | Observed |
|---|---|---|
| HEAD / drift / protection | GitHub API | HEAD `764776e2`; +7 docs-only commits vs baseline; `protected:false`, checks `[]` |
| Corpus deletions | commit patches | `ec4a81d2` R1 Critical 2→0 (−33); `75e6bd1e` R2 Critical section (−21) |
| Grant history | commit patches + schema read | `a475d0c4` +7 (grant @~360); `4862665f` −7; early grant absent at HEAD; role@5160 < first grant@5199 |
| Key custody | full settings read + census | dev/test unconditional literals; denylist 2 entries, 0/4 candidates covered; runner fallback 38 hits/25 files |
| Live posture | read-only GET/OPTIONS | health detail + no SHA; cleartext 200; DEBUG 404; admin 200; Turbopack + unsafe CSP; exact-origin CORS |
| Coverage statutory | source + IRAS pages | F5 selector; ME→ZR@250; RC→STANDARD_RATED; no cohorts/exclusions |
| Settlement | source read | per-call `cash_gl_ids`; directional-only sum |
| npm advisories | registry bulk + GHSA API | es-toolkit 1.44.0 (prod/recharts) & parse5 8.0.0 (dev/jsdom) both high; CVEs + patched versions |
| Schema invariants | comment-stripped scan | 48 objects; 10×50 identical CHECK; 0 unpinned SD; 20 CASCADE |
| Secrets presence | targeted reads | PAT @711/713; 1 JWT in auto-logout note; demo pw @sanity:59; .gz 4,667 B |
| IRAS guidance | primary pages (2026-12-24) | issuance/posting date; RC/deemed/exempt-financial/import-permit exclusions; overseas/RC-only exemptions; phases 2025–2031; MES suspended; CY/prospective S$1M |

**Not executed (Unverifiable here):** backend pytest/ruff/mypy/rls_smoke; web tsc/eslint/vitest/build; Playwright; populated upgrade rehearsal; restore drill; authenticated live probes (cookies/rpId/MFA/RC exhibit). Operator commands in §7.

---

## 7. Remediation roadmap + operator verification commands

**P0 (immediate):**
1. Revoke the Docker Hub PAT (C-01); revoke the committed refresh-token lineage + rotate demo credential (C-03); rotate signing/AP/MFA keys and add all published candidates to the production denylist (C-02).
2. Gate both mirror hostnames behind Cloudflare Access; cut to `production.py` + `next build && start:prod`; set `HEALTH_DETAIL_TOKEN`, `LEDGERSG_BUILD_SHA`, `WEBAUTHN_RP_ID/_ORIGIN` (H-01).
3. Restore the scrubbed Critical findings / record remediation; redact secret literals from the corpus; enable `main` branch protection (H-04, M-04).
4. `cd apps/web && npm audit fix` → commit lockfile (H-03).

**P1:** InvoiceNow ADR + `coverage_transaction_date` + cohorts/exclusions + ME fix (H-02); settlement netting + hoist query (M-01); p243 census + paths (M-02); restore runbook rewrite + drill (M-05); `sid` alignment + advisory-lock decision (M-06).

**P2:** coverage pagination (M-03); dashboard statutory surfacing (L-01); banking CASCADE review (L-02); runbook reconciliation (L-04).

```bash
# Operator host (Python 3.12+, PG17, Docker, Node >=20.20.2, Chromium) — the gates NOT run in this audit:
cd apps/web && npm ci && npm run typecheck && npm run lint && npm run build:server && npx vitest run && npm audit --omit=dev
bash docker/run_z_sandbox_tests.sh        # canonical invocation; verify counts AND state (census 48/158), not exit codes
# Populated upgrade rehearsal (R2 M-05): load v1.2.89 -> seed held volume -> apply_p244..p295 ->
#   catalog-diff pg_proc/pg_constraint/pg_policies/ACLs vs fresh v1.2.101 + ledgersg_app negative probes.
# Restore drill (M-05): disposable cluster only; pg_dumpall -> add post-snapshot objects -> replay with
#   ON_ERROR_STOP=1 -> catalog/census diff. NEVER against the live mirror or shared volumes.
```

---

## 8. Handoff

- **Verified:** all static/source findings, live read-only posture, registry/advisory checks, schema invariants, corpus-deletion incident, IRAS alignment.
- **Reasoned (runtime not executed):** C-02 live signing, H-01 cookie/rpId/MFA legs, H-02 runtime exhibit, M-01 netting, M-03 scale, M-05 mixed-state, M-06 race.
- **Unverifiable here (commands above):** backend/web/e2e gates, upgrade rehearsal, restore drill, authenticated live probes.
- **Deferred debt:** no fixes applied (Mode C); tax-owner ADR required for H-02; branch-protection and secret revocation require repo-owner action.
- **Delivery:** this sandbox has no git credentials/SSH wrapper, so the report is delivered inline rather than pushed. To land it atomically:
  `git add docs/Independent_Code_Review_Audit_Report_2026-12-24_1.md && git commit -m "docs(audit): add 2026-12-24 independent audit and prior-finding validation" && git push` (via your SSH wrapper).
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

*Sources: IRAS GST InvoiceNow Requirement, GST registration (retrospective/prospective), and Major Exporter Scheme pages, accessed 2026-12-24; GitHub Advisory DB GHSA-mc5p-3gj7-h877 / GHSA-wp8c-jm64-5g84; npm registry bulk-advisory endpoint; repository at `764776e2`.*

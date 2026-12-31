# REMEDIATION PLAN — 2026-12-31 — P339 (session 683)

**Baseline:** `main` @ `411c3271` (the P338 push `2b280a0a` + the owner's
`docs/session_682.md` log). **Prior plan:** `docs/REMEDIATION_PLAN_2026-12-31_P338.md`.
**Schema rung:** unchanged this wave — **v1.2.109 holds** (the rung-dependent
register items wait for v1.2.110; see §1 Wave F).

**The wave's purpose.** P338 audited and fixed the P337 code, but its OWN fix
wave was never audited as a whole. P339 is the **P338-code audit wave + the
un-dispositioned report rows**: audit `a2e1d1bc..2b280a0a` with fresh eyes,
fix what validates test-first, give every row of the six independent reports
(2026-12-29_5 … 2026-12-31_1) a recorded disposition, and re-establish the
baseline on measured numbers — one complete suite run on the untouched tree
BEFORE any edit, and one on the final tree.

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (act only on
outcome feedback — none arrived); Django 6.1 the standing skip; the
z_sandbox dev/demo mirror warnings ignored BY DESIGN (`ledgersg.jesspete.shop`
/ `ledgersg-api.jesspete.shop` are the intentional dev/demo mirror — the
dev env settings are NOT changed); `skills/` excluded from code checking,
testing and compilation.

## §0 Validation ledger (what was claimed vs what the tree shows)

| Row | Claim (source) | Validated at source / by execution | Disposition |
|---|---|---|---|
| The P338 fix wave is correct | its touched families pass (161) and each fix was mutation-checked, but no fresh-eyes review of the whole changeset (`a2e1d1bc..2b280a0a`: 20 files, +678/−84) | **Wave B** — a fresh audit (backend; web + Docker); validated findings fixed with TDD |
| Mobile navigation works; no Tailwind v4 bug (P338's verdict) | re-verified on THIS tree with the Playwright `mobile-nav` project + a live viewport probe + a fresh `p339_*` screenshot set | **A3** |
| The six reports' rows are all dispositioned | NOT TRUE — eleven rows carry no recorded disposition in P336/P337/P338 (by ID or keyword): 12-31_1 GST-03/04/05/09/10/11, MFA-03/06/09, DOC-01; 12-30_4 L-03, L-07 | **Wave C** — each re-validated at source below and dispositioned |
| GST-11 (12-31_1 LOW) | `period_lock.py` says the application layer "NEVER" sets the override GUC / "never app-set" — but `return_service.py` sets the pair with a ticket (the P314 amend seam's statutory reversal, disarmed at block end); `gst-engine.ts:8` cites a "Django ComplianceEngine" that exists nowhere; the "dead import" is gone (ruff F401 clean) | **C1** — the two comments corrected (comment-only; no behaviour change) |
| MFA-03 (12-31_1 MED) | `core.totp_device` SELECT policy is `current_user_id() = user_id` (RLS enabled + FORCED); `mfa_reseal_devices` and `mfa_unlock_totp_device` query it with NO tenant context → under `ledgersg_app` the reseal reports "live devices: 0" and exits 0 | **C2** — the two commands run their reads AND writes under a per-user context (`app.current_user_id` only; the UPDATE policy also demands `current_org_id() IS NULL`); RED under `SET LOCAL ROLE ledgersg_app` |
| MFA-09 (12-31_1 LOW) | `STEP_UP_STAMPED_SCOPES == STEP_UP_SCOPES` is BY DESIGN (P218: the stamped set EQUALS the registry, pinned by the p218 gate) — the always-false disjunct is the pinned contract, not a defect; `FORECAST_KEY` IS defined twice in `org_policy_service.py` (lines 60 and 510) | **C3** — the duplicate constant removed; the registry equality recorded as by-design |
| MFA-06 (12-31_1 LOW) | the unauthenticated passwordless begin supersedes the live challenge (P185 serialization) — an email-knowing attacker can force a restart inside the 120 s window; bounded by the per-IP enrolment rate limit; no credential exposure, no lockout (the victim re-begins) | **REGISTERED** — the P185 one-live-challenge invariant is the stronger property; widening it is a design decision |
| GST-03 / GST-09 / GST-10 (12-31_1 MED) | the snapshot-hash scope; override cross-field sanity ("myTax rejection needs confirmation"); the 8%→9% rate re-resolution on a tax-point move (a boundary no future document can cross) | **REGISTERED — tax-owner rulings** (no IRAS primary source retrievable) |
| GST-04 / GST-05 (12-31_1 MED, maintainability) | `override_divergence` is NOT dead — the declaration block is live and P318-pinned (`tests/gst/test_override_divergence_p318.py`); the 1,403-line `file_return` and the eight-place compute population are real | **REGISTERED** — the compute-population consolidation rides the v1.2.110 SQL-twin parity work |
| DOC-01 (12-31_1 LOW) | NOT REPRODUCED — both demo-password truths are documented side by side (`docker/env_settings_explained.md:173`), and the `_refresh_cookie.py` docstring describes the unset-default host-only posture and the `SESSION_HINT_COOKIE_DOMAIN` knob accurately | **Corrected disposition** — no change |
| L-07 (12-30_4 LOW) + the live audit | `npm audit` TODAY: **1 high (js-yaml 4.0.0–4.3.2, uncontrolled resource consumption) + 2 moderate (minimatch, @isaacs/nonrecursive-glob-match)**, all dev-only (prod exposure 0); AGENTS.md's "npm audit 0 high" cell has drifted | **C5** — fixed through the package manager (never a hand-edited lockfile); the web gates re-run; the cell re-pinned truthfully |
| L-03 (12-30_4 LOW) | the rung-history checksum is apply-file provenance by design (P335's explicit classification) | **REGISTERED** (design limitation; a catalog fingerprint belongs to the parity report) |
| M-07 / M-08 (12-30_4) | the populated-upgrade baseline; `main` branch protection | **REGISTERED** (P335 §0; the branch protection is owner-side) |
| DEP-01/02/05/06/07/08 (12-31_1) | the dev/demo mirror posture | **NOT remediation items** (owner instruction) |
| The v1.2.110 rung | `RECOVERY_CODES_REGENERATED` + the outbox notice kind; the outbox CHECK's `NOT VALID` + `VALIDATE` shape; the `compute_f5_return` twin parity | **REGISTERED** — a dedicated wave (the version-pin family, the drill chain and the ledger seed move together) |

## §1 The validated register → waves (execution order)

### Wave A — baseline truth

| Item | What | Evidence |
|---|---|---|
| A1 | One complete canonical backend run on the UNMODIFIED tree before any edit — 20 failed / 5968 passed, classified to ONE root cause and fixed test-first (the credential seam) | the run's summary line + the seam gate |
| A2 | The web gates measured on the unmodified tree: `npx vitest run`, `npx tsc --noEmit`, `npm run lint`, `npx playwright test --list` | exact counts |
| A3 | The mobile navigation verified live (the Playwright `mobile-nav` project; a viewport probe at 320/375/390/412/767/768/1280; the Tailwind v4 compiled-CSS evidence) with `docs/screenshots/p339_*` | the pass/fail table + the images |
| A4 | `.env.example` (backend + web) re-checked against the code | the sweep's zero-drift line |

### Wave B — the fresh audit of the P338 code

| Item | What | Evidence |
|---|---|---|
| B1 | Backend audit of `git diff a2e1d1bc..2b280a0a` — Critical 0 / High 0 / Medium 0 / Low 5 / Informational 3; all eight P338 claims verified (the pay seam matches Django 6.0.11's own `get_or_create` template; the schema diff is comments-only) | the audit report |
| B2 | Web + Docker audit of the same range — Critical 0 / High 0 / Medium 0 / Low 3 / Informational 3 (the drawer's a11y contract passes live in full; the vitest/Playwright configs sound) | the audit report |
| B3 | Every VALIDATED finding fixed test-first (RED → GREEN → mutation check): backend F1/F2 (the atomic lint's remaining write shapes + the two pre-existing depth-walk defects), F3/F4 (the restore preflight's `LIKE` wildcard + stdout/stderr handling), F5 (the compactor's dropped TLS options → `Redis.from_url`), F8 (the pay seam's idempotency check ignores allocation status → `status="POSTED"`); web L1 (the P338 frame-relative assertion was vacuous for its own regression → a frame comparison that kills a wait-until-visible mutant), L2 (the z-sandbox runner header's stale figures). Non-reproducing: L3 (the pre-hydration login wipe — 12/12 probes kept the values under an 8× CPU throttle; a dev-server recompile artifact) | §2 |

### Wave C — the un-dispositioned report rows (re-validated, then fixed test-first)

| Item | Row | Disposition at P339 |
|---|---|---|
| C1 | GST-11 | the `period_lock.py` + `gst-engine.ts` comments corrected |
| C2 | MFA-03 | the two MFA management commands under a per-user context; RED under the app role |
| C3 | MFA-09 | the duplicate `FORECAST_KEY` removed |
| C5 | L-07 + the live npm audit | `npm audit` had drifted to 1 high + 2 moderate (js-yaml, minimatch, @isaacs/nonrecursive-glob-match — all dev-only, prod exposure 0); `npm update` of the three packages (lockfile-only, 4 entries, `package.json` untouched) → 0 vulnerabilities |

### Wave D — documentation, Docker and config alignment

| Item | What |
|---|---|
| D1 | `docs/DEPLOYMENT.md` — the fresh-host walk re-validated against this session's own rebuild (git clone → PG → Redis → venv → node_modules → both databases → daemons) |
| D2 | `API_CLI_Usage_Guide.md` — a 3.125.0 entry for this wave's API-visible changes (if any) |
| D3 | `docs/ledgersg_poster.html` — the wave labels, figures and plan links |
| D4 | `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` — §3e: this session's own walk (the `/home/z/my-project` bind-mount finding, the Redis-before-API ordering, the symlink trap) |
| D5 | Both Docker families re-validated statically (`bash -n`, YAML load, `py_compile`, the health self-test); the dev/demo mirror settings untouched |
| D6 | The vitest / Playwright configs reviewed (B2) |
| D7 | `CHANGELOG.md` 3.160.0, the version cells, `docs/session_683.md`, `worklog.md`, this plan into `docs/` |
| D8 | The corpus re-pin to the OBSERVED counts; `README.md`, `AGENTS.md`, `CLAUDE.md` aligned |
| D9 | `apps/backend/.env.example` + `apps/web/.env.example` verified against the code (zero drift — no new variable this wave); shipped unchanged |

### Registered (not this wave)

| Item | Why |
|---|---|
| The v1.2.110 rung | a dedicated wave |
| A live boot of the contained Docker stack | no Docker daemon in this sandbox; the command is recorded for the owner |
| The F7-owed indicator | a product decision |
| The tax-owner rulings (GST-03/09/10, H-03/H-04/H-05) | no IRAS primary source retrievable |
| The z-mirror rebuild; Django 6.1; the dev/demo mirror posture | owner-side / by instruction |

## §2 Execution status and gates (close-out)

| Item | Status | Evidence |
|---|---|---|
| A1 the complete run on the UNMODIFIED tree | DONE (classified) | two runs: **20 failed, 5968 passed** (515.9 s / 527.9 s) — ONE invocation-environment class in three shapes; fixed test-first: `tests/_pg_seams.owner_env/owner_password/owner_user`, every pass-through site routed, the dual-tolerant psql seam everywhere; the standing gate `test_pg_credential_seam_p339.py` (17 rows — two AST walks, the seam's controls, two live child-pytest proofs); GREEN under `PGPASSWORD` = the app password / unset / wrong; the skill's recipe corrected (§3d + §3e) |
| A2 web gates | DONE | vitest 1554 / 195 files (294 s); tsc exit 0; eslint exit 0; npm audit 0 (was 1 high + 2 moderate — C5) |
| A3 mobile navigation | DONE | works; no Tailwind v4 bug — Playwright mobile-nav 19/19; 164/164 live checks at 320/375/390/412/767 (+768/1280); compiled-CSS evidence; eleven screenshots `docs/screenshots/p339_*` |
| A4 env examples | DONE | zero drift (backend 47 reads / 49 keys; web 1 / 2) — shipped unchanged |
| B1 backend audit | DONE | Critical 0 / High 0 / Medium 0 / Low 5 / Informational 3; all eight P338 claims verified |
| B2 web + Docker audit | DONE | Critical 0 / High 0 / Medium 0 / Low 3 / Informational 3 |
| B3 the audit fixes | DONE (test-first, mutation-checked) | the atomic lint's remaining write shapes + the two depth-walk defects (`try` handlers; an atomic `with` under an `if`) + the narrow DB-error-handler rule its new reach surfaced; the restore preflight's `strpos` + identifier-only discovery + the rc-branched abort message; the compactor's `Redis.from_url` (the TLS options survive; `_sweep_url` keeps the `db=` keyword authoritative); the pay seam's `POSTED`-only seam-key check (45/45 across both pay-seam families); the P338 frame-relative focus assertion → a click-frame comparison that kills a wait-until-visible mutant + a `finally` restore; the z-sandbox runner header. NOT REPRODUCED: L3 (12/12 probes kept the login values under an 8× CPU throttle — a dev-server recompile artifact) |
| C1 GST-11 | DONE | the `period_lock.py` docstring's two "never app-set" sentences corrected (the P314 amend seam is the one application setter); `gst-engine.ts` names the real server engine |
| C2 MFA-03 | DONE | `common.tenant_context.user_context()` (the user GUC alone; the prior value restored on the normal exit path); both commands' reads AND writes under it; the discovery keeps the one-query path for a role RLS bypasses; RED under `SET LOCAL ROLE ledgersg_app` → GREEN 7 rows; the bypass-path mutant reproduces `live devices: 0` |
| C3 MFA-09 | DONE | the duplicate `FORECAST_KEY` removed; the scope-registry equality recorded as by design (P218) |
| C5 L-07 + the live npm audit | DONE | `npm update js-yaml minimatch @isaacs/nonrecursive-glob-match` — lockfile-only (4 entries), `package.json` untouched; prod exposure 0 → 0 vulnerabilities |
| D1–D9 docs/Docker/config | DONE | DEPLOYMENT.md (the P339 re-walk note; §7's credential note); the API guide 3.125.0; AGENTS/CLAUDE/README Docker notes; the skill §3e + the recipe correction; both Docker families re-validated statically (`bash -n` ×6, YAML ×2, `py_compile`, the health checker's `--self-test` PASS); the orchestrator's `test` lane documented as inheriting the seam; the poster; `.env.example` unchanged |
| The corpus re-pin | DONE | the manifest P339/session_683 — backend **6039** (MOVES, +51 = 24 this wave's own rows + 27 the audit fixes), web 1554 (+0; 195 files), e2e 94 (+0; 22 always + 72 gated), badge 7687, mypy tests 3425; CHANGELOG 3.160.0; AGENTS/PAD 3.160.0; ledgersg_SKILL 2.110.0; CLAUDE 2.221.0; the corpus family **99 passed** |
| The complete run on the FINAL tree | **DONE — OBSERVED** | run A (pre-re-pin): 3 failed (the AGENTS header placeholders) / 6036 passed; **run B (the exact final tree): 6039 passed, 0 failed, 0 skipped — exit 0 (548.7 s)** |
| The remaining gates on the final tree | DONE | ruff ×2 clean; the mypy ratchets 0/0 (product) + 3425/3425 (tests); the atomic-error lint clean (47 modules); e2e **94/94** through the canonical runner (6.0 m; the corpus-armed pair — a direct `E2E_API_URL` invocation answers 93 + 1 by-design skip) |

### Registered (not this wave — carried forward)

The v1.2.110 rung; a live boot of the contained Docker stack; the F7-owed indicator; the tax-owner rulings (GST-03/09/10, H-03/H-04/H-05); MFA-06; GST-04/05 (the compute-population consolidation); L-03; M-07/M-08; the z-mirror rebuild, Django 6.1 and the dev/demo mirror posture (owner-side / by instruction).

## §3 Standing rows (unchanged unless re-classified above)

Carried verbatim from P338 §3.

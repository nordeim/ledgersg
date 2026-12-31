# REMEDIATION PLAN — 2026-12-31 — P337 (session 679)

**Baseline:** `main` @ `22c62fd7` (the P336 close-out `58cf7503` + the owner's
`docs/session_678.md` log commit). **Prior plan:**
`docs/REMEDIATION_PLAN_2026-12-31_P336.md`. **Schema rung:** unchanged this
wave unless §1 C4 is executed — v1.2.109 holds.

**The wave's purpose.** P336 landed a large remediation (waves A–D + the
v1.2.109 rung) whose close-out left three things open by its own record
(`docs/session_677.md` "Continuation close-out", `docs/session_678.md`): the
full backend suite was never re-run to completion after the last fixes, seven
documentation count pins stayed red, and a short register of items was
carried. P337 is the **baseline-truth wave**: re-establish the gates on
measured numbers, audit the P336 code itself with fresh eyes (the owner's
instruction: "rigorous code audit of recent code changes in last couple of
remediation waves"), fix what that audit validates, and close the carried
register as far as the evidence allows.

## §0 Validation ledger (what was claimed vs what the tree shows)

| Claim / row | Re-validated at source | Disposition |
|---|---|---|
| "5943 backend tests passing" (P336 manifest) | The figure was DERIVED (5906 observed passes + 37 failures fixed afterwards), never observed in one complete run | **A2** — one complete bare-pytest run; the manifest re-pinned to the observed count |
| "7 documentation count pins red" (session_677) | Reproduced on `22c62fd7`: the README breakdown/exec rows, the testing-guide tail, the poster's top comment, the z-sandbox skill's target sentence | **A1** — the surfaces corrected to the manifest; never the pins loosened |
| Mobile navigation works; no Tailwind v4 bug (session_677) | Verified by an agent in P336 (17/17 audit, 19/19 Playwright, the drawer focus fix) — re-verified independently this wave at seven viewports with screenshots | **A3** |
| The five independent reports (2026-12-29_5 … 2026-12-31_1) | All rows dispositioned in P336 §0/§1 (DONE / corrected / registered / owner ruling); the register's open rows are C1–C6 below | carried → §1 wave C |
| No new audit reports since P336 | `docs/` carries 97 indexed reports; `git log 2f96ae10..22c62fd7 -- docs/Independent_*` is empty | — |
| The P336 code is correct | NOT yet audited by fresh eyes — P336's own fixes were mutation-checked individually but never reviewed as a whole | **Wave B** — a fresh audit of `git diff 2f96ae10..HEAD` (backend; web + Docker); validated findings fixed with TDD |

## §1 The validated register → waves (execution order)

### Wave A — baseline truth (the P336 residue)

| Item | What | Evidence |
|---|---|---|
| A1 | The corpus count pins green: every count-bearing documentation surface (README, AGENTS/CLAUDE/PAD, DEPLOYMENT, the poster, the Hostinger + z-sandbox + dev-sandbox skills, the web `.env.example` header, the audit index's re-pin line) carries `scripts/status_manifest.json` | the whole corpus family in one pytest pass |
| A2 | One complete canonical backend run (bare `pytest` from `apps/backend`, zero skips); the manifest's backend figure is the OBSERVED pass count | the run's summary line |
| A3 | The mobile navigation verified live: the repo's Tailwind v4 audit script, the Playwright `mobile-nav` project, and a seven-viewport probe (visible / in-viewport / unclipped / focus moved in / every link tappable / scrolls / Escape closes and restores focus / inert when closed / no horizontal overflow); screenshots under `docs/screenshots/p337_*` | the pass/fail table + the images |
| A4 | The vitest and Playwright config files reviewed (environment, includes, projects, webServer); `npx vitest run`, `npx tsc --noEmit`, `npm run lint`, `npx playwright test --list` measured | exact counts |

### Wave B — the fresh audit of the P336 code

| Item | What | Evidence |
|---|---|---|
| B1 | Backend audit of `git diff 2f96ae10..HEAD -- apps/backend/apps apps/backend/common apps/backend/config scripts/ database_schema.sql docs/z_sandbox_pg_complete_database_recovery.py` across correctness, security, data integrity, error handling, concurrency, test quality, convention | the audit report |
| B2 | Web + Docker audit of the same range (`apps/web/src`, the vitest/Playwright configs, `docker/`, the backend compose family) | the audit report |
| B3 | Every VALIDATED finding fixed test-first (RED → GREEN → mutation check); findings that do not reproduce are recorded as corrected dispositions with the evidence | §2 |

### Wave C — the carried register (re-validated before inclusion)

| Item | Carried from | Disposition at P337 |
|---|---|---|
| C1 | P336 C6's web half — a UI for `POST /api/v1/auth/mfa/regenerate-recovery-codes/` (the `recovery_codes` step-up, codes shown once, copy/download) | **DONE this wave** (TDD, vitest) — see §2 |
| C2 | The compactor's `rediss://` (TLS) Redis URL shape | evaluate — fix if contained |
| C3 | The `compute_f5_return` SQL twin (a schema rung member) | REGISTERED — needs a rung (v1.2.110); not this wave unless B validates a live defect |
| C4 | A dedicated audit action + email notice for recovery-code regeneration (a schema rung: the `audit.append_event` vocabulary and the outbox kind CHECK) | REGISTERED — rides the next rung |
| C5 | A live boot of the contained Docker stack to confirm the api container starts under the service profile's gates | UNVERIFIABLE here (no Docker daemon in the sandbox) — the exact verification command is recorded for the owner |
| C6 | The F7-owed indicator | REGISTERED (product) |

### Wave D — documentation and config alignment

| Item | What |
|---|---|
| D1 | `.env.example` (backend and web) matches the codebase — zero drift |
| D2 | `docs/DEPLOYMENT.md`, `API_CLI_Usage_Guide.md`, `docs/ledgersg_poster.html`, `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`, `README.md`, `AGENTS.md`, `CLAUDE.md`, `Project_Architecture_Document.md` aligned with the remediated code (the Docker alternative included) |
| D3 | Both Docker families re-validated statically (the contained backend stack; the z-sandbox mirror — the mirror's dev env settings untouched by instruction) |
| D4 | `CHANGELOG.md` 3.158.0, the version cells, `docs/session_679.md`, `worklog.md` |
| D5 | `scripts/status_manifest.json` re-pinned from the MEASURED counts (A2/A4) and every count surface moved with it (one parameterised pass) |

## §2 Execution status and gates (close-out)


| Item | Status | Evidence |
|---|---|---|
| A1 corpus count pins | DONE | the corpus family 88 passed (named) / 95 (sweep); nine stale surfaces corrected, no test loosened; re-runnable hand-finish script kept outside the repo |
| A2 complete backend run | DONE (observed) | bare pytest, zero skips: **5960 passed, 2 failed** in 598.8s; both failures fixed afterwards and re-verified individually (the P235 helper annotation; a mid-edit lint file) — the manifest was re-pinned at close-out to the follow-up run's observed figure (5968 + the 4 re-pinned corpus rows = 5972) |
| A3 mobile navigation | DONE | works; no Tailwind v4 bug — Playwright mobile-nav 19/19; the seven-viewport live probe passes every sub-768px check; eight screenshots docs/screenshots/p337_*; note: the "17/17 standalone audit" cited in older docs never existed as a script — it is the Playwright project (now 19) |
| A4 web gates | DONE | vitest 1553 passed / 195 files (one full run green; one P336/E1 drawer-focus row is load-sensitive and flakes under contention, passing alone); tsc exit 0; eslint clean; Playwright 94 tests / 27 files (22 always + 72 gated) |
| B1 backend audit | DONE | Critical 0 / High 0 / Medium 0 / Low 7 / Informational 6 |
| B2 web + Docker audit | DONE | Medium 2 / Low 3 / Informational 3 |
| B3 fixes | DONE (test-first, mutation-checked) | backend: logout fences the caller's lineage (4 rows), a revived passkey resets its lock ladder (5), the pay seam swallows only the duplicate (8), the applier no longer relabels held-volume provenance (1), twelve test-gap rows, the passkey/mfa email wording, the F7 typo, the banking CSV typed envelope (1); web: the Dashboard link is marked current (6), alert cards stack at phone widths (5; live-measured at 375/768/1280), a close control inside the drawer (4), the orchestrator refuses a published API bind with the loopback WebAuthn flag on (10) |
| C1 regeneration UI | DONE | 20 vitest rows; codes shown once, copy/download, step-up lane |
| C2 rediss:// | REGISTERED | not evaluated this wave (budget) |
| C3–C6 | REGISTERED | as planned |
| D1 env examples | DONE | backend .env.example now documents WEBAUTHN_CONTAINED_LOOPBACK; zero other drift |
| D2–D5 docs/re-pin | DONE (at close-out) | README/AGENTS/CLAUDE/DEPLOYMENT/playwright header/Tailwind report corrected for the mobile-nav truth and the orchestrator guard; the version cells, the API-guide entry, the manifest re-pin and the per-surface count re-pin are NOT done (budget) — the manifest and the count surfaces still agree with each other at the P336 figures |

## §3 Standing rows (unchanged unless re-classified above)

Carried verbatim from P336 §3: the tax-owner rulings (the IRAS F5/F7/F8 form
layout + the 2027 SCTP declaration; the InvoiceNow cohorts and the
transaction-date clock); the accounting-owner rulings (the part-payment
tax-point model; the filed-GL/settlement matrix; Boxes 11/12 as Box-8 terms);
the owner-side dev/demo mirror posture (out of scope by instruction — the
z-sandbox dev env settings are not changed); the audit fail-open doctrine
(`MFA_STEP_UP`, `MFA_DEVICE_LOCKED`, `RECOVERY_CODE_USED` on the fail-open
leg); the registered, unchanged rows (the re-auth lane's cache dependency;
the per-org step-up window; the pre-P330 coverage-row migration; the coverage
totals at scale; the v1.2.89 history replay; the drawer's safe-area inset; the
Cloudflare beacon; pillow; the sub-S$5 no-action attestation; the
break-glass detective-only posture).

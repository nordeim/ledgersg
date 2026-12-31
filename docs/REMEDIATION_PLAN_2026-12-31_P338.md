# REMEDIATION PLAN — 2026-12-31 — P338 (session 681)

**Baseline:** `main` @ `ce918757` (the P337 push `a2e1d1bc` + the owner's
`docs/session_680.md` log). **Prior plan:** `docs/REMEDIATION_PLAN_2026-12-31_P337.md`.
**Schema rung:** unchanged this wave — **v1.2.109 holds** (the rung-dependent
register items C3/C4/I6 wait for v1.2.110).

**The wave's purpose.** P337 audited and fixed the P336 code, but its OWN fix
wave was never audited as a whole, and its close-out carried a register:
the manifest's backend figure (5972) is derived, not observed on the final
tree; five no-rung robustness items; the rung-dependent items; the
product/daemon-bound items. P338 is the **P337-code audit wave + the no-rung
register**: audit `22c62fd7..a2e1d1bc` with fresh eyes, fix what validates
test-first, close the no-rung register, and end with one complete suite run
on the exact final tree so the manifest figure is OBSERVED, not derived.

## §0 Validation ledger (what was claimed vs what the tree shows)

| Claim / row | Re-validated at source | Disposition |
|---|---|---|
| "5972 backend tests passing" (the P337 manifest) | Derived: the observed 5968 + 4 re-pinned corpus rows; no complete run on the final pushed tree | **A2** — one complete bare-pytest run on THIS wave's final tree; the manifest re-pinned to that observed count |
| The P337 fix wave is correct | Its 572 targeted family tests pass and each fix was mutation-checked individually, but no fresh-eyes review of the whole changeset | **Wave B** — a fresh audit of `22c62fd7..a2e1d1bc` (backend; web + Docker); validated findings fixed with TDD |
| The mobile navigation works; no Tailwind v4 bug (P337's verdict, the standing screenshots) | Verified at P337 (Playwright 19/19; the live probe; 8 screenshots) — re-verified on the current tree with a fresh screenshot set | **A3** |
| The no-rung register (P337 §2 "Registered") | Re-validated: the two plain-string error bodies (banking 276, journal 372), the atomic lint's return-create/comprehension blindness, the restore script's re-run-after-abort, the compactor's `rediss://` shape, the load-flaky P336/E1 vitest row | **Wave C** — all five fixed test-first |
| The rung-dependent register | C3 (the `compute_f5_return` SQL twin), C4 (the `RECOVERY_CODES_REGENERATED` audit word + outbox notice kind), I6 (the outbox CHECK's `NOT VALID` shape) all need schema changes | REGISTERED — the v1.2.110 rung (next wave) |
| The daemon/product-bound register | C5 (a live Docker boot — no Docker daemon in this sandbox, re-checked this wave), C6 (the F7-owed indicator, a product decision) | REGISTERED |

## §1 The validated register → waves (execution order)

### Wave A — baseline truth

| Item | What | Evidence |
|---|---|---|
| A1 | The corpus count pins green on the P338 tree at close-out (the figures move with the wave's own added tests) | the corpus family in one pytest pass |
| A2 | One complete canonical backend run (bare `pytest`, zero skips) on the FINAL tree — the observed count, not a derivation | the run's summary line |
| A3 | The mobile navigation re-verified live (the Playwright project, the eight-viewport probe, the P337 defects re-checked: the Dashboard marker, the alert cards, the close control) with the `p338_*` screenshot set | the pass/fail table + the images |
| A4 | The web gates measured: vitest, tsc, eslint, `playwright test --list` | exact counts |

### Wave B — the fresh audit of the P337 code

| Item | What | Evidence |
|---|---|---|
| B1 | Backend audit of `git diff 22c62fd7..a2e1d1bc` (the logout lineage fence, the passkey revival reset, the pay seam's narrow suppression, the applier's relabel move, the test-gap rows, the emails, the banking envelope) | the audit report |
| B2 | Web + Docker audit of the same range (shell.tsx's route normalisation + close control, the alert-card layout, the mfa-card regeneration lane, the orchestrator's published-API guard) | the audit report |
| B3 | Every VALIDATED finding fixed test-first (RED → GREEN → mutation check); non-reproducing findings recorded as corrected dispositions with evidence | §2 |

### Wave C — the no-rung register (re-validated, then fixed test-first)

| Item | Carried from | Disposition at P338 |
|---|---|---|
| C1 | The two plain-string `error` bodies: `apps/banking/views.py` ~276 (the deprecated payment-create refusal) and `apps/journal/views.py` ~372 (a validation-result body) | **DONE this wave** — the typed envelope with `details`, HTTP-pinned |
| C2 | The compactor's `rediss://` (TLS) Redis URL shape (`scripts/compact_demo_substrate.py`) | **DONE this wave** — the sweep derives TLS endpoints from the URL (a live TLS Redis if the sandbox can run one; otherwise unit-pinned) |
| C3 | The atomic lint's blindness: `return Model.objects.create(...)` and writes inside comprehensions (`scripts/atomic_error_lint_p159.py`) | **DONE this wave** — the walk reads both shapes; the live tree stays clean |
| C4 | The restore script's re-run after an abort: `QUARANTINE_NAMES` is empty on a second run, so the quarantine pair is left for a manual drop (`docs/z_sandbox_pg_complete_database_recovery.py`) | **DONE this wave** — the re-run discovers the `*_quarantine_*` pair by pattern and reports/drops it honestly |
| C5 | The load-flaky P336/E1 vitest row (the drawer focus re-request: "expected 2 to be 1" under CPU contention, passes alone) | **DONE this wave** — the frame-relative assertion per the audit's diagnosis (the row's meaning kept, the flake gone) |

### Registered (not this wave)

| Item | Why |
|---|---|
| The v1.2.110 rung: C3-old (the `compute_f5_return` SQL twin), C4-old (`RECOVERY_CODES_REGENERATED` + the outbox notice kind), I6 (the outbox CHECK's `NOT VALID` + `VALIDATE` shape) | schema changes — one rung, next wave |
| A live boot of the contained Docker stack | no Docker daemon in this sandbox (re-checked at P338); the exact command is recorded for the owner |
| The F7-owed indicator | a product decision |
| The applier's fresh-boot relabel (the mirror image of the P337 L5 fix) | the rung family's own registered row |

### Wave D — documentation and config alignment

| Item | What |
|---|---|
| D1 | `.env.example` (backend + web) re-checked against the code — zero drift |
| D2 | The corpus re-pin to the OBSERVED counts (A2/A4): the manifest, README, AGENTS/CLAUDE/PAD, DEPLOYMENT, the poster, the skills, the runner's expect lines — one parameterised pass + the hand-finish script |
| D3 | `CHANGELOG.md` 3.159.0, the version cells, the API guide's 3.124.0 entry, `docs/session_681.md`, `worklog.md`, this plan's §2 |

## §2 Execution status and gates

| Item | Status | Evidence |
|---|---|---|
| A1 corpus count pins | DONE | the corpus family **105 passed, 0 failed** on the final tree |
| A2 the complete run, observed | DONE | run 1 caught a damaged shared test DB (see the incident below); run 2 on the repaired DB: **5986 passed, 2 failed**; both failures fixed at source (the API-guide entry's two documented paths corrected — the pin caught a real error; the session pointer closed with the re-pin); run 3 on the exact final tree: **5988 passed, 0 failed, 0 skipped** — the manifest figure is OBSERVED, not derived (run 3's first attempt was killed mid-run by the sandbox's 6-hour process reaper taking PostgreSQL down; restarted and re-run to green) |
| A3 mobile navigation | DONE | works; no Tailwind v4 bug — Playwright mobile-nav 19/19 (56.4s); the eight-viewport live probe passes every check; the P337 defects re-verified live with measurements (the Dashboard marker, the alert cards' zero text/action intersection at 375/768, the close control); eight screenshots docs/screenshots/p338_* |
| A4 web gates | DONE | vitest 1554 / 195 files; tsc exit 0; eslint clean; Playwright 94 (75 chromium + 19 mobile-nav) |
| B1 backend audit | DONE | Critical 0 / High 0 / Medium 0 / Low 1 / Informational 2; the manifest's 5972 verified by collection as a side effect |
| B2 web + Docker audit | DONE | High 1 (the flaky row — diagnosed with an instrumented proof) / Low 1 / Informational 4 |
| B3 fixes | DONE (test-first, mutation-checked) | the pay seam's canonical handler-outside-atomic shape (a raw-SQL RED row reproducing the audit's exact 500); the rung (f) prose scoped to the whole-file load; the applier docstring census; the flaky P336/E1 row frame-relative (3× green under tsc contention, was 20/20 failing solo); the close-control index over-pin dropped; the route prefix match given a segment boundary (+1 row) |
| C1 the two envelopes | DONE | banking `payment_create_deprecated` (the hint moved into details); journal additive — `valid` stays, `error` typed (`entry_needs_two_lines`); nothing read the plain string (grepped tests/web/guide) |
| C2 rediss:// | DONE | the endpoint tuple carries the scheme; the client builds with ssl=(scheme == "rediss"); TLS live check not possible (no redis-server/docker in this sandbox) — unit rows carry it, flagged |
| C3 the lint walk | DONE | return-creates and comprehension writes read; the live tree stays 47 modules clean |
| C4 the restore re-run | DONE | a preflight step discovers orphaned *_quarantine_* databases and aborts fail-closed, naming each as a rollback copy with both remedies |
| D1 env examples | DONE | zero drift (backend 49/49) |
| D2 the re-pin | DONE | the manifest (backend 5988, web 1554/195, e2e 94 = 22 + 72, badge 7636, mypy 3425, wave P338, session_681) + every count surface; the corpus family 105 passed |

### The run-1 incident (recorded for the register)

Run 1 errored 246 times with `NotNullViolation: django_content_type.name` — the shared test DB carried a stray Django-native 4-column `django_content_type` (and only 1 recorded migration row) left by the P338 backend audit's disclosed probe incident: its crashed `--ds` probe ran an interrupted migrate, and the schema-file repair's `CREATE TABLE IF NOT EXISTS` silently skipped the stray table. The skill documents this exact class (§ "Never run manage.py test… If that ever happens, DROP the stray table and reload"). The repair: the test database was dropped and rebuilt from the schema file (02-test-db.sh's own first-boot path), verified by the census gate + four previously-erroring families (49 passed) before run 2. The dev database was never touched.


## §3 Standing rows (unchanged unless re-classified above)

Carried verbatim from P337 §3: the tax-owner rulings (the IRAS F5/F7/F8 form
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
break-glass detective-only posture; the snapshot trigger's honest scope —
snapshot-only writes).

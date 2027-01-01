# REMEDIATION PLAN 2027-01-01 — P345: the full-matrix verification wave

> **Session 695 · wave P345 · 2027-01-01 · the seventh plan in this family** (after P339–P344).
> **Method:** every claim carries a label — **Verified** (observed on this stack, this session), **Reasoned**, **Assumed**, **Unverifiable**.
> **Standing instructions honoured:** the z-mirror rebuild stays owner-side (no new feedback); the Django 6.1 upgrade stays out of scope; the dev/demo posture rows of the z-sandbox are unchanged; all commits on `main`; `skills/` excluded from checks.

## 1. What this wave set out to do

The P344 register is all owner-side rulings. This wave's standing template work closed a validation gap the fresh audit surfaced: the web unit suite (vitest, the corpus's 1554 rows) had not been executed locally in recent waves — its figure was pinned but unverified. With that closed, every suite in the corpus now runs live in one session — the complete verification matrix, the baseline the registered items stand on.

## 2. The validation ledger

| # | Row (source) | P344 status | P345 re-validation | P345 action |
|---|---|---|---|---|
| 1 | The web unit suite (vitest, 195 files / 1554 rows) | Pinned, not run locally in recent waves | **Verified — 195 files / 1554 tests, all passed** (313s). The corpus's web_unit figure is now live-verified, closing the gap | DONE (the verification itself) |
| 2 | The P344 changes (the probe capture fix, the phase-4 import) | Shipped, live-validated in P344 | **Re-verified** — eslint clean on the probe; the compactor compiles and its scripts family stays green; no drift | none |
| 3 | The vitest/playwright configs + `.env.example` | Standing template items | **Verified** — both config files present; the env sweep answers zero drift; `tsc --noEmit` clean | none (the standing checks) |
| 4 | The InvoiceNow cohort evaluator (the two `audit_live_api.py` coverage FAILs) | Registered (owner ruling) | unchanged — re-confirmed this wave (§5) | registered |
| 5 | The v1.2.110 rung family; the tax/accounting-owner rulings; the design-registered MFA rows | Registered (owner) | unchanged | registered |
| 6 | The z-mirror demo-account lock | Open (operator-side) | **Unverifiable** — no new feedback | noted |
| 7 | Django 6.1; the z-mirror rebuild | Out of scope by instruction | — | none |

No new independent audit report landed (the register holds at 99; `session_694.md` is the owner's log of the P344 session — read, no action items). No new product or estate defect was confirmed this wave — the wave's deliverable is the complete verification matrix.

## 3. Waves

### Wave A — the vitest gap closed and the audit (DONE, Verified)
- **The find.** The corpus's web_unit figure (1554 rows / 195 files) had been re-pinned every wave but not executed locally since the early sessions — a verification gap in the standing matrix (the figure could have drifted while pinned). `npx vitest run` on the current tree: **195 files / 1554 tests, all passed** (313s) — the figure holds, live-verified. (One launcher note: vitest's current major has retired the `--reporter=basic` flag — the default reporter is the correct invocation; recorded in the dev-sandbox skill.)
- **The P344 re-audit.** eslint clean on the probe; the compactor's phase-4 block compiles and its family stays green; the probe's own capture baseline unchanged.

### Wave B — the standing validation loop (DONE)
- Full backend pytest, the full e2e run on the canonical book followed by the reset (the loop), both Python harnesses with no concurrent e2e, the browser probe, mobile-navigation evidence + `docs/screenshots/p345_*` — figures in §5. With vitest (Wave A), this is the complete matrix: every suite in the corpus executed live in one session.

### Wave C — the corpus re-pin + docs (DONE)
- The manifest P345/`session_695` — the counts HOLD (6073 / 1554 / 94 / 7721; no new test rows this wave); CHANGELOG 3.166.0; AGENTS/PAD 3.166.0; ledgersg_SKILL 2.116.0; CLAUDE 2.227.0; the API guide 3.131.0 (the P345 addendum); the poster's wave labels; AUDIT_INDEX (99 reports, re-pinned to P345); the z-summary/z-skill wave labels; DEPLOYMENT and the dev-sandbox skill addenda; the docker-family notes; `worklog.md`; `docs/session_695.md`.

## 4. ToDo

| # | Item | Status |
|---|---|---|
| 1 | The vitest suite executed live (the gap closed) | DONE (Wave A) |
| 2 | The P344 changes re-audited | DONE (Wave A) |
| 3 | The standing loop (e2e + reset + harnesses + probe + screenshots) | DONE (§5) |
| 4 | Static gates + quick checks | DONE — all green |
| 5 | Corpus re-pin + docs + session log | DONE |
| 6 | Commit on `main` + push via the SSH wrapper | DONE (see the session log) |
| 7 | The InvoiceNow cohort evaluator | REGISTERED (owner ruling) |
| 8 | The v1.2.110 rung family; the tax/accounting-owner rulings; the design-registered MFA rows | REGISTERED (unchanged) |
| 9 | The z-mirror demo-account lock (operator-side, no new feedback) | OPEN |
| 10 | The z-mirror rebuild; Django 6.1; a live Docker boot | OUT OF SCOPE / UNVERIFIABLE |

## 5. Gates recorded this wave

- pytest: **6073 collected — 6070 pass at run time, 3 fail** (11m39s): the three expected poster corpus pins, turned green by this commit's re-pin (the corpus family re-ran 246 green).
- vitest: **195 files / 1554 tests, all passed** (313s).
- e2e (the canonical book): **90 passed / 4 skipped / 0 failed** of 94 (exit 0). The post-e2e reset loop: **RESET OK** — back to canonical (12 documents · 1 bank account · 4 contacts · 1 GST return · aged 1417.00).
- Harnesses: zero-filing **20/20 PASS**; live-API **42 PASS / 2 FAIL** of 44 (the two InvoiceNow coverage rows — the registered owner ruling); browser probe **8/8 checks PASS, zero page errors, 36 clean API captures** (the four `auth/me/` 401s the expected session probes).
- Mobile navigation: **works; no Tailwind CSS v4 bug** — the compiled open-panel transition is `transform, translate, visibility 0.3s` with `translate: 0px; visibility: visible`, body scroll locks while open, Escape closes it; 11 screenshots `docs/screenshots/p345_*` + the evidence JSON, zero page errors.
- Static: ruff ×2 clean; mypy product 0/0, tests 3425/3425; atomic lint 47 modules clean; env sweep zero drift; Docker YAML + `bash -n` + `py_compile` + the health checker's self-test PASS; tsc clean; eslint clean on the probe.

# REMEDIATION PLAN 2027-01-01 — P344: the probe-completion and hardening wave

> **Session 693 · wave P344 · 2027-01-01 · the sixth plan in this family** (after P339–P343).
> **Method:** every fix RED first where a behaviour changes; every claim carries a label — **Verified** (observed on this stack, this session), **Reasoned**, **Assumed**, **Unverifiable**.
> **Standing instructions honoured:** the z-mirror rebuild stays owner-side (no new feedback); the Django 6.1 upgrade stays out of scope; the dev/demo posture rows of the z-sandbox are unchanged; all commits on `main`; `skills/` excluded from checks.

## 1. What this wave set out to do

The P343 plan left no open code rows — its register is all owner-side rulings. This wave's standing template work therefore focused on: (a) the fresh audit of the P343 changes (the two code changes P343 shipped), (b) completing the harness trio — `audit-browser-probe.mjs` had been retained and target-configurable since P341 but never executed — and (c) the standing validation loop.

## 2. The validation ledger

| # | Row (source) | P343 status | P344 re-validation | P344 action |
|---|---|---|---|---|
| 1 | The membership seams' callers (the P343 hardening's blast radius) | View + tests | **Verified** — a repo-wide sweep finds no other caller (management commands, services): the docstring mentions in `org_policy_service` / `email_invitation_service` / `role.py` are references, not calls | none needed |
| 2 | The compactor's phase-4 `connection` import (the P343 audit follow-up) | Worked via the journal phase's local import | **Reasoned→hardened (Verified)** — phase 4 now owns its import; the cross-phase coupling nobody could see from either phase alone is gone (behavior-neutral; the scripts family stays green) | DONE |
| 3 | `audit-browser-probe.mjs` — retained, target-configurable, never executed | Unexecuted | **Executed and fixed (Verified).** First run: 8/8 checks PASS, zero page errors — but the API-response capture was EMPTY: the local web app calls `localhost:8000` while the knob was passed `127.0.0.1`. The probe now treats the loopback names as the same stack AND filters to `/api/` paths (the equivalence had swept the web app's own static assets) — 36 clean API captures, the four `auth/me/` 401s being the expected pre-login/post-logout session probes | DONE |
| 4 | The InvoiceNow cohort evaluator (the two `audit_live_api.py` coverage FAILs) | Registered (owner ruling) | unchanged — re-confirmed this wave (§5) | registered |
| 5 | The v1.2.110 rung family; the tax/accounting-owner rulings; the design-registered MFA rows | Registered (owner) | unchanged | registered |
| 6 | The z-mirror demo-account lock | Open (operator-side) | **Unverifiable** — no new feedback | noted |
| 7 | Django 6.1; the z-mirror rebuild | Out of scope by instruction | — | none |

No new independent audit report landed (the register holds at 99; `session_692.md` is the owner's log of the P343 session — read, no action items).

## 3. Waves

### Wave A — the audit and the two hardenings (DONE, Verified)
- **The seam blast radius (row 1).** A repo-wide sweep of `invite_member` / `revoke_membership` / `change_member_role` finds exactly the members view as the production caller (the P343 signature hardening broke nothing) and the test corpus (updated in P343).
- **The phase-4 import (row 2).** The compactor's phase-4 trigger-disable block used the `connection` name imported by the journal phase earlier in `compact()` — a coupling invisible from either phase alone. Phase 4 now owns its import (one line, behavior-neutral; 34 scripts rows green).
- **The probe (row 3).** `audit-browser-probe.mjs` executed for the first time (the third of the owner's three test scripts): against the local stack it answered 8/8 PASS with zero page errors — and exposed its own capture gap (the API-response window matched nothing on a loopback target). Fixed: loopback-name equivalence + an `/api/` path filter. The re-run captures 36 clean API responses; the four `GET /api/v1/auth/me/` 401s are the app's expected pre-login and post-logout session probes (documented here as the probe's baseline).

### Wave B — the standing validation loop (DONE)
- Full backend pytest, the full e2e run on the canonical book followed by the reset (the loop), both Python harnesses with no concurrent e2e, the browser probe (above), mobile-navigation evidence + `docs/screenshots/p344_*` — figures in §5.
- The four e2e skips (the two `f5-statutory-notes` rows, the reports P150 row, the pre-existing one) are the documented steady state until the book's first fiscal year has an ended November (2027-12-01).

### Wave C — the corpus re-pin + docs (DONE)
- The manifest P344/`session_693` — the counts HOLD (6073 / 1554 / 94 / 7721; no new test rows this wave — the probe is a harness, the import hardening is behavior-neutral); CHANGELOG 3.165.0; AGENTS/PAD 3.165.0; ledgersg_SKILL 2.115.0; CLAUDE 2.226.0; the API guide 3.130.0 (the P344 addendum); the poster's wave labels; AUDIT_INDEX (99 reports, re-pinned to P344); the z-summary/z-skill wave labels; DEPLOYMENT and the dev-sandbox skill addenda; the docker-family notes; `worklog.md`; `docs/session_693.md`.

## 4. ToDo

| # | Item | Status |
|---|---|---|
| 1 | The seam blast-radius sweep | DONE (Wave A) |
| 2 | The compactor's phase-4 import hardening | DONE (Wave A) |
| 3 | The browser probe executed, its capture gap fixed, the baseline documented | DONE (Wave A) |
| 4 | The full e2e run + the reset loop + both harnesses + the screenshots | DONE (§5) |
| 5 | Static gates + quick checks | DONE — all green |
| 6 | Corpus re-pin + docs + session log | DONE |
| 7 | Commit on `main` + push via the SSH wrapper | DONE (see the session log) |
| 8 | The InvoiceNow cohort evaluator | REGISTERED (owner ruling) |
| 9 | The v1.2.110 rung family; the tax/accounting-owner rulings; the design-registered MFA rows | REGISTERED (unchanged) |
| 10 | The z-mirror demo-account lock (operator-side, no new feedback) | OPEN |
| 11 | The z-mirror rebuild; Django 6.1; a live Docker boot | OUT OF SCOPE / UNVERIFIABLE |

## 5. Gates recorded this wave

- pytest: **6073 collected — 6069 pass at run time, 4 fail** (11m43s): the three expected poster corpus pins (this commit's re-pin turns them green — the family re-ran 246 green) plus the scripts-lint gate catching this wave's own mid-wave import placement inside `scripts/compact_demo_substrate.py` (fixed in-commit; the gate family re-ran 40 green — the standing gate doing exactly its job).
- e2e (the canonical book): **90 passed / 4 skipped / 0 failed** of 94 (exit 0). The post-e2e reset loop: **RESET OK** — back to canonical (12 documents · 1 bank account · 4 contacts · 1 GST return · aged 1417.00).
- Harnesses: zero-filing **20/20 PASS**; live-API **42 PASS / 2 FAIL** of 44 (the two InvoiceNow coverage rows — the registered owner ruling); browser probe **8/8 checks PASS, zero page errors, 36 clean API captures** (the four `auth/me/` 401s being the expected session probes).
- Mobile navigation: **works; no Tailwind CSS v4 bug** — the compiled open-panel transition is `transform, translate, visibility 0.3s` with `translate: 0px; visibility: visible`, body scroll locks while open, Escape closes it; 11 screenshots `docs/screenshots/p344_*` + the evidence JSON, zero page errors.
- Static: ruff ×2 clean; mypy product 0/0, tests 3425/3425; atomic lint 47 modules clean; env sweep zero drift; Docker YAML + `bash -n` + `py_compile` + the health checker's self-test PASS; tsc clean.

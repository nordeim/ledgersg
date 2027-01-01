# REMEDIATION PLAN 2027-01-01 — P343: the actor-seam and dependents wave

> **Session 691 · wave P343 · 2027-01-01 · the fifth plan in this family** (after P339, P340, P341 and P342).
> **Method:** every fix RED first; every claim carries a label — **Verified** (observed on this stack, this session), **Reasoned** (inferred from code or doctrine), **Assumed**, **Unverifiable** (not reachable from this sandbox).
> **Standing instructions honoured:** the z-mirror rebuild stays owner-side (no new feedback since the P342 note); the Django 6.1 upgrade stays out of scope; the dev/demo posture rows of the z-sandbox are unchanged; all commits on `main`; `skills/` excluded from checks.

## 1. What this wave set out to do

The P342 plan left one registered code-quality row — the membership services' `actor=None` default (a future non-view caller could silently skip the step-up gate and the P96 hierarchy guard) — and asked the next wave to audit the recent changes rigorously to establish the baseline for the registered items. This wave closed the actor seam test-first and, in the audit of the P342 return-deletion code, found that the deletion phase had never been exercised against the rows it exists to clear: two more guards refused (the append-only settlement ledger and the FILED-return statutory immutability) and one PROTECT dependent was missed entirely. All closed test-first.

## 2. The validation ledger

| # | Row (source) | P342 status | P343 re-validation | P343 action |
|---|---|---|---|---|
| 1 | The `actor=None` step-up shim (the P342-registered Low) | Registered | **Closed (Wave A).** `actor` is keyword-only and REQUIRED on `invite_member` / `revoke_membership` / `change_member_role` — omission is a `TypeError`, never a silent skip; an explicit `actor=None` keeps the modeled system-action shape (5 rows; 23 test call sites made explicit) | DONE |
| 2 | The compactor's stray-return deletion phase (the P342 code, audited fresh) | Shipped, unexercised against its real inputs | **Two defects + one miss found and closed (Wave B).** The P342 rows pinned `collect_fodder` only; driving the REAL `compact()` against a book whose stray returns are FILED with dependents found: (a) `core.RetainedAsset.return_obj` is a THIRD PROTECT FK the census missed; (b) `gst.settlement_allocation` is append-only by `trg_settlement_allocation_append_only` (P239) — the P342 clearing line itself would raise; (c) a FILED stray return is guarded by `trg_gst_return_statutory_immutable` — DELETE refuses. All three closed inside the compactor's own surgical in-transaction trigger-disable doctrine (2 rows: the behavioral deletion proof + the census pin) | DONE |
| 3 | The InvoiceNow cohort evaluator (the two `audit_live_api.py` coverage FAILs) | Registered (owner ruling) | unchanged — a product ruling, not a code defect | registered |
| 4 | The v1.2.110 rung family; the tax/accounting-owner rulings; the design-registered MFA rows | Registered (owner) | unchanged | registered |
| 5 | The z-mirror demo-account lock | Open (operator-side) | **Unverifiable** — no new feedback landed | noted |
| 6 | Django 6.1; the z-mirror rebuild | Out of scope by instruction | — | none |

No new independent audit report landed since P341 (the register holds at 99; `session_690.md` is the owner's log of the P342 session — read, no action items).

## 3. Waves

### Wave A — the actor seam closed (DONE, Verified)
- **The hardening.** `actor` is KEYWORD-ONLY and REQUIRED on all three membership seams. A caller that omits it now gets a `TypeError` at the call site instead of silently skipping the P340 `role_grants` step-up gate AND the P96/A09 hierarchy guard (an Admin could grant the Owner role). An explicit `actor=None` remains the modeled system-action shape — a deliberate, greppable choice at the call site.
- **The rows (RED first).** `tests/security/test_membership_actor_required_p343.py` (5): the three TypeError rows (one per seam), the keyword-only pin (a positional actor also refuses), and the explicit-None control (the system-action shape keeps working).
- **The call sites.** 23 test call sites across seven files made explicit (`actor=None` on fixture/plain lanes; the guard-testing files already passed real actors). The production view was already explicit — unchanged.

### Wave B — the return-deletion phase hardened (DONE, Verified)
- **The find.** The P342 return collection was pinned only at `collect_fodder` level; its deletion phase had never met the rows it exists to clear. Driving the REAL `compact()` against a fixture book whose stray returns are FILED and carry dependents surfaced, in order: `RetainedAsset.return_obj` (a third PROTECT FK the census missed), the append-only settlement ledger (a DB trigger — `DELETE never applies`), and the FILED-return statutory immutability (another DB trigger).
- **The census (pinned at source).** The full inbound-FK census of `core.GSTReturn`: `peppol.InvoiceNowCoverageDocument.gst_return` (PROTECT), `core.GSTSettlementAllocation.gst_return` (PROTECT), `core.RetainedAsset.return_obj` (PROTECT), `core.ReminderDelivery.return_obj` (CASCADE), `GSTReturn.source_return` (self, SET_NULL). The census row fails if a fourth PROTECT FK ever appears without a clearing line.
- **The fix.** The deletion phase now clears `RetainedAsset` first, then the coverage rows, then the settlement ledger and the returns themselves — each of the last two inside the compactor's own surgical in-transaction trigger-disable doctrine (disable, delete, re-arm before commit; a failure anywhere rolls the guard back to armed). This tool resets a DEMO substrate, not a statutory ledger — the same doctrine the journal phase has carried since P58/P154.
- **The rows.** `tests/scripts/test_compactor_protect_dependents_p343.py` (2): the behavioral proof (a FILED F8 with a retained asset + a FILED F5 with coverage and settlement evidence — all cleared, exactly the canonical bootstrap F5 survives) and the census pin.

### Wave C — the standing validation pack (DONE)
- Full backend pytest, the full e2e run on the canonical book followed by the reset (the loop — this time the e2e leg mints the FILED returns and settlement rows that exercise Wave B's path live), both Python harnesses with no concurrent e2e, mobile-navigation evidence + `docs/screenshots/p343_*`, the quick checks (vitest/playwright configs, env sweep, Docker statics + the health checker's self-test), and the static gates (ruff ×2, mypy ratchets 0/0 and 3425/3425, atomic lint, tsc + eslint) — figures in §5.
- Corpus re-pin: the manifest P343/`session_691`; CHANGELOG 3.164.0; AGENTS/PAD 3.164.0; ledgersg_SKILL 2.114.0; CLAUDE 2.225.0; the API guide 3.129.0 (the P343 addendum); the poster; AUDIT_INDEX (99 reports — none landed, re-pinned to P343); the z-summary/z-skill wave labels; DEPLOYMENT and the dev-sandbox skill addenda; the docker-family notes; `worklog.md`; `docs/session_691.md`.

## 4. ToDo

| # | Item | Status |
|---|---|---|
| 1 | The actor seam: keyword-only required `actor` on the three membership seams (RED first) | DONE (Wave A, 5 rows) |
| 2 | The 23 test call sites made explicit | DONE (Wave A) |
| 3 | The compactor's return-deletion census: the third PROTECT dependent + the two trigger guards | DONE (Wave B, 2 rows) |
| 4 | The full e2e run + the reset loop on the canonical book (the new path exercised live) | DONE (§5) |
| 5 | The harnesses, the mobile-nav evidence, the screenshots, the quick checks, the static gates | DONE (§5) |
| 6 | Corpus re-pin + docs (plan, session log, CHANGELOG, versions, poster, AUDIT_INDEX, skills, worklog) | DONE |
| 7 | Commit on `main` + push via the SSH wrapper | DONE (see the session log) |
| 8 | The InvoiceNow cohort evaluator (the two harness coverage FAILs) | REGISTERED (owner ruling) |
| 9 | The v1.2.110 rung family; the tax/accounting-owner rulings; the design-registered MFA rows | REGISTERED (unchanged) |
| 10 | The z-mirror demo-account lock (operator-side; no new feedback) | OPEN |
| 11 | The z-mirror rebuild; Django 6.1; a live Docker boot (static only here) | OUT OF SCOPE / UNVERIFIABLE |

## 5. Gates recorded this wave

- pytest: **6073 collected — 6070 pass, 3 fail** (`PGPASSWORD=… .venv/bin/pytest -q -p no:cacheprovider`, 11m39s). The three reds are the expected corpus pins (the poster's provenance line still named P342 at run time — the re-pin in this same commit turns them green; verified after the re-pin below).
- e2e (the canonical book, the canonical identity): **90 passed / 4 skipped / 0 failed** of 94 (exit 0). The post-e2e reset loop: **RESET OK** — the run's FILED return and its payment evidence (the settlement row) cleared through the hardened deletion path live; back to canonical (12 documents · 1 bank account · 4 contacts · 1 GST return · aged 1417.00).
- Harnesses: zero-filing **20/20 PASS** (cleanup `default_restored: true`); live-API **42 PASS / 2 FAIL** of 44 (the two InvoiceNow coverage rows — the registered owner ruling).
- Mobile navigation: **works; no Tailwind CSS v4 bug** — the compiled open-panel transition is `transform, translate, visibility 0.3s` with `translate: 0px; visibility: visible`, body scroll locks while open, Escape closes it; 11 screenshots `docs/screenshots/p343_*` + the evidence JSON, zero page errors.
- Static: ruff `check .` and the `E501,I001,W,N` pass clean; mypy product 0/0, tests 3425/3425 (shrink-only, unchanged); atomic lint 47 modules clean; env sweep zero drift; Docker YAML + `bash -n` + `py_compile` + the health checker's self-test PASS; tsc + eslint clean.

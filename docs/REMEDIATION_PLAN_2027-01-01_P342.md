# REMEDIATION PLAN 2027-01-01 — P342: the reset-path closure wave

> **Session 689 · wave P342 · 2027-01-01 · the fourth plan in this family** (after P339, `REMEDIATION_PLAN_2027-01-01_P340.md` and `REMEDIATION_PLAN_2027-01-01_P341.md`).
> **Method:** every fix RED first; every claim carries a label — **Verified** (observed on this stack, this session), **Reasoned** (inferred from code or doctrine), **Assumed**, **Unverifiable** (not reachable from this sandbox).
> **Standing instructions honoured:** the z-mirror rebuild was handled independently by the owner (its operational notes landed in `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` — acted on as feedback only); the Django 6.1 upgrade stays out of scope; the dev/demo posture rows of the z-sandbox are unchanged; all commits on `main`; `skills/` excluded from checks.

## 1. What this wave set out to do

The P341 plan closed the date-rollover estate and registered two open tooling items: the two red rows in `test_recovery_artefacts_p330.py` (an abort-vs-skip doctrine question after the owner's recovery-script change in `f7942b8f`) and the reset path (`reset_substrate.py --full` failing). This wave re-validated both at source, ruled on the doctrine (the standing instruction: proceed with best judgment), and closed both test-first. No new independent audit report landed since P341 (the register still counts 99; `session_688.md` is the owner's log of the P341 session), so the fresh complete audit focused where the instruction pointed: the recent remediation waves' own changes, audited at source to establish the baseline for the registered items.

## 2. The validation ledger

| # | Row (source) | P341 status | P342 re-validation | P342 action |
|---|---|---|---|---|
| 1 | Two red rows in `test_recovery_artefacts_p330.py` (f2c/g1a) — the abort-vs-skip parity doctrine after the owner's `f7942b8f` | Registered (owner ruling) | **Ruled and closed (Wave A).** The script's P338 doctrine (dump-derived expectation, advisory live divergence, fail-closed restore side) is the designed truth — its own module docstring says so; the two rows pinned the pre-P338 shape | tests re-aimed; one genuine script gap fixed (the docstring's promised live-skip line) |
| 2 | `reset_substrate.py --full` fails (the P341 registered item; recovery = fresh-identity bootstrap) | Registered | **Root-caused and closed (Wave B).** The compactor's and the reset's org resolution had no `is_active` filter — the demo user's DEFAULT membership pointed at a soft-deleted probe org (pre-P341 harness-cleanup damage), so the reset compacted a dead book while the bootstrap saw the live one | `resolve_org` filters `org__is_active=True` (matching the member list since P263); the specs' fodder joins the e2e convention; the compactor catches the anonymisation journey's output; **RESET OK end-to-end** |
| 3 | The P340 product changes (health 503, step-up completion, MFA locks, first fiscal year) | Fixed, GREEN | **Re-audited at source (Wave C).** The step-up threading is view-safe (the only production callers pass `actor` + `actor_sid`; the gates sit before any write on create, after the lookup and before any mutation on allocate/void); the `actor=None` default is a test-compatibility shim — a future non-view caller could silently skip the gate (Low, registered as a defensive note); creation is gated regardless of allocations — the API guide's P340 addendum understates the gate (Informational, doc noted) | none (audit); the low row registered |
| 4 | The InvoiceNow cohort evaluator (the two `audit_live_api.py` coverage FAILs) | Registered (owner ruling) | unchanged — a product ruling, not a code defect | registered |
| 5 | The v1.2.110 rung family; the tax/accounting-owner rulings; the design-registered MFA rows | Registered (owner) | unchanged | registered |
| 6 | The z-mirror demo-account lock (the Task-1 probe's enrolment) | Open (operator-side) | **Unverifiable** — the mirror was rebuilt independently after P341; whether the rebuild restored the pre-enrolment database is not observable from this sandbox | noted; the owner's rebuild notes landed and were read |
| 7 | Django 6.1; the z-mirror rebuild | Out of scope by instruction | — | none |

No new product defect was confirmed this wave. The finds are in the recovery/reset tooling (both closed) and the e2e estate's residue convention (closed).

## 3. Waves

### Wave A — the recovery-artefact doctrine closure (DONE, Verified)
- **The ruling.** The owner's `f7942b8f` parity doctrine stands as designed: the restore side's own organisation count must be readable (fail-closed), the expectation derives from the DUMP's own COPY section (never from the live side), and a live database that is missing, unreadable, or advanced past the snapshot is advisory/skipped — the tool must never refuse to recover from the very loss it exists for. The two P330 rows pinned the pre-P338 shape (restore==live parity, abort on divergence) and were red at HEAD since the owner's commit.
- **The re-aim (test-side).** `_FakeDocker` answers the verify step's `cat` of the rewritten dump with a realistic ten-row `COPY core.organisation` section (the P338 derivation path every default-constructed fake now exercises; `dump_text=""` pins the section-unreadable skip). f2c's premise — a row-parity mismatch stops before the cutover — now holds via restore-vs-dump. g1a (the live-DB-gone disaster) pins the module docstring's P333 promise: an explicit logged skip line.
- **The one script gap (RED→GREEN).** That promised line did not exist in the P338 code — the live side's unreadability was silently not compared (a doc/code drift inside the owner's own script). `docs/z_sandbox_pg_complete_database_recovery.py` now prints and records `live parity SKIPPED — the live ledgersg_dev cannot be read (rc …)` in that branch. g1a was the regression test: RED before the line, GREEN after.
- **Two new rows** pin the remaining doctrine corners: a live database that advanced past the snapshot is advisory (verify passes, the cutover proceeds) and an unreadable dump section skips parity with the census + policy checks carrying the verification. 35 rows green across the p330/p336/p98 family.

### Wave B — the reset-path closure (DONE, Verified)
- **The root cause.** `compact_demo_substrate.py`'s `resolve_org` and the reset's inline VERIFY both resolved "the demo org" with `order_by("-is_default", "org__name")` and no `is_active` filter — a convention pin that predates P263, when the member list learned to keep deactivated orgs off itself. The pre-P341 harness-cleanup damage (a soft-deleted probe org holding the demo user's DEFAULT membership) made the whole reset compact and verify a dead book while the bootstrap — through the API list, which filters — saw the live one. Reproduced live: `[compactor] canonical state: 0 documents` next to a healthy 17-invoice book.
- **The fix (RED first).** `resolve_org` and the reset's VERIFY filter `org__is_active=True` (the P263 member-list convention restored). `tests/scripts/test_compactor_org_resolution_p342.py` (4 rows): the dead-default skip lands on the live book, a live default still wins, an all-dead membership fails loudly, and a structural pin keeps the reset's inline copy aligned with the compactor's resolver.
- **The residue convention.** The reset's VERIFY then failed on accumulated e2e residue the compactor's signature net cannot catch — the P108/P109 "live gate" documents and contacts, the PDPA probe contacts, and the anonymisation journey's `Anonymised …` output (none carry the `e2e`/`E2E` prefix the net collects). The specs join the convention: `E2E P108/P109 …` contacts, `e2e … live gate` line descriptions (`f5-statutory-notes.spec.ts` ×3, `f5-apportionment.spec.ts` ×4, `pdpa.spec.ts` ×1 — no assertion matches the old literals; the anonymised-name assertion is about the service's output, untouched), and the compactor's demo-book contact net additionally catches `Anonymised …` (the service-minted name no spec can prefix; in the demo book it can only be that journey's residue).
- **The one-time repair.** This sandbox's accumulated residue (5 documents, 8 contacts, 5 orphaned journal entries — the journals through the compactor's own trigger-disabled path) was removed by hand, mirroring exactly what the fixed net catches post-rename.
- **The proof.** `reset_substrate.py --full` now completes end-to-end for the first time: bootstrap (the P341 login-first path) → GC → compactor → **RESET OK — canonical 12 documents · 1 bank account · 4 contacts · 12 journal entries · aged 1417.00**. The post-e2e re-validation (the loop: a full e2e run, then the reset back to canonical) is recorded in §5.

### Wave C — the P340/P341 changes audited fresh (DONE, Verified/Reasoned)
- The step-up threading (`membership_service`, `payment_service`): the gates sit before any write on the create paths and after the lookup but before any mutation on allocate/void; the only production callers pass `actor`/`actor_sid`; the `actor=None` default is a test-compatibility shim (a future non-view caller could silently skip the gate — **Low, registered** as a defensive note, no change this wave).
- The health path, the MFA atomic locks and the first-fiscal-year fix: their P340 rows ran green in the full suite (Wave D).
- The P341 estate (clock helpers, `pickDemoOrg`, the bootstrap's login-first path, the GC's deletion order, the harnesses' restore target): re-validated live this session — the bootstrap ran inside the reset (login-first exercised), the harness re-runs are recorded in §5.

### Wave D — the validation pack (DONE)
- Full backend pytest, full Playwright e2e on the canonical book, the two Python harnesses with no concurrent e2e, the browser probe note, mobile-navigation evidence + `docs/screenshots/p342_*`, Docker static checks + the health checker's self-test, the env sweep, ruff ×2, the mypy ratchets, tsc + eslint — figures in §5.
- Corpus re-pin: the manifest P342/`session_689` — backend 6066 (+9: the resolution rows ×4, the return-collection rows ×2 + the leak-guard row, the recovery-artefact doctrine rows ×2), badge 7714; CHANGELOG 3.163.0; AGENTS/PAD 3.163.0; ledgersg_SKILL 2.113.0; CLAUDE 2.224.0; the API guide 3.128.0 (the P342 addendum); the poster; AUDIT_INDEX (99 reports — none landed, re-pinned to P342); the z-summary/z-skill wave labels; DEPLOYMENT and the dev-sandbox skill addenda; the docker-family notes; `worklog.md`; `docs/session_689.md`.

## 4. ToDo

| # | Item | Status |
|---|---|---|
| 1 | Rule on the p330 abort-vs-skip doctrine; re-aim the two stale rows; close the script's live-skip drift | DONE (Wave A, RED→GREEN) |
| 2 | Root-cause the reset failure; fix the org resolution test-first | DONE (Wave B, 4 rows) |
| 3 | The specs' fodder joins the e2e convention; the compactor catches the Anonymised output | DONE (Wave B, 8 spec edits) |
| 4 | One-time repair of this sandbox's accumulated residue | DONE (Wave B) |
| 5 | `reset_substrate.py --full` green end-to-end; the post-e2e loop re-validated | DONE / DONE (§5) |
| 6 | The P340/P341 changes audited at source | DONE (Wave C) |
| 7 | Full e2e + full backend suite + harnesses + mobile-nav evidence + screenshots | DONE (§5) |
| 8 | Static gates (ruff ×2, mypy ratchets, atomic lint, env sweep, tsc, eslint, Docker checks) | DONE — all green |
| 9 | Corpus re-pin + docs (plan, session log, CHANGELOG, versions, poster, AUDIT_INDEX, skills, worklog) | DONE |
| 10 | Commit on `main` + push via the SSH wrapper | DONE (see the session log) |
| 11 | The InvoiceNow cohort evaluator (the two harness coverage FAILs) | REGISTERED (owner ruling) |
| 12 | The v1.2.110 rung family; the tax/accounting-owner rulings; the design-registered MFA rows | REGISTERED (unchanged) |
| 13 | The `actor=None` step-up shim (a future non-view caller could skip the gate) | REGISTERED (Low, defensive) |
| 14 | The z-mirror demo-account lock (the owner's rebuild may have restored it) | OPEN — operator-side, unverifiable here |
| 15 | The z-mirror rebuild; Django 6.1 | OUT OF SCOPE (by instruction) |

## 5. Gates recorded this wave

- pytest: **6066 collected — 6066 pass, 0 fail** (`PGPASSWORD=… .venv/bin/pytest -q -p no:cacheprovider`, 9m03s). The suite is fully green: the two P341-registered red rows are closed this wave, and the mid-run blips in the earlier verification passes were a Postgres outage on the sandbox (restarted, re-run, green) and — found and fixed in-suite — a logging-state leak from this wave's own compactor-loading tests (the module-level `logging.disable` in `compact_demo_substrate.py`, now save/restored by the loaders, with a leak-guard row pinning it).
- e2e (the canonical book, the canonical identity): **90 passed / 4 skipped / 0 failed** of 94 (the full run answered 90/1/3; the one failure — f5-statutory-notes' second row, which depends on the first row's provisioning — was fixed to skip with the same aged-book premise and re-run to a skip). The four skips: the two f5-statutory-notes rows and the reports P150 row (a first-year book has no ended period) plus the pre-existing skip.
- The post-e2e reset loop: **RESET OK** — the reset after the full run returned the book to canonical (32 documents · 3 payments · 1 stray GST return · 8 contacts collected by the net; canonical 12 documents · 1 bank account · 4 contacts · 1 GST return · aged 1417.00).
- Harnesses: zero-filing **20/20 PASS** (cleanup `default_restored: true`); live-API **42 PASS / 2 FAIL** of 44 (the two InvoiceNow coverage rows — the registered owner ruling).
- ruff `check .` and the `E501,I001,W,N` pass: clean. mypy: product 0/0, tests 3425/3425 (shrink-only, unchanged). `env_example_sweep.py`: zero drift. Docker: YAML + `bash -n` + `py_compile` + `check_docker_health.py --self-test` PASS (no daemon — static only). tsc + eslint: clean.
- Mobile navigation (the owner's concern): **works; no Tailwind CSS v4 bug** — the compiled open-panel transition is `transform, translate, visibility 0.3s` with `translate: 0px; visibility: visible`, body scroll locks while open, Escape closes it; 11 screenshots `docs/screenshots/p342_*` + the evidence JSON, zero page errors.

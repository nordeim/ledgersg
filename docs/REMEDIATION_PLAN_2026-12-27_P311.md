# REMEDIATION PLAN 2026-12-27 — P311 (the fresh-eyes baseline + the register's actionable rows)

The wave's input: **no new independent audit reports landed after P310** (the five
2026-12-26 reports are fully remediated at `663a2e06` — re-verified this session
at the register's grain: H-01/C-01/H-02/H-03/M-01/M-02/M-03/M-05/L-01 all landed in
the P310 waves). The P311 inputs are (a) the standing mandate's fresh-eyes channel
over the P310 changeset `663a2e06` (the same channel that produced P310's own
Wave A/B/F material from the P309 changeset), (b) the P310 plan's §3.6
"registered for P311+" rows re-verified at source, and (c) the standing register's
actionable rows re-validated — every row personally re-verified at source this
session (the H-1 guard executed first-hand: it raises; the M-1 skip lanes read at
`return_service.py:2626-2646` + `apportionment_service.py:150-215`; the two
org-FK targets read at `database_schema.sql:1067/1789`; the restore runbook read
at `z_sandbox_db_backup_RESTORE_RUNBOOK.md:14-48`; the 29 hard-coded port sites
censused; the break-glass Textarea read at
`settings/components/break-glass-card.tsx:147-152`).

## §0 The verified findings (the fresh-eyes verdicts at HEAD)

| # | Finding (source-verified) | Verdict | Disposition |
|---|---|---|---|
| **H-1** `scripts/apply_p310_rung.py`'s twin-source guard **aborts on every invocation** — `_RUNG_DDL` carries the NOTICE split over two adjacent SQL string literals (`:59-61`) while the schema file's §13 v1.2.102 block carries it as ONE literal (`database_schema.sql:13996`); the guard's normalization only reconciles the ASCII-hyphen/em-dash difference, never the literal split. **Executed first-hand: GUARD-RAISES at HEAD** (the rung applier is dead-on-arrival for existing databases — the exact migration path it exists for; the rung landed on both live DBs during P310 by the pre-guard DDL path, so the live DBs are NOT stale — the SCRIPT is). | **Confirmed (executed)** | **Wave A** |
| **M-1** the filing seam's apportionment posting is **silently skipped in reachable lanes**: the posting runs AFTER `gst_return.save()` (`return_service.py:2614→2626`), is dated `timezone.localdate()` (`apportionment_service.py:205-207`), and rides `assert_not_gst_locked` — so (1) early filing (today inside the return's own period: the just-saved FILED row covers today) refuses, (2) out-of-order filing (a later FILED period covers today) refuses, (3) no open fiscal period for today refuses, (4) the degenerate pool returns `None` with no log at all (`apportionment_service.py:167-173`) — all four swallowed by the `except Exception` (`:2634-2646`) → Box 7 carries the apportioned figure with NO 1600 re-class, only a server log (nothing for the operator). The module's own doc-code contradiction: "the GL note rides the return's own notes below" — no note is written. | **Confirmed (read at source; lanes traced)** | **Wave B** |
| **L-2** the swallow can itself kill the filing for DB-level failures: no savepoint around the posting inside the outer atomic — a DB error outside `create_entry`'s internal atomic (the pool cursor, the exists probe) poisons the outer transaction → the subsequent `build_coverage_ledger` raises `TransactionManagementError` → the whole filing 500s. | **Confirmed (read at source)** | **Wave B** |
| **L-1** `_get_empty_dashboard()`/`_get_degraded_dashboard()` lack `bills_overdue` (`dashboard_service.py:261-291`) while the healthy payload carries it (`:216`) and the web zod schema REQUIRES it (`dashboard.ts:70`) — a type-contract lie on the degraded shape. | **Confirmed (read at source)** | **Wave D** |
| **L-3** `_field_error_summary` leaves the list-of-dicts nested shape (`{"lines": [{"unit_price": ["msg"]}]}`) falling to the generic "Validation failed" toast (`common/exceptions.py:349-378` — no branch walks `value[0]` as a dict). No repr leak (P310's goal holds); a completeness gap only. | **Confirmed (read at source)** | **Wave D** |
| **I-1..I-5** the fresh-eyes informational set: the dead `sid` re-fetch (`authentication.py:179-182`), the "63-char" prose (actually 64 — denylist byte-exact, prose-only), no `assertNumQueries` pin on the budget-neutral claim, `mint_refresh`'s missing fallback arm (tests-only), the alert-vs-count status-list asymmetry (`dashboard_service.py:596-603` vs `:736-743`). | Confirmed | **Wave D (the assertNumQueries pin; the rest registered prose/cosmetic)** |
| **M-04 (r4)** the restore runbook **drops both databases first** (`z_sandbox_db_backup_RESTORE_RUNBOOK.md:20-21`), replays with **no `ON_ERROR_STOP`** (`:22`), and re-adds ~18 pytest-residue FKs `NOT VALID` (`:41-48`). | **Confirmed (read at source)** | **Wave D** |
| **L-03 (r4)** 29 hard-coded `port=5432` literals across 17 test files (only host+bin seamed via `tests/_pg_seams.py`); the p294 PATH site assumes psql is not in `/usr/bin` (`test_rung_v1_2_100_p294.py:242` — false on stock images). | **Confirmed (censused)** | **Wave D** |
| **L-05 (r4)** the unlabeled Settings form control IDENTIFIED: the break-glass Textarea (`settings/components/break-glass-card.tsx:147-152`) — placeholder-only, no label/aria-label/id; every other Settings control is labeled. | **Confirmed (read at source)** | **Wave D** |
| **loose isdigit()** 4 sites: `peppol/serializers.py:52`, `peppol/models.py:280`, `coa/serializers.py:126` + `:171` — Unicode digits (Arabic-Indic, superscripts) pass `isdigit()` and store verbatim (legal_entity_id → Storecove; account codes). The version-family sites are already hardened (`base.py:868`). | **Confirmed (read at source)** | **Wave D** |
| **parse-guard lane** `test_no_unseamed_host_literals_pr4.py:261-270` catches `SyntaxError` only — a non-UTF-8 tests file raises `UnicodeDecodeError` (a ValueError) from `read_text` and crashes the gate run. | **Confirmed (read at source)** | **Wave D** |
| **M-03 (r1-3)** populated multi-rung upgrade parity is not a gate: `schema_parity_check.py` is fresh-vs-live only; CI loads fresh only; no populated v1.2.89→v1.2.102 replay drill exists. | **Confirmed (read at source)** | **Wave E** |
| **org-FK family (23_5 L-03)** the census HOLDS: exactly 20 CASCADE of 43 org FKs at HEAD. journal.entry itself is already RESTRICT (P286); `gst.threshold_snapshot` (`:1067`) and `banking.bank_transaction` (`:1789`) — the statutory-evidence class — still CASCADE. | **Confirmed (read at source)** | **Wave C** |
| journal.entry org-FK RESTRICT (R5-L-01) + the gst_payable label (R5-L-03) | **Already-fixed** (P286 RESTRICT; P286/P287 unfiled-liability label + tests) | **Obsolete — dropped** |
| **A2** status-blind membership (`return_service.py:5269-5273`) | Confirmed — **ruling-bound** (the register's own disposition: a DRAFT return IS an unfiled statutory return; status-blind is the honest default) | **Stays REGISTERED** |
| **t3** the e111 stub's header coupling (`test_e111_rung_drift_p301.py:61-85` — the stub tuple re-aims at every rung bump) | Confirmed — the mechanical decoupling (derive the stub row from the schema file's own `Version:` header) | **Wave D (stretch)** |
| **rule 4's shape narrowness** (the AST gate's setdefault matcher) | Confirmed standing — the widening lanes (Subscript-assign form, keyword `default=` form) | **Stays REGISTERED** (the gate's change surface stays minimal this wave; the fix shape is documented at the register) |

The mirror dev-status family stays IGNORED by design (the z_sandbox dev/demo
environment per the owner's standing instruction); the owner-side rows (branch
protection, credential rotation, session revocation) stay registered owner-side;
the tax-owner ruling family, FIN-01, OPS-01, BCRS, Django 6.1 (the standing skip),
and z-mirror (owner-side) stay registered untouched.

## §1 The waves (TDD RED-first)

### Wave A — the rung appliers' own truth (H-1)

`apply_p310_rung.py`'s `_RUNG_DDL` NOTICE joins into the single-literal form
(the schema file's own §13 block byte-for-byte modulo the guard's documented
hyphen normalization) — the twin-source guard then PASSES at HEAD. The guard
sweep: every `scripts/apply_p*_rung.py` guard in the chain executed at HEAD (the
same class anywhere else surfaces now — the chain is the Wave E drill's own
spine). TDD: `tests/security/test_rung_applier_guards_p311.py` — RED at HEAD
(the p310 guard raises), GREEN after the literal join; the family row asserts
every guard in the chain imports + passes against the schema file (no DB
dependency — the guards are pure file comparisons).

### Wave B — the apportionment posting's honest lanes (M-1 + L-2)

The posting restructure at the filing seam: the posting moves ABOVE
`gst_return.save()` (same transaction — the pair still lands or dies together,
but the lock query no longer sees the row being filed), and the entry date
chooses from the candidates `[today, period_end]` — the first candidate with an
open fiscal period AND no OTHER filed return covering it (the codebase's own
`void_document_entry` date-fallback precedent). The residual skip lanes (no
candidate qualifies / the degenerate pool) become operator-visible: the
filing_declaration carries the typed skip reason (never silent, the module's
own promised "GL note" finally lands) + the log. The savepoint: the posting
runs inside its own `transaction.atomic()` within the swallow so DB-level
failures roll back to a savepoint and the filing transaction stays usable
(L-2). The amend seam mirrors the same disclosure honesty (a reversal failure
discloses, never silently vanishes). TDD: RED rows — (b1) early filing (today
inside the return's own period) → the journal POSTS (dated period_end);
(b2) the degenerate pool → the declaration discloses the skip; (b3) a DB-error
simulation mid-posting → the filing survives (the savepoint); (b4) the amend
reversal skip → the disclosure. Controls: the happy-path posting + the
reconciliation gate stay green (the P310 C4 gate is the standing invariant).

### Wave C — THE RUNG v1.2.103 (the statutory-evidence org-FK RESTRICT continuation)

`gst.threshold_snapshot` + `banking.bank_transaction` org FKs CASCADE →
RESTRICT — the ADR-P182 turnover evidence and the banking evidence class (an
org with statutory rows refuses deletion; the p286 journal.entry + p294
banking.payment precedents; the census HOLDS 48/158 — an FK-action move is
census-blind). The schema file's FK lines + the §13 rung block v1.2.103 + the
VERSION CHANGELOG row + `scripts/apply_p311_rung.py` (the p310 shape WITH the
Wave-A discipline: the single-literal guard from birth) + the docker-initdb +
health-contract mirrors in-step. THE RUNG applied to both DBs. The version
banners re-pinned 1.2.102 → 1.2.103 across the test tree (the established
family) + the corpus cells.

### Wave D — the robustness truths

**D1 — the restore runbook's fail-closed rewrite (M-04)**: restore into FRESH
names (`ledgersg_dev_restore` / `test_ledgersg_dev_restore`), the replay with
`-v ON_ERROR_STOP=1` + the explicit allow-list for the four role-exists errors,
the verification pass, then the switch-and-drop; the NOT VALID re-attach becomes
the typed, named residue lane (each FK named, the VALIDATE step documented).
**D2 — the port seam (L-03)**: `pg_test_port()` in `tests/_pg_seams.py`
(`TEST_PG_PORT`, the empty-knob fallback doctrine); the 29 sites re-pointed
through the seam; the p215 parity pin + the p309 seam-scope inventory pin
re-aimed; the p294 PATH site points at a guaranteed-empty dir (no /usr/bin
assumption). **D3 — the break-glass Textarea label (L-05)**: the visible label
+ id; a vitest a11y pin over the Settings tree (every form control carries an
accessible name). **D4 — the isdigit hardening**: the shared
`is_ascii_digit` helper (`isascii() and isdigit()` — the base.py version-family
doctrine) at the 4 sites + typed refusals + RED characterization rows (the
Arabic-Indic legal_entity_id + account code refuse). **D5 — the parse-guard
widening**: `except (SyntaxError, UnicodeDecodeError)` answering the same clean
offender row + the synthetic binary-file RED pin. **D6 — the empty/degraded
dashboard key parity (L-1)**: `_get_empty_dashboard()` gains
`"bills_overdue": 0` (the three shapes carry key parity). **D7 — the
`_field_error_summary` list-of-dicts branch (L-3)**: the `value[0]-is-a-dict`
lane walks to the leaf (`lines[0].unit_price`-shaped path). **D8 (stretch) —
the t3 decoupling**: the e111 stub's header row derives from the schema file's
own `Version:` header (the read `base.py:805-813` already performs) — the
coupling dies mechanically. **D9**: the `assertNumQueries` pin on the bank-list
budget-neutrality claim (the fresh-eyes I-3).

### Wave E — the populated-upgrade parity drill (M-03)

`scripts/populated_upgrade_parity.py`: materialize a populated v1.2.89 volume
in a scratch DB (the v1.2.89 schema extracted from git history + representative
statutory rows: an org, accounts, a journal entry pair, a DRAFT return — the
row shape the rung NOT VALID paths exercise), replay the applier chain
`apply_p244 → apply_p310` IN ORDER (both env DB knobs at the drill volume; the
stamper's ordered-history gate enforces the ladder), then the normalized
catalog comparison against the fresh v1.2.102 load (the parity check's own
dimensions) + the app-role negative probes. Typed exit 0/1. The CI wiring: the
`populated-upgrade` job in `.github/workflows/ci.yml` (path-filtered on
`database_schema.sql` + `scripts/apply_*_rung.py` + the drill script) —
statically validated in this sandbox (GitHub Actions cannot run here; the
yaml's shape mirrors the existing jobs). The drill EXECUTED live this session
as the wave's own evidence.

### Wave F — the corpus + the deliverables

The 5-shot screenshot set under `docs/screenshots/` (three desktop 1280×720 +
the mobile pair 375×812, PIL-verified md5-unique, the nav-open shot
DOM-verified); the `.env.example` zero-drift sweep; the vitest + playwright
definitive runs; the corpus re-pin AFTER the definitive runs (the manifest
counts re-measured, the version cells 3.133.0 (AGENTS/PAD) +
ledgersg_SKILL 2.87.0 + CLAUDE 2.197.0, CHANGELOG 3.133.0, the poster cells +
sprint label P310 → P311 + plan links, the docker family rows + the P311
upstream brief, DEPLOYMENT's expect line + the §13 ladder row v1.2.103,
TESTING.md, the dev-sandbox SKILL header figures, the API guide's P311
Addendum, worklog + session_632).

## §2 The gate matrix (the definitive runs)

pytest (bare, the pytest.ini addopts) — the measured count **zero-skip** (the
new rows: the guard family, the apportionment-lanes family, the rung v1.2.103
family, the D-family rows); vitest (re-measured — the a11y pin moves the
count); e2e **86/86** (the canonical runner; the substrate's standing state
rides); `tsc --noEmit` 0; `eslint` 0; `make lint` ×3 0; `make lint-mypy` 0/0 +
the tests ratchet re-measured; `make warnings-ratchet` 0/0; census **48/158 both
DBs** (the FK-action move is census-blind; the v1.2.103 banner verified via
the rung stamp); `make schema-parity` PARITY ×11; rls_smoke 17/17; the
populated-upgrade drill PARITY (the Wave E evidence); the corpus pin series
green post-re-pin; screenshots PIL-verified; badge recomputed from the
observed trio; the 79th consecutive mobile-nav proof POST-change.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The apportionment posting restructure moves the posting above the status
   save** (the self-lock dies by ordering; the pair still lands atomically) —
   the date candidates `[today, period_end]` with the self-exemption by
   ordering, the disclosure lane as the backstop. The never-silently-skip
   doctrine (the P256/P285 lineage) over the P310 best-effort swallow.
2. **The rung scope is exactly the two statutory-evidence tables** — the
   remaining 18 CASCADE sites stay registered (the operational/config class
   is CASCADE by design; the family continues by evidence class).
3. **The restore runbook's primary path becomes restore-into-fresh-names** —
   the drop-then-replay stays as the documented last-resort fallback only.
4. **A2 stays registered** (ruling-bound); **rule 4 stays registered** (the
   gate's matcher surface stays minimal this wave; the widening lanes are
   documented for the next wave); **t3 decoupling is Wave D stretch**.
5. **The drill's population is representative-not-complete** — the audit's
   18-scenario expansion (interruption/replay, checksum, retention
   reconstruction) stays REGISTERED as the CI-lane follow-up; this wave lands
   the populated ladder + parity + the negative probes (the M-03 core ask).
6. **Django 6.1 stays skipped; z-mirror stays owner-side; the dev/demo
   posture warnings stay ignored by design; the AgentMail credentials stay
   staged by design.**

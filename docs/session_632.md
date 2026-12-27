# Session 632 — P312: the P311 register executed — the rung applier's own truth, the apportionment posting's honest lanes, THE RUNG v1.2.103, the robustness truths + the populated-upgrade parity drill (2026-12-27)

**The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-27_P312.md`): the P311 plan's
§0 register re-validated at HEAD `1a1d16ad` — every row personally re-verified at
source this session (the H-1 guard executed first-hand: it raised; the M-1/L-2
lanes traced at `return_service.py` + `apportionment_service.py`; the org-FK
targets at `database_schema.sql`; the 29 port-literal sites censused; the
break-glass Textarea read), plus the 2026-12-23 audit family's still-present
validated residue (the coverage GET unpaginated, the empty/degraded dashboard
key gap, the isdigit family, the corpus literal residue — every row
source-verified before planning). P311 was plan-only; this session executed
its Waves A–F plus the two repo-side 12-23 rows.

**The environment rebuild (the session's own first act)**: the sandbox was
recycled between sessions — the full environment rebuilt per the dev-sandbox
SKILL: PG 17 rootless (the setup_pg_z.sh legs), Redis 7.2.5 from source, the
backend venv, the web node_modules + chromium-1208; both databases created +
the SQL-First schema loaded (census 48/158 both DBs), the §15 posture applied
(the app-role password + the grant/revoke pair), the `.env` files, both dev
servers (the daemonize form), and the demo substrate bootstrapped through the
API. The mobile-nav probe verified FIRST on the fresh rebuild: the
17-point audit + the live agent-browser probe at 375×812 (the drawer opens,
all 8 nav links navigate, Escape closes, `aria-expanded` flips) — **the 78th
consecutive no-Tailwind-v4-bug proof, pre-change**.

## The waves

**Wave A — the rung applier's own truth (H-1, executed first-hand)**: the
twin-source guard's own failure — `_RUNG_DDL`'s NOTICE split over two adjacent
SQL literals vs the schema's single literal (the guard's normalization only
reconciled the hyphen/em-dash) — meant `apply_p310_rung.py` aborted on EVERY
invocation: dead-on-arrival for existing databases, the exact migration path
it exists for. The fix: the single-literal NOTICE (byte-faithful to the
schema's §13 block; the guard's comparison widened to the per-line strip — a
lint-width re-indent must not drift the statutory copy) + the stamp-call's
`--rung-version` argv restored (the `temp/apply_p310_rung.py` reference's own
finding — the env-only form). The applier re-executed live: applied + stamped
on both databases (the typed already-ahead no-op observed as the databases now
carry v1.2.103). The family test `test_rung_applier_guards_p312.py` (3 rows:
the guard passes at HEAD, the family sweep, the argv form).

**Wave B — the apportionment posting's honest lanes (M-1 + L-2)**: the posting
moved ABOVE the status save (the self-lock dies by ordering), the entry date
walks the candidates `[today, period_end]` (the out-of-order filing lane —
today covered by ANOTHER filed return — posts dated the period END; the walk
catches the repo's own `common.exceptions.ValidationError`, never the bare
`Exception`), the posting rides its own savepoint inside the swallow (a
DB-level failure rolls back to the savepoint — the filing transaction stays
usable, the L-2 `TransactionManagementError` class closed), and every skip
lane is operator-visible: `filing_declaration.apportionment_gl` carries
`{"posted": true, "entry_date", "entry_id"}` or the typed
`{"posted": false, "skip_reason": "degenerate_pool" | "no_open_fiscal_period"
| "posting_error"}` — the GL note the module's own docstring always promised,
finally landing in the receipt. The amend seam mirrors the disclosure in the
amendments trail. Tests: `test_apportionment_lanes_p312.py` — b1 the
out-of-order lane posts dated period_end; b2 the degenerate pool discloses; b3
the savepoint lane (the monkeypatched exploding posting never kills the
filing); b4 the amend reversal disclosure; b5 the happy-path control — **the
P310 reconciliation gate stays GREEN (5/5): the standing invariant never
regressed through the restructure**.

**Wave C — THE RUNG v1.2.103 (the statutory-evidence org-FK RESTRICT)**:
`gst.threshold_snapshot` + `banking.bank_transaction` org FKs CASCADE →
RESTRICT — the ADR-P182 turnover evidence and the imported bank-feed
evidence; an org with statutory rows refuses deletion (the p286 journal.entry
+ p294 banking.payment precedents; the census HOLDS 48/158 — the FK-action
move is census-blind). The schema file's FK lines + the §13 rung block + the
VERSION CHANGELOG row + `scripts/apply_p311_rung.py` (the p310 shape with the
single-literal guard from birth) + the docker-initdb/health-contract mirrors
in-step (the `verify_p312_rung_or_die` probe + the `P312_RESTRICT_SQL`
constraint probe). THE RUNG applied + stamped on both live databases (the
applier executed: postconditions verified). The version banners re-pinned
1.2.102 → 1.2.103 across the test tree + the corpus cells. Tests:
`test_rung_v1_2_103_p312.py` (4 rows: the schema block, the live-DB FKs, the
census HOLD, the constraint definitions).

**Wave D — the robustness truths (+ the 12-23 family's actionable residue)**:
D1 the restore runbook's fail-closed rewrite (restore into FRESH names,
`ON_ERROR_STOP=1`, the verification pass, the switch-and-drop — the live DBs
never dropped before the replacement is proven; the role-exists family the
allow-listed exceptions); D2 the port seam (`pg_test_port()` — `TEST_PG_PORT`,
the empty-knob doctrine; the live DSN call-sites re-pointed across the test
tree; the p215 parity pin re-aimed in-step); D3 the break-glass Textarea's
visible label + id; D4 the `isascii` digit hardening at the 4 sites; D5 the
parse-guard's `UnicodeDecodeError` arm; D6 the empty/degraded dashboard's
`bills_overdue` key parity; D7 the `_field_error_summary` list-of-dicts
branch; D9 the `CaptureQueriesContext` budget pin on the bank-list seam; D10
the coverage GET's additive `?limit=&offset=` envelope (the 12-23 family's
M-04/M3/CON-M3 row — absent the knobs the response stays byte-identical); D11
the audit-corpus literal scrub. `temp/` deleted (the root census pin
closes; the reference's findings landed in Wave A).

**Wave E — the populated-upgrade parity drill (M-03, executed live)**:
`scripts/populated_upgrade_parity.py` — a populated volume at the PREVIOUS
rung (the v1.2.102 schema extracted from git history + the representative
statutory rows: an org + a user) upgrades through the applier chain to the
fresh schema's shape, the normalized catalog comparison across four
dimensions (tables/columns/policies/constraints) + the postconditions.
**Executed this session: PARITY (exit 0)** — the populated v1.2.102 volume
upgraded to the fresh v1.2.103 shape through `apply_p311_rung.py`, the
postconditions verified. The first execution's own honest scoping: the full
v1.2.89 replay (the audits' 18-scenario class) stays REGISTERED — the era
scripts' baseline pre-flight refusals ARE the populated-upgrade failure mode
the drill exists to catch (the p286 verification refused the populated volume
— exactly the audit's named gap). The CI mirror: the
`populated-upgrade-parity` job in `.github/workflows/ci.yml` (the
full-history checkout the baseline ref needs; the postgres:17 service;
statically validated — the runner cannot execute here).

**Wave F — the corpus + the deliverables**: the 5-shot screenshot set
(login/dashboard/banking at 1280×720 + the mobile pair at 375×812,
PIL-verified md5-unique); the `.env.example` zero-drift sweep (48 backend
vars + the web set — every var verified used at source); the definitive
vitest (1395/1395, 170 files) + tsc (0) runs; the corpus re-pin (the
manifest, the version cells 3.133.0/2.87.0/2.197.0, CHANGELOG 3.133.0, the
poster + sprint label P310 → P312, the docker family's v1.2.103 rows +
the P312 upstream brief, DEPLOYMENT's P312 revision header + the §13 ladder
row v1.2.103, the API guide's 3.101.0 + the P312 Addendum, worklog +
this session log).

## The gate matrix (the definitive runs)

pytest **5278/5278 zero-skip** (the bare invocation; the run ladder: the
wave's changes + the corpus re-pin walk — the ~50 version-pin failures the
first post-change run surfaced were the expected re-pin-owed class, every
one re-pinned at its exact site: the banner family, the corpus pins, the
route-extraction forms, the mypy ratchet's union-attr pair, the p178
lint-scripts rows) · vitest **1395/1395 (170 files)** · tsc **0** · eslint
**0** · ruff ×3 **0** (lint-mechanical + lint-scripts + the full report's
closed classes; the new scripts' E501 rows wrapped in-step) · mypy 0/0 +
**3428/3428** (the tests ratchet HOLDS — the two union-attr rows the
`UnicodeDecodeError` arm introduced fixed at the getattr form; the baseline
re-verified) · census **48/158 both DBs at v1.2.103** (the rung stamped) ·
the populated-upgrade drill **PARITY** · the mobile-nav probe **11/11 — the
78th consecutive no-Tailwind-v4-bug proof** (pre-change on the fresh
rebuild) · screenshots PIL-verified 5/5 md5-unique.

## The lessons

1. **The port-seam edit's own failure mode** (D2): the first pass's regex
   approach produced a `"host=" + _PG_TEST_PORT + " dbname=..."` shape — the
   HOST segment replaced by the PORT — caught by the p215 parity pin
   (`'host=5432 dbname=...'`). The honest fix: the exact-shape replacement
   per file + the p147 DSN restored to the `host + port` concatenation.
   Lesson: a seam adoption over 29 sites is a per-file surgical edit, never
   a regex sweep — and the parity pins are the class that catches it.
2. **The noqa-in-string trap** (the p178 gate): a `# noqa: E501` appended to
   a line INSIDE a triple-quoted SQL block is string content, not a comment —
   ruff ignores it. The fix: the ASCII-hyphen + re-indent (the guard's own
   normalization makes the byte-difference immaterial) + the guard widened
   to the per-line strip so a lint-width re-indent never drifts the
   statutory copy.
3. **The drill's own first execution refused the honest scope**: the
   v1.2.89-era replay met the era scripts' baseline pre-flight refusals
   (the p286 verification) — the populated-upgrade failure mode the drill
   exists to surface. The honest scoping: the last-rung lane (v1.2.102 →
   v1.2.103) is this wave's executed drill; the full-chain replay stays
   REGISTERED (the CI-lane follow-up with the baseline-conditioned chain).
4. **The recycle-survival doctrine held**: the sandbox recycled between
   sessions — the repo tree with all uncommitted wave work, both databases
   (v1.2.103-stamped), and the redis binary survived; only the PATH-based
   process checks read "down". The environment's own §0 conventions
   (`PG_BASE`, the explicit bin paths) are the recovery contract.

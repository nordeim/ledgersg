# REMEDIATION PLAN 2026-12-27 P313 — the P312 self-audit register

**Scope doctrine (unchanged):** the z-mirror 镜像重建 stays owner-side (no
upstream feedback — untouched this wave); the Django 6.1 upgrade stays the
standing skip; the z_sandbox dev/demo environment warnings are ignored by
design (the owner's standing instruction — dev status and demo credentials
are the deployed test env, not findings). The `skills/` folder is excluded
from code checking, testing and compilation.

**Source register (how this wave was born):** the five 2026-12-26 audit
reports were fully converged in P310 and re-verified in P312; no NEW
independent audit reports landed since (the remote's only new commit
`091cac73` adds `docs/session_633.md` — the P312 session log). This wave's
register is therefore the P312 OWN-CHANGESET FRESH-EYES AUDIT: every product
file touched by commit `4888ccfe` re-reviewed against its seams, family
precedents and doctrines, plus the two baseline-gate drifts observed on the
pulled tree. Twelve findings raised, all re-validated at source by this
session before registration; four dismissed (see §4).

## §0.1 the standing target (the P312 brief, carried forward)

The P312 upstream brief (`5265/5265/1395 at v1.2.102`) closed at
**5278/5278/1395 at v1.2.103** (commit `4888ccfe`). P313 rides the same
corpus: the gates must hold at **5278 backend (+ this wave's new tests) ·
1395 vitest · census 48/158 · ruff ×3 0 · mypy 0/0 + 3428/3428 (tests
ratchet may grow only by the new files' honest count) · tsc 0 · eslint 0**.

## §0.2 the baseline gates on the pulled tree (session 634's own finds)

| Gate | Result | Disposition |
| --- | --- | --- |
| full pytest | 5276P/2F | both failures = stale v1.2.102 pins on the P312 schema-banner gates (`test_break_glass_backstop_p242.py` a1's head/tail literals; `test_box13_gl_sourcing_p183.py`'s header literal) — the P312 banner re-pin missed these two (Wave D below) |
| schema structural truth | the §13 "END OF SCHEMA SCRIPT" banner sat ABOVE the P312 rung block — the banner is documented as the file's last row; the rung block appended after it | the banner moved to the true EOF (executed this session, schema re-loaded both DBs, census HOLDS 48/158 — Wave D's registered row already landed) |
| vitest | 1 failed → 1395/1395 on the definitive rerun (two suites had contended for the same browser pool) | flake, no finding |
| tsc / eslint | 0 / 0 | — |
| corpus pins (51) | all green | — |
| mobile-nav (live, 375×812) | drawer opens, 8 links, Banking navigates, Escape closes, `aria-expanded` correct — the 79th consecutive no-Tailwind-v4-bug proof | — |

## §1 Wave A — the populated-upgrade drill's own truth (the drill must drill)

**A1 (M-class) — `_baseline_ref()` resolves to the CURRENT commit: the drill
is tautological.** `scripts/populated_upgrade_parity.py:106-119` runs
`git log --format=%H -S "Version:    1.2.102"` and takes `splitlines()[0]`
— the NEWEST pickaxe hit. The pickaxe returns the commits that ADDED and
REMOVED the string; newest-first that is `4888ccfe` itself (its schema reads
v1.2.103 — verified live). The baseline loaded into the scratch DB is the
CURRENT schema; the applier no-ops idempotently; fresh-vs-fresh = PARITY by
construction. The v1.2.102→v1.2.103 lane the docstring promises never runs.
It only "worked" when first executed because the removal commit did not exist
yet; the standing CI job inherits the broken resolution forever.
**Fix:** resolve the baseline as the commit whose schema header READS
v1.2.102 — pickaxe for the string, then keep only the refs whose
`git show ref:schema` header actually carries `Version:    1.2.102` (the
ADD hit, not the REMOVE hit) — the eldest such ref. RED test: resolve
against the real history and assert the extracted baseline's header reads
`1.2.102` (today it reads `1.2.103` — RED observed).

**A2 (M-class) — POPULATION_SQL does not populate the rung's own tables.**
The population inserts only `core.organisation` + `core.app_user` while the
comment claims "the tables the rung chain itself touches (entry
source_type, threshold_snapshot, bank_transaction) carry rows BEFORE the
upgrade". No `gst.threshold_snapshot`, `banking.bank_transaction`, or
`journal.entry` rows exist — the CASCADE→RESTRICT move (the rung itself) is
never exercised against live rows: a RESTRICT FK is unobservable on empty
tables.
**Fix:** extend POPULATION_SQL with one populated row per touched family
that satisfies the constraints: a `journal.entry` carrying
`source_type='GST_APPORTIONMENT'` (the v1.2.102 CHECK value — proving the
upgrade PRESERVES statutory rows), a `gst.threshold_snapshot` row and a
`banking.bank_transaction` row for the drill org (both currently CASCADE —
proving the FK action actually MOVES on populated volumes: post-upgrade the
`org with statutory rows refuses deletion` probe). The drill then asserts
RESTRICT refusal LIVE: `DELETE FROM core.organisation WHERE …` must fail
with the FK violation (RED today — the delete succeeds on empty tables).

**A3 (L-class) — the catalog probes fail-open.** On a probe
`returncode != 0` the dimension is `continue`d and `drift` untouched: if all
four probes fail (auth hiccup, transient connection), the script prints
PARITY and exits 0. The baseline-load lane is fail-closed; the comparison
lane is not.
**Fix:** a failed probe sets `drift = True` (or a dedicated infra-fail
exit 2) — the family's own fail-closed doctrine. RED test: monkeypatch the
probe runner to return returncode 1 → the script must NOT answer PARITY.

**A4 (L-class) — the dead `load` statement + the temp-file leak.**
`scripts/populated_upgrade_parity.py:148` `load = _run(base_args + ["-d",
SCRATCH], env)` (no `-c`/`-f`) is immediately overwritten at line 153; and
the `NamedTemporaryFile(delete=False)` baseline file is never unlinked —
every run leaks a `.sql` in /tmp.
**Fix:** delete the dead statement; `finally`-unlink the temp file. RED
test: run the script twice → /tmp carries zero leaked `.sql` files after.

## §2 Wave B — the rung-applier family's own verdicts (fail-closed posture)

**B1 (H-class) — `apply_p311_rung.py` does not handle the "refused"
verdict: fail-open on damaged volumes.** The `apply()` special-cases only
`"already-ahead"`; a `"refused"` verdict (damaged volume — core schema
present but rung ledger missing; failed namespace probe; failed ledger
read) falls through and the DDL applies anyway, then stamps. The shared
gate's own docstring calls "refused" the "typed CENSUS DRIFT exit BEFORE
the DDL" — the family precedent (`apply_p294_rung.py:173-176`,
`_rung_pre_flight.py:220-226` `gated_databases`) treats it as fatal.
**Fix:** `if verdict == "refused": print(...); return "refused"` — the
caller treats a refused database as a hard stop (never applies over a
damaged volume). RED test: a scratch DB with the core schema present but
the rung ledger dropped → the applier must exit non-zero WITHOUT applying
the DDL (today it applies — RED observed by construction).

**B2 (L-class) — the em-dash normalisation is a no-op and the per-line-strip
hardening was not ported.** `apply_p311_rung.py:103`
`.replace(" — ", " — ")` (both arguments identical — a vestige of p310's
`" - " → " — "`); and the per-line-strip guard hardening that landed in
`apply_p310_rung.py:117-123` was not ported — the p311 guard compares raw
text, so a cosmetic re-indent of the schema's v1.2.103 block produces a
false "drifted" SystemExit.
**Fix:** port the p310 guard verbatim (per-line strip both sides; drop the
no-op replace). RED test: re-indent the schema block in a copy → the guard
must still pass (today it exits — RED by construction).

**B3 (L-class) — the p311 stamp's applied_by.** The p310 applier restored
the `--applied-by/--rung-version` argv stamps (the P312 Wave A fix); p311
was written with the argv contract from birth — verified intact. No
action (register-only row, closed on re-validation).

## §3 Wave C — the apportionment/amend seams' own residual truths

**C1 (M-class) — `reverse_apportionment_adjustment` has no candidate walk
(the M-1 class, unfixed at the mirror).** The reversal posts at
`timezone.localdate()` only (`apportionment_service.py:286`). An
early-filed return amended while still inside its own period self-locks:
the just-saved AMENDED row covers today, `assert_not_gst_locked` refuses,
and the refusal surfaces as `posting_error` in the amendments trail. The
FILING seam got `[today, period_end]` candidates for exactly this class;
the reversal did not.
**Fix:** mirror the filing seam's walk — candidates `[timezone.localdate(),
gst_return.period_end]` with the same `except ValidationError: continue`
shape, typed skip when none lands. RED test: the P312 b1-style fixture
(out-of-order lock covering today) on the AMEND seam → today the reversal
discloses `posting_error`; after the fix it posts at `period_end`.

**C2 (M-class) — the skip reason mislabels the refusal lane.** When all
candidates fail, the single reason is `"no_open_fiscal_period"` — but the
caught `ValidationError` may equally be "The period containing X is
GST-locked" or "No GST Input control account found (code 1600)". The
operator-visible `apportionment_gl.skip_reason` can assert a false cause.
**Fix:** capture the LAST refusal's message verbatim into the skip
disclosure (the walk already sees it; keep a stable machine-readable
prefix + the verbatim cause). RED test: a GST-locked window → the disclosed
reason must name the lock (today it names no_open_fiscal_period).

**C3 (L-class) — the amend seam double-appends the amendment record.** The
P151 block (~2899-2911) already appended `{reason, filer, at,
previous_status}` and saved; the reversal-skip block (2947-2962) appends a
SECOND full amendment entry repeating the same reason/filer/at plus
`apportionment_reversal`. One amend action writes two amendment records —
consumers counting amendments overcount. (The P151 test was knowingly
relaxed `== 1` → `>= 1`, confirming the shape change.)
**Fix:** the reversal disclosure ENRICHES the just-written amendment entry
(the one the P151 block appended — same transaction, the entry is the
caller's own) instead of appending a second: `amendments[-1]
["apportionment_reversal"] = {...}` before the single save. RED test: one
amend → the declaration carries EXACTLY one amendment record carrying the
`apportionment_reversal` key (today: two records).

## §4 Wave D — the pagination envelope + the drift residue (dismissed rows closed)

**D1 (M-class) — the coverage GET's pagination envelope deviates from the
family contract.** `peppol/views.py:406-412` answers `next`/`previous` as
BOOLEANS; every other paginated endpoint (`common/pagination.py:153-177`
`page_envelope`, used at banking/gst/audit/invoicing/journal/peppol
transmission views) answers URL-or-NULL strings. A consumer following the
documented P26/BE-M4 precedent treats `next` as a link and receives `true`.
**Fix:** the position seam keeps its dict shape but adopts the family
envelope's URL semantics: `"next": <url or None>, "previous": <url or
None>` (the request is available at the view; the same `_page_url` helper
— or the booleans' `.data` field names change to the family's keys with
URL values). RED test: GET with `?limit=1` → `next` is a STRING starting
with `http` when more rows exist, `None` when not (today: `True`/`False`).

**D2 (L-class) — the baseline banner drift (ALREADY EXECUTED this
session, registered for the record):** the §13 END banner now sits at the
schema file's true EOF; both DBs re-loaded; census HOLDS 48/158 on both.
The two stale pins (p242 a1's head+tail, p183's header) re-aimed at
v1.2.103. Verified: 35/35 tests green post-fix.

**D3 (dismissed — closed on re-validation, register-only):** the
`dashboard_service.py` mis-indented `bills_overdue` row: functionally
clean (the dict literal is whitespace-insensitive); ruff-format gate
re-run green on the file — closed as a format nit with no drift left.

**D4 (M-class — re-opened on live inspection):** the CI job's
`PG_BIN: /usr/bin/psql` with NO postgresql-client install step — the
ubuntu-24.04 runner does not ship psql at that path (the job has the
postgres:17 service container but no client). The script exits 2
("psql not found") — the job is red on its first run, permanently.
**Fix:** add the `sudo apt-get update && sudo apt-get install -y
postgresql-client` step before the drill step (the ubuntu-runner family
precedent). RED test: the job YAML carries the install step (the
static gate family — assert the step name sequence).

**D5 (the API-guide alignment row):** the coverage GET's envelope change
(D1) is consumer-visible → the API guide's P312 Addendum row gains the
P313 correction note (Wave F's corpus re-pin rides together).

## §5 Execution order (TDD, one wave at a time)

1. **Wave A** — the drill's own truth (A1 baseline resolution, A2 the
   real population, A3 fail-closed probes, A4 the leak): RED
   `tests/security/test_populated_upgrade_drill_p313.py` (4 tests).
2. **Wave B** — the applier verdicts (B1 refused hard stop, B2 the
   ported guard): RED `tests/security/test_p311_refused_verdict_p313.py`
   (2-3 tests; the family precedent's own scratch-DB harness).
3. **Wave C** — the apportionment/amend mirrors (C1 the reversal walk,
   C2 the verbatim skip cause, C3 the single amendment record): RED
   `tests/gst/test_amend_seam_lanes_p313.py` (3 tests, reusing the P312
   b-fixtures).
4. **Wave D** — D1 the envelope family contract + D4 the CI psql
   install: RED `tests/peppol/test_coverage_envelope_p313.py` (2-3
   tests) + the ci.yml apt step + D5 the guide row.
5. **Wave F** — the corpus re-pin: manifest 5278+9 → 5287 (or the
   measured count), the version cells (AGENTS/PAD 3.134.0, skill 2.88.0,
   CLAUDE 2.198.0, CHANGELOG 3.134.0, API guide 3.102.0 + P313 note),
   worklog + session_634, the P313 screenshots (4 already landed), the
   DEPLOYMENT/README/AGENTS/CLAUDE rows as needed.

## §6 The standing register (unchanged this wave)

The owner-side rows (FIN-01, OPS-01, the org-FK family's remaining rows,
rule 4's shape narrowness, the UnicodeDecodeError parse-guard lane —
closed in P312/D5, re-verified green), Django 6.1 (the standing skip),
z-mirror (owner-side, no upstream feedback) — all carried unchanged.

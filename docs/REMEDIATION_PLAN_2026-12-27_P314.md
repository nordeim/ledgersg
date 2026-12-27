# REMEDIATION PLAN 2026-12-27 P314 — the P313 follow-up register + the self-audit

**Scope doctrine (unchanged):** z-mirror 镜像重建 stays owner-side (no
upstream feedback — untouched); Django 6.1 upgrade stays the standing
skip; the z_sandbox dev/demo environment warnings are ignored by design;
the `skills/` folder is excluded from code checking, testing and
compilation.

**Source register:** the remote's only new commit `eb9e9d00` adds
`docs/session_635.md` (the P313 session log) — **no new independent
audit reports landed** (the 2026-12-26 five closed in P310/P312; the
12-23 family closed earlier). This wave's register is (a) the P313
plan's own registered follow-up (the corpus re-pin + the gates re-run)
and (b) the P313 own-changeset fresh-eyes audit (7 findings, all
re-validated at source this session).

## §0.1 the measured baseline on the pulled tree (session 636's own finds)

| Gate | Result | Disposition |
| --- | --- | --- |
| full pytest | 5276P / 5F | the 5 failures ARE the P313 follow-up register: poster/sprint/prov cells still read P312 (4 of the 5: p213 ×2 [the schema-versions cell + the sprint cell], p228 [the foot-prov cell]) + the tests-tree mypy ratchet (p235 m1) |
| tests-tree mypy | 3430 errors (296 files) | ≤ the pinned 3441 — the slice is GREEN standalone; the p235 m1 failure is the suite-invocation shape (the ratchet script must run under the venv python — the bare `python3` shape exits the no-mypy lane; re-run with `.venv/bin/python` = RATCHET OK product 0/0) |
| product mypy | 0/0 (RATCHET OK) | — |
| ruff check | clean | — |
| tsc | 0 | — |
| vitest | (pre-change 1395/1395 carried from the P313 log; re-run in Wave F) | — |
| substrate | REBUILT this session (wiped by the P313-era drill scratch-family? no — a recycle between sessions; the bootstrap script rebuilt it: EXIT=0, org/contacts/bank/invoice/CN landed) | — |

## §1 Wave A — the P313 self-audit register (the 7 findings)

**A1 (H-class) — the B1 "hard stop" is not a hard stop: a `refused`
verdict falls through to the stamp.** `scripts/apply_p311_rung.py:200-221`:
`main()` only checks `all(o == "skipped")`; a `"refused"` outcome proceeds
directly to `_stamp_schema_rung.py`, which stamps v1.2.103 on BOTH
databases and returns exit 0 — a refused/damaged volume ends with a
rung-history row claiming the rung applied. The p294 precedent raises
`SystemExit(1)` on refused. The populated-upgrade drill accepts exit 0,
so the mask propagates.
**Fix:** `if any(o == "refused" for o in outcomes): raise SystemExit(1)`
before the stamp (the refused lane NEVER stamps). RED test: a scratch
family where one DB answers refused → the applier exits non-zero AND the
rung-history carries no new row for the refused DB.

**A2 (M-class) — the C1 period_end candidate is structurally dead at
the amend seam; the skip is falsely labeled.** The amend seam saves
`status="AMENDED"` BEFORE the reversal call, and `assert_not_gst_locked`
(FILED/AMENDED) sees the return's own row covering period_end (always,
since period_end ∈ [period_start, period_end]) and today — BOTH
candidates are refused for every amend; `reversal=None` →
`reversal_skip="no_apportionment_entry"` — a false label for "entry
exists but posting was refused", and the `except _Ve: continue`
discards the verbatim cause. The filing seam's walk works only because
the posting runs BEFORE the status save.
**Fix:** move the reversal call BEFORE the status save (the filing
seam's own order — posting above save), keep the candidates
`[today, period_end]`, and label the skip `"posting_refused: <verbatim
cause>"` (the C2 doctrine at the mirror). RED test: the early-filed
amend class → the reversal POSTS (today: `no_apportionment_entry`).

**A3 (M-class) — the drill's bank_transaction population is a silent
no-op.** `scripts/populated_upgrade_parity.py:84-88`: the `INSERT …
SELECT … FROM banking.bank_account ba LIMIT 1` inserts ZERO rows — the
freshly loaded v1.2.102 baseline seeds no bank_account rows and the
drill org has none; an INSERT…SELECT over an empty source succeeds with
returncode 0. The RESTRICT evidence for that table is never exercised
(only threshold_snapshot carries rows).
**Fix:** seed one `banking.bank_account` row for the drill org in
POPULATION_SQL (then the bank_transaction INSERT…SELECT has its source)
+ make the population ASSERT row counts (a zero-row insert into either
RESTRICT family fails the drill loudly). RED test: the drill run
reports both families' row counts > 0.

**A4 (M-class) — the RESTRICT refusal probe is fail-open.** Any
non-zero exit prints "the populated org refuses deletion (the RESTRICT
posture holds)" — an infra failure (connection refused, permission)
reads as the expected posture. The same commit made the catalog probes
fail-closed (A3's sibling fix); the refusal probe was not.
**Fix:** the probe must verify the failure IS the FK violation (the
SQLSTATE 23503 family / the constraint name in the stderr) — an
unrelated failure is exit 2 (infra), never PARITY. RED test: a
connection-refused probe → exit 2, not 0.

**A5 (M-class) — the coverage envelope's page links are ABSOLUTE —
the P201 authority-leak class.** `peppol/views.py:409-414`:
`request.build_absolute_uri(request.path)` bakes the serving Host into
next/previous; the family's `_page_url` deliberately returns relative
`f"{request.path}?…"` (the P201 fix removed exactly this from the
family; `tests/integration/test_peppol_pagination_p26.py:219-227` pins
relative links). The sibling PeppolTransmissionLogView uses
`page_envelope/_page_url`; the coverage view re-implements with the
opposite semantics while citing the family contract.
**Fix:** relative links (`f"{request.path}?{query.urlencode()}"`), the
`_page_url` family shape. RED test: next starts with `/api/` and
carries no `"://"` (the p26 pin re-aimed at the coverage view).

**A6 (L-class) — the stale lane pin.** `tests/gst/
test_apportionment_lanes_p312.py:187-189`: the accepted set still
contains `"no_open_fiscal_period"` (a dead arm — production now answers
`posting_refused:`), and no test anywhere pins the new
`posting_refused:` format.
**Fix:** re-aim the accepted set; add the format pin test (rides with
A2's RED test). (The dead `"degenerate_pool"` arm is production-real —
the early return's own answer — stays.)

**A7 (L-class — register-only, closed on re-validation):** the C3
else-branch (the append fallback) is unreachable defensive code (the
P151 block always appends when the C3 outer condition holds). Harmless;
stays as defense.

## §2 Wave B — the corpus re-pin (the P313 registered follow-up)

**B1-B4 — the poster/prov cells** (4 of the 5 pytest failures): the
poster's prov-line sprint, the sprint tile, the foot-prov, and the
schema-versions cell all read P312 → re-aim at P313 (the docs/
register's latest plan = P313). The poster HTML carries 7 `P312` cells
+ 1 `P310` (the count row — verify against the new manifest).
**B5 — the p235 m1 ratchet lane:** the ratchet must run under the
venv python (the invocation shape); the suite-side pin re-aimed (the
3430 count ≤ 3441 holds — the ratchet cell carries the re-measured
count 3430 if the pin requires it).
**B6 — the manifest/version cells:** AGENTS/PAD 3.134.0,
ledgersg_SKILL 2.88.0, CLAUDE 2.198.0, CHANGELOG 3.134.0, API guide
3.102.0 + the P313 addendum row (the coverage envelope's URL
semantics change is consumer-visible), the counts manifest
5278→5281+ (the measured post-wave count), the worklog + session_636.

## §3 Execution order (TDD)

1. **Wave A** — the 7 findings (A1 first — the stamp mask is
   H-class): RED tests under
   `tests/security/test_p313_audit_register_p314.py` (A1/A3/A4 drill
   family) + `tests/gst/test_amend_reversal_walk_p314.py` (A2/A6) +
   the A5 envelope re-aim.
2. **Wave B** — the corpus re-pin (B1-B6) — the 5 baseline failures
   close as the cells re-aim.
3. **Wave F** — the final gates: full pytest (the count lands in the
   manifest), vitest, tsc, eslint, the live mobile-nav check + the
   P314 screenshots, worklog/session_636, commit + push.

## §4 The standing register (unchanged)

z-mirror (owner-side), Django 6.1 (the standing skip), the
FIN-01/OPS-01 owner-side rows — carried unchanged. The vitest +
playwright suites exist and are current (the user's standing request
was verified satisfied in P313: `vitest.config.ts` + `playwright.config.ts`
both live; no duplication this wave).

# REMEDIATION PLAN 2026-12-27 P316 — the P315 register's own self-audit

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side; Django 6.1 the
standing skip; z_sandbox dev/demo warnings ignored by design; `skills/`
excluded from code checking, testing, compilation.

**Register:** the remote's only new commit is session_639.md (the owner's
upload of the P315 completion narrative) — no new independent audit reports
(still 29). The baseline full suite at the wave's start: **5291 passed /
0 failed** (the honest arithmetic: P314's definitive count was 5288 —
the P314 manifest cell read 5287 — plus the P315's 3 behavioral tests =
5291; the P315 manifest cell's "5290" and its "+3 from 5287" arithmetic
are stale-by-one). The wave's register: the P315 own-changeset fresh-eyes
audit (6 findings, all validated at source).

## §1 the fresh-eyes audit register (validated at source)

**C1 (HIGH — the override scope leak, the latent bypass).** The P315
comment claims "The GUC reverts with the savepoint" — **false on the
success and no_apportionment lanes**: `set_config(..., true)` is SET
LOCAL semantics (lasts to the END of the transaction; PG 8.3+ RELEASE
SAVEPOINT does NOT cancel it). On those lanes the savepoint releases
and the override pair stays armed for the rest of the request
transaction (ATOMIC_REQUESTS=True). No live exploit today (nothing
after the block writes journal rows — only `gst_return.save()`
enrichment writes on gst.return, which the journal triggers don't
cover), but the invariant is wrong: any FUTURE journal write in the
same request after amend_return would silently bypass the DB period
lock AND emit PERIOD_LOCK_OVERRIDE evidence attributed to the amend
ticket. The failure lane is clean (ROLLBACK TO a savepoint predating
the set_config cancels it).
**Fix:** disarm the pair explicitly at the end of the with-block
(`set_config('ledgersg.period_lock_override', 'off', true)` + the
ticket cleared) — the tight, local invariant, independent of what the
outer transaction does later. **RED test:** within one transaction,
set the pair (the seam's own shape) → disarm → a journal INSERT into a
locked window is refused again (the DB trigger's own arm), proving
the disarm is load-bearing.

**C2 (MEDIUM — the b1 docstring's causal claim is false).** The b1
test's period is 2024-01 (past): the walk tries `localdate()` first —
today (2026-12-27) is covered by no filed window → the reversal INSERT
passes the DB trigger WITHOUT the pair. b1 would pass on P314 code
except the B2 disclosure assertion. The genuine pair-is-load-bearing
proof is b1b (the PERIOD_LOCK_OVERRIDE audit row exists only because
the pair was set). **Fix:** reword the docstrings to the honest claims
(b1 proves the reversal posts + the disclosure; b1b proves the pair
was armed; the DB-refusal-resolved-by-pair class is unreachable through
the filing gate — the honest conclusion in session_639) + add the C1
RED test that directly demonstrates the pair's DB-layer arm (the
armed pair lets an INSERT into a locked window through; the disarmed
pair refuses).

**C3 (LOW — b1c's attribution).** The observed refusal in b1c is the
app guard's (assert_not_gst_locked at create_entry), not the DB
trigger's. The behavior is real; the docstring's "refused by the DB
trigger" is wrong. **Fix:** reword + keep the lane (the app guard's
refusal is the honest first-line defense; the C1 RED test now covers
the DB trigger's own arm directly).

**C4 (MEDIUM — the manifest stale-by-one).** The manifest's backend
cell reads 5290; the definitive suite measured 5291. All pinned
surfaces are manifest-DRIVEN (the pin families compare doc cells to
`m["backend"]`), so nothing fails — but the drift is structurally
invisible. **Fix:** re-pin the manifest to the measured **5291**
(badge 6772) with the note's honest arithmetic (5288+3=5291, the
P314 cell's own stale-by-one acknowledged), sync all derived cells.

**C5 (LOW — the second save's extra audit row).** The success lane's
`gst_return.save()` fires `trg_audit_gst_return` once more (one amend
action → two gst.return audit rows). No Django signals exist anywhere
(house style; the skip lane has the identical shape). **Standing
note only — no change** (the disclosure enrichment must persist; the
audit row is the row's own change-log truth).

**C6 (TRIVIAL — the B2 elif body indent).** One extra level (28 vs
24 spaces) — same class as the P315 B3. Fix the indent.

## §2 Execution order (TDD)

1. **Wave A** — C1 (the disarm + RED test: armed pair lets a locked
   INSERT through at the DB layer; disarmed pair refuses — the direct
   DB-trigger arm proof) + C2/C3 (the honest docstrings).
2. **Wave B** — C6 (the indent) + C4 (the manifest re-pin 5291/6772
   + all derived cells).
3. **Wave F** — the final gates + the corpus re-pin (the note carries
   the wave; version cells 3.136.0; CHANGELOG 3.136.0; the API guide
   unchanged — no consumer-visible change this wave beyond the
   operator-visible disarm note in the Addendum's honesty row);
   screenshots; worklog + session_640; commit + push.

## §3 Standing rows (unchanged)

z-mirror (owner-side), Django 6.1 (the standing skip), FIN-01/OPS-01
(owner-side), the .env.example (re-verify at cutoff — the 48-var
zero-drift sweep held at P315).

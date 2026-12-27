# REMEDIATION PLAN 2026-12-27 P315 — the P314 follow-up register + the fresh-eyes audit

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side; Django 6.1 the
standing skip; z_sandbox dev/demo warnings ignored by design; `skills/`
excluded from code checking, testing, compilation.

**Register:** the remote's only new commit is session_637.md (the P314 log)
— no new independent audit reports (still 29). The wave's register:
(a) the P314 plan's own one outstanding item (the tests-tree mypy ratchet
+2 drift — CLOSED this session: the `failing_probe_run` annotation + the
import/return ignores, 3428/3428 GREEN), and
(b) the P314 own-changeset fresh-eyes audit (5 findings).

## §1 the fresh-eyes audit register (validated at source)

**B1 (HIGH — the A2 exemption is defeated at the DB layer).** The
app-layer `exclude_return_id` passes the guard, but the DB trigger
`core.enforce_gst_period_lock` (database_schema.sql:3956+, BEFORE INSERT
on journal.entry) has NO exemption concept: any entry dated inside ANY
FILED/AMENDED window is refused `check_violation`. The amend reversal's
candidates (today, period_end) both sit inside the row's own window →
the INSERT is refused at the DB → the walk's `except _Ve` misses it
(DatabaseError) → the catch-all labels it `posting_error`. The
exemption admits at the app layer and is defeated at the DB layer: the
early-filed amend class STILL never posts its reversal.
**Fix (the P131 doctrine's own path):** the amend seam's statutory
reversal rides the §11e override pair — transaction-scoped
`set_config('ledgersg.period_lock_override','on',true)` +
`set_config('ledgersg.period_lock_override_ticket', <the return id
+ reason>, true)` around the reversal call (the app's own
`set_config(...,true)` precedent — auth.py:532, membership_service.py:307).
The GUC pair auto-reverts at transaction end; the ticket gate is
fail-closed; the evidence trigger emits the PERIOD_LOCK_OVERRIDE audit
row. The `exclude_return_id` exemption stays (the app guard's honest
self-window semantics) — but the DB layer now sees the documented
override path.

**B2 (HIGH — test gap): no behavioral test of the exemption/override.**
The A2 pins are source-text asserts only.
**Fix:** a real integration test: file a return with an apportionment
entry (the P310 family's own fixtures), amend it while today sits
inside its own window → the reversal ENTRY actually posts
(`is_reversed` on the original, a reversal row exists, the skip is
None), and a DIFFERENT covering row (a second overlapping FILED
return) still refuses (the exemption is self-only).

**B3 (LOW — cosmetic): the `exclude_return_id=exclude_return_id,`
kwarg indent at journal_service.py:857** (8-space against 12-space
siblings). Fix the indent.

**B4 (LOW — the drill's stderr truth): the literal "23503" never
appears in default psql stderr** (the match lands on the
"violates foreign key" arm — correct but the label overstates). Fix:
probe with `-v VERBOSITY=verbose` (or accept the second arm as the
documented match — simplest: keep the OR, reword the comment).

**B5 (TRIVIAL — cosmetic): the refused lane's per-DB verdict prints
to stdout while the aggregate goes to stderr** (apply_p311_rung.py).
Fix: route the per-DB REFUSED verdict to stderr too.

## §2 Execution order (TDD)

1. **Wave A** — B1 (the override pair at the amend seam) + B2 (the
   behavioral test, RED first: amend-inside-own-window → the reversal
   must post) + B3/B5 (the two cosmetic rows).
2. **Wave B** — B4 (the probe's verbose verbosity arm, or the comment
   rewording).
3. **Wave F** — the final gates + the corpus re-pin (the manifest note
   carries the wave; the version cells 3.135.0; CHANGELOG 3.135.0; the
   API guide's P315 Addendum row — the amend reversal's GUC path is
   operator-visible (the PERIOD_LOCK_OVERRIDE audit row)); the
   screenshots; worklog + session_638; commit + push.

## §3 Standing rows (unchanged)

z-mirror (owner-side), Django 6.1 (the standing skip), FIN-01/OPS-01
(owner-side), the .env.example (verified current in P314 — the 48-var
zero-drift sweep holds; re-verify at cutoff).

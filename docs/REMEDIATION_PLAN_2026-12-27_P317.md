# REMEDIATION PLAN 2026-12-27 P317 — the P316 register's own self-audit

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side; Django 6.1 the
standing skip; z_sandbox dev/demo warnings ignored by design; `skills/`
excluded from code checking, testing, compilation.

**Register:** the remote's only new commit is session_641.md (the owner's
upload of the P316 completion narrative) — no new independent audit
reports (still 29). The baseline full suite at the wave's start:
**5293 passed / 0 failed**. The wave's register: the P316 own-changeset
fresh-eyes audit (the C1 disarm verified CLEAN on all lanes — every
normal lane disarms, the exception lane's rollback cancels arm+disarm,
no other production code arms the pair; the c1/c1b family's fixtures
schema-valid, no cross-test ordering dependence; the badge arithmetic
5293+1395+86=6774 verified) — plus 5 defects, all validated at source.

## §1 the fresh-eyes audit register (validated at source)

**D1 (MEDIUM — the C2 fix was partially lost: b1's false claim
survives).** `test_amend_override_pair_p315.py:88` still carries the
exact claim P316 was supposed to remove — "(without the pair the
INSERT was refused check_violation)" — and the b1 docstring
(:34-39) still asserts the false causal story ("the walk's
period_end candidate sits inside the row's own now-AMENDED window;
the §11e pair carries the INSERT past the DB trigger"). Root cause:
the first rewording script asserted on the b1c anchor and aborted
BEFORE writing the file; only the later partial script (b1c-only)
landed. The b1 fixture's return covers 2024-01 (past) — the walk
tries localdate() first, covered by no filed window — so the
reversal INSERT passes the DB trigger WITHOUT the pair. The genuine
pair-is-load-bearing proof is b1b (the PERIOD_LOCK_OVERRIDE audit
row exists only because the pair was set) + the P316 c1 family (the
armed/disarmed DB-layer arm).
**Fix:** land the b1 rewording now (docstring + assertion message →
the honest claims, matching the landed b1c).

**D2 (MEDIUM — the CHANGELOG overclaim).** CHANGELOG 3.136.0's C2/C3
bullet says "the P315 b1/b1c test docstrings re-worded" — only b1c
was. Land with D1 (the claim becomes true once D1 lands).

**D3 (LOW — CHANGELOG's internally inconsistent corpus bullet).**
The 3.136.0 re-pin bullet was half-amended: "the manifest
(5293/6774 …)" but the trailing parenthetical still reads
"the hostinger summand 5290+1=5291" (the actual cell reads
5292+1=5293). Sync the parenthetical.

**D4 (LOW — worklog's stale re-pin line).** worklog.md:11 (Session
640's corpus bullet) still reads "(5291/6772/P316/session_640)",
contradicting the amended C4 bullet in the same entry and the
manifest. Sync to 5293/6774.

**D5 (LOW — the poster's visible label).** `ledgersg_poster.html:613`
link text reads "remediation plan (P315)" while the href points at
the P316 plan (the label was never changed with the href).
User-visible on the marketing poster. Fix the label → P317 wave
label + P317 plan link while there (the poster's wave cells ride the
re-pin as usual).

**Minor observations (registered, not this wave):** the P316 plan's
own C4 text is point-in-time (5291/6772 — the plan is a chronological
record, not a live cell); the poster's 41-vs-40 audit-covered-tables
header/foot discrepancy is pre-existing (P302/P304 registered).

## §2 Execution order (TDD)

1. **Wave A** — D1 (the b1 docstring + assertion rewording — the
   tests stay GREEN throughout; the rewording makes the file's claims
   honest) + D2 (the CHANGELOG bullet becomes true).
2. **Wave B** — D3 + D4 + D5 (the three stale cells + the poster's
   wave label/plan link → P317).
3. **Wave F** — the final gates + the corpus re-pin (the manifest
   5293 holds — no new tests this wave unless D1's rewording adds
   one; version cells 3.137.0; CHANGELOG 3.137.0; the API guide's
   honesty row holds; screenshots; worklog + session_642; commit +
   push.

## §3 Standing rows (unchanged)

z-mirror (owner-side), Django 6.1 (the standing skip), FIN-01/OPS-01
(owner-side), the .env.example (re-verify at cutoff — the 48-var
zero-drift sweep held at P316).

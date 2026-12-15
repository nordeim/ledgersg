# Session 451 (2026-12-15) — P223: the report-5/report-6 actionable-follow-ups wave

**The mandate:** the owner's 2026-12-15 continuation session — the
workspace re-cloned after a sandbox recycle (HEAD `20ee392a`, the
report-6 commit), the environment rebuilt from scratch per the repo's
own setup legs (PG 17 rootless, Redis 7.2.5, the venv, npm + chromium;
the `ledgersg`/`ledgersg_app` roles; both databases at v1.2.67/141
policies; the §9 bootstrap substrate; the daemonised :8000/:3000
stack), the mobile-nav family re-proven live (7/7 e2e + 4/4 CI spec +
23 vitest rows — the ELEVENTH consecutive live proof, NO TailwindCSS
v4 bug), then the two audit reports validated row-by-row live.

**The validation register:** LSG8-M02 (negative journal amounts → 500)
reproduced LIVE; LSG8-M03 (unknown settings key → 200 false-success;
dereg-before-reg accepted) reproduced LIVE; LSG8-M05 (evidence-only
IGDS writes bypassing the approval gate — a future then a NULL date
persisting under an active approval) reproduced LIVE; LSG8-L01 (the
hard-coded "declared" label on an unapproved org) reproduced LIVE;
LSG8-M06 (emit without savepoint — the P221 poison class) and LSG8-M09
(append_event's org branch without the existence check) validated at
source. The dev/demo posture family (C01/H01/H02/M07/M08/L02) IGNORED
per the owner's standing instruction — the z_sandbox mirror is an
intentional dev/demo environment.

**The fix (TDD, 15-row gate `tests/core/test_p223_audit_followups.py`:
11 RED / 4 controls → 15/15 GREEN; NO schema rung — the census HOLDS
at 42/141, the version HOLDS at v1.2.67):**
1. the journal line pair gains `min_value=0` (M02 — the DB CHECK
   surfaces as the typed 400, never the 500);
2. the IGDS evidence rules extend to ANY IGDS-keyed write on an
   approved org (M05 — the future/NULL evidence-only dates refused);
3. all three label sites read `"declared" if approved else "none"`
   (L01 — the settings GET, the audit payload, the serializer dict);
4. the settings PATCH refuses unknown keys with the typed 400 +
   enforces dereg-after-reg ordering (M03);
5. the non-critical emit branch wraps in `transaction.atomic()` — a
   failed emission rolls back only itself (M06 — the P221 poison
   class closed at the seam);
6. `append_event`'s organisation branch SELECTs the live row (M09 —
   a bogus UUID RAISES; landed at the schema file + BOTH live DBs).

**The fallout re-aimed in-step:** the P221/P207 IGDS families (23/23
green — the label rows' approved-org shapes unchanged), the
test_organisation_settings ignores-disallowed-fields row re-aimed to
the refusal contract, the poster's sprint surfaces P222 → P223.

**The final matrix:** pytest **3868/3868** (3853 + 15, the honest
arithmetic) · vitest **1314/1314** · tsc 0 · eslint 0 · ruff 0 ·
e2e:full **86/86** · the corpus gates green (badge **5253 → 5268**,
schema v1.2.67 HOLDS) · the env sweep zero-drift · the mobile-nav
family 17/17 live · screenshot set **2704–2713 (ALL 10
PIXEL-VERIFIED)**.

**The standing register after this wave:** the P216 redesign rows (F7
supersession, payment reconciliation, F8 public route, UEN
entity-claim) + the journal.line composite-FK/insert-seal family
(R5-M01) — each its own schema rung + ADR + dedicated wave. The
report-5/report-6 actionable code rows are CLOSED.

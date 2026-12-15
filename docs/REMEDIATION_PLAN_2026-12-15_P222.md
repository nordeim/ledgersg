# REMEDIATION PLAN — P222 — 2026-12-15 (session 449)

## The missing-comma regression-gate wave — the external mirror-refresh finding (docs/external_test_discovered_bug_with_fix_for_review_and_validation.md, the owner's z_sandbox Docker run at HEAD `3622aa4d`) closed with the standing gate the finding's own "regression shape" demands

The head: this session's directive (the owner's 2026-12-15
continuation instruction) re-validated the project state. The
sandbox was recycled mid-cycle — the workspace re-cloned from
`ea8dde5f` (the owner's commit preserving my session-447 log as
`docs/session_448.md` + the external mirror-refresh doc), the
environment rebuilt from scratch (PG 17 rootless initdb · Redis ·
the venv · backend + web), and the smoke matrix re-proven green on
the rebuilt stack.

**The external finding (validated at source THIS session):**

1. **Bug #4 — the missing comma at `database_schema.sql:8683`** (MY
   P221 wave's own defect): in the final `chk_event_log_action`
   re-derive, the line `'IGDS_APPROVAL_DECLARED',
   'IGDS_APPROVAL_WITHDRAWN'` lacked its trailing comma before
   `'MFA_DEVICE_LOCKED'` — Postgres concatenates adjacent string
   literals separated only by a newline, so the CHECK admitted
   ONE bogus word `'IGDS_APPROVAL_WITHDRAWNMFA_DEVICE_LOCKED'`
   and NEITHER real word. Every `MFA_DEVICE_LOCKED` /
   `IGDS_APPROVAL_WITHDRAWN` audit emit then failed its CHECK —
   swallowed fail-open in production (silent audit-row loss), and
   in the test suite poisoning the enclosing transaction (36
   failures on a fresh mirror load). Count-based gates stayed
   green (the census holds, the suite counts hold) — only
   execution on a FRESH load exposes it. **The owner's fix
   (`ea8dde5f`) landed the comma at source — verified at HEAD
   this session, and my freshly-loaded DBs verified word-for-word
   (both real words present as separate CHECK entries).**
2. **The stale guide-window pin** — `test_api_guide_routes_p207.py`'s
   sweep-note head window outgrown again (P214 note at byte 5544
   past the 5000 window) — widened to 6000, the P219 convention.
   Also landed at `ea8dde5f`; verified at HEAD.

**The gap this wave closes (the finding's own demand):** the doc
prescribes the regression shape — *"a fresh-load constraint-word
census (the live `pg_get_constraintdef` word list must contain both
words as separate entries)"* and the doctrine — *"after any rung
that re-derives the audit vocabulary, diff the LIVE constraint word
list against the file's final block; a missing comma is invisible
to every count-based gate"* — but NO standing gate enforces it.
The p103 single-source gate compares the FILE's seven blocks to
EACH OTHER (all identical ⇒ pass — even when all seven share the
same missing comma); nothing diffs the file's words against the
LIVE database's `pg_get_constraintdef` truth, and nothing scans
the file for the adjacent-literal-concatenation class at the
`chk_event_log_action` sites.

**The fix — the standing gate `tests/security/test_audit_vocab_live_census_p222.py`:**

1. **The adjacent-literal scanner (the class detector):** at every
   `chk_event_log_action` vocabulary site in `database_schema.sql`,
   a word-literal line NOT ending in a comma followed by a next
   line beginning with a word-literal is the concatenation defect
   class (the benign multi-line literals elsewhere in the file —
   the p158 `||`-style comment continuations — are NOT at these
   sites; the scanner is scoped to the vocabulary blocks only, no
   false-positive surface).
2. **The live-census pair (the execution truth):** the live
   `pg_get_constraintdef(oid)` word list on the TEST database
   (loaded fresh from the file at session start — the doctrine's
   exact shape) must contain BOTH the IGDS pair words AND every
   word the file's final block carries, as SEPARATE entries — no
   merged word, no missing word. This is the row that would have
   caught bug #4 the day P221 shipped it.
3. **The words-count parity row:** the live word-list count must
   equal the file's final-block word count (the honest-parity
   arithmetic — a merged word shows as count drift, a missing word
   as a subset failure; both arms catch it independently).
4. **The doctrine pin:** the schema file carries the P222 doctrine
   comment (the diff-the-live-constraint lesson) beside the rung's
   changelog row — the future rung-writer's tripwire.

**The shape:** ONE gate module (11 rows) + the doctrine comment +
the changelog row. NO schema rung, NO count change (the corpus
HOLDS at backend 3842 + 11 = 3853, badge 5242 + 11 = 5253 — the
honest arithmetic), NO API change, NO doc-surface change beyond
the corpus bump + the register rows.

## Leg A — the RED-first gate (the module that fails on the unfixed tree)

`tests/security/test_audit_vocab_live_census_p222.py` — 11 rows:

1. **The scanner rows (4):** every vocabulary site's word-literals
   are comma-terminated (the class detector); the site count is
   exactly 7 (the single-source family's own figure); the IGDS
   pair appears at all 7 sites; the MFA_DEVICE_LOCKED word appears
   at all 7 sites.
2. **The live-census rows (4):** the live constraint word list
   contains both IGDS words as separate entries; it contains
   MFA_DEVICE_LOCKED (the word the merged literal destroyed); the
   live count equals the file's final-block count; no merged word
   (the `\bWITHDRAWNMFA\B`-style concatenation shape) exists in
   the live list.
3. **The parity row (1):** file-final-block word set == live word
   set (the subset AND superset — both directions).
4. **The doctrine pin (1):** the schema file carries the P222
   doctrine comment naming the missing-comma class.
5. **The control (1):** a genuinely-merged literal planted in a
   scratch copy of the final block FAILS the scanner (the
   detector's own proof — the row that would have caught bug #4).

RED expectation on the unfixed tree: the live-census rows would
fail against a merged-word constraint (they pass on THIS tree —
the owner's fix landed first; the control row proves the detector
works either way).

## Leg B — the gate module + the doctrine comment + the changelog row

The module rides the p103 house shapes (SCHEMA_FILE read, the
django test-DB connection for the live census). The doctrine
comment lands beside the v1.2.67 rung row in the schema file's
changelog.

## Leg C — the fallout forecast

The corpus bump (backend 3842 → 3853, badge 5242 → 5253 — the
honest arithmetic, the P220/P221 lesson applied twice) + the
register surfaces (the README badge, the manifest, the
count-bearing docs). No test-family fallout (the gate is additive;
no fixture touches it).

## Leg D — the verification + docs batch

The full matrix re-run (pytest [3842 + 11] · vitest 1314 · e2e 86)
· the honest corpus bump · CHANGELOG 3.99.55 · the API guide 3.99.29
register row · docs/session_449.md · the worklog entry · the sandbox
SKILL's P222 notes (the recycle-rebuild procedure + the live-census
gate) · the canonical screenshot set · the commit + the wrapper push.

## The open decisions (this session's own calls, made and recorded)

1. **The gate audits the TEST database's constraint** (loaded fresh
   from the file at rebuild — the honest fresh-load posture the
   doctrine demands); the dev DB's census is the operator's own
   re-apply discipline (documented in DEPLOYMENT §13's ladder row,
   not gated — the test DB is the reproducible truth).
2. **The scanner is scoped to the vocabulary sites ONLY** — the
   file-wide adjacent-literal scan the external doc ran produced 4
   hits, 3 of them benign intentional multi-line literals; a
   file-wide gate would pin those 3 as permanent false-positive
   surface. The vocabulary sites are where the CHECK words live;
   the class is scoped where it bites.
3. **The control row plants the merged literal in a SCRATCH
   string** (never the file) — the detector's proof needs no
   tree mutation.

## The standing register after this wave

The P216 register's four remaining rows (F7 supersession, the
payment reconciliation, the F8 public route, the UEN entity-claim)
— unchanged, each its own schema rung + ADR + dedicated wave.
The external-finding wave (bug #4's regression gate) is CLOSED.

---

## The execution record (session 449 — the plan validated, then executed)

Executed as written, with one material find recorded: the plan's Leg A
expected the live-census rows to pass on the fixed tree — they did,
but **the scanner row (a1) failed first**, finding **six additional
latent sites of the missing-comma class** in vocabulary blocks 2–7
(the intermediate `ALTER ... ADD CONSTRAINT` re-derives — the owner's
`ea8dde5f` fixed only the final block at line 8683). Any standalone
re-apply from those blocks would CHECK-fail-swallow every
`MFA_DEVICE_LOCKED` / `IGDS_APPROVAL_WITHDRAWN` /
`MFA_DEVICE_OPERATOR_UNLOCK` / `RECOVERY_CODE_USED` emit. The fix: 18
word lines comma-terminated across the seven blocks (the first
mechanical attempt corrupted two block headers via a
mutate-while-iterating regex — caught by the block-count check,
reverted, and re-done with a clean single-pass `pat.subn`; the
lesson: never `finditer`-and-splice on offsets mid-mutation). Both
live DBs re-applied from the fixed file (39 words, 0 merged words,
census 141 policies holds). The gate then GREEN 11/11. The final
matrix: pytest **3853/3853** (3842 + 11, the honest arithmetic
confirmed by the collected count) · vitest 1314/1314 · e2e 86/86 ·
ruff 0 · the corpus gates green (badge 5253, the schema version
HOLDS at v1.2.67 — no rung). Leg D's artifacts (the docs batch, the
canonical screenshot set, the wrapper push) executed in full.

# REMEDIATION PLAN — P225 — 2026-12-15 (session 455)

## The LSG8-L04 README Current Status manifest-parity wave (report 6's stale-figures row closed TDD-first; NO schema rung — the version HOLDS at v1.2.68, the census HOLDS at 42/141)

The head: the owner's session-log commit `419fe8be` (adding
`docs/session_454.md` — my own P224 session record; the codebase
unchanged since my push `4ee78ef8`). The baseline re-verified green
first (fast gates 45/45 · ruff 0 · vitest/tsc/eslint hold · pytest
3876/3876 · mobile-nav 7/7 live — the THIRTEENTH consecutive proof,
NO TailwindCSS v4 bug).

## The finding (report 6's LSG8-L04 — Low, Verified)

The README's `Current Status` table carried figures three-plus
months stale: `924 unit tests` (the manifest says 1314), `2235 tests
passing` (3876 at the session's head), `v1.2.19` (the schema header
says v1.2.68). The same file's header block and the corpus-truth
gates carried the live numbers — the table was the one surface nobody
pinned. An operator reading the table makes release decisions from
stale counts (L04's own impact statement).

## The fix (the audit's recommended shape)

1. **Leg A — the gate first (TDD):**
   `tests/security/test_readme_status_table_p225.py` (3 rows): the
   frontend row's unit figure must read the manifest's `web_unit`; the
   backend row's passing figure must read the manifest's `backend`;
   the database row's version must read the schema header's own
   figure. RED 3/3 on the unfixed tree (the stale figures confirmed).
2. **Leg B — the three rows re-aimed:** the frontend row (1314 unit
   tests + 86 e2e), the backend row (3879 tests passing — the wave's
   own +3 rides the same commit), the database row (v1.2.68). The
   rows' historical prose keeps its content; only the leading
   figures re-aim (the corpus-truth doctrine's own shape).
3. **The corpus re-aimed in-step:** badge 5276 → 5279 (backend
   3876 → 3879); the AGENTS/PAD/CLAUDE/README/backend-README/
   TESTING.md rows; DEPLOYMENT §7's expected-output comment; the
   docker runner's expect-lines + README totals; the Hostinger
   skill's figures (the p110 arithmetic shape); the poster's tile +
   meta description (5,279).

## The standing asks riding this wave

- **The screenshots (the standing ask deferred from P224):** the
  session-455 10-page set (2714-2723) — login, dashboard, invoices,
  ledger, settings, banking, reports, the Trial Balance TAB, the
  mobile nav closed + open. All 10 pixel-verified non-blank
  (non-white > 0.98) and pairwise distinct (the flat trial-balance
  shot was a duplicate of the reports frame — caught by the pixel
  check, re-captured through the tab click). The capture script:
  `scripts/capture-screenshots-session455.js` (the session-402
  shape, the next numbering slot).
- **The `.env.example` zero-drift check:** exact key parity with the
  live `.env` — no missing rows, no extra rows (verified by key-set
  diff, empty).

## The owner's standing IGNORE instruction (applied, unchanged)

The dev/demo posture family stays IGNORED (LSG8-C01/H01/H02/M07/M08/
L02/L03 — the z_sandbox tunnel mirrors are intentional dev/demo
environments; no setting changes).

## The register after this wave

The P216 register's four remaining rows (F7 supersession, payment
reconciliation, F8 public route, UEN entity-claim) stay registered —
each its own schema rung + ADR + dedicated wave. The report-5/report-6
actionable rows are now ALL closed or registered: M01 (P224), M02/
M03/M05/M06/M09/L01 (P223), L04 (this wave); M04/M07/M08 the
registered redesigns; L02/L03 the dev/demo posture family (IGNORED).

---

## The execution record (session 455 — the plan validated, then executed)

**Leg A:** the gate RED 3/3 (the three stale figures confirmed as
the audit stated). **Leg B:** the three rows re-aimed; the gate GREEN
3/3. The corpus family re-run green (90 gates across p84/p159/p178/
p213/p214/p216/p110/p141/p154/p160 + the P225 gate). The full battery:
**pytest 3879/3879** (3876 + 3, honest arithmetic). The corpus
re-aim: badge 5279; every surface the p84/p159/p178/p213 families
pin now reads the manifest's figures.

The screenshots: the 10-page session-455 set (2714-2723), 10/10
pixel-verified non-blank, pairwise distinct, the mobile-nav pair the
THIRTEENTH consecutive live proof of the TailwindCSS v4 verdict.

The final matrix: pytest **3879/3879** · vitest 1314/1314 · tsc 0 ·
eslint 0 · ruff 0 · corpus-drift / poster-truth / docker-stack gates
green · census HOLDS 42/141 · badge 5279.

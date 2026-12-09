# LedgerSG — Remediation Report P84: The Corpus-Truth Pass (The Standing Gate That Pins Every Status Surface) + The Date-Line Test-Stability Defect (found live)

**Date executed:** 2026-12-03 (session 187/188) · **Base:** `6d788d9e` (main)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-03_P84.md` · **Session log:** `docs/session_188.md`
**The finding:** audit report 2's **F-06 (MEDIUM, VERIFIED)** — *"Systemic documentation drift (headers current, bodies stale)"* — re-verified across the corpus this session before execution, PLUS a live defect caught by the fresh-session baseline re-run (the exact class the reproduce-the-baseline-before-any-change doctrine exists to catch).

## 1. The verified findings

### Finding A — the date-line window defect (executed RED, live, before any change)

The fresh-session baseline re-run on the untouched tree: `pytest -q` → **1 failed, 1323 passed** — `tests/peppol/test_overdue_sweep_p83.py::test_sweep_iterates_every_org` (the P83 sprint's own test). Root cause (probed live at 16:08 UTC / 00:08 Singapore):

- The sweep task filters `due_date__lt=timezone.now().date()` — the **UTC** calendar date (`USE_TZ=True`).
- The test fixtures used `date.today()` — the **server-local** date (UTC+8 under the repo's `TIME_ZONE="Asia/Singapore"`).
- Between **16:00 UTC and midnight UTC** the two disagree: `date.today()` = 2026-12-04 vs the task's 2026-12-03. The fixture "past-due" date (today − 1 = 2026-12-03) was NOT `< 2026-12-03` under the task's clock — never marked, assertion failed.
- The P83-time run passed only because it executed **inside the agreement window** (Singapore daytime = both dates equal). A test whose truth depends on the wall-clock hour is not a valid gate.

**The fix:** every fixture date in the suite now derives from `_today()` — `timezone.now().date()`, the SAME clock the task filters with. The suite is date-line-independent at any hour; the full-suite re-run (the exact context where the defect surfaced) is green.

### Finding B — the status-corpus drift (F-06's named surfaces, re-measured live)

| Doc | Surface | Stale → Live |
|---|---|---|
| README.md | Test Suites intro | **2,096** (1257+786+53) → 2,176 (1328+795+53) |
| README.md | Backend Suite row | **1270** → 1328 |
| README.md | Frontend Unit row | **786 (95 files)** → 795 (97 files) |
| README.md | expected-output comment | **1279** → 1328 |
| CLAUDE.md | Frontend status row | **779 unit + 48 e2e (11+37)** → 795 + 53 (15+38) |
| Project_Architecture_Document.md | Test Coverage row | **2,026 = 1199+779+48** → 2,176 = 1328+795+53 |
| docs/DEPLOYMENT.md | §7 expected-output comment | **1279** → 1328 |

(The historical changelog lines — the per-sprint "The gate" blocks, AGENTS' sprint narratives, PAD's per-sprint notes, DEPLOYMENT §16 — carry their era's numbers VERBATIM by doctrine: history, not status; deliberately outside the gate's walk.)

## 2. The executed remediation (TDD RED-first, +4 tests, all GREEN)

- **T1 — the standing corpus-truth gate** (`tests/security/test_no_status_corpus_drift_p84.py`, 4 tests): the six-surface walk (+ the README badge) asserting each carries `scripts/status_manifest.json`'s numbers; the manifest self-consistency check (badge_total == backend + web + e2e; the e2e split sums); the stale-marker guard (the known-stale values — 2,096 / 2,026 / 1199 / 1270 / 1279 / 779+48 — may not reappear in the status regions); the generator render check. **RED pre-fix** (2 failed: the walk + the stale-marker guard — exactly the named stale surfaces) → **GREEN 4/4 post-corrections**.
- **The single source + the generator**: `scripts/status_manifest.json` (backend 1328 · web_unit 795 · e2e 53 = 15 always + 38 gated · badge_total 2176) + `scripts/status_block.py` (renders the canonical one-line status string; `python3 scripts/status_block.py` prints it for any docs edit).
- **T2 — the six surfaces corrected** (the table above) — every surface now cites the gate.
- **T3 — the date-line fix** (Finding A): the `_today()` rework — the sprint's found-live bug, fixed before the remediation proper (the doctrine's own order: reproduce the baseline, diagnose, fix, then sprint).
- **The docs batch:** the four governing headers (CLAUDE 2.82.0 / SKILL 2.66.0 / PAD 3.71.0 / AGENTS P84 status block), the API guide 3.18.0 + the P84 addendum (no API-surface change), DEPLOYMENT's §16 P84 revision, both posters, the sandbox-setup runbook skill (the four observed recycle shapes incl. the SURVIVED-host class this session validated; the §9b corpus-gate + date-line doctrine; two new troubleshooting rows; frontmatter read_when additions), `.env.example`'s P84 sweep entry (zero drift, sixteenth consecutive re-verification).

## 3. The gate (post-change, every number executed)

pytest **1328P/0F/0S ×2** (1324 + the gate's own 4; the date-line fix re-proven inside the FULL suite run — the exact context where the defect first surfaced) · vitest **795/795** (inertness — zero web source change) · tsc 0 · eslint 0 · ruff 0 (all touched files, the closed-class selector included) · mypy **631/823 — unchanged, the ratchet holds** · **e2e:full 53/53** (5.2m, the live stack) · the p47/p48/p53/p54/p55/p58/p62/p63/p72f3/p83 probes PASS (**10/10**) · the new corpus-truth gate 4/4 · **mobile-nav 17/17 + the translate probe PASS — the TWENTY-FIRST consecutive sprint, NO TailwindCSS v4 bug (first-run PASS, re-proven POST-change)** · 8 screenshots (624-631) DOM-truth asserted + pixel-verified · npm audit 0 (+ `--omit=dev` 0) · the `.env.example` sweep holds (zero drift).

## 4. The deferred register (honest, unchanged from the audit's sequencing)

P85 — the membership-cache invalidation on revoke/role change + the RLS trust-boundary claim rewording + the SECURITY DEFINER read functions + the claim-precision remainder (F-07/08/09). P86 — the BCRS per-line UI affordance + the Quick Start/archive/LFS/skills-submodule hygiene (F-11/12/13). Period-end FX revaluation remains the roadmap item (P82's documented non-goal).

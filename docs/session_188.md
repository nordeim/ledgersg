# Session 188 — the P84 sprint log

**The brief:** the standard six-phase prompt (the corpus now includes
session_187 — the P83 transcript the user committed at `6d788d9e`).

**The environment:** the SURVIVED host — the repo, PG 17 with its
data, Redis, the venv, node_modules + chromium-1208 all intact; the
stack up (backend 200 · web 307). The fresh-session baseline re-run
caught a REAL DEFECT before any change was made: **pytest 1 failed,
1323 passed** — `test_sweep_iterates_every_org` (my own P83 test)
FAILED, while every other gate reproduced (vitest 795/795 · tsc/eslint
0 · mypy 631/823 · mobile-nav 17/17 + translate PASS · the p83 probe
9/9).

**The live finding (diagnosed before any change): the the date-line
window defect.** The sweep task filters
`due_date__lt=timezone.now().date()` — the **UTC** calendar date
(Django USE_TZ=True). The P83 test fixtures used `date.today()` — the
**server-local** date (the sandbox clock runs Singapore-aligned,
UTC+8). Between **16:00 UTC and midnight UTC** (00:00–08:00 Singapore)
the two disagree: at the 16:08 UTC session start, `date.today()` =
2026-12-04 but the task's UTC date = 2026-12-03, so `inv2`'s "past-due"
fixture (today − 1 = 2026-12-03) was NOT `< 2026-12-03` under the
task's clock — never marked. The P83-time run passed only because it
executed inside the agreement window (Singapore daytime). **Fixed:**
every fixture date now derives from `_today()` —
`timezone.now().date()`, the task's own clock — the suite is
date-line-independent at any hour (4/4 standalone; the full-suite
re-run is the exact context where the defect first surfaced).

**The sprint (audit report 2's F-06 — the P83 deferred register's next
item, re-verified across the corpus this session: the status bodies
had drifted behind the headers — README 2,096 vs the live 2,176; the
1270/1279 backend rows vs the live 1,328; the 779/48 frontend row vs
the live 795/53; the PAD 2,026 table vs the live 2,176):** (1) the
**standing corpus-truth gate**
(`tests/security/test_no_status_corpus_drift_p84.py` — 4 tests: the
six-surface walk + the manifest self-consistency + the stale-marker
guard + the generator render; **RED** while the surfaces carried the
stale values → **GREEN** after the corrections); (2) the **single
source** (`scripts/status_manifest.json` — backend 1328 · web 795 ·
e2e 53 = 15+38 · badge 2176) + the **generator**
(`scripts/status_block.py`); (3) the **six status surfaces corrected**
(the README test-suite intro + backend row + frontend-unit row +
expected-output comment + badge, the CLAUDE frontend row, the PAD Test
Coverage row, DEPLOYMENT §7's comment) — the historical changelog
lines carry their era's numbers VERBATIM by doctrine, deliberately
outside the walk; a future suite-count change without a manifest bump
now FAILS the suite — the "headers current, bodies stale" drift class
is structurally impossible.

**The gate (post-change, every number executed):** pytest **1328P/0F/0S
×2** (1324 + the gate's own 4) · vitest **795/795** (inertness — zero
web source change) · tsc 0 · eslint 0 · ruff 0 (all touched files) ·
mypy **631/823** (unchanged) · **e2e:full 53/53** (5.2m) · the
p47/p48/p53/p54/p55 + p58/p62/p63/p72f3/p83 probes PASS (10/10) ·
**mobile-nav 17/17 + translate — the TWENTY-FIRST consecutive sprint,
NO TailwindCSS v4 bug (first-run PASS, re-proven POST-change)** · 8
screenshots (624-631) DOM-truth asserted + pixel-verified · npm audit 0
(+ `--omit=dev` 0) · the `.env.example` sweep holds (the P84 entry,
zero drift).

**The docs batch:** the six corpus surfaces themselves (the gate's
target) + CLAUDE 2.82.0 / SKILL 2.66.0 / PAD 3.71.0 headers + status;
AGENTS.md's P84 Current Status; the API guide 3.18.0 + the P84
addendum (no API-surface change); DEPLOYMENT's §16 P84 revision;
the posters (ds1 + qw4); the sandbox-setup runbook skill (the user's
explicit ask — the four observed recycle shapes incl. this session's
SURVIVED-host class, the §9b corpus-gate + date-line doctrine section,
the two new troubleshooting rows, the frontmatter read_when additions);
`.env.example`'s P84 entry; worklog + this session log.

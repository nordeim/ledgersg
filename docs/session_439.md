# Session 439 (2026-12-15) — P217: the invoicing-truth + settings-surface wave

**The brief:** the owner's 2026-12-15 continuation session — the workspace
re-cloned at `cd0b02e0` (the four 2026-12-15 audit reports at HEAD), the
sandbox FULLY-REBUILT via the §1–§7 path, the baseline matrix re-proven
green, the four audit reports validated at source, the P217 plan written
(`docs/REMEDIATION_PLAN_2026-12-15_P217.md`), its five actionable
code-level residuals closed TDD-first, the fallout re-aimed, the corpus
bumped, the docs batch landed, the screenshots captured, the tree shipped.

**The environment (rebuild):** rootless PG 17 (`setup_pg_z.sh`), the
roles + both databases + the schema load (42/141 census on BOTH, the
`--set app_password` seam, the grants + the P199 statutory REVOKEs),
Redis 7.2.5 built from source, the venv (Python 3.12.16 / Django
6.0.11), `npm install` + the chromium-1208, the `.env` files verbatim
from `.env.example`, the framework migrate, the canonical substrate
bootstrap, both dev servers up (backend healthy, demo login 200, web 307).

**The baseline re-proven BEFORE any change:** pytest **3791/3791** ·
vitest **1314/1314** (160 files) · e2e:full **86/86 first-run clean** ·
the mobile-nav family **13/13 live** under per-run credentials (the
Tailwind v4 `translate` compiled-contract row + the axe scan — **NO
TailwindCSS v4 bug, the fifth consecutive live proof**) · ruff 0 ·
mypy product 0/0 · tests ratchet 3441 · rls_smoke 17/17 · the corpus
gates 31/31 · the env sweep zero drift.

**The four 2026-12-15 audit reports validated at source:** the
dev/demo posture family (C-01/H-01/H-02 rows) IGNORED per the owner's
standing instruction; the five actionable code-level residuals named
(each carried by ≥2 of the four reports): the DocumentSummaryView
mis-statement (A3-M01), the manual-journal guard over-block
(A3-M02/LSG-M08), the blanket IntegrityError→UEN mapping (A3-L03/
LSG-L04), the CN-against-DRAFT gap (A3-L01), the gst_dereg_date
silent-unwritable settings surface (LSG-M02). The P216-registered
redesign family stays REGISTERED.

**The sprint (TDD RED-first, +16 backend tests → 3807):** the gate
`tests/invoicing/test_summary_journal_org_truth_p217.py` RED 11 rows →
GREEN 16/16 after Leg B (the five code-seam edits: the summary's
AR/AP split through the dashboard service's own netting semantics; the
journal guard narrowed to the is_control + GST/RE code family; the
constraint-name mapping; the CN original's post-approval family; the
gst_dereg_date settings surface). The fallout re-aimed in-step: the
p11/p14/p38 CN-posting fixtures approve their originals; the p89
summary query budget ≤7 (the split's four walks); the p187 quantize
pin 77→79 (the two money() sites); the p213 poster tile re-aimed.

**The verification matrix after:** pytest **3807/3807** (exit 0) ·
the corpus bump `scripts/bump_status_corpus_p217.py` (backend 3791 →
3807, badge 5191 → 5207, the twelve surfaces: README badge+row,
AGENTS/PAD headers+rows, CLAUDE row, DEPLOYMENT §7, TESTING.md, API
guide rows, poster tile+meta+prov, sandbox skill, hostinger skill, the
docker family) · vitest 1314/1314 · e2e 86/86 · ruff 0 · the mobile-nav
verdict standing. NO schema rung — v1.2.65 holds, the census holds at
42/141.

**The docs batch:** CHANGELOG **3.99.50**; the API guide **3.99.24**
(the P217 register row: the summary envelope pair + the settings
PATCH's new field + the CN-original contract + the journal-guard
narrowing + the integrity error contract); the poster re-aimed at P217;
this session log; the worklog entry.

**The session artifacts:** the canonical screenshot set **2600-2607**
(the 8 standing surfaces on the reset canonical substrate, including
the 375px mobile-nav open drawer).

**The tree shipped:** commit on `main`, pushed via the SSH wrapper
(the operator key materialized outside the repo and shredded after
the push, the remote ref verified equal to local HEAD).

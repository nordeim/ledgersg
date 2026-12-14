# REMEDIATION PLAN — P213 — 2026-12-14 (session 426)

## The unpinned-surface truth wave — the poster's stat-tile family + the Hostinger skill's live rows (the same drift class P212's F-A closed on the docker family, found this session on TWO more unpinned surfaces) + the standing gate that pins them

The head: the standing audit sweep for stale live-figure surfaces (the
class P212's F-A closed — "the docker-family addendum surfaces sit
OUTSIDE the corpus gate's pinned set; exactly how the drift slipped
through a green gate") re-run this session across EVERY unpinned
docs surface found **two more surface families carrying stale live
figures** while the ten corpus-pinned surfaces all read current
(the p84 gate passes green — the drift class is structural, not
content: the pinned set is finite):

- **F-A — the poster's stat-tile family (`docs/ledgersg_poster.html`):**
  the tests badge + the stat-note carry the current 3742/1314/86/5142
  (the corpus bump script's pinned trio — badge + stat-note + meta
  description), but the SAME poster's stat TILES + the prov line +
  the sprint-era link block carry the **P178-era snapshot**: the
  "RLS policies · FORCE on tenant tables" tile reads **129** (the
  live census is **141** — pinned by the p198-class gates and the
  docker runner's own expect-line); the "Domain objects · 7
  PostgreSQL schemas" tile reads **39** (the live census is
  **42**); the no-JS/screen-reader fallback text under the tests
  counter reads **4,268** (the live badge is **5,142** — a
  sighted/no-JS and a screen-reader divergence on an
  accessibility surface); the prov line reads "Figures as of sprint
  P178 · **schema v1.2.47** · manifest 2026-12-11" (the live schema
  is **v1.2.65**; the top HTML comment separately reads v1.2.61 —
  the poster carries TWO mutually-inconsistent stale schema
  versions); and the sprint tile + the register link name "latest
  **P178**" + `REMEDIATION_PLAN_2026-12-11_P178.md` (twelve waves
  stale).
- **F-B — the Hostinger skill's live operational rows
  (`docs/ledgersg-hostinger-vps-deployment_SKILL.md`):** the "End
  state this skill produces" block reads "backend venv (**Django
  6.0.10**)" (the manifest pins **6.0.11** — the P212 bump never
  reached this surface; the pip-install comment at §7 carries the
  same stale 6.0.10); the end-state figures read "pytest
  **3594/3594**, vitest **1312/1312**" (the live manifest reads
  **3742/1314**); and the §11 "Manifest for the validated tree" row
  reads "pytest **3594** · vitest **1312** (160 files)" (same
  staleness) + the p110-gate comment's "3593 passed + this 1 =
  3594/3594" arithmetic.

The exposure read: these are operator-facing surfaces, not
decoration — the poster is the project's public claims surface (a
visitor's first read of the platform's security posture: the RLS
policy count and the domain-object census are the multi-tenancy
claims), and the Hostinger skill is a runbook a fresh host follows
(the Django row names what the venv WILL install; the figure rows
are the expect-lines an operator diffs a live run against — a
3594-expect against a 3742-yield reads as a mystery delta, exactly
the confusion class the corpus-truth doctrine exists to prevent).
The same wave as P212's F-A: the fix is BOTH the surface
corrections AND the standing gate that pins the class shut.

## 0a. Source-validation ledger (every row measured at THIS tree, `96b17ec7`)

- **The environment battery (the P212 matrix's own shape, re-proven
  before any change):** PG 17 rootless :5432 (both databases live,
  the schema header v1.2.65), Redis :6379 (PONG), the backend :8000
  healthy (`{"status":"healthy","database":"connected"}`), the web
  :3000 (307), the venv (Python 3.12.16 / Django 6.0.11), the
  vitest/playwright configs intact, the mobile-nav contract specs
  intact. All four services SURVIVED the recycle with their
  processes alive (the P186 shape — zero rebuild).
- **The baseline re-proven BEFORE any change: pytest 3742/3742**
  (7:01, zero failures — the P212 matrix reproduced exactly, zero
  flakes).
- **The posture pair (the per-session cadence row): pip-audit 0
  known vulnerabilities** (only the editable-skip table) · **npm
  audit 0** (prod + full) — the P212 closure holds.
- **The four 2026-12-13 audit reports re-validated at THIS tree**
  (the standing ritual): every code-level row closed by the
  P206–P211 waves (the closure gates all green inside the 3742);
  the dev-posture family IGNORED per the owner's standing
  instruction; R9-L6 parked per the P16 doctrine; the
  phone/fax-masking residuals unactionable without live canonical
  data. No new actionable rows.
- **The recent-changes audit (the owner's own ask, fresh eyes):**
  the P211 notification seam re-read end-to-end (the service's calm
  doctrine + all four call sites verified: mfa_service ×3 [the TOTP
  lock, the recovery consume, the disarm] + webauthn_service ×1
  [the passkey twin's lock]); the P212 floor module re-read (the
  three rows + the pin sweep); the mobile-nav shell re-read (the
  P23/FE-M1 translate-in-transition-list fix + the P13/H-2
  visibility contract + the focus trap — all intact; the e2e
  family re-proves it live in the matrix below).
- **F-A measured:** the poster's tiles read 129/39/4,268 (vs the
  live census 141 policies / 42 objects — measured against the
  test DB this session — and the manifest badge 5142); the prov
  line reads "sprint P178 · schema v1.2.47 · manifest
  2026-12-11"; the top comment reads "Schema v1.2.61"; the sprint
  tile + both plan links name P178; the stat-note + the badge
  (the corpus-pinned trio) read current 3742/1314/86/5142 — the
  poster is HALF-current, exactly the half-and-half shape the
  bump script's finite pinned set produces.
- **F-B measured:** the Hostinger skill's live rows read Django
  6.0.10 (the end-state row + the install comment) vs the
  pyproject pin `django==6.0.11` (line 24); the figure rows read
  3594/1312 (the end-state block, the validated-tree manifest row,
  the p110-comment arithmetic) vs the manifest's 3742/1314/86/17.
- **The corpus-pinned surfaces re-verified current** (the p84 gate
  green inside the baseline): README ×4, CLAUDE, PAD, DEPLOYMENT
  §7; the docker-family addenda (P211 + P212) verified current;
  the runner expect-lines read 3742/1314/86; the API guide reads
  3.99.19; the CHANGELOG reads 3.99.45. The hostinger_vps_codebase
  status doc is era-stamped by design (session_412/P205 — a
  historical validation record, deliberately outside the walk).

## 1. The legs (TDD — every RED measured against the current tree before its fix)

- **Leg A — the standing unpinned-surface truth gate (RED-first):**
  the new module `tests/security/test_unpinned_surface_truth_p213.py`
  pins the two surface families to the LIVE truth sources (the
  manifest, the schema header, the live census, the pyproject pin,
  the docs/ plan register):
  1. **the poster's census tiles** — the RLS-policies tile's
     `data-n`/`data-final`/fallback/sr-only all carry the LIVE
     policy census (the DB-derived count, the p198 idiom), and the
     domain-objects tile's the same for the object census (RED:
     129/39 vs the live 141/42);
  2. **the poster's tests fallback** — the no-JS fallback text and
     the sr-only companion equal the manifest badge total
     (RED: 4,268 vs 5,142);
  3. **the poster's schema versions** — BOTH schema-version
     surfaces (the top HTML comment + the prov line) equal the
     schema file's VERSION header (RED: v1.2.61/v1.2.47 vs v1.2.65);
  4. **the poster's sprint-era surfaces** — the "latest P###"
     tile text + both plan links name the highest-numbered
     `docs/REMEDIATION_PLAN_*.md` (RED: P178; turns GREEN when the
     poster is re-aimed at P213 in this same wave — the newest
     plan file lands with the fix, the p91 §13-ladder
     same-commit doctrine);
  5. **the Hostinger skill's Django rows** — the end-state venv
     row + the pip-install comment carry the pyproject's
     `django==X` pin (RED: 6.0.10 vs 6.0.11);
  6. **the Hostinger skill's figure rows** — the end-state block +
     the validated-tree manifest row carry the manifest's
     backend/web_unit/e2e (+ rls 17) figures (RED: 3594/1312 vs
     3742/1314/86).
  GREEN: the surface corrections (Leg B) — all rows green
  together.
- **Leg B — the surface corrections:**
  - the poster: the policies tile 129 → 141; the objects tile
    39 → 42; the tests fallback 4,268 → 5,142 (both the visible
    fallback and the sr-only companion — the a11y parity); the
    prov line "sprint P178 · schema v1.2.47 · manifest
    2026-12-11" → "sprint P213 · schema v1.2.65 · manifest
    2026-12-14"; the top comment's schema row v1.2.61 → v1.2.65 +
    the figures-era note re-aimed; the sprint tile "160+ · latest
    P178" → "210+ · latest P213"; BOTH plan links →
    `REMEDIATION_PLAN_2026-12-14_P213.md`;
  - the Hostinger skill: "backend venv (Django 6.0.10)" →
    "(Django 6.0.11)"; "# Django 6.0.10 etc." → "# Django 6.0.11
    etc."; the end-state figures "pytest 3594/3594, vitest
    1312/1312" → "pytest 3742/3742, vitest 1314/1314"; the §11
    validated-tree manifest row 3594/1312 → 3742/1314 (the e2e 86
    + rls 17/17 already current); the p110-comment arithmetic
    "3593 passed + this 1 = 3594/3594" → "3741 passed + this 1 =
    3742/3742".
- **Leg C — the docs batch:** CHANGELOG **3.99.46**; the API guide
  **3.99.20** (the P213 register row — NO API surface change; the
  p207 guide-route gate's version pin re-aimed in-step); the
  corpus bump `scripts/bump_status_corpus_p213.py` (the ten
  surfaces + the manifest: backend 3742 → 3742+N [N = the gate's
  own rows], badge 5142 → 5142+N); the session log
  `docs/session_426.md`; the worklog entry; the sandbox SKILL's
  lessons section (8a-novemdecies — the session's live lessons).
- **Leg D — the full matrix + the live proofs + the artifacts:**
  the whole battery (below) + the live proofs on :8000 (the health
  + the login 200 + the P210 read-posture surfaces) + the
  screenshots **2365–2372** (the login, the dashboard, the
  settings + settings#security, the invoices, the banking, the
  375px mobile-nav drawer CLOSED + OPEN pair — the pair verified
  differing).

## 2. The fallout forecast (the honest count, pre-registered)

- The new module adds its own rows to the backend suite (the
  corpus math: 3742 → 3742 + N); ZERO existing tests are expected
  to move (a docs-only wave — no production code, no schema rung,
  no web-code change).
- The mypy tests pin: the module is written fully-typed — the pin
  is expected to HOLD at 3441 (a raw-error count, not a module
  count).
- The corpus bump moves the ten pinned surfaces + the manifest in
  one step (the p84 gate stays green through the bump).
- The P213 plan file itself is F-A row 4's expected value: the
  plan, the poster re-aim, and the gate land in the SAME commit
  (the same-commit doctrine, or the gate reads RED on its own
  wave's plan file — the p91 precedent's shape).

## 3. The verification matrix (the canonical invocations, all to run this session)

pytest 3742 + N (the full battery, single-process `pytest -q
--reuse-db --no-migrations`) · vitest **1314/1314** (160 files) ·
tsc 0 · eslint 0E/0W · ruff ×2 0 (product + scripts) + the BARE
gate clean · mypy ratchet 0/0 (product) + the tests pin ·
rls_smoke **17/17** (the :8001 app-role daemon) · the docker
backend-stack gates (static — inside the suite) · e2e:full
**86/86** (the canonical runner, the mobile-nav family inside: the
P12/A-1+A-2, P13/H-2 + M-1, P23/FE-M1 translate-contract specs —
the standing TailwindCSS v4 verdict re-proven: **no v4 bug at this
tree**) · the corpus-drift gate 4/4 · the env sweep zero-drift ·
pip-audit 0 / npm audit 0 (re-proven above) · the live proofs
(login 200 + the read-posture surfaces 200 on :8000) · the
screenshots 2365–2372 (the drawer pair verified differing).

## 4. What this wave deliberately does NOT do

- No schema rung — v1.2.65 holds, the census HOLDS at 42/141.
- No production code, no API-surface change, no web-code change —
  a docs + gate wave (the corpus math is the only suite delta).
- The dev-posture family + the demo-credential literals stay
  IGNORED per the owner's standing instruction; R9-L6 stays parked
  per the P16 doctrine; the phone/fax-masking residuals stay
  unactionable without live canonical data.
- The hostinger_vps_codebase status doc stays era-stamped (a
  historical validation record by design — the P205-era numbers
  are that host's measured record, not a live claim).

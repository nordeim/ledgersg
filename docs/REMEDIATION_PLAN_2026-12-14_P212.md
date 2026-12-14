# REMEDIATION PLAN — P212 — 2026-12-14 (session 424)

## The dependency-security wave — the Django 6.0.10 → 6.0.11 patch bump (the seven CVEs the standing pip-audit posture check surfaced at THIS tree) + the docker-family P211-addendum gap

The head: the standing security-posture check (pip-audit, re-run this
session at the P211 tree — the P70-era convention, lapsed since the
last run) reports **7 known vulnerabilities in exactly 1 package —
django 6.0.10** — every one fixed in the 6.0.11 patch release of the
same 6.0.x line (the audit's own fix_versions: 5.2.20 / 6.0.11 /
6.1.4):

- **CVE-2026-132092** — SQL injection in the `range` and `in`
  lookups under query aliases (the one row with real exposure
  surface through ORM query building at this tree);
- **CVE-2026-132809** — `django.contrib.gis.gdal.OGRGeometry.wkb`
  undersized buffer (contrib.gis is not installed/used here — inert
  at this tree);
- **CVE-2026-115868** — `truncatechars_html` /
  `django.utils.text.Truncator.chars()` (template-filter family);
- **CVE-2026-127929** + **CVE-2026-119642** — the admin changelist
  view-permission pair (the admin is gated OFF in production —
  `ENABLE_ADMIN` defaults false — and dev-only here);
- **CVE-2026-124827** — gis `RasterField` file creation (inert —
  no gis at this tree);
- **CVE-2026-125673** — `UpdateCacheMiddleware` /
  `django.views.decorators.cache` (the cache middleware is not in
  this stack's middleware chain).

The honest exposure read: four of the seven are inert at this tree
(no gis, no admin in production, no cache middleware), but the
`range`/`in`-lookup row touches the ORM lookup path every
django-filter surface rides, and the patch bump is a same-line
6.0.x PATCH release (no API/behavior change intended by the
framework) — the bump closes all seven at minimal risk. The npm
side re-proven clean in-step (`npm audit`: 0 vulnerabilities, both
prod and the full tree).

The second finding (F-A, the P211 docs batch's own gap): the
docker-family addendum surfaces — `docker/README.md` and
`docker/z-sandbox-tests-execution_SKILL.md` — both stop at the
P210 addendum (3726/1314/86, badge 5126) while the runner's own
expect-lines read 3739 and the manifest's badge reads 5139: the
P211 wave bumped the runner + the corpus-pinned surfaces but never
wrote the P211 addendum rows on those two files (they sit OUTSIDE
the corpus gate's pinned surface set — exactly how the drift
slipped through a green corpus gate).

## 0a. Source-validation ledger (every row measured at THIS tree, `adfd033c`)

- **The environment battery (the P211 matrix's own shape, re-proven
  before any change):** PG 17 rootless :5432 (both databases live,
  the schema header v1.2.65), Redis :6379 (PONG), the backend :8000
  healthy (`{"status":"healthy","database":"connected"}`), the rls
  daemon :8001, the web :3000 (307), the venv (Python 3.12.16 /
  Django 6.0.10), the vitest/playwright configs intact, the
  mobile-nav contract specs intact.
- **The baseline re-proven BEFORE any change: pytest 3739/3739**
  (7:16, zero failures — the P211 matrix reproduced exactly, zero
  flakes).
- **pip-audit (`--skip-editable`, the venv's own 2.10.1):** "Found
  7 known vulnerabilities in 1 package" — the django 6.0.10 rows
  enumerated above; every row's fix_versions includes 6.0.11; the
  index offers 6.0.11 (`pip index versions django`). **npm audit:
  0 vulnerabilities** (prod + full).
- **The four 2026-12-13 audit reports re-validated at THIS tree**
  (the standing ritual): every code-level row closed by the
  P206–P211 waves (F-09 closed at P211 — the notification service
  + the four call sites + the production SMTP knobs + the live
  AgentMail proof all re-read this session); the dev-posture
  family IGNORED per the owner's standing instruction; R9-L6
  parked per the P16 doctrine; the phone/fax-masking residuals
  unactionable without live canonical data. No new actionable rows.
- **The P211 deliverable re-audited with fresh eyes (the recent
  code changes — the owner's own ask):** the notification seam's
  templates' claims verified against the code (the disable DOES
  revoke every session — `blacklist_all_user_tokens` inside the
  atomic tail; a recovery code DOES clear the whole ladder — the
  conditional consume's ladder reset; a successful factor check
  DOES reset the ladder — `_record_success`); `AppUser.full_name`/
  `email` exist (the context dict's field access is safe); the
  AgentMail probe script is credential-clean (env-only, hosts only
  as defaults); the pin sweep v1.2.65 consistent (the schema header
  + the gate files); the corpus surfaces 5139 = the manifest; the
  P210-touched views (FiscalYearListView / GSTReturnListCreateView)
  carry the member-open read posture with the method-level write
  gates.
- **F-A measured:** `docker/README.md`'s latest addendum = P210
  (its expect-line note reads 3726/1314/86, badge 5126) and
  `docker/z-sandbox-tests-execution_SKILL.md`'s latest = P210 (the
  same counts) — vs the runner's actual expect-lines 3739/1314/86
  and the manifest's 5139. The corpus gate's pinned surfaces
  (README/CLAUDE/PAD/DEPLOYMENT) all read 5139 correctly (the gate
  passes — the two addendum surfaces are unpinned).
- **The manifest is single:** `apps/backend/pyproject.toml` pins
  `django==6.0.10` (line 24); the repo root's `requirements.txt`
  is the P9/S-4 stub (no second pin to drift — verified).

## 1. The legs (TDD — every RED measured against the current tree before its fix)

- **Leg A — the dependency-security floor gate (RED-first):** the
  new module `tests/security/test_dependency_security_floor_p212.py`:
  (1) **the CVE floor row** — the installed Django meets the
  6.0.11 floor (the seven-CVE register named in the module's
  docstring; RED at 6.0.10); (2) **the manifest↔venv coherence
  row** — the pyproject's `django==X` pin equals the INSTALLED
  version (the root-stub's own lesson class: a manifest that
  contradicts the environment is a silent-drift trap; this row
  passes pre-bump as the control — both read 6.0.10 — and proves
  the bump left no drift behind); (3) **the floor-constant row** —
  the module's own `DJANGO_CVE_FLOOR` constant parses as (6, 0, 11)
  (the floor the row-1 assert rides — the register's own
  self-check). GREEN: the pyproject bump `django==6.0.10` →
  `django==6.0.11` + the venv reinstall (the editable install
  re-resolves the pin) — all three rows green together.
- **Leg B — the posture re-proof (the operator-side evidence):**
  pip-audit re-run on the bumped venv → **0 known
  vulnerabilities**; npm audit re-run → 0. The transcript lands in
  the session log (the P70 precedent's shape — the advisory
  closure's own evidence row).
- **Leg C — the docs batch:** the README's Django badge
  (6.0.10 → 6.0.11) + the README tree line ("Django 6.0.10
  Application" → 6.0.11) + the README H-8/H-9 claims row (the
  "zero known advisories" claim re-anchored to the re-proven
  pip-audit + npm audit at 6.0.11); the CLAUDE H-8/H-9 row (the
  same re-anchor); the AGENTS stack lines (the live-stack surfaces
  at §"Django 6.0.10" → 6.0.11 — the historical P15-era note rows
  stay verbatim: wave-era records); **the F-A closure** — the P211
  addendum rows written on `docker/README.md` +
  `docker/z-sandbox-tests-execution_SKILL.md` (the counts
  3726 → 3739 / badge 5126 → 5139, the runner's expect-lines
  3739/1314/86, the v1.2.65 rung's held-volume note) + the P212
  addendum rows on the same two surfaces (the mirror-refresh note:
  the Dockerfile/uv path auto-picks 6.0.11 from the manifest at
  build time — no image-layer pin exists to re-aim; NO schema rung
  — v1.2.65 holds; the counts 3739/1314/86 UNCHANGED); the
  `docs/z-dev-sandbox_containers_start_log_6.md` forward note
  gains the P212 line (the Django bump rides the next image
  rebuild); the API guide → 3.99.19 (the P212 register row: the
  dependency-security wave — NO API surface change; the p207
  guide-route gate's version pin re-aimed in-step, its own
  convention); CHANGELOG 3.99.45 (the P212 entry); the PAD/AGENTS
  heads' status rows re-verified (the counts UNCHANGED — the
  corpus surfaces stay 3739/1314/86/5139; the gate passes as-is);
  the poster (generic "Django 6" pills — no change; the badge
  5139 unchanged); the sandbox SKILL's §8/8a lesson rows (the
  session's own live lessons); DEPLOYMENT's §5 venv section
  re-verified against the bump (the pin flows from the manifest —
  no literal to change; the §7 expected count line 3739 UNCHANGED).
- **Leg D — the full matrix + the live proofs + the artifacts:**
  the post-change matrix on the bumped venv — pytest 3739/3740+
  (the floor module adds 3 rows → **3742**; the bump itself must
  move ZERO existing tests), vitest 1314 (no web-code change),
  tsc 0, eslint 0E/0W, ruff ×2 0 + the bare gate, mypy ratchet 0/0
  (product) + the tests pin (the new module fully typed — the pin
  moves only by its own typed rows), rls_smoke 17/17 as
  ledgersg_app (the :8001 daemon restarted onto the bumped venv),
  the docker backend-stack gates (static — the pyproject flows into
  the build), e2e:full 86/86 via the canonical runner (the
  mobile-nav family inside — the standing TailwindCSS v4 verdict
  re-proven: no v4 bug at this tree), the corpus-drift gate (the
  surfaces unchanged — the gate passes), the env sweep (no new
  config() reads — zero drift), the live proofs on the restarted
  :8000 (the health + the login surface + the notification outbox
  path still green), the screenshots (the session's numbered set —
  the login page, the dashboard, the settings#security surface,
  the invoices, the banking, the 375px mobile-nav drawer CLOSED +
  OPEN pair, the pair verified differing), the session log
  (`docs/session_424.md`) + this worklog entry + the local commit
  (main only) → the SSH-wrapper push → the key destroyed.

## 2. Forward register (after this wave)

- **R9-L6** — the UEN/GST-number checksum (conditional on ACRA —
  the P16 doctrine; stays parked).
- **R9-M2's part (a)** — the MFA-enrolment-at-first-privileged-action
  window (the owner policy decision).
- The dev-posture family + the demo-credential literals (the owner
  decisions — IGNORED per the standing instruction).
- The audit's honest unverified-live residuals (phone/fax masking —
  no action without a live canonical contact carrying phone/fax).
- **The standing posture cadence** — the pip-audit/npm-audit pair
  re-run EVERY session (the P70 precedent, lapsed between P70 and
  P212 — seven advisories accumulated unobserved; the P212 lesson:
  the posture check is part of the session matrix, not an occasional
  sweep). The next dependency event as the advisories land.
- The next audit's findings as the owner directs.

## The execution checklist

- [x] 0. The environment battery + the full baseline matrix re-proven
  BEFORE any change (pytest 3739/3739 — the P211 count reproduced
  exactly) + the pip-audit/npm-audit posture check run at the
  baseline (the 7-CVE register measured; npm clean).
- [x] 1. The four independent audit reports + the external API
  authorization audit re-validated at THIS tree (the §0a ledger —
  every code-level row closed by P206–P211; the dev-posture family
  ignored per the standing instruction).
- [x] 2. The plan saved as `docs/REMEDIATION_PLAN_2026-12-14_P212.md`.
- [x] 3. Leg A RED → GREEN (the dependency-security floor module —
  the RED measured at 6.0.10, then the pyproject bump + the venv
  reinstall → GREEN together with pip-audit 0).
- [x] 4. Leg B (the posture re-proof — pip-audit 0 + npm audit 0,
  the transcript in the session log).
- [x] 5. Leg C (the docs batch: the version surfaces + the F-A
  docker-family P211/P212 addenda + the guide 3.99.19 + CHANGELOG
  3.99.45 + the SKILL lesson rows).
- [x] 6. The static gates: ruff ×2 0 (product + scripts) + the BARE
  gate · mypy ratchet 0/0 (product) + the tests pin · tsc 0 ·
  eslint 0E/0W.
- [x] 7. The full post-change matrix: pytest (the honest fallout row
  by row — the bump must move ZERO existing tests) · vitest 1314 ·
  e2e:full 86/86 (the canonical runner — the mobile-nav family
  inside, the standing TailwindCSS v4 verdict re-proven) · the
  corpus gate (the surfaces unchanged) · the env sweep · rls_smoke
  17/17 · the docker backend-stack gates.
- [x] 8. The live proofs on the restarted :8000 (health + a login +
  the outbox notification path) + the screenshots (the session's
  numbered set, the drawer pair verified differing).
- [x] 9. The docs batch completed + the worklog entry + the session
  log (`docs/session_424.md`) + the local commit (main only) → the
  SSH-wrapper push → the key destroyed.

# Session 430 — the P215 host-adaptation env-seam merge wave (2026-12-14)

The owner's continuation session: the sandbox was FULLY-RECYCLED (the
third complete-rebuild class) — the `git clone` was fresh (`cee12663`,
the P214 head + the VPS deployment-notes commits), and the §1–§7
rebuild path ran in full: rootless PG 17 via `docs/setup_pg_z.sh`
(after a half-alive `pg/data` wipe — the `pg_notify`-missing FATAL
class), the `ledgersg` role + both databases + the SQL-First schema
load (42/141, the P199 statutory REVOKEs), Redis 7.2.5 built from
source (PONG), the venv (Python 3.12.16 / Django 6.0.11), `npm
install` + the matching chromium-1208, the `.env` files verbatim from
`.env.example`, the framework migrate, the canonical substrate
bootstrap, both dev servers up (backend healthy, login 200, web
307). The four `docs/Independent_Code_Review_Audit_Report_
2026-12-13_{1..4}.md` reports re-validated at THIS tree: every
code-level row closed by the P206–P214 waves (the closure gates green
inside the baseline); the dev-posture family IGNORED per the owner's
standing instruction; R9-L6 parked per the P16 doctrine; the
phone/fax-masking residuals unactionable without live canonical
data. The fresh-eyes stale-surface sweep: NO new unpinned live
surface. The mobile-nav shell re-read at source (the P23/FE-M1
translate fix + the P13/H-2 visibility contract intact); the
vitest/playwright suites re-proven (1314/1314 + the e2e family in
the matrix).

## The head (the Hostinger VPS change request CR-1…CR-4 — the pending upstream decision — MERGED)

`docs/changes_merge_request_with_justifications.md` (written at the
P214 tree by the owner's VPS operator, evaluated per the CR
document's own method) proposed merging the four host-adaptation
patches upstream as env seams. This wave is that merge, TDD-first:

- **CR-4** — `apps/web/playwright.config.ts`'s `webServer.url`
  readiness probe hard-coded loopback while `baseURL` honoured
  `PLAYWRIGHT_BASE_URL` — merged to the same expression (env unset →
  byte-identical).
- **CR-2** — `config/settings/testing.py`'s cache `LOCATION`
  hard-coded `redis://localhost:6379/1` — merged in the same file's
  own P62/BE-C1 DB_NAME doctrine (`os.environ.get`, invocation-env
  only). **The deliberate strengthening over the CR document's
  literal `config()` form is measured, not stylistic**: decouple
  resolves an EMPTY `.env` row to `''` instead of the default
  (verified empirically at authoring), so the canonical
  `.env.example`→`.env` copy flow would retarget the suite's cache —
  the P62 trap class.
- **CR-1** — `config/settings/development.py`'s `ALLOWED_HOSTS`
  literal list (silently ignoring the env value the base profile
  itself honours) — merged in the base profile's own `Csv()` idiom
  (env unset → `['localhost', '127.0.0.1']`, the P96 default
  posture preserved).
- **CR-3** — the five live-DB DSN test files (9 sites) — merged as
  the `TEST_PG_HOST` env seam via the concatenation form (the `{db}`
  placeholder + the literal 5432 port untouched; the literal VPS
  socket path merged NOWHERE — the never-merge guard row).

## The legs (TDD — the full RED measured 10 failed / 3 passed across the one module before any fix; the 10 seam rows failing exactly as the plan predicted, the 3 default-parity controls passing as designed)

- **Leg A — the standing host-adaptation env-seam gate:**
  `tests/security/test_host_adaptation_env_seams_p215.py` (13 rows
  in four classes): the CR-4 seam + its same-string control; the
  CR-2 seam + the settings-level parity control + the
  env-honour subprocess; the CR-1 seam + the parity subprocess +
  the honour subprocess; the CR-3 rows (one per DSN file — a fresh
  importlib load: env unset → the byte-identical literal, env set →
  the honoured host segment, plus the never-merge guard).
- **Leg B — the seam edits (GREEN 13/13):** the four files + the
  five DSN files edited (all shapes per the CR document's own
  snippets, with the CR-2 strengthening documented at the seam
  itself).
- **Leg C — the docs batch:** the CR document's status → MERGED
  UPSTREAM at P215; the Hostinger status doc's Addendum 9 (the
  merge record + the VPS follow-through); the `.env.example`'s
  TEST_REDIS_URL documentation comment (NO uncommented row — the
  P62 doctrine); the corpus bump `scripts/bump_status_corpus_p215.py`
  (the ten surfaces + the manifest + the TESTING.md tail + the
  Hostinger figure rows re-aimed in-step: backend 3764 → 3777,
  badge 5164 → 5177); the docker-family P215 addenda on
  `docker/README.md` + `docker/z-sandbox-tests-execution_SKILL.md`;
  the start_log_6 forward note's P215 line; the API guide 3.99.22
  (the p207 pin re-aimed); CHANGELOG 3.99.48; the sandbox SKILL's
  8a-vicies lessons section; this session log + the worklog entry.
- **Leg D — the full matrix + the live proofs + the artifacts:** the
  whole battery (below) + the live proofs on :8000 + the CR-3
  live-socket proof (`TEST_PG_HOST=<the sandbox's own PG socket dir>`
  → the p147 suite over the Unix socket, 4/4 — the exact mode the
  VPS runs) + the screenshots (the 375px mobile-nav drawer CLOSED +
  OPEN pair included).

## The fallout (the honest count)

TWO standing-gate catches on the wave's own mid-flight state, both
measured and closed in-step: the p160 bare-lint gate caught the new
module's TC003 (`types.ModuleType` — moved into the TYPE_CHECKING
block), and the p213 gate caught the P215 plan landing before the
poster's sprint re-aim (the corpus bump's in-step re-aim closed it —
the standing convention). Two regex lessons at authoring (the P213
wrap class: the seam expressions wrap E501 — the gate's parsers
widened to the parenthesised expression). The decouple empty-row
trap measured at authoring — the CR-2 form strengthened to the P62
doctrine BEFORE the parity row could go red on a fresh rebuild. The
baseline itself took two runs: the first rebuild run's 34 failures
were ALL the one fresh-load root cause (the schema §15
`ledgersg_app` password meta-variable — `psql -f` run BARE
provisions NOLOGIN; fixed by the documented `--set=
app_password=CHANGE_ME_IN_PRODUCTION` seam), and the second run's 2
failures were the wave's own artifacts above. ZERO existing tests
moved — the final full matrix measured **3777/3777** (exactly 3764 +
the module's own 13 rows).

## The matrix (this session's own runs)

pytest **3777/3777** (+13; the seams + gate wave moved ZERO existing
tests) · vitest **1314/1314** (160 files — no web-code change) · tsc
0 · eslint 0E/0W · ruff ×2 0 (product + scripts) + the BARE gate
clean · mypy ratchet 0/0 (product) + the tests pin HOLDS at
3441/3441 · rls_smoke **17/17 as ledgersg_app** (the :8001 daemon)
· the docker backend-stack gates (static — inside the 3777) ·
e2e:full **86/86** (the canonical runner, the mobile-nav family
inside: the P12/A-1+A-2, P13/H-2 + M-1, P23/FE-M1
translate-contract specs green; the standing TailwindCSS v4 verdict
re-proven: **no v4 bug at this tree** — the edited webServer probe
still reuses the running :3000 dev server) · the corpus-drift gate
4/4 (the badge **5164 → 5177**) · the env sweep zero-drift ·
**pip-audit 0 / npm audit 0** (the posture pair re-proven at this
tree) · the live proofs (the health + the login 200 + the P210
read-posture surfaces on :8000) · the CR-3 live-socket proof (the
p147 suite under `TEST_PG_HOST=<socket-dir>`, 4/4).

The screenshots: the P215 set (the login page, the dashboard, the
settings + settings#security surfaces, the invoices, the banking,
the 375px mobile-nav drawer CLOSED + OPEN pair — the pair verified
differing [the pixel-hash + the right-band brightness drop]).

## Next

The P216 register: the stale-live-figure sweep's three gate families
(p84 corpus + p213 poster/Hostinger + p214 app-tier) + the new p215
seam-parity family; the sweep for NEW unpinned surfaces stays a
manual per-session row; the posture pair stays a per-session row;
R9-L6 (ACRA-conditional, the P16 doctrine — stays parked); R9-M2's
part (a) (the owner policy decision); the dev-posture family + the
demo-credential literals (the owner decisions — IGNORED per the
standing instruction); the phone/fax-masking residuals (no action
without live canonical data); the VPS's post-merge follow-through
(the patch drop + the env exports at its next refresh — Addendum 9's
record); the next dependency event as the advisories land; the next
audit's findings as the owner directs.

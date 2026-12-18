# REMEDIATION PLAN — 2026-12-19 — P255: the z-mirror refresh's independent changes validated + the P249 typing tail closed + the coverage property-call regression pin

**Session 512.** The wave's register rows, validated against the
current tree at `7a1223e2` (the owner's z-sandbox commit — the P254
mirror refresh executed on the real Docker host; my own P254 push
`bc7a4cfb` sits beneath it, unchanged).

## §0 The standing context

P254 closed the recovery-code pepper re-key (the REGISTERED
hardening half of L06b): the `MFA_RECOVERY_PEPPER` knob, the
HMAC-SHA-256 mint, the dual-read migration window, the E100
production boot gate. The full certification: backend 4431/4431,
vitest 1343/1343, e2e 86/86 (the 54th mobile-nav proof), the tests
ratchet 3432, the census HOLDS 48/157 at v1.2.87. The docker
z-mirror re-verification was REGISTERED (Docker unavailable in the
authoring sandbox).

**What happened since:** the owner executed the P254 mirror refresh
on the real Docker host (HEAD `18d84a70`, commit `7a1223e2`): volumes
wiped, fresh initdb at v1.2.87, census 45/150 → 48/157, images
rebuilt, the FULL canonical run. Run 1 read backend 4426/5-failed —
the mirror's cold-cache environment exposed **six mypy errors over the
tests-ratchet pin + three in-step runner gaps**, all fixed by the
owner at source in `7a1223e2`, the final FULL run ALL GREEN
(4431/1343/86). The owner's own docs name the changes the
"z-sandbox deploy test changes" and this wave is charged to
**review and validate** them (docs/independent_code_changes_to_
review_and_validate.txt + docs/z-dev-sandbox_containers_start_
log_9.md).

## §1 The owner's independent changes — validation verdicts

All four source fixes examined at the tree and executed live this
session (the sandbox was rebuilt from scratch first — see §0.5):

1. **`coverage_service.py` — the `is_configured()` property-call
   runtime bug (THE GENUINE BUG).** `OrganisationPeppolSettings.
   is_configured` is a `@property` returning bool
   (apps/peppol/models.py:247-248); `coverage_position` called it
   with parens — `'bool' object is not callable` TypeError whenever
   a settings row existed, breaking the coverage read for every
   configured org. VALIDATED LIVE: the property confirms via
   `isinstance(..., property)` and the pre-fix call shape raises
   exactly the reported TypeError. The fix (parens removed) is
   correct; every other call site in the tree already uses property
   access. **This was MY P249's own defect** — shipped in
   `fcc551e7`, caught by the mirror's fresh environment because the
   sandbox's warm pytest path never touched a configured-settings
   org through coverage_position. This wave adds the regression
   module the codebase lacked (§3).
2. **`auth_service.py` — the two `token_backend.decode` cast
   sites.** P251's sites annotated with the file's own
   `cast("Token", …)` house pattern (the import at :14). Verified:
   both decode sites (:986, :1515-shape) + the existing
   `RefreshToken(cast(...))` precedent; mypy 0 errors on the file.
3. **`mfa_service.py` — the `exclude_pk: uuid.UUID` annotation.**
   P253's `_revoke_legacy_recovery_siblings` param annotated; `uuid`
   already imported at module scope (line 42 block). mypy 0 errors.
4. **`production.py` — the E100 `_rows` narrowing.** P254's E100
   gate gained `assert isinstance(_rows, list)` before `len()` —
   the honest narrowing for the `_rows: object` kwargs contract.
   mypy 0 errors; the gate module re-run green (10/10).

**The runner/doc changes** (docker/run_z_sandbox_tests.sh + the five
docker docs + the two new docs): the census gate 48/157, the P244
psql shim (the container's psql symlinked onto the author-sandbox
path the p244 gates shell out to), the P244 ledger-stamp arming
(version+hash derived from the mounted schema file — no pinned rung
to rot), the expect-lines 4431/1343/86, and the P254 refresh
execution records. Examined: consistent with the tree (the expect
4431 matches the manifest; the census matches the live DB count).

**§0.5 The sandbox rebuild (this session's own prerequisite).** The
authoring sandbox was recycled between sessions (the repo directory,
the venv, node_modules, and the `.env` files wiped; the PG data
directory SURVIVED under /home/z/my-project/pg). Rebuilt via the
repo's own scripts: `docs/setup_pg_z.sh` (the data dir needed only
its empty runtime subdirs recreated — pg_notify, pg_stat_tmp,
pg_tblspc, pg_logical/{snapshots,mappings} — a stale postmaster.pid
cleared), `docs/setup_leg_redis.sh`, `docs/setup_leg_venv.sh`,
`docs/setup_leg_web.sh`, the `.env` restored from `.env.example`
with the documented dev values. Both DBs hold at v1.2.87 (26 core
tables); the P254 modules re-validated green on the rebuilt
environment (20/20).

## §2 The P249 typing tail — the product ratchet's +3 (MY OWN DEBT)

The cold-cache product ratchet on this tree reads **3 errors > the
pinned 0** — all in `apps/peppol/views.py`, all P249's own additions
(verified via `git show fcc551e7`): the coverage API's
`get_permissions(self)` (an untyped REPLACEMENT of the typed
:136 override — P249's diff swapped the annotated
`Sequence[_SupportsHasPermission]` return for a bare def) and the
two untyped helpers `_get_org` + `_get_return`. The P249 wave's cert
ran the tests ratchet but evidently not the product ratchet cold —
the same class as the mirror's findings. **The fix**: the three
annotations restored in the file's own house shapes (the
`Sequence[_SupportsHasPermission]` return from :136's precedent,
`Organisation` + the request-`Response` shapes for the helpers).
The product ratchet returns to 0/0. No behavior change.

## §3 Module A — the coverage property-call regression pin (TDD)

The genuine runtime bug the mirror caught had NO regression pin:
P249's module covered the ledger/position logic but never a
configured-settings org through `coverage_position` — exactly the
hole the parens bug sat in. **The module**
`tests/security/test_coverage_property_regression_p255.py`:

- **a1 (RED→GREEN)**: a Peppol-CONFIGURED org (a settings row that
  `is_configured` reads truthy) through the REAL
  `coverage_position` read — no TypeError, the position returns the
  honest `ap_configured=True`. This is the row that would have been
  RED at `fcc551e7` (the parens bug) and is GREEN at the fixed tree.
- **a2 (control)**: a no-settings org reads `ap_configured=False`
  (the pre-existing GREEN row, pinned).
- **a3 (source discipline)**: the file-scan row — no `.is_configured()`
  paren-call anywhere in apps/ (the AST-level grep; the bug class
  can't return silently).

## §4 Module B — the corpus rows

- The manifest P255/session_512 (backend 4431 → 4436, +5 the module;
  badge 5860 → 5865); CHANGELOG 3.99.88; the version cells; the
  README badge + rows; the AGENTS/PAD matrices; the CLAUDE cell; the
  TESTING tail; the docker runner expect-lines (4436) + the z
  SKILL/README targets where the counts live.
- The z-summary gains the P255 VALIDATION entry (the owner's
  7a1223e2 reviewed: the four source fixes validated live, the
  runner changes examined, the verdicts recorded) — the register's
  z-mirror row moves from REGISTERED to **CLOSED (validated this
  wave)** for the P254 refresh cycle, with the NEXT refresh
  (P255+) staying REGISTERED as standing posture.
- The sandbox setup skill gains the §0.5 rebuild lessons (the
  survived-data-dir + the missing runtime subdirs + the stale pid).
- The API guide's P255 addendum (no endpoint shape moved — the
  coverage fix is behavior-restoring, not shape-moving).

## §5 The standing rows (re-proof, no code expected)

- **The mobile-nav row (the 55th proof)**: the agent-browser live
  check at 375px + the e2e:full 86/86 + the source discipline.
- **The vitest/playwright configs**: both in place (re-cloned).
- **Both mypy ratchets**: run COLD on the rebuilt venv this session
  (the mirror's lesson executed at home): tests 3432 holds; the
  product 0/0 restored by §2.

## §6 The register after this wave

- **CLOSED**: the P249 typing tail (the three peppol/views.py
  annotations — the product ratchet back to 0/0); the coverage
  property-call regression gap (the P255 module); the P254
  z-mirror refresh VALIDATED (the owner's changes reviewed, run,
  and confirmed — the register row for the cycle).
- **REGISTERED**: the NEXT mirror refresh (P255+ tree) — standing
  posture; the coverage ledger's WEB surface (the member panel,
  P249's standing row); the plain-read window retirement (an
  operator step, documented at §12.9c).
- **IGNORED**: the dev/demo-posture family (the owner's standing
  instruction — no z_sandbox env changes).

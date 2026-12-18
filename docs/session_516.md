Session 512 — the P255 wave. The pull brought two commits:

`18d84a70` — the owner's session-log update (`docs/session_515.md`,
the transcript of my P254 wave; the convention, no new directives).
`7a1223e2` — "z-sandbox deploy test changes": the owner EXECUTED the
P254 z-mirror refresh on the real Docker host (the row my P254 plan
left REGISTERED — Docker unavailable in the authoring sandbox), and
the commit carries BOTH the execution (the docker docs + runner) and
the at-source fixes the mirror's cold-cache environment forced:
volumes wiped, fresh initdb at v1.2.87, census 45/150 → 48/157, run 1
read backend 4426/5-failed, all closed in-step, the final FULL run
4431/1343/86 ALL GREEN. The owner's own docs
(independent_code_changes_to_review_and_validate.txt +
z-dev-sandbox_containers_start_log_9.md) hand the changes to this
wave for review and validation.

The sandbox was recycled between sessions — the workspace reset. The
rebuild: the repo re-cloned (the reset took the whole ledgersg
directory); the PG data directory SURVIVED (it lives under
/home/z/my-project) — the server needed only its empty runtime
subdirs recreated (pg_notify, pg_stat_tmp, pg_stat, pg_serial,
pg_snapshots, pg_commit_ts, pg_twophase, pg_replslot, pg_tblspc,
pg_logical/{snapshots,mappings}) and the stale postmaster.pid
cleared; NO re-initdb — both databases held at v1.2.87, 26 core
tables, census 48/157 intact. Redis via setup_leg_redis.sh; the
venv + node_modules rebuilt via setup_leg_venv.sh/setup_leg_web.sh;
the `.env` restored from `.env.example` (the recycle takes it — the
backend refuses boot without SECRET_KEY). Both dev servers up; the
P254 modules re-validated green on the rebuilt environment (20/20).

The validation of `7a1223e2`, examined at the tree and executed:

(1) **The genuine runtime bug** — coverage_service's
`coverage_position` called `is_configured` — a `@property` — WITH
PARENS: `TypeError: 'bool' object is not callable` whenever a
Peppol settings row existed. Validated live: the property shape
confirmed via isinstance, the pre-fix call shape raises exactly the
reported error. THE HONEST REGISTer ENTRY: this was MY P249's own
defect (shipped in fcc551e7) — the authoring sandbox's warm test
path never drove a configured-settings org through the position
read; the mirror's fresh environment did, on the first try. The
owner's fix (the parens removed) is correct; every other call site
in the tree already used property access.

(2) The auth_service `cast("Token", …)` pair (P251's decode sites,
the file's own house pattern), the mfa_service
`exclude_pk: uuid.UUID` annotation (P253's helper), the production
E100 `_rows` assert-narrowing (P254's gate) — all examined, the
affected families re-run green (84/84 + the pepper module 10/10),
mypy 0 on all four files.

(3) The runner + docker docs: the census gate 48/157, the P244 psql
shim (the container's psql symlinked onto the author-sandbox path
the p244 gates shell out to), the P244 ledger-stamp arming
(version+hash derived from the mounted schema file — no pinned rung
to rot), the expect-lines 4431/1343/86, the P254 refresh execution
records — examined, consistent with the tree.

The mirror's other find — the cold-cache PRODUCT ratchet — exposed
**MY P249 typing tail**: three untyped defs in apps/peppol/views.py
(the untyped `get_permissions` REPLACEMENT of the typed :136
override, `_get_org`, `_get_return` — all verified via
`git show fcc551e7` as P249's own additions). Run cold on the rebuilt
venv: the product ratchet read **3 > the pinned 0**. Closed this
wave: `get_permissions` restored to the file's own
`Sequence[_SupportsHasPermission]` house shape, the two helpers
annotated (`Organisation`, `GSTReturn`) with the model names added to
the TYPE_CHECKING block — the ratchet **0/0** again, zero behavior
change (the peppol family 91/91). The lesson executed at home: run
BOTH ratchets cold after any rebuild (the authoring cert's warm
cache was precisely the hole the P249 tail shipped through).

The TDD work: `tests/peppol/test_coverage_property_regression_p255.py`
(3 rows) — a1 the CONFIGURED org through the real
`coverage_position` read (the row that would have been RED at
fcc551e7), a2 the no-settings control (the r6 posture pinned), a3 the
source-discipline scan (no `.is_configured()` paren call anywhere in
apps/ — the bug class can't return silently). The RED claim PROVEN
LIVE: scratch-reverting the owner's one-line fix made a1 fail with
the exact TypeError and a3 fire; restored, 3/3 GREEN. The fixture
lessons: the settings row must save through the model (the P97 seal
at write), and `coverage_position` requires a real GSTReturn (the
response embeds its id) — the P249 module's own `_make_return` shape
reused.

The corpus re-pin: the manifest P255/session_512 (4434/1343/86,
badge 5863 — the arithmetic lesson re-learned: the badge is the SUM,
4434+1343+86 = 5863, and the p84 self-consistency gate caught my
first 5865 pin), CHANGELOG 3.99.88, the version cells, the README
badge + rows, the AGENTS/PAD matrices, the CLAUDE cell, the TESTING
tail, the Hostinger + sandbox skills (the latter gaining the P255
rebuild-lessons section: the survived data dir, the runtime subdirs,
the .env restore, the cold-ratchet doctrine), the DEPLOYMENT §7
comment, the poster's full family, the docker runner expect-lines,
the docker README totals, the z-summary (counts + the P255 VALIDATION
entry + the session pointer), the z-sandbox SKILL (label + target),
the API guide's P255 addendum + stamp.

The full certification: backend pytest 4434/4434 · vitest 1343/1343 ·
e2e 86/86 (the 55th consecutive mobile-nav proof) · tsc/eslint clean
· the bare ruff + scripts-tree gates clean · the tests ratchet 3432
· the product ratchet 0/0 · NO schema rung (the census HOLDS 48/157,
the schema HOLDS v1.2.87).

The register after the wave: the P254 z-mirror refresh VALIDATED
(the cycle's row CLOSED); the NEXT refresh (the P255+ tree) stays
REGISTERED as standing posture; the coverage ledger's WEB surface
stays REGISTERED (P249's standing row); the dev/demo-posture family
stays IGNORED per the owner's standing instruction.

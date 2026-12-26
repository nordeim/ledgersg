# Session 622 — P307 execution transcript (the working log)

1. The context compacted mid-wave (NOT a sandbox recycle): the
   workspace survived whole — the repo with the wave's uncommitted
   changes (Wave A's 11 patched files + `_pg_seams.py` + the two PR-4
   pin files + the P307 plan), the venv, node_modules, PG running,
   Redis running, both dev servers. The five-command verification
   ritual answered healthy; the canonical census 48/158 on BOTH
   databases (a wrong-schema-family probe's phantom "12 missing
   tables" dismissed — the canonical form excludes the django-family
   names).
2. The resumed work: the AST gate's single-pass optimization (the
   O(n²) per-constant re-walk answered ~60s; the one-walk
   identity-keyed maps — the constants as (node, value) pairs + the
   argv-adjacency ids + the exempt ids — answered in 1.6s; the
   gate + the resolution pins: 7 passed).
3. Wave B2: the p295 d1c/d1d fixture fix (the `test_organisation`
   fixture takes the crutch's place; the file 9/9 green).
4. Wave C: the three substrate tools' `DB_*` setdefault blocks
   deleted (FIX-5); the compactor's `_configured_redis_url()`
   resolver + the sweep call-site (FIX-6); the setup_pg_z.sh
   Default-file guard probe (C3); the 13 era scripts' value-pins in
   the p306 file (C4 — the CHAIN table pinned to the schema's own
   rung-comment values). The Wave C pin file
   (`tests/scripts/test_substrate_tools_env_resolution_pr4.py`)
   RED-first proven against HEAD's pristine copies; 11 passed; a
   `str.index` keyword-arg straggler fixed in-step.
5. The environment's standing deliverables executed while the
   suites ran: the five-shot screenshot set (the
   daemon-viewport carry-over caught — the previous session's
   375×812 viewport persisted in the agent-browser daemon, the
   desktop shots came out mobile-sized with one md5 duplicate —
   re-captured at 1280×720 + 375×812, PIL-verified 5/5 md5-unique);
   the `.env.example` zero-drift sweep; the eyJ tree sweep (zero
   live literals — the 3 surviving matches are the detection-pattern
   documentation strings).
6. The backend Docker family: the `stack_test` entry gains the seam
   family (TEST_PG_HOST=db + PGHOST=db + the throw-away layer's
   postgresql-client — the eleven seam'd files route to the db
   service through the sanctioned interface; `bash -n` clean; the
   gate-only live smoke of the reset tool boots through the decouple
   path and answers its honest verdict). The 02-test-db.sh /
   check_docker_health.py census pair verified aligned (48/158).
7. The PR-4 merge gate #7: the VPS runbook's §6 host-patch table
   RETIRED at PR-4 (the eleven files ride the seam — the battery is
   green with the env exports alone); the CR-5 row and the
   fresh-test-DB-seam workaround row CLOSED in the same §6.
8. The definitive run #1 (`pytest tests/` — NOT the canonical bare
   form): 9 failed / 4790 passed. The decomposition: the 3
   poster-era pins (re-pin-owed); the p160/p178 lint failures (the
   new pin files' E402/I001/F401/TC002/TC003/UP037 stragglers + the
   compactor resolver's S110 — all fixed: the seam imports hoisted
   into the top blocks, the TYPE_CHECKING forms, the ruff --fix
   family, the one justified noqa); the p235 mypy ratchet (+6 → the
   broad Constant.value typing + the three missing annotations —
   fixed with the (node, value) pairs + the `MonkeyPatch`
   annotations; the ratchet holds 3428/3428); the p244 a2/a7 pair
   — connection timeout to **10.0.0.9**.
9. **The live find — the p215 loader's env-leak** (the root cause of
   the a2/a7 pair): `_load_dsn_module`'s finally arm restored the
   MUTATED env snapshot — the probe host leaked into every later
   test's env. Standalone-passes/mid-suite-fails was the tell. The
   repair restores the ORIGINAL snapshot; the missing parity pin
   file `test_pg_seam_parity_pr4.py` written (the p215 idiom
   extended to the module-`_DSN` family — p226/p227/p236/p244: the
   unset-env byte-identical parity + the sentinel honor + the
   loader-hygiene pin); the AST gate's ALLOWED set gained its row
   (8 entries, each justified).
10. The full seam-family verification after all fixes: 155 passed.
    The collection-gap lesson: the bare `pytest` collects
    `apps/*/tests/test_*.py` TOO (~424 tests); `pytest tests/` alone
    answers short — the canonical battery is the bare invocation;
    5223 = 5184 + 39 (the wave's pin files: resolution 5 + parity 6
    + the gate 2 + the substrate 12 + the value-pins 14 — the
    arithmetic exact).
11. The fresh-test-DB proof (FIX-4's own gate): test_ledgersg_dev
    dropped + reloaded from `database_schema.sql` (the P295/D1
    idempotent no-op notice answering as documented; census 48/158);
    the definitive bare run #2 (the FIRST RUN on the fresh DB): the
    d1c/d1d pair green straight away — the trap closed; 4 failed /
    5219 passed (the 3 poster pins + the substrate file's UP037
    quoted-annotation straggler).
12. vitest 1394/1394 (169 files) — the web surface holds (no web
    change this wave).
13. The corpus re-pin (AFTER the definitive observation): the
    manifest (5223/1394/86/6703 + the P307 note + wave/session_621);
    the runner expect-lines ×3 (5184 → 5223 + the header rows); the
    version cells 3.128.0 → 3.129.0 (AGENTS/PAD) + the At-P307
    status lines + the Test Coverage/Backend/Total Passing rows; the
    CHANGELOG [3.129.0] entry; ledgersg_SKILL 2.83.0 + the P307
    project_state; CLAUDE 2.193.0 + its backend row; the README
    badge URL + the standing gate + the arithmetic rows; the API
    guide's P307 Addendum + the Last Updated line; the poster (the
    badge tile + the stat-note + the sprint label ×3 forms + the
    plan links + the meta description + the prov lines +
    `remediation plan (P307)`); DEPLOYMENT's §7 expect line
    prepended; TESTING.md; the docker family (README / the SKILL
    brief's P307 label + counts / the z-summary's session pointer →
    session_621 + the count row); the Hostinger targets table +
    the p110 arithmetic's summand form + the §11 manifest row + the
    fresh-DB-seam closure note; the dev-sandbox SKILL (the header
    count + the P307 session notes at the ladder top).
14. The definitive run #3 surfaced the LAST 5 re-pin-owed rows (the
    p159/p216 Total Passing rows on PAD/AGENTS; the p191 poster
    meta-description count; the p235 z-summary session pointer +
    the z-sandbox SKILL wave label) — all fixed in-step; the corpus
    pin family 38 passed.
15. The remaining gates: tsc 0 · eslint 0 · npm audit 0 (both
    modes) · ruff ×3 0 (make lint / lint-mechanical / lint-scripts
    with the venv PATH) · mypy 0/0 (product) + 3428/3428 (tests) ·
    warnings-ratchet 0/0 · schema-parity PARITY ×11 (PGHOST/
    PGPASSWORD exported; the 5-minute timeout learned — run it
    unloaded) · rls_smoke 17/17 (the :8001 app-role server started;
    the `--backend-log` seam explicit — the token channel reads the
    serving backend's own console log).
16. The e2e full runner: the first foreground run answered 85
    passed + 1 skipped — the forced-reset corpus leg skipped ("no
    runserver process matches 'manage.py runserver 127.0.0.1:8000'"
    — the dev server's bind form was 0.0.0.0:8000). The backend
    restarted under the conventional bind form; the FINAL run:
    **86/86 passed** (the corpus leg green; the logout-blacklist
    teardown + the plain-backend restoration green). The
    background-process death class (the nohup'd npm runners died
    mid-run twice — the vitest + the first e2e) — run the
    node-family suites in the foreground.
17. The definitive run #4 (the clean run after ALL edits): **5223
    passed, 0 failed, 0 skipped** — the ZERO-SKIP suite holds; the
    measured count matches the manifest exactly.
18. The session docs written (session_621 + this transcript) + the
    worklog + the commit + the push (the SSH wrapper,
    `docs/how-to-git-push-using-ssh-wrapper_SKILL.md`).

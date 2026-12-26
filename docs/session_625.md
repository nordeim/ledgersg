# Session 625 — P308 execution transcript (the working log)

1. The workspace refreshed: `git pull` brought exactly one file —
   the owner's `docs/session_623.md` (the P307 completion log, no
   code change). P307 verified complete at `b9e2e0d7`; the P307
   plan's §0/§1/§2 rows re-checked (all done); no new audit
   reports after the 2026-12-23 set (the newest docs by git are
   session_623 itself).
2. The environment: PG survived with the mildest recycle class
   (`pg_serial`/`pg_snapshots` re-created; `timezonesets/Default`
   intact). `pg_ctl`'s wait timed out but `pg_isready` answered
   accepting connections (the known false alarm). Redis re-launched
   from `/home/z/redis/root/usr/bin/redis-server` (+PONG). Both dev
   servers green on arrival; the demo pair login 200. The canonical
   census (`_ERA_CENSUS_SQL` verbatim): **48/158 on BOTH databases**
   — an ad-hoc schema-family probe answered 36 on the test DB (the
   false-reading class; the canonical form excludes the
   django-family tables).
3. The mobile-nav probe (pre-change): a fresh pair minted via the
   register API; the first verify call hit the wrong endpoint
   (`/verify-email/` re-sends and SUPERSEDES the token — the same
   mistake the P307 session made once); the newest outbox token +
   `/verify-email/confirm/` answered verified. The 11-point probe at
   375×812 through the real UI login: **11/11 — the 75th
   consecutive no-Tailwind-v4-bug proof** (the hamburger flip, the
   8-link drawer, the computed `transition-property: transform,
   translate, visibility`, the live drawer contract, the Reports
   navigation with auto-close, Escape, the backdrop edge click at
   (370,405), the X button, the closed-rest visibility=hidden, the
   backdrop unmounted, zero console/page errors).
4. The fresh-eyes subagent audit over the P307 changeset answered
   13 findings (F-1..F-13). The load-bearing ones personally
   re-verified at source: F-2's three `setdefault("PGHOST",
   "127.0.0.1")` literals (p285:64/p286:64/p287:60); F-1's
   claimed-but-missing pin (`rg p306` over the parity file → zero
   hits; DSN_FILES covers exactly 4 files); F-3's `before.pop()` +
   the "not in after" assert; F-7's `load_env` leak + `sys.exit`;
   F-9's mislabeled buckets (parity 6, value-pins 14 — the +39
   total exact); F-10's stale docker attributions.
5. The P308 plan written and saved
   (`docs/REMEDIATION_PLAN_2026-12-26_P308.md`); the baseline
   pytest launched in the background (answered 4 failed / 5219
   passed — 3 poster-era re-pin-owed [the new plan file advanced
   the register] + 1 mypy ratchet [the pin file's annotation
   stragglers, written mid-run] — both classes expected and
   resolved in-step).
6. Wave A (RED-first): the pin file written — RED observed
   (env-dict t1/t2/t3, the empty-knob pin, the diagnostic pins;
   the protection pins GREEN at HEAD by design). The three
   `setdefault` fixes applied; the gate's rule 4 + the parse guard
   implemented; **the rule-4 RED-proof executed against HEAD's
   pristine copies: exactly the three sites**; the gate + the pins
   GREEN after the fix.
7. Wave B: the call-site pins verified RED against the pristine
   pre-P307 copies and GREEN at HEAD; the gate's ALLOWED docstring
   updated to name the pin that now exists.
8. Wave C: the hygiene pin's posture fix (`after == before`, the
   ambient value included — the export-posture merge gate executed
   live: `TEST_PG_HOST=<sentinel>` → GREEN); `pg_test_host`'s
   empty-knob normalization; `require_psql`'s file-shaped default
   guard; the substrate `.env` contingency pin (the four-surface
   parity through the development settings). A straggler found
   in-step: the first require_psql pin was too weak (it called
   `psql_binary` directly, bypassing the join) — strengthened to
   call `require_psql` itself (the zero-skip suite's own observable:
   at HEAD the corrupted candidate answered the loud skip).
9. Wave D: `test_db_conn.py`'s leak-free `load_env` (read-only
   overlay; the exported env wins — the decouple precedence) +
   `pytest.fail` never `sys.exit`; the count-label corrections on
   5 surfaces; the docker family's attributions re-aimed.
10. The definitive runs: pytest run #1 — **5233 collected, 5230
    passed / 3 failed** (the poster-era re-pin-owed class; the
    post-re-pin standalone 13/13). vitest **1394/1394** (169
    files). e2e **86/86** (the canonical runner — the dev server
    already rode the conventional `127.0.0.1:8000` bind form this
    session). tsc 0 · eslint 0 · npm audit 0 (both modes) · ruff ×3
    0 (via the venv PATH — the bare `make lint` answers "command
    not found" without it) · mypy 0/0 + the tests tree 3428/3428
    (the ratchet holds exactly) · warnings-ratchet 0/0 (re-run
    clean after the pytest contention — the ratchet refuses a
    partial family set under a concurrent full run) ·
    schema-parity **PARITY ×11** (with the PG env contract:
    PGHOST/PGUSER/PGPASSWORD — the bare invocation hangs on the
    password prompt otherwise) · census 48/158 both DBs.
11. The screenshots: the five-shot set captured (the login shot
    after cookies clear; the daemon viewport reset to 1280×720
    explicitly before the desktop shots — the P307 lesson) —
    PIL-verified 5/5, md5-unique 5/5.
12. The corpus re-pin AFTER the definitive observation: the
    manifest (5233/1394/86/6713, P308, session_624), the runner
    expect-lines ×3, the version cells (AGENTS/PAD 3.130.0,
    ledgersg_SKILL 2.84.0, CLAUDE 2.194.0), the poster (sprint
    P307 → P308 across all cells + the plan links + the comma-form
    counts the p228 pin caught), the docker family, the Hostinger
    targets + arithmetic label, DEPLOYMENT, TESTING.md, the
    dev-sandbox SKILL, the API guide's P308 Addendum, CHANGELOG
    3.130.0, the worklog entry, this transcript + session_624.
13. The blanket-replace hazard caught in-step: the `5223 → 5233`
    sweep also hit per-era historical narratives (the P307 session
    notes' arrows, the API guide's P307 Addendum record, the
    manifest's history paragraph) — the era records restored after
    a context audit of every touched surface; the lesson registered
    in the dev-sandbox SKILL's P308 notes.

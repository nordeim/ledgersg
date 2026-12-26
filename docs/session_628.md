# Session 628 — P309 execution transcript (the working log)

1. The workspace refreshed: `git pull` brought exactly one file —
   the owner's `docs/session_626.md` (commit `6cd137dd`, the P308
   completion log, no code change). P308 verified complete at
   `08b15dd4`; the P308 plan's rows re-checked at the worklog's
   own paragraph (all done). No new audit reports after the
   2026-12-23 set — the newest actual input: the P308 register's
   own blind-spot rows + the P308 changeset itself.
2. The environment: PG green on arrival (the mildest recycle
   class did NOT repeat — `pg_serial`/`pg_snapshots` intact);
   Redis `+PONG` from its rootless tree (TCP :6379 — the unix
   socket absent, the known shape); both dev servers green; the
   demo pair `demo@ledgersg.sg`/`demo1234pass` login 200 (the
   first 401 was the wrong password guess — the documented pair
   found in DEPLOYMENT). The canonical census 48/158 on BOTH
   databases. The baseline full suite launched in the background
   (the fresh-eyes subagent audit overlaps it cleanly):
   **5233/5233 zero-skip in 8:04**.
3. The fresh-eyes subagent audit over the P308 changeset (36
   files) answered 7 findings. The load-bearing ones personally
   re-verified at source: F-1's byte-identical p224 pin pair
   under a membership-only assert (p224 carries exactly 2
   occurrences, lines 215/255); F-2's `5222 passed + this 1 =
   5233/5233` fossil (the summand never re-derived by the P308
   blanket replace); F-3's `rows.get("DB_HOST", "127.0.0.1")` vs
   `development.py:88`'s `localhost` default; F-4's
   setdefault-only `_env()` bodies (a present-but-empty PGHOST
   survives); F-5's `args[1:]` slice (the seam fallback IS
   args[0] — the docstring-vs-code mismatch).
4. The register-row sweeps (before the plan): the bin FILE
   inventory (four surfaces — the p294 `or`-arm the offender
   class, the p295 ×2 the sanctioned default-position class, the
   p110/p306 ALLOWED); the f-string DSN inventory (exactly the two
   sanctioned sites: `test_db_conn.py:93` + the parity pin's own
   `f"host={SENTINEL_HOST} "`); the scripts/ tree (29 PGHOST
   fallbacks across 24 scripts, all the canonical loopback, zero
   non-loopback). The rule-5 RED proof executed statically — a
   probe replicating the gate's own single-pass maps + the proposed
   rule answered exactly ONE offender (p294:272).
5. The P309 plan written and saved
   (`docs/REMEDIATION_PLAN_2026-12-26_P309.md`); the mobile-nav
   probe executed pre-change (the 76th consecutive 11/11; the
   probe pair minted — one 400 round on the 12-char password
   minimum, then register/verify-email/confirm/login 200).
6. Wave A (RED-first): the gate's rule 5 + the exemption split
   (env-read narrows, seam-call covers args[0:]) + the parse
   guard's docstring — RED observed live (the gate's offender row
   naming p294:272), then the p294 `or`-arm fix (`psql_binary`
   adoption + the `assert psql_bin is not None` narrowing) —
   GREEN (10 passed over the gate + p294).
7. Wave B: the new pin file
   `tests/security/test_pg_seam_scope_p309.py` — the f-string
   containment pin first RED against ITSELF (the pin's own assert
   message carried the `host=` substring — a JoinedStr Constant
   part; the message reworded), then GREEN; the scripts doctrine
   pin GREEN (the 29-site coherence).
8. Wave C: the multiplicity pins (the `CALL_SITE_PINS` table
   becomes `(file, fragment, expected_count)` — the p224 pair
   collapses to one entry with expected 2; GREEN at HEAD, the
   count assert answers 2), the substrate fallback alignment
   (`localhost`), the empty-PGHOST normalization pin RED at HEAD
   (the three `_env()` bodies answered `''` under the monkeypatched
   empty ambient) — then the guard added to the three machinery
   files — GREEN (16 passed over the three files' battery).
9. Wave D: the Hostinger arithmetic pin in the p228 corpus gate —
   RED observed live at the fossil (5222 + 1 ≠ 5233), the fossil's
   summand corrected, GREEN.
10. The definitive runs: run #1 — **5238 collected, 5232 passed
    / 6 failed**: 3 poster-era re-pin-owed rows (the P309 plan
    file advanced the register) + the p160 lint-gate pair (the new
    pin file's `import pytest` unused) + the p235 mypy ratchet
    (+2: the p294 `str | None` pair). All fixed in-step (the
    TYPE_CHECKING `MonkeyPatch` form; the I001 blank-line after
    the trailing-comment import; the `assert psql_bin is not
    None` narrowing) — ruff ×3 0 and mypy 3428/3428 re-verified
    after. vitest **1394/1394** (the first launch used
    `--reporter=basic` — a startup error on this vitest version;
    the default reporter re-ran clean; a mid-run background
    process was recycled once — the synchronous re-run
    authoritative). e2e **86/86** (the canonical
    minted-credentials runner, 6.6m, the logout-blacklist teardown
    + the plain-backend restoration green).
11. The screenshots: the five-shot set captured (the login shot
    after cookies clear; the desktop shots at 1280×720 after the
    explicit viewport reset). The md5-unique check caught the
    nav-open shot identical to the dashboard shot — the
    `[aria-expanded]` querySelector had clicked "Switch
    organisation" (the first carrier in DOM order), not the
    hamburger; the ref-based click (`@eN`) re-shot with the
    drawer verified open ("Close navigation"=true) — PIL-verified
    5/5, md5-unique 5/5.
12. The corpus re-pin AFTER the definitive observation: the
    manifest (5238/1394/86/6718/P309/session_627 + the P309 note),
    the runner expect-lines ×3, the version cells 3.131.0 /
    2.85.0 / 2.195.0 (AGENTS/PAD/ledgersg_SKILL/CLAUDE), the
    poster (sprint label + cells + plan links + meta), the docker
    family (count rows + the P309 upstream brief + the refresh
    summary's expected counts + the session-log chain row), the
    Hostinger targets + figure rows + arithmetic row
    (`5237 + this 1 = 5238/5238`, label P245→P309),
    DEPLOYMENT's expect line, TESTING.md, the dev-sandbox SKILL's
    P309 notes at the ladder top, the API guide's P309 Addendum +
    Last-Updated, CHANGELOG 3.131.0, worklog + this transcript +
    session_627. The corpus pin series re-run green (14/14 over
    p213/p228 — the Hostinger arithmetic pin + the figure-rows pin
    answering the re-pinned counts).
13. The certification run #2 (the full clean suite after the
    corpus re-pin): **5238/5238 zero-skip** — the definitive
    count.

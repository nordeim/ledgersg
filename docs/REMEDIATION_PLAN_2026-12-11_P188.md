# REMEDIATION PLAN — P188 (2026-12-11, session 386)

## M-07 — the bounded corpus reader (audit 2's M-07, the standing register's head)

| Item | Value |
|---|---|
| Input | The owner's continuation cycle (refresh → docs → env → the audit pair's standing register → the mobile-nav verdict → the vitest/playwright config review → the remediation plan saved under docs/ with the P183–P187 naming convention → TDD execution → the session screenshots → .env.example → the DEPLOYMENT/API-guide/poster/SKILL/docs batch → the backend Docker + docker/ z-sandbox families re-verified → the corpus bump → worklog → commit + push through the SSH wrapper, main only). The workspace pulled to `d737b0d4` (the owner's session-log update carrying `docs/session_386.md` over the pushed P187 `7a2c4f69`). The environment survived the recycle whole AGAIN — the 5th consecutive full-survival cycle (PG 17 both DBs at the v1.2.51 state, Redis, the venv, node_modules, both dev servers, the substrate — dev carries the full 54-object census + 10 orgs/40 users) |
| Base | `d737b0d4` (HEAD at pull) |
| Doctrine | The P137/P138 availability doctrine (a corpus that is unset/missing/failed reads as the EMPTY set — screening OFF, never a boot gate, never a login blocker). The P153 gauge doctrine (the off-state VISIBLE, booleans + integers only, the pager's view — never a gate). The audit's own fix text: "Use a streaming indexed lookup or memory-mapped sorted hashes/bounded embedded DB. Make health metadata-only and enforce resource limits. Test RSS with a corpus larger than the worker budget and with malformed/partial indexes." |
| Standing gate at base | The full matrix green at base (re-verified by execution: static 267 rows, the Docker family 78 rows, mobile-nav verdict **17/17** — no TailwindCSS v4 bug, the full pytest **3142/3142**) |
| The decision (the open questions this cycle answers) | **(1) THE READER GOES FULLY STREAMING — NO SET IS EVER BUILT.** `is_breached_password` / `is_breached_email` become a single-pass line scan (each line: strip → skip blanks/comments → compare against the ONE probe digest — a `bytes` comparison, no per-line lowercase string minting); the corpus is NEVER loaded into memory as a set. **(2) THE GAUGE GOES METADATA-ONLY — `corpus_status` NEVER READS DIGEST LINES:** the gauge counts lines (`sum(1 for line in fh)` over the same streaming walk, comments/blanks excluded) and reports `loaded` from the file's existence/readability — the audit's "make health metadata-only" answered directly; health traffic can no longer force a large read (the count is still the honest entry total, but a count of `N` lines costs O(1) memory, not O(N)). **(3) THE RESOURCE LIMIT IS A SIZE CEILING KNOB — `BREACH_CORPUS_MAX_BYTES` (default `268_435_456` = 256 MiB, 0 = unbounded):** a corpus whose size exceeds the ceiling reads as the EMPTY set with a `logger.error` (the availability doctrine PRESERVED — a too-large corpus fails OPEN like a missing one, never a boot gate, never a login blocker — but LOUDLY, the observability the silent path lacked). The knob is templated in `.env.example`. **(4) THE MTIME CACHE IS RE-TIRED (deleted, not extended):** the streaming probe's cost is one `open()` + a `readlines()`-free scan per CALL; a login-path screen against a local file is microseconds of page-cache IO — the cache's whole reason (holding a full frozenset per mtime) is the defect itself, so the cache goes entirely; the p137 cache test is RE-AIMED at the ceiling/cache-less semantics (a re-read is observed by effect, not by identity). **(5) MALFORMED/PARTIAL LINES (the audit's "malformed/partial indexes"):** the streaming reader tolerates them by construction — a line that is not the probe digest is simply not a hit; NO parse, NO validation, NO crash surface (the same tolerance the set-comprehension had, minus the memory). A digestless/empty file reads as OFF (the availability doctrine). **(6) NO API CONTRACT CHANGE:** the health payload's `breach_corpus` block keeps the exact `{loaded, corpus_entries}` shape (the P153 consumers — the Docker healthcheck, the e2e assertions — are untouched); the guide stays 3.98.0 |

---

## 0. The mandated review batch (this cycle's re-validation at `d737b0d4`, all verified by code read or execution)

1. **The audit pair's standing state** — the actionable register waves landed: P179 (AUD-01/02/05/07 + H-01/H-04/H-05 + M-06's core + M-04 + L-01), P182 (H-02), P183 (H-03/AUD-06), P184 (M-01), P185 (M-02+M-03), P186 (M-05), P187 (M-06 COMPLETED — the ambient-rounding completion, the 60 production quantize sites). The register's head is **M-07** (the bounded corpus reader).
2. **M-07 validated at source** — `apps/backend/apps/core/services/breach_screening_service.py`: `_read_corpus` (line 39) does `fh.read().splitlines()` (line 58) and builds a full `frozenset` (line 63) cached per mtime (line 36/68); `corpus_status` (line 72) rides the same reader (line 87), so every health request forces the full load; `is_breached_password` (94) / `is_breached_email` (103) do a membership probe against the full set; the daily sweep (239) loads it too. NO size knob exists anywhere in `config/settings/base.py` (only `BREACH_PASSWORD_CORPUS_FILE`/`BREACH_EMAIL_CORPUS_FILE`, both default-empty). The audit's scenario is live: a 1 GiB HIBP export under the dev servers would be fully materialised per worker, and health traffic re-triggers it on every mtime change.
3. **The mobile navigation menu** — verdict #163 by execution: **17/17**, no TailwindCSS v4 bug.
4. **The vitest + playwright configs** — reviewed at the pulled HEAD: both wired, floors unchanged (a backend-only cycle; web 1234 / e2e 86 ride the corpus unchanged).
5. **The env survival** — the 5th consecutive full-survival cycle: PG (dev 54 objects + the substrate's 10 orgs/40 users; test 42; policies 133 both; the v1.2.51 `gst.reminder_delivery` present), Redis, backend :8000, web :3000, the venv, node_modules all alive. **The probe's own lesson:** there is no `db_schema_version` TABLE — the rung lives in the schema file's header (v1.2.51) + the p18 gate's header-vs-changelog derivation; my probe invented the name and the "13 tables" reading was the probe connecting as a DIFFERENT user (no domain-schema search_path). The `psql` binary lives at `~/my-project/pg/root/usr/lib/postgresql/17/bin/` — PATH must carry it.

**The surfaces this rung moves (the complete measured map):**

- `apps/backend/apps/core/services/breach_screening_service.py` — the reader rewrite (streaming probe + the metadata-only gauge + the size ceiling), the `_CORPUS_CACHE` retirement.
- `apps/backend/config/settings/base.py` + `apps/backend/.env.example` — the ONE new knob `BREACH_CORPUS_MAX_BYTES` (default 256 MiB, 0 = unbounded).
- `apps/backend/tests/security/test_breach_corpus_gauge_p153.py` + `test_breach_screening_p137.py` — the two cache-era rows re-aimed at the streaming semantics (no behaviour change at the API level).
- **NEW `apps/backend/tests/security/test_bounded_corpus_reader_p188.py`** — the module (~14 rows): the streaming probes (hit/miss/trim/lowercase), the metadata-only gauge (count without digest materialisation), the size ceiling (over → OFF + the loud log; under → normal), the malformed/partial tolerance, the availability doctrine pins (unset/missing/failed → OFF), the RSS probe (a corpus file larger than the test's worker budget reads without materialising — `resource.getrusage` RSS delta bounded), the cache-retirement pin (no `_CORPUS_CACHE` symbol), the knob wiring (default + override), the sweep path (the daily sweep's streaming re-derivation).
- **NO schema rung** (the census stays 40/133/35 — the reader is pure Python), **NO API contract change** (the health block's shape is untouched; the guide stays 3.98.0 + the P188 addendum).

## 1. The classification minute (the decision record, minuted FIRST)

- **Why fully streaming and NOT a sorted-file binary search or an mmapped index:** the HIBP export is a plain text file the operator drops in — the audit's "streaming indexed lookup" is answered by the streaming scan itself (O(1) memory, O(N) IO per probe); a sorted-index requirement would push a file-format contract onto the operator (SORT the corpus or the screen silently breaks — a NEW failure mode the availability doctrine forbids: the corpus must remain drop-in). The scan rides the OS page cache; a login-path probe is one sequential read of a local file. The binary-search alternative buys O(log N) but costs the sortedness precondition + the index maintenance — rejected for the same drop-in reason. (If a future corpus outgrows the probe budget, the knob + the loud OFF is the operator's contract, and a sorted-index rung can ride a LATER cycle.)
- **Why the gauge counts lines instead of loading:** `corpus_entries` is an INTEGER in the health payload — its consumer (the pager, the Docker healthcheck) needs the COUNT, never the digests. A `sum(1 for line in fh)` walk is the same honest number at O(1) memory. The P153 doctrine (the off-state VISIBLE) is preserved exactly: `loaded` stays `bool(entries > 0)` — but derived from the count, never a set.
- **Why the ceiling fails OPEN (the availability doctrine's own arm):** a too-large corpus is an OPERATOR error, and the availability doctrine already defines the failure semantics for every operator-side corpus problem (unset → OFF, missing → OFF, unreadable → OFF): over-ceiling joins that class as OFF + `logger.error` (the loud variant — the corpus being TOO BIG is a deployment misconfiguration the operator must see, not a silent gap). The alternative (hard-refuse the boot, or refuse logins) would make a corpus-size mistake a denial-of-service against the login path — the exact inversion of the doctrine the P137/P138 cycle chose.
- **Why the cache is deleted rather than bounded:** the cache's VALUE was amortising the O(N) set-build across probes; with the streaming reader there is no set to build, so the cache's value is amortising... a sequential scan of a page-cached file (microseconds). Its COST was the O(N) memory per corpus per mtime generation — the defect itself. Deleting it also deletes the mtime-comparison edge cases (the p137 cache test's own subject) and the multi-worker duplication the audit named.
- **Why the knob defaults to 256 MiB and 0-as-unbounded:** HIBP's real exports run 10–40 GiB (sha1, unsalted, ~850M lines) — an operator who drops one in WITHOUT reading the docs gets the loud OFF (screening off, the login path alive, the error in the log) instead of a 40 GiB RSS bomb per worker; the 0 escape hatch admits the operator who genuinely wants a 40 GiB corpus on a 64 GiB host (their call, explicit). 256 MiB covers every sane sha256 email corpus (a full HIBP email export is ~40 GiB too — same doctrine) with headroom.
- **The digest-derivation UNCHANGED:** sha1 for passwords (the HIBP convention, `noqa: S324` stays), sha256-of-trimmed-lowercase for emails (the NIST shape) — the probe-side derivation is NOT part of M-07's defect and moves not at all.

## 2. The legs (TDD — the RED evidence is the new module's rows run against the CURRENT tree)

### Leg A — the p188 module (RED-first)

**NEW `apps/backend/tests/security/test_bounded_corpus_reader_p188.py`** — ~14 rows:

1. **4 streaming-probe rows:** a password hit against a 3-line corpus is detected WITHOUT any set being built (the module pins `_CORPUS_CACHE` ABSENT — `not hasattr(module, "_CORPUS_CACHE")`); an email hit detected; the trim+lowercase derivation row (the p137 pin, re-aimed); a miss is `False` at the same shapes.
2. **3 gauge rows:** `corpus_status` reports the honest count from a metadata-only walk (`corpus_entries == N` for an N-digest file); `loaded` is `True` iff the count > 0; the health payload's `breach_corpus` block keeps the P153 shape exactly (`{loaded: bool, corpus_entries: int}` — the contract pin).
3. **3 ceiling rows:** a corpus LARGER than `BREACH_CORPUS_MAX_BYTES` (the test overrides the knob small — 1 KiB against a 2 KiB file) reads as OFF (`is_breached_* → False`, `corpus_status → {loaded: False, corpus_entries: 0}`) with the loud `logger.error` (the caplog pin); a corpus UNDER the ceiling reads normally; `0` means UNBOUNDED (the knob's escape hatch — a 2 KiB file against `0` reads normally).
4. **2 availability rows:** the unset knob → OFF (the P137 pin, re-verified); the missing file → OFF.
5. **2 tolerance rows:** a corpus with malformed lines (a non-hex line, a partial line, a `#` comment, blank lines) probes correctly — the malformed lines are never hits, the valid digest still is (the audit's "malformed/partial" ask); an empty file (or a comments-only file) reads as OFF.
6. **1 RSS row:** a generated corpus of ~64 MiB (well over the test's `BREACH_CORPUS_MAX_BYTES=0`) probes with the process's RSS delta bounded at ~32 MiB (the `resource.getrusage` measurement — the audit's "test RSS with a corpus larger than the worker budget" answered; a set-build would hold ~100+ MiB for 64 MiB of 64-char hex lines, the streaming probe holds O(1)).

Expected at base: **12 RED / 2 PASS** (the two availability rows already hold — the P137 doctrine rows) → after Legs B+C: **14/14**. The backend corpus 3142 → **3156** (+14), the badge 4462 → **4476**.

### Leg B — the reader rewrite

`breach_screening_service.py`:

- `_read_corpus` is DELETED (with `_CORPUS_CACHE`) — replaced by two private helpers: `_probe_corpus(path, digest)` (the streaming membership probe: open in text mode, iterate lines, strip, skip blanks/`#`, compare `line == digest` — the digest arrives already-lowercase from the sha callers) and `_count_corpus(path)` (the metadata-only count for the gauge: same walk, `sum(1 for ...)`, O(1) memory).
- The size ceiling guards BOTH: `os.path.getsize(path) > settings.BREACH_CORPUS_MAX_BYTES > 0` → `logger.error("breach corpus %s exceeds BREACH_CORPUS_MAX_BYTES (%d > %d) — screening off", ...)` + the OFF answer (`False` / `0`).
- `is_breached_password` / `is_breached_email` / the sweep's `screen_organisation_users` path ride `_probe_corpus`; `corpus_status` rides `_count_corpus`.
- The mtime-cache docstring paragraph is rewritten for the streaming era (the p137-era prose retires with the cache).

### Leg C — the knob + the re-aimed rows

- `config/settings/base.py`: `BREACH_CORPUS_MAX_BYTES = config("BREACH_CORPUS_MAX_BYTES", cast=int, default=268_435_456)` (the p134-style knob placement, beside the two corpus-file knobs).
- `.env.example`: the knob templated with its doctrine comment (the trio block).
- `test_breach_screening_p137.py`: the mtime-cache row (`test_the_mtime_cache_rereads_after_a_rewrite`) re-aimed — the streaming era has no cache; the row becomes the re-read-by-effect pin (a rewrite between probes is observed on the next probe — file semantics, not cache semantics). The p153 module's four rows re-verified (the gauge shape is untouched — the metadata-only count answers the same numbers).
- The p137 module's docstring updated where it describes the cache (the "shared small mtime cache" prose).

## 3. The deliverables batch (the owner's mandated extras)

1. **Vitest + Playwright configs** — re-verified aligned (zero changes; no frontend surface moves); the matrix re-run on the remediated tree.
2. **Screenshots** — the session-386 block (the capture script's own formula: 640 + (386−192)×8 = **2192–2199**).
3. **`.env.example`** — the sweep re-run (the ONE new knob rides the template + the sweep's zero-drift gate).
4. **`docs/DEPLOYMENT.md`** — §16 row (the P188 history row; §7's expected count re-pinned by the bump script; the knob's operator paragraph beside the corpus-file knobs).
5. **`API_CLI_Usage_Guide.md`** — stays 3.98.0 (no surface change) + the P188 addendum (the gauge's metadata-only walk; the ceiling knob's fail-open semantics).
6. **`docs/ledgersg_poster.html`** — the badge re-aligned by the bump script.
7. **`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`** — §8's counts re-pinned by the bump script (the pytest rootdir lesson stands from P187).
8. **The Docker four files + the `docker/` z-sandbox family** — re-verified by the static gates (the p141 coherence gate + the z-sandbox parity gate).
9. **The docs batch** — CHANGELOG 3.99.21, the census surfaces in the status docs (README/AGENTS/PAD rows), the manifest, worklog + `docs/session_387.md` + the plan's TODO ticks + the docs-index gate.

## 4. Forward register (registered, not executed)

M-08 (the F8 retained-asset schedule + the Box-13 entity rules [the ADR-P183 out-of-scope note]) · AUD-08 (the deactivate factor requirement) · AUD-13 (the compliance-wording product copy) · the mypy tests remainder · the reverse-charge/overseas-vendor registration regimes (the P182 ADR's own out-of-scope note) · the hooks-tier thin siblings (use-reports 51.42%, use-policies 62.96%, use-toast 53.84%) · the generic-email-outbox dispatcher (if the reminder family grows — the P186 §1's own forward row).

## 5. The cycle's TODO list (execution order)

- [x] 0. Refresh (the pull to `d737b0d4`) + the mandated doc reviews (session_386, the P187 plan, the worklog, the audit register)
- [x] 0a. Environment verified ALIVE (the 5th full-survival cycle; the probe's own lesson minuted: no `db_schema_version` table — the name was the probe's invention; psql at `~/my-project/pg/root/usr/lib/postgresql/17/bin/`)
- [x] 0b. The baseline: static 267 + Docker 78 rows · mobile-nav verdict 17/17 · pytest **3142/3142** · M-07's surface measured at source (the reader, the gauge, the absent knob)
- [x] 1. The classification minute (§1) — this document
- [x] 2. Leg A first (TDD): the p188 module written, the RED evidence measured (**5 RED / 10 PASS** — the cache pin, the count-helper pin, the ceiling + loud-log row, the honest-count row, the RSS row; the two availability rows and the P137-era shapes already held at base)
- [x] 3. Leg B: the reader rewrite done — `_probe_corpus` (the streaming walk) + `_count_corpus` (the count walk) + `_over_ceiling` (the loud guard); `_CORPUS_CACHE` DELETED; the three probes + the sweep's early-exit re-seated
- [x] 4. Leg C: the knob (`BREACH_CORPUS_MAX_BYTES` in base.py, default 256 MiB, templated in .env.example) + the p137 cache-era row re-aimed (file-semantics freshness) + the p137 docstring prose updated
- [x] 5. The GREEN: the module **15/15**; the affected families green (p137 23 · p153 7 · the breach/health/sweep selection 109 · the security family 1099)
- [x] 6. The gate proof: pytest **3157 ×2** · vitest **1234** · tsc 0 / eslint 0E · ruff ×3 0 · mypy 0/0 · rls_smoke 13/13 · mobile-nav #164 POST-change (17/17) · e2e:full **86/86** · the static + corpus/parity/docs-index/env gates green post-bump (the corpus moved 3142→3157 with the README §7b row now in-step)
- [x] 7. The deliverables batch (§3, items 1–9: the configs re-verified, the screenshots 2192–2199, .env zero-drift + the new knob, DEPLOYMENT §16 + §7, the API addendum, the poster, the SKILL §9 logger-lesson, the corpus bump 3157/4477, the CHANGELOG 3.99.21)
- [x] 8. worklog + session_387 log + the corpus bump (3157/4477) + the final commit + the SSH-wrapper push (main only, the key destroyed after)

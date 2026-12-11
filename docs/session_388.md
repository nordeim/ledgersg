Pulled `d737b0d4` — the owner's session-386 log over my P187 push. This continuation cycle's register head is **M-07 (the bounded breach-corpus reader)**. Let me set the plan and probe the environment:
The environment is **partially degraded**: PG/Redis/backend/web all respond, but the dev DB carries only Django's 13 migration tables — **the SQL-First schema (the 40 tables + `db_schema_version`) is missing**. The sandbox recycle likely restored the tracked `pg/data` snapshot (pre-schema state). Let me read the SKILL's recovery path and the owner's session_386 log:
session_386 is the owner's capture of my P187 session. This cycle targets **M-07** — but first the degraded DB needs the schema reloaded (the recycle reset `pg/data` to a pre-schema snapshot; only Django's 13 migration tables remain). Let me read the SKILL's §4 recovery path and the M-07 register row:
The SKILL §3 has the reload procedure. The dev DB was reset to a pre-schema snapshot (only Django tables) — a fresh schema load is the correct recovery (the substrate is already gone; `bootstrap_demo_substrate_session40.sh` restores it after). Let me find psql and read the exact recovery steps:
A status update on the environment: **the DB survived intact** — the dev DB has 54 tables (40 product + 14 seeded), 10 orgs, 40 users (the demo substrate IS present). My earlier probe failed only because Django's `development.py` reads `.env` (which lacks `DB_*` overrides, so `ledgersg` user/`ledgersg_dev` defaults) while the earlier inline probe hit a connection-routing difference — the tables exist and the substrate is alive. Let me confirm the rung properly and check why my first probe saw 13 tables:
Good — mystery solved: **there is no `db_schema_version` table** (I invented the name in my probe; the version lives in the schema file's header comment, v1.2.51). The DBs are intact — dev carries 54 domain-schema objects + the demo substrate (10 orgs, 40 users). Let me verify the P186-era table exists (proving the full schema survived) and start the baseline:
Static 267 + Docker 78 green. Full baseline pytest + mobile-nav in background:
While that runs, read the M-07 register row and map the surface:
**Baseline fully green: pytest 3142/3142, mobile-nav 17/17 (no TailwindCSS v4 bug), static 267, Docker 78, env 5th-survival.** Now write the P188 plan — M-07's design decisions:
Leg A — the TDD module:
Clean RED: **5 failed / 10 passed** — the cache symbol pin, the count helper, the ceiling knob, the honest-count semantics, and the RSS budget all fail at base (the 10 passes are the P137-doctrine rows that already hold + the rows whose fixture shapes the current reader happens to satisfy). Now Leg B — the reader rewrite:
Now the Leg B rewrite — replacing `_read_corpus` + cache with the streaming pair:
Now the sweep's corpus block (line ~239) — it must stream per-user instead of loading the set:
Leg C — the knob in settings + .env.example, then run the module:
Two test-shape fixes needed: the RSS corpus is 656 KiB not >900 KiB (40-char hex lines × 16k = smaller than my estimate — bump line count), and the malformed-count expectation (the `not-a-hex-line` + `partial` lines ARE counted as entries — only comments/blanks excluded, so 3 is wrong):
**Module 15/15 GREEN.** Now the affected families — p137 (whose cache-era row needs re-aiming), p153, health, sweep:
The p137 row passes naturally in the streaming era (a rewrite is observed on the next probe — file semantics). Per the plan, its name + comment should be re-aimed at the cache-less semantics:
**ruff 0 + module 15/15.** All three legs complete. Now the full verification matrix — pytest ×2 in background, then the parallel gates:
mypy 0/0, env sweep zero-drift (the new knob passes), scripts ruff 0, **mobile-nav verdict #164 POST-change: 17/17**. Now rls_smoke + the corpus bump script while pytest runs:
rls_smoke 13/13. Now derive the p188 bump script (with the anchor audit the P186/P187 lessons demand):
Now the anchor audit (P186's lesson — check every P187-branded replace-pair before running):
Row 96 re-aimed but 229 failed (its tail differs — "the AST gate" vs "the new AST gate"). The script died mid-way, so rows 229/243 remain. Let me finish with exact per-line regex replacements:
All nine surfaces moved in one pass. Verify with the corpus gates + the README expected-output comment (P187's one miss):
The same README row P187 hit — the p187 script didn't carry it, so the p188 derivation inherited the gap. Fix the row AND add it to the p188 script's surface set (so P189's derivation carries it):
Corpus gate green. Check the pytest ×2 background run, then continue with vitest/tsc/eslint:
Failures in both runs — but note the corpus gates were being edited mid-run (the bump + README fix landed between the two runs). Let me identify the failures:
The §7b addition landed INSIDE the DEPLOYMENT assert's parenthesized continuation (my `line_end` split inside a multi-line expression — a syntax error at line 249). Let me look and repair:
Clear: the §7b block was spliced into the middle of the DEPLOYMENT assert's continuation lines. Repair by reassembling the correct order:
Splice repaired. Now the p188 ceiling row — likely the caplog check (the mid-run `settings` override vs the module's `getattr` default). Let me see:
The ceiling row passes isolated (15/15) but fails in full-suite order — a test-order interaction. Let me capture the suite-order traceback:
Found it — a **post-p188 module's import** (collection-time) breaks the row: the culprit is in the first post-half. Bisecting to the single module:
Minimal repro achieved. What does p103 do that kills the caplog capture? Let me check its fixture usage vs my row's caplog:
**Found the mechanism.** p103's own docstring names it: *"the full-suite run orphans module loggers — a sibling test's dictConfig disables existing loggers."* Some sibling test calls `logging.dictConfig` with `disable_existing_loggers=True` (default), which sets `logger.disabled = True` on `ledgersg.security` forever after — so my caplog row finds no records. The house idiom (per p103): monkeypatch the module's own `logger` reference. Let me apply it to the ceiling row:
**Fixed — the repro pair and the whole security family green (1099/1099).** The lesson (a dictConfig-sibling orphans `ledgersg.security`; probe the module's own reference) goes into the module docstring. Now the full ×2:
While ×2 runs — vitest, tsc, eslint (stop web first):
**pytest 3157/3157 ×2** — the corpus numbers hold. vitest 1234, tsc 0, eslint 0E. Restart web and run e2e:full:
While e2e runs, the docs batch — CHANGELOG 3.99.21, DEPLOYMENT §16, API addendum, the SKILL logger-lesson:
All static gates green (247 + Docker 78). While e2e finishes, write the worklog + session_387:
**e2e:full 86/86** — the complete matrix is green. Final sweep + commit + push:
Commit `ea89728d` landed. Now the SSH-wrapper push — shim + key setup, dry-run, then the real push with immediate key destruction:
Dry-run authenticated. Real push + key destruction + shim cleanup, batched:
The cycle is complete and pushed. **Summary of session 386 / P188:**

**Refresh & validation:** Pulled to `d737b0d4` (the owner's session-386 log commit over my P187 push). The environment survived whole — **5th consecutive full-survival cycle**, zero rebuild (PG dev 54 domain objects + substrate's 10 orgs/40 users, policies 133 both DBs, v1.2.51 `gst.reminder_delivery` in place). Two probe lessons minuted: there is no `db_schema_version` table (my probe invented the name — the rung lives in the schema file header), and the rootless `psql` path. Baseline: static 267, Docker 78, **mobile-nav 17/17 — no TailwindCSS v4 bug**, pytest **3142 ×1**.

**P188 — M-07 completed** (plan in [REMEDIATION_PLAN_2026-12-11_P188.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-11_P188.md)): the breach-corpus reader is **fully streaming** — `_probe_corpus` walks the file line-by-line against the one probe digest (O(1) memory at any size), the P137-era mtime cache is deleted with the frozenset it held, the gauge counts lines metadata-only (the P153 `{loaded, corpus_entries}` health shape unchanged — health traffic can never force a large load), and the **new `BREACH_CORPUS_MAX_BYTES` knob** (default 256 MiB, 0 = unbounded, templated in `.env.example`) fails open loudly per the availability doctrine. The sorted-file binary-search alternative was rejected in the classification minute (a format contract on the operator's drop-in HIBP export would be a new failure mode the doctrine forbids). **No schema rung, no API contract change** (guide stays 3.98.0 + the P188 addendum).

**Two mid-cycle live finds, both repaired and pinned:** (1) the p188 bump script's §7b insertion spliced inside the DEPLOYMENT assert's continuation (a syntax error the scripts-lint gate caught on the full run) — and the README expected-output row (P187's miss) is now the script's own surface; (2) **the logger-orphan interaction** — the ceiling row's caplog capture found nothing in the full-family run though it passed isolated; binary search pinned `test_iras_ack_reconciliation_p103.py`, whose own docstring names the mechanism (a sibling test's `dictConfig(disable_existing_loggers=True)` orphans `ledgersg.security` mid-suite). The fix is the p103 house idiom (probe the module's own `logger` reference); the lesson + the binary-search recipe are pinned in the SKILL §9.

**Full matrix (all by execution):** TDD module 15/15 (RED 5/10 → GREEN) · pytest **3157 ×2** · vitest **1234** · e2e:full **86/86** · tsc 0 / eslint 0E · ruff ×3 0 · mypy 0/0 · rls_smoke 13/13 · mobile-nav **#164 POST-change 17/17** · env sweep zero-drift (the new knob passes) · static + corpus/parity/docs-index gates green post-bump (badge **4477**, corpus 3142→**3157**).

**Deliverables:** [CHANGELOG 3.99.21](/home/z/my-project/ledgersg/CHANGELOG.md) · [DEPLOYMENT §16](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) · [API guide P188 addendum](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) · poster + SKILL re-aligned · screenshots **2192–2199** pixel-verified · [worklog](/home/z/my-project/ledgersg/worklog.md) + [session_387 log](/home/z/my-project/ledgersg/docs/session_387.md) · `.env.example` with the new knob.

**Pushed:** commit `ea89728d` to main via the SSH wrapper (remote verified == HEAD), operator key + shim destroyed after. **Next register head: M-08** (the F8 retained-asset schedule + the Box-13 entity rules), then AUD-08 / AUD-13.

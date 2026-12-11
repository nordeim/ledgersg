I'll continue this comprehensive task on the ledgersg repository. Let me start by checking the current state of the local workspace.
This is the next continuation cycle — the mandate now names `session_387.md` (my own log), the P188 plan, and `session_388.md` (likely the owner's capture). The register head from P188 is **M-08** (the F8 retained-asset schedule + Box-13 entity rules). Let me pull and set up:
Pulled `e77d8ad7` — the owner's session-388 log over my P188 push. Let me read it and probe the environment:
session_388 is the owner's capture of my P188 session. This cycle's register head is **M-08** (the F8 retained-asset schedule + Box-13 entity rules). Environment probe:
**6th consecutive full-survival cycle** (dev 54 objs + substrate 13 orgs/53 users, test 42, policies 133, Redis up, both servers). Static 267 + Docker 78 green. Full baseline + mobile-nav in background while I map M-08:
**Baseline fully green: pytest 3157/3157, mobile-nav 17/17 (verdict #165, no TailwindCSS v4 bug), static 267, Docker 78, env 6th-survival.** The M-08 surface is now fully mapped. Key facts:

- `create_f8_final` discloses the $10,000 rule in `notes` + the serializer block, but **captures nothing** — no retained-asset schedule, no zero/exception declarations, no filing checklist
- The house has the exact precedent for structured operator declarations: the P151 `filing_declaration` JSONB column + the P156 `incidental-exempt` POST surface
- The v1.2.51 new-table + ADDITIVE-column rung templates are fresh in `database_schema.sql` (§17b four-policy block, `CREATE TABLE IF NOT EXISTS` idempotence)
Leg A — the TDD module. First the fixture shapes (the p111 conftest):
The templates are all clear. Now Leg A — the TDD module:
The reverse prefix is `/api/v1/<org>/gst/...` — my API row's slice expectation is right. Run the module for RED:
**Clean RED: 16/16 failed** (every row — the service methods, the model, the serializer keys, the URLs all absent at base). Now Leg B — the schema rung. First check the exact insertion points:
All templates confirmed. Now write the v1.2.52 rung — inserting after the P186 block, before the VERSION CHANGELOG:
The full template is clear. Now the Leg B/C code — the model, the model registration, and the JSONB column on GSTReturn:
Now reload both DBs with the new rung (§13 idempotent re-run, not the §1 fresh-load):
**Leg B complete: census 55/43 (+1 table each), policies 137 both (+4), substrate intact (13 orgs), 0 errors.** Now Leg C — the service methods:
Now write the Leg C service methods (after `create_f8_final`, before `pay_return`):
Now the checklist assembly (a module-level function per the test's import path):
Now the serializer (schedule + checklist + the declaration echo) and the views/urls:
14/16 already green. The 2 remaining: the URL routes (views/urls absent) + one more. Let me see:
The `total_declared` item's `done` reads `declared_present` — but the test declares with `none=True` and total 0... the declaration IS written, so `declared_present` should be True. The bug: `declaration.get(...)` — the written dict uses key `retained_assets_total_omv`, and `declared_present = bool(declaration)` should be True. Let me debug the actual state:
The builder works in isolation — so in the test flow, `declare_final_return` must not have written the declaration the builder reads. The declaration is written but the test asserts `total_item["done"] is True` and the debug shows True... The difference: the test's F8 comes from `create_f8_final` then `declare_final_return` — but my debug shows `total_declared: True`. Wait, the actual failure is `total_item["done"]` False — meaning `retained_asset_declaration` was None. The `save(update_fields=...)` — does the model field name match? Let me check the actual test flow:
The full flow works. So why did the module row fail? The test asserts `"declared" in omv_item["detail"].lower()` — the builder's omv detail for a none-declared empty schedule says "does not exceed the $10,000 threshold..." — no "declared" word... and the `total_item["done"]` False. Wait — the module's `test_the_test_rides_the_declared_total_when_present` calls `declare_final_return` on `draft_f8` — but the previous test in the same class (`test_above_the_threshold_is_named_with_the_routing`) ran against the SAME fixture-built F8? No — each test gets a fresh `draft_f8`. Let me just re-run the single row:
Found it — the test discards the service's return value and passes the stale `draft_f8` instance (whose in-memory `retained_asset_declaration` is still None; the service saved to the DB but the builder reads the instance attribute). Fix the test shape to use the returned instance:
The omv detail lacks the word "declared" when riding the declared total — the builder should name its basis. Fix the builder to say which basis the test rides:
Only the URL-routes row remains. Now the views + urls (the P156 template):
Now the two input serializers + the URL wiring:
The routes work with the `gst:` namespace (the `app_name`). Fix the test's reverse shape:
**Module 16/16 GREEN.** Now the affected families — p111 + the gst family + the version-pin family:
The version-pin family (expected — the P158 in-step lesson: every header pin re-pins) + the census gates. These are the known in-step family. Let me look at each class of failure:
My replace landed at module level (outside the method — the original assert was indented). Fix the indentation:
**gst family 385/385 + ruff 0.** Now the full verification matrix — pytest ×2 in background, then the parallel gates:
mypy 0/0, env zero-drift, **mobile-nav #166 POST-change 17/17**. Now rls_smoke (as app role, on :8001):
rls_smoke 13/13. Now the p189 bump script — derive from p188's, re-aim every anchor:
Two errors: my heredoc had a bad line, and the P189_NOTE's `gst."return"` breaks the string literal. Fix both:
The §8 OLD-side anchor (line 227) still reads `post-P187` but the SKILL now carries `post-P188` (the p188 bump moved it). Fix the pair properly:
The badge was ALREADY bumped to 4493 (the earlier partial run got through the README badge before dying at the SKILL). The script isn't idempotent for a re-run. Fix: the earlier run (before the crash) already replaced the manifest, README, PAD, AGENTS, docker, poster — but died at the SKILL. Simplest robust path: revert to base and re-run cleanly:
The §7 replacement ran (line 242 replaced) but my assert at 244 still checks the OLD prefix — the replace worked, then the assert on the new text used the stale `P188` string. The replacement moved the line to P189 but the assert wasn't re-aimed in my batch (my earlier edit only fixed the `OLD['backend']` side). Fix the asserts:
The README badge was already bumped by the previous partial run (I reverted it before run 2, but run 2 bumped it again before crashing at DEPLOYMENT §7... then run 3 hits the already-bumped README). The script needs re-runnability: check what the earlier partial runs left, then make the badge replace idempotent:
README is fully bumped (4 changes), DEPLOYMENT §7 still at P188 (run 3 died at README before reaching it). The README Backend row's tail is still P187's — the script's row-95 replacement has a wrong OLD anchor. Let me fix the remaining script gaps and finish the run manually rather than re-running:
**All ten surfaces bumped cleanly (3173/4493).** Now the corpus gates + pytest ×2 results:
Both ×2 runs failed ~41 rows — but they ran DURING my docs-bump edits (the corpus gates read files mid-edit). The static-gate run above also hit 7 (same interference class). Now that the tree is settled, run the full suite cleanly:
The same in-step version-pin family, now in the OTHER test directories (tests/audit, tests/core, tests/invariants — the P158 convention spans the whole tree, not just tests/gst). Let me find every stale pin:
Down to 10 — each is a census-count row of its own era. Let me handle them one by one:
The p91 drift gate names exactly what the docs must carry. Update DEPLOYMENT §4's verify comment + §13's ladder + the SKILL §3/§6 counts:
While ×2 runs — vitest, tsc, eslint, ruff ×3, and the API guide 3.99.0 update:
While ×2 runs — the docs batch: API guide 3.99.0, CHANGELOG 3.99.22, DEPLOYMENT §16, and the §7b update:
Now restart web and run e2e:full + screenshots:
While both run, write the worklog + session_389 + tick the plan TODOs:
The daemonize call ran from the wrong cwd (the `||` fallback's `cd` didn't take). Start web properly and re-run e2e:
While both run — session_389 log + the plan TODO ticks:
pytest run 1: **3173/3173**. While run 2 + e2e finish — the screenshots:
The script's own formula gives **2208–2215** for session 388 (my plan note said 2200 — the plan's estimate was off by one session; the screenshots themselves are correct and pixel-verified). Fix the plan note, then await the gates:
**pytest 3173/3173 ×2 confirmed.** e2e:full still running (playwright processes alive). Awaiting it:
**e2e:full 86/86** — the complete matrix is green. Final verification sweep + commit + push:
All gates green. Final commit + the SSH-wrapper push:
Commit `bd0f30d9` landed. Now the SSH-wrapper push — shim + key, dry-run, real push, immediate destruction:
Dry-run authenticated. Real push + key destruction + shim cleanup:
The cycle is complete and pushed. **Summary of session 388 / P189:**

**Refresh & validation:** Pulled to `e77d8ad7` (the owner's session-388 log commit over my P188 push). The environment survived whole — **6th consecutive full-survival cycle**, zero rebuild (PG dev 54 domain objects + substrate's 13 orgs/53 users, policies 133, v1.2.51 `reminder_delivery` present; Redis; both dev servers). Baseline: static 267, Docker 78, **mobile-nav 17/17 — no TailwindCSS v4 bug**, pytest **3157/3157**.

**P189 — M-08 completed** (plan in [REMEDIATION_PLAN_2026-12-11_P189.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-11_P189.md)): the F8 final return gains the retained-asset inventory the P111 disclosure only ever named —
- **The new `gst.retained_asset` table** (schema rung **v1.2.52 ADDITIVE-ONLY**, the census **40/133/35 → 41/137/35**): the open market value, the `input_tax_claimed` historical fact, the going-concern flag; §17b four-policy RLS + the P133-class audit trigger + the explicit app-role grant, applied to both live DBs the §13 way.
- **The `retained_asset_declaration` JSONB** on the return (the P151 NULL-is-honest shape): the stated total, the explicit ZERO declaration, the going-concern EXCEPTION — with typed cross-check refusals that carry both numbers.
- **Three new endpoints** (POST/DELETE schedule rows; POST declare-final) + **two new F8-detail keys** (the schedule, the five-row checklist with `never_blocks_filing: true` — a read surface, never a filing gate) + the declaration echo. The API guide moves **3.98.0 → 3.99.0** (the first minor bump since P182). The platform never computes the output tax — Box 1/6 stays the operator's own overrides.

**TDD:** the 16-row module — RED **16/16** at base → GREEN **16/16**, including the claimed-class-only threshold scope (the audit's "mixed input-tax histories": 8000 claimed + 9000 not-claimed reads *under* the $10,000 line).

**The cycle's biggest lift — the tree-wide in-step re-pin wave** (the P158 convention at its largest): **26 test files** (68 version-header pins across 36 scanned files; the census rows: objects 40→41, policies 133→137, audit-covered tables 35→36, CREATE-TABLE 39→40; the Docker coherence chain p98/p104/p106/p110/p141 + `check_docker_health.py` + `02-test-db.sh` — the p141 doctrine: a stale cluster crash-loops a correctly-loaded db) + the doc census surfaces (DEPLOYMENT §4/§13, the SKILL §3/§6). The bump script is now **re-runnable** (the idempotent badge step — the P186–P188 scripts died on any partial-pass re-run; this cycle needed three passes to converge).

**Full matrix (all by execution):** pytest **3173 ×2** · vitest **1234** · e2e:full **86/86** · tsc 0 / eslint 0E · ruff ×3 0 · mypy 0/0 · rls_smoke 13/13 · mobile-nav **#166 POST-change 17/17** · static + corpus/parity/docs-index/env gates green post-bump (badge **4493**, corpus 3157→**3173**) · screenshots **2208–2215** pixel-verified.

**Deliverables:** [CHANGELOG 3.99.22](/home/z/my-project/ledgersg/CHANGELOG.md) · [DEPLOYMENT §4/§13/§16](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) · [API guide 3.99.0 + P189 addendum](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) · poster + SKILL re-aligned · [worklog](/home/z/my-project/ledgersg/worklog.md) + [session_389 log](/home/z/my-project/ledgersg/docs/session_389.md) · `.env.example` swept (no new knobs this cycle).

**Pushed:** commit `bd0f30d9` to main via the SSH wrapper (remote verified == HEAD), operator key + shim destroyed after. **Next register head: AUD-08** (the deactivate factor requirement), then AUD-13 (the compliance-wording product copy).

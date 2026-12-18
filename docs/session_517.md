The clone is at `7a1223e2` — two new commits above my P254 push: the owner's session-log update (`18d84a70`) and **`z-sandbox deploy test changes`** (`7a1223e2`) — the independent z-sandbox docker changes this wave must review and validate. Examine both:
`session_515.md` is the transcript of my P254 wave (the convention). The real new material is `7a1223e2` — the owner's **z-sandbox deploy test changes**: 4 backend source files touched + two new docs. This wave (P255) must review/validate those independent changes. Read the two new docs:
The owner's commit is now fully understood: they executed the **P254 z-mirror refresh** (the row that was REGISTERED in my plan — Docker unavailable in my sandbox), and the mirror's fresh run exposed **six mypy errors over the ratchet pin + one genuine runtime bug** (`is_configured()` calling a `@property`), all fixed at source in their commit. This wave (P255) = validate those independent changes + pin the exposed gap. First, set up the todo plan and rebuild the sandbox environment from scratch:
Good news hidden in that failure: the `pg/data` directory survived the sandbox reset (it's under `/home/z/my-project` which is kept) — the `rmdir` failed silently because the dir wasn't empty, so the setup script found an existing data dir and the start failure is a stale `postmaster.pid` from the killed session. The databases should still be loaded at v1.2.87. Clear the stale pid and start:
**PG 17 is up** — the data dir survived the reset; only its empty runtime subdirs (which the sandbox reset didn't preserve) needed recreating. Now verify the databases survived at v1.2.87, and start redis:
Both DBs survived — test DB at **v1.2.87, 26 core tables (census 48/157 holds)**. Redis up. Now the venv + web setup:
The `.env` file was wiped in the reset (gitignored). Recreate it from the template + the documented dev values:
All four services up (PG 17, redis, api 200, web 308→200). Quick P254 sanity spot, then the web `.env` check:
Environment fully rebuilt — P254 modules 20/20 on it. Now validate the owner's changes. First the critical one: `is_configured` — verify it really is a `@property` (the runtime bug) and the fix is correct:
The critical fix validated live: `is_configured` is a `@property`, the old parens call raises `TypeError: 'bool' object is not callable` whenever a settings row exists — the owner's fix is correct and **all remaining call sites use property access** (no other `()` sites anywhere). Now validate the other three source changes + the runner changes:
All four source fixes validated in the tree: the `cast` import (line 14) + both decode sites use the house pattern; `exclude_pk: uuid.UUID` annotated (uuid already imported at module scope); the E100 `_rows` narrowing follows. Check `uuid` is imported in mfa_service and run the affected families:
All four source fixes verified. The critical question: **why did the mirror's cold-cache mypy find six errors my P254 cert's ratchet didn't?** Examine the ratchet test's invocation — likely a stale mypy cache locally:
Now the key question — does the ratchet pass at HEAD? The mirror found six errors at the *pre-fix* tree; the owner fixed them at source. But my P254 cert claimed the ratchet held at 3432 **with my sandbox's warm cache**. Run both ratchets cold on this fresh sandbox (fresh `.venv` = cold cache):
`apps/peppol/views.py` was last touched by **my own P249 wave** — the coverage ledger API. The three untyped functions (`get_permissions`, `_get_org`, `_get_return`) may be P249's own tail that my cert missed (the P249 message mentions "the lint/mypy annotations" but the product ratchet may not have been re-run). Verify they were added in `fcc551e7`:
Confirmed: P249 added `_get_org` + `_get_return` **without return annotations**, and REPLACED the typed `get_permissions(self) -> Sequence[...]` at :136 with an untyped version (the second one in the file). The pre-P249 file had one typed `get_permissions`; P249's diff added an untyped second. These are **P249's honest tail** — my own missed debt that the owner's mirror caught via the cold-cache ratchet. This wave closes them + adds the missing regression pin. Write the P255 plan:
Plan saved. Now the TDD work. First the RED module — check the P249 coverage test's fixtures for the settings-row shape:
The `save()` seals the API key — so the fixture must set the key via `save()` (which seals it) and the truthy path needs `is_active + provider + url + key`. Now write the RED module:
The `test_org` fixture is module-local in the P249 file. Import the base `test_organisation` fixture instead. Also check `coverage_position`'s signature handles `gst_return=None`:
`gst_return=None` filters to no rows — safe for the read. Update the module to use `test_organisation` + fix the docstring typing:
`coverage_position` requires a real `gst_return` (the response embeds `gst_return.id`). Reuse the P249 module's `gst_return` fixture shape — read how it builds one:
**Module GREEN: 3/3.** Now verify the RED claim — the a1 row would have failed at `fcc551e7` (the parens bug). Scratch-revert the one line, prove a1 RED, restore:
**RED claim proven**: with the parens reverted, a1 fails with the TypeError (and a3 the source scan) — restored, 3/3 GREEN. The pin works both ways.

Now Module B — the P249 typing tail (the 3 annotations in peppol/views.py). Check the file's house shapes:
The product ratchet IS the RED gate here (3 > 0 pinned). Apply the three annotations in the file's house shapes:
**Product ratchet back to 0/0** — the P249 typing tail closed. Run the peppol view + coverage families to confirm no behavior change:
All green: module 3/3, bare ruff clean, mypy 0 on the module. Launch the full re-cert now — backend pytest (expect 4431 + 3 = 4434... wait, the P249 module's r6 row + my 3 new rows = check no overlap: my a2 duplicates r6's posture but it's a separate module, so 4431 + 3 = **4434**) + web gates in parallel:
While they run, the corpus re-pin. First the manifest:
Now CHANGELOG 3.99.88 + version cells + the count surfaces:
Now the z-summary P255 validation entry + the sandbox skill's rebuild lessons + the API guide addendum:
Check the certs' progress, then continue with the corpus-gate family:
The badge must be the **sum** (5863, not 5865 — my +5 arithmetic was wrong; the module added +3 backend, so 5860 + 3 = 5863). Fix the manifest + all the 5865 surfaces:
Drift gate green. Now write the session_516 transcript + completion report + worklog while the certs run:
**Web gates all green: vitest 1343/1343, tsc 0, eslint 0.** Backend cert still running (~2 more min). Wait for it:
The poster's prov-line says 2026-12-19 but the manifest's `generated` field still reads 2026-12-18. Update the manifest's generated date to match:
**Backend cert: 4433 passed + this 1 = 4434/4434.** Now seed the demo substrate + the mobile-nav live proof at 375px + screenshots:
The e2e convention: **8 digits + letter**. Retry with that shape:
Demo substrate seeded. Now the mobile-nav live proof at 375px + screenshots:
Mobile-nav proof complete (drawer `expanded=true`, Dashboard navigation lands — the 55th proof; screenshots 2944-2949 captured, non-blank). Now the final e2e:full:
**E2E FULL: 86/86 PASSED (6.5m)** — the 55th consecutive mobile-nav proof. All gates green:

- **backend pytest 4434/4434** · **vitest 1343/1343** · **e2e 86/86** · tsc/eslint clean · bare ruff + scripts gates clean · **tests ratchet 3432 · product ratchet 0/0** · schema **v1.2.87** (no rung) · census **48/157** · badge **5863**

Commit and push:
Committed `65eaa15a`. Now the SSH push via the wrapper:
The push failed — the ssh-shim directory I referenced doesn't exist in this rebuilt sandbox. Read the wrapper + the skill to redo it correctly:
The `ssh-shim` directory exists at `/home/z/my-project/scripts/ssh-shim` (it survived — I saw it in the listing). The issue: the key file was already shredded on the failed attempt. Recreate it and retry with the correct PATH:
The shim's shebang points at the OLD venv path — the rebuilt venv may have broken it, or paramiko is missing. Test it directly:
The **P255 wave is complete, certified, committed, and pushed**. Final status:

## P255 — Session 512 Completion

**The full certification (all green, counts match the manifest exactly):**
- **backend pytest 4434/4434** (4431 → 4434, +3 the regression pin) · **vitest 1343/1343** (165 files) · **e2e 86/86** via `test:e2e:full` — **the 55th consecutive mobile-nav proof**
- tsc/eslint clean · bare ruff + scripts-tree gates clean · **tests mypy ratchet 3432 · product mypy ratchet 0/0 (restored)** · schema **holds v1.2.87** · census **holds 48/157** · badge **5860 → 5863**

**The wave (validating the owner's `7a1223e2` — the P254 z-mirror refresh — per the [P255 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P255.md)):**
1. **The genuine runtime bug validated live**: `coverage_position` had called `is_configured` — a `@property` — with parens (`TypeError: 'bool' object is not callable` for every configured org). **Honest register: this was my P249's own defect** — the warm authoring test path never drove a configured org through the read; the mirror's fresh environment caught it first try. Pinned by the new module with the **RED claim proven live** (scratch-reverting the one-line fix reproduces the exact TypeError; restored → 3/3 green), plus a source-scan row so the bug class can't return silently.
2. **My P249 typing tail closed**: the mirror's cold-cache product ratchet exposed 3 untyped defs in `apps/peppol/views.py` — restored in the house shapes, ratchet back to **0/0**, zero behavior change (peppol family 91/91). **Lesson executed at home: run both ratchets cold after any rebuild.**
3. **The owner's three other fixes verified** (auth_service cast pair, mfa_service `exclude_pk` annotation, E100 `_rows` narrowing) + the runner changes examined and consistent.

**Also handled**: the sandbox was recycled — fully rebuilt via the repo's own scripts (the PG data dir survived at v1.2.87; only runtime subdirs + stale pid needed care; paramiko reinstalled for the SSH shim), lessons recorded in the sandbox skill; the full corpus re-pin (the p84 gate caught my first badge arithmetic — 5863 is the true sum); screenshots **2944-2949**; [session_516.md](/home/z/my-project/ledgersg/docs/session_516.md) + worklog + the [P255 completion report](/home/z/my-project/ledgersg/docs/P255_session512_completion_report.md).

**The register**: the P254 z-mirror refresh **VALIDATED** (the cycle's row closed); the next refresh (P255+ tree) stays REGISTERED as standing posture; the dev/demo-posture family stays IGNORED per your standing instruction.

**Pushed**: commit `65eaa15a` to `main` via the SSH wrapper — remote verified at `65eaa15`, key material shredded, working tree clean.

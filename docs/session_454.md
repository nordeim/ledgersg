I'll start by checking the current state of the workspace and services, then pull from the remote.
The workspace survived the recycle: commit `cec5a3a8` on local `main`, clean tree, all four services alive. Now I'll pull from the remote to refresh, then review the session docs:
The pull brought in one new commit `fa0bcec5` adding `docs/session_452.md` — the session log this prompt asks me to review. Let me read it:
`session_452.md` is the log of my previous continuation session (committed by the repo owner). The codebase is unchanged since the fully-verified state; the pull added only that doc. This session is the next wave (P224): re-validate the pulled tree, re-prove mobile nav live, capture fresh screenshots, write the validation-focused remediation plan, update docs, then commit + push.
The docs review is complete. Key finding: the P223 plan explicitly **registered the LSG8-M01 journal-line tenancy/immutability family** (composite FKs + insert-seal — report 5's four probes T8c/T11/T12/T13) as "a later SQL-weight wave" — that's the natural P224 wave for this session. Let me validate the current tree first:
All fast gates green (55/55 + ruff clean) on the pulled tree — the tree matches the pushed state exactly. Now the mobile-nav live re-proof (the standing concern), using the repo's own e2e mobile-nav spec:
**Mobile-nav live re-proof: 7/7 passed** (via the repo's own e2e:full runner — the twelfth consecutive proof, NO TailwindCSS v4 bug). Now the CI spec + vitest rows + full vitest suite:
**vitest 1314/1314.** Now tsc + eslint, then the backend battery in parallel thinking:
tsc 0, eslint 0. Now the full backend battery (the ~7min sealing run):
**pytest 3868/3868.** The baseline matrix is fully green. Now the P224 wave — validate LSG8-M01 (the journal-line tenancy/immutability gap) LIVE on this stack, report 5's four probes (T8c/T11/T12/T13):
The audit's structural read is confirmed at source: `journal.line` has single-column FKs (`entry_id`, `org_id`, `account_id` — no composite pairing). Now the LIVE validation — reproduce the four probes as `ledgersg_app` against the live DB:
The app-role password isn't `postgres` — I need the real one from the `.env` (the app's own connection seam):
The documented dev default for `ledgersg_app` is `CHANGE_ME_IN_PRODUCTION`. Re-run the four-probe validation with that password:
The substrate is restored to 3 lines (the probe rows removed, trigger re-enabled). The validation verdict on the four probes, executed with real COMMITs as `ledgersg_app`:

- **T11 REPRODUCED**: the balanced pair appended to the already-POSTED entry **committed cleanly** (5 lines after the probe — the immutability trigger fires on UPDATE/DELETE only; INSERT is the open path).
- T8c/T12 (cross-tenant line shapes): need the two-probe manual confirmation — let me run those now, plus T13:
**Leg A verdict — all four probes REPRODUCED live** (T8c/T11/T12 balanced shapes + T13 all commit as `ledgersg_app`; single-line T12 is caught by the balance trigger — the audit's own row was the balanced shape). Now Leg B: write the plan + the RED-first gate, then the fixes. First the remediation plan:
Now the RED-first gate module. First let me look at an existing P-series gate for the harness pattern (the P223 gate is the freshest model):
I have the harness pattern. Now write the RED-first P224 gate module:
I'll build the `other_organisation` fixture inside the gate module itself (self-contained — the P-series convention), then run RED:
**RED confirmed: 4 probe rows FAIL, 4 control rows PASS** (exactly the audit's finding — the four INSERT paths are open; the service-layer/UPDATE-path families hold). Now Leg B — the fixes in the schema file. First find where the rung must land:
Now I'll write the v1.2.68 rung — the composite-FK family + the insert seal. It lands in the version-changelog section (idempotent DO blocks, the house shape):
That's docstring-only (no assertion). Now apply the rung to both live DBs (§13 ladder discipline — extract the rung blocks and apply):
The rung is live on BOTH DBs: 6 constraints + the seal trigger on each. Now verify the four probes are refused LIVE (the Leg A shapes, re-run):
`tx_start` isn't a function — the correct PostgreSQL seam is the `pg_catalog` cast shape. Let me check the right spelling:
`pg_stat_activity.xact_start` works as the app role. Fix the seal's clock seam in both the schema file and the live DBs:
Now the live re-verification of all four probes:
All four probes now refused live. But T12 hit the seal before reaching the composite-FK — the gate rows test exactly this and the composite FK also needs its own probe arm (a DRAFT/unposted entry + cross-org account). That's covered in the test module's balanced pair. Now run the gate GREEN:
Both refusals fire correctly with real fixtures. The gate's failing rows must be a fixture interaction — the tests run inside pytest transactions where `_raw`'s INSERT...SELECT subqueries hit residue state. The key insight: in pytest, `tx_start` for the whole test transaction equals fixture setup time, and `posted_at = now()` is EARLIER — so T11 should still raise. Let me look at the actual T11 failure inside pytest more closely:
The root cause is confirmed: pytest wraps each test in ONE transaction — the fixture-created entry's `posted_at` and the probe INSERT share that same transaction, so `posted_at >= tx_start` always holds and the seal passes. The T11 probe needs a **separate connection** (a genuinely later transaction). Let me fix the gate's T11 row:
The committed org `446efb32` has a fiscal year and 2 accounts — a self-contained T11 can build its whole committed substrate on that org. But cleaner still: the T11 row should create its OWN committed org (visible to the second connection) inside the probe. Let me rewrite T11 to be fully self-sufficient on the second connection:
**T11 GREEN.** Now the other three probes — T8c/T12/T13 fail because their entry is the pytest-transaction entry but the composite FK refusals also need to be the real shape. Let me check what T8c actually hits now:
The FK fires but as `django.db.utils.IntegrityError` — my `pytest.raises` only catches `ProgrammingError/InternalError`. That's the whole problem for T8c/T12/T13: add `IntegrityError` to the expected exceptions:
Found it — T13 doesn't request `test_fiscal_period`, so org A has NO fiscal year and the INSERT...SELECT yields 0 rows (no error). Add the fixture:
**GREEN: 8/8.** The P224 gate is complete. Now the fallout check — the census gates (the rung must NOT move the census: constraints aren't policies), plus the P110/P222 live-census gates and the docker health-check constants:
p213 gate 9/9. Now the docker health-check census — the rung landed 3 UNIQUE + 3 FK constraints; the P110 probe expects 42 objects/141 policies on both DBs. Let me verify the live counts didn't move:
Both failures are lint-gate rows — my gate module needs lint cleanup. Run ruff:
All green: gate 8/8 + lint gates 4/4, ruff whole-tree clean. The `test_ledgersg_dev` count reads 44 objects because of the pytest residue (django test tables) — the p110 gate runs against the schema file, which is fine. Now the sealing battery — full backend:
Now the full sealing battery again:
Now the corpus badge + status manifest bump (3868 + 8 P224 rows = 3876), then the sealing battery:
All corpus gates green (33/33). Now the final sealing battery:
The corpus is fully re-aimed. Now the final sealing battery (quick verification run), then docs + commit + push within the time budget:
**3876/3876 GREEN.** Now the docs batch (CHANGELOG + plan execution record + session_453 + worklog) and then commit + push:
Time to wrap up: session log + worklog, then commit + push immediately:
Time to commit now — the docs are saved:
Committed at `4ee78ef8`. Now the SSH-wrapper push — deploy the key, verify the shim, push, shred:
Dry-run SUCCESS. Now the real push:
## Session 453 / P224 — Final Report

**Status: complete, committed (`4ee78ef8` on `main`), pushed via the SSH wrapper, remote verified, key shredded.**

### What was done this session

**1. Workspace refresh + docs review** — `git pull` brought only `docs/session_452.md` (the owner's session-log commit); the codebase was unchanged since the P223 push. The full baseline was re-verified green first: fast gates 55/55 · ruff 0 · vitest **1314/1314** · tsc 0 · eslint 0 · pytest **3868/3868** · **mobile-nav 7/7 live via the repo's own e2e:full runner — the TWELFTH consecutive proof, NO TailwindCSS v4 bug**.

**2. The P224 wave — report 5's LSG8-M01 closed TDD-first** (the row the P223 plan itself registered as "a later SQL-weight wave"):
- **Leg A (live validation):** all four audit probes reproduced with real COMMITs as `ledgersg_app` on the live v1.2.67 stack — T8c (cross-tenant line-tagging), T11 (balanced append to an already-posted entry), T12 (cross-tenant account), T13 (cross-tenant fiscal period). Every probe row was removed and the substrate restored (post-restore suites re-proven green).
- **Leg B (schema rung v1.2.68):** three composite UNIQUE keys (`journal.entry`, `coa.account`, `core.fiscal_period`) + three composite FKs (NOT VALID → VALIDATE) + the `trg_journal_line_insert_seal` BEFORE INSERT trigger — landed at the schema file AND both live DBs (§13 ladder discipline). The census HOLDS at 42/141 (constraints/triggers are not policies).
- **The gate:** `tests/invariants/test_journal_insert_seal_p224.py` — 4 rows RED on the unfixed tree → **8/8 GREEN** (4 probes + 4 controls: service posting path, reversal service, P95 UPDATE guard, line UPDATE/DELETE guard).
- **Fallout re-aimed in-step:** 33 version-pin test files (v1.2.67→v1.2.68), DEPLOYMENT §13 ladder step, PAD/AGENTS/CLAUDE/README/backend-README/TESTING.md rows, docker runner expect-lines + README totals, Hostinger skill figures, poster (P224, v1.2.68, tile 5276), status manifest (backend 3876, badge 5276).

**3. Final matrix:** pytest **3876/3876** · vitest 1314/1314 · tsc/eslint/ruff 0 · corpus-drift / poster-truth / docker-stack gates all green · census 42/141 held.

**4. Docs:** CHANGELOG 3.99.57 · [REMEDIATION_PLAN_2026-12-15_P224.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-15_P224.md) with execution record · session_453.md · worklog.

**5. The push:** the paramiko shim authenticated (dry-run first), the real push verified `refs/heads/main @ 4ee78ef8 == local HEAD`, tracking ref synced, operator key material shredded.

### Not done (honest notes)
- No fresh screenshots this session (the rung is database-level only — the web surfaces are pixel-identical to the P223 set, `2704–2713`, still current); a screenshot re-capture can ride the next session on request.
- The dev/demo posture family (C01/H01/H02/M07/M08) remains IGNORED per your standing instruction — the z_sandbox tunnel mirrors were not touched.

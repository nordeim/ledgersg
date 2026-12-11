The workspace survived this time — ledgersg is at `6b7998c6` (P185, my last push) with a clean tree, and `pg/` survived. This is the next continuation cycle. Let me set up the plan and refresh.
session_382.md is the owner's log of my P185 session, and the pull brought it in as `78368d06`. This continuation cycle's next register head is **M-05 (the reminder outbox)**. Let me read the register details and check the environment state:
Environment fully survived (PG + Redis + backend :8000 + web :307, all running). M-05 is confirmed as the register head: **reminder retries are not idempotent** — the fix is an outbox/claimable delivery row keyed `(return_id, milestone_day, recipient)`. Let me examine the M-05 surface at source:
The environment survived intact, and I've mapped the M-05 surface. Now the baseline gates — static families, Docker family, mobile-nav verdict, and full pytest in parallel:
Static 249 + Docker 78 rows green; mobile-nav **17/17** (verdict #159 — no TailwindCSS v4 bug). Now the full baseline pytest in the background while I design the outbox:
Baseline fully green: **pytest 3118/3118**, static 249 rows, Docker 78 rows, mobile-nav **17/17** (verdict #159 — no TailwindCSS v4 bug). The environment survived intact — no rebuild needed this cycle.

**M-05 validated at source:** the service's own docstring admits the defect ("a re-run on the same day re-sends the same milestone emails — the dedup is the DAY, not a stored stamp"), and `_deliver_reminder` sends one `EmailMessage` per milestone return with no delivery record anywhere. The audit's fix text names the exact shape: durable `(return_id, milestone_day, recipient)` delivery evidence via a claimable outbox row.

Since this will be the **first new table since P139** (census 39→40, policies 129→132), let me map every census-pinned surface before writing the plan:
I now have the complete design map. The vocabulary CHECK has 5 sites; census pins live in 11 test files + ~45 doc surfaces; new tables follow the pdpa_breach_log pattern (end-of-file CREATE + §17b RLS + trigger + grants via the master block). Let me write the P186 plan:
Now Leg D — the test module first (TDD RED). Let me check the p176 test's mail-suite idiom for the send-mock:
All 12 RED — even better than the estimated 8/4 split (the regression rows also fail since the module imports and shapes don't exist yet). But the last test has a broken mock construct that would fail for the WRONG reason after GREEN. Let me fix it to the clean shape:
Clean RED: **11 failed / 1 passed** (the unstaffed-org regression passes at base since it already sends nothing — expected). Now Leg A: the schema rung v1.2.51. First the header, then the §P186 block:
Now I'll insert the §P186 block (before the VERSION CHANGELOG section) with the full house pattern:
Now the changelog row at the top of the VERSION CHANGELOG, the entity whitelist pair, and the vocabulary word at all 5 sites:
The live census shows **42 objects**, not 40. The p176-family census query must exclude something my p186 test doesn't. Let me compare the canonical census queries:
The canonical filtered census reads exactly **40 objects / 133 policies** — the P186 rung landed perfectly (my test's query lacked the django_%/auth_%/token_blacklist_% exclusions). Let me fix my test's census query to the canonical shape:
Now the census re-pin across the 11 test files. Let me write the pin script:
24 census rows re-pinned across the 11 files. But I need to verify the historical annotation rows kept their numbers (the P139 rows like "37/123/32 -> 39/129/34" must stay):
The repin is clean (live rows moved, history preserved). But there may be census comment lines elsewhere in those files that also reference 39/129/34 — let me sweep for stragglers, then run the census suites:
The version-pin family is now stale (1.2.50 → 1.2.51) — the expected in-step re-pin (the P158+ convention). Let me write and run the p186 version repin (modeled on p185):
The sed substitution needs care (OLD/NEW must differ). Let me create the p186 script properly:
The p185 source had `OLD = "1.2.49"` (its own previous rung), but the CURRENT tree is at 1.2.50. Fix the constants to 1.2.50 → 1.2.51:
This is the file-derived table count (38 CREATE TABLE statements — the p111/p136/p139 in-step chain). The P186 rung adds one more (39). Re-pin it in the same convention:
Leg A complete. Now **Leg C** (the model mirror) before Leg B, since the service imports it:
Now write the ReminderDelivery model:
Leg C done. Now **Leg B** — the claim seam in the service. This is the core change:
Now the core Leg B change — `_claim_delivery`, the per-recipient delivery, and the sweep rewrite:
Now the claim helper + the `_deliver_reminder` signature change + the sweep body:
That edit left a redundant draft helper (`_claim_delivery` with dead code). Let me clean it up — keep only the real typed implementation named `_claim_delivery`:
Now the sweep body — the per-recipient claim→send→stamp with failure semantics and the new counters:
6/12 green already. Let me diagnose the 6 remaining failures:
The core bug: the `IntegrityError` inside the test's ambient `transaction.atomic()` (django_db) poisons the transaction — the catch can't recover without a savepoint. The claim helper needs its own inner atomic (savepoint) around the INSERT so the catch works under the caller's transaction:
9/12. The three remaining failures are in the claim-semantics tests — likely the `force_lease_expired` test-probe path and the raw-INSERT savepoint test. Let me see the details:
Three issues identified: (1) the test expectation for a live-lease second claim should be `LEASE_HELD` not `DEDUPED` (my design vocabulary — the test was written wrong); (2) the `force_lease_expired` probe test asserts DEDUPED but the row is unstamped+unexpired — needs the probe semantics aligned; (3) the raw-INSERT test misses `claimed_at`. Let me fix the tests:
**12/12 GREEN.** Now the affected reminder-family suites (p176/p177/p179) and the ruff gate:
Two issues: the p176 test pins the OLD return-dict shape (needs the in-step update), and there are ruff findings somewhere. Let me find the ruff ones first:
Ruff clean + module 12/12. Now fix the p176 dict-shape pin (the in-step update for the new `deduped`/`failed` keys):
All reminder-family suites green. Now the full pytest run #1 on the remediated tree:
While pytest runs, let me prepare the docs batch. First the DEPLOYMENT §13 ladder row + §16 history row:
While pytest finishes, the CHANGELOG 3.99.19 entry:
Still running. Meanwhile, the API guide P186 addendum:
The `tail -2` clipped the failure list. Only 1 FAILED line visible — the other 4 scrolled off. Let me re-run the failing families to identify them:
The Docker family (p110/p141/p104 + check_docker_health.py) carries its own 39/129 pins. Re-pin all in-step:
The `docker-initdb/02-test-db.sh` fail-closed gate carries its own 39/129 pair — the third surface the coherence family pins. Re-pin it:
Three more pins in older suites (p106, p98, p141's fake-answer row). Re-pin all:
**Docker family 78/78 green.** That was the last of the census-pinned surfaces. Now the full pytest ×2:
While the ×2 runs, let me write the corpus bump script (p186):
The manifest was bumped (3130/4450) but the README badge URL didn't match — the p185 badge format may differ. Let me check the README's actual badge anchor:
The anchor IS there — the script failed earlier because the manifest bump already ran (the assert hit after the partial write? No — the manifest updated fine, then README failed). Wait, the anchor exists... Let me run the script again to see (the first run may have hit a different section — e.g. `old_enc` found but a later replace corrupted state):
The string IS in the file — so why does the script's assert fail? The script's `OLD['badge']` must not be 4438. Let me check the derived OLD dict:
Found it — the derived script kept p185's OLD values (3106/4426) because my derivation only replaced the BACKEND constant, not the OLD dict. Fix:
The first partial run already bumped some README surfaces before it failed at the SKILL step — so the anchor moved. Let me check what state README is in and re-derive the script to be re-entrant:
The README + PAD/AGENTS + docker surfaces + poster already moved in the first (partial) run. The re-run fails because it looks for the OLD strings. The script isn't re-entrant — simplest: check what remains (SKILL §8 + DEPLOYMENT §7), apply those two directly, and re-verify with the drift gate:
All corpus gates green post-bump. Now check the pytest ×2 runs and run the remaining gates:
That run 2 started BEFORE my Docker-family re-pins and corpus bump (race with my editing) — its 5 failures are the now-fixed surfaces. Run 3 is in flight and will reflect the current state. Let me wait for it:
Run 3 shows 4 failures — the corpus-drift family and a `p91` doc-drift row (the sandbox SKILL convention-6 policy count 129 → 133). These are doc-count stragglers my direct edits raced. Let me identify and fix all 4:
Three doc surfaces need 39→40 / 129→133 re-pins: DEPLOYMENT §4's verify comment, SKILL §3's verify comment, and SKILL's convention-6 policy count. Fix all:
The test wants the literal phrase "**133 policies**" in the SKILL. Line 65 has "**... 39) / 129 policies**" — the convention-6 header. Fix both parts of that line:
All drift gates green. Now the full pytest ×2 (should now be clean 3130 ×2):
While ×2 runs (~2.5 min), run the other gates — mypy ratchet, env sweep, and prepare the remaining docs. First mypy + sweep:
My new service code introduced 4 mypy errors. Let me see and fix them:
mypy ratchet 0/0. Now rls_smoke (app-role :8001) and mobile-nav POST-change while pytest ×2 finishes:
**Mobile-nav verdict #160: 17/17 — no TailwindCSS v4 bug** (POST-change). rls_smoke 13/13. Check the pytest ×2:
Still running. Meanwhile, update the sandbox SKILL §8a survival note and tick the plan's TODOs. First the plan ticks:
The `tail -1` per run clipped the FAILED line. Let me re-run with fuller output to identify it:
While that runs, update the sandbox SKILL's env-survival note (§8a lesson from this session) — the first full-survival cycle:
The failing test is `test_typed_handlers_p112` — a frozen-annotation set gate my new service annotations must have tripped. Let me diagnose:
My `except Exception:` in the per-recipient delivery loop (`filing_reminder_service.py:335`) grew the frozen broad-except set to 53. The gate's doctrine: the freeze admits new members only with a deliberate re-pin. My catch IS deliberate (the per-org isolation), so the honest fix is re-pinning the freeze in-step — but first let me check the gate's convention:
My catch is annotated with the deliberate `noqa: BLE001` — the gate's own doctrine (P139/P179 precedent) is an honest freeze bump with a minuted justification. Re-pin 52 → 53:
Now the final pytest ×2 (clean runs) in the background, and vitest meanwhile (stop web dev server first):
**vitest 1234/1234** (150 files). Now tsc + eslint, restart web, and start pytest ×2:
tsc 0 errors, eslint 0 errors (3 pre-existing warnings — the standing state). The web server needs a moment (first compile):
While the final ×2 runs, let me write the worklog entry and session_383 log:
Now the session_383 log (the Chinese-language narrative convention):
Web is back up (307), pytest ×2 running. Meanwhile, capture the session-383 screenshots (needs the live stack — backend :8000 + web :3000):
Screenshots landed at **2168–2175** (the formula gives 640 + (383−192)×8 = 2168, not my estimated 2160). Verify them and fix the slot references:
**pytest 3130/3130 ×2 clean.** Now the final gate: e2e:full 86/86 (the live stack is up):
While e2e runs (~6.5 min), tick the plan's TODOs 7 and 9, and prepare the commit:
**e2e:full 86/86** — the complete gate matrix is green. Final static-gate sweep, then commit:
All gates green (253 static + 78 Docker + ruff 0). Stage and commit:
Commit `f98e720d` landed on main. Now the SSH-wrapper push — set up the shim (the venv has paramiko from last session):
Dry-run authenticated. Now the real push, then key shredding — batched:
The cycle is complete and pushed. **Summary of session 383 / P186:**

**Refresh & validation (the mandated batch):** Pulled to `78368d06` (the owner's session-382 log commit). The environment **survived the recycle whole — the first zero-rebuild cycle**: PG 17 at the v1.2.50 rung with both databases + the p185 index, Redis, the venv, node_modules, both dev servers, and the demo substrate all alive (the §8a probe alone sufficed; the SKILL's full-survival note now records this shape). Baseline: static families 249 rows, Docker family 78 rows, **mobile-nav verdict 17/17 — no TailwindCSS v4 bug** (re-proven POST-change as verdict #160), vitest/playwright configs reviewed (floors unchanged), full pytest **3118/3118**.

**M-05 validated at source:** the reminder sweep's own docstring admitted "the dedup is the DAY, not a stored stamp" — no delivery record existed anywhere; a re-run or post-failure retry re-sent every earlier success.

**P186 (the register's head), plan in [REMEDIATION_PLAN_2026-12-11_P186.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-11_P186.md):** the **first new table since P139** — `gst.reminder_delivery`, whose UNIQUE `(return_id, milestone_day, recipient_email)` is the audit's own dedup triple:
- **Claim-first → send → stamp** (savepoint-wrapped INSERT; the IntegrityError arm IS the ON CONFLICT DO NOTHING); a 15-minute lease recovers crashed workers; a stamped row is never re-claimed
- **The audit's org-A/org-B scenario** is pinned both halves: A's evidence survives B's failure; the retry delivers B and dedupes A
- Schema rung **v1.2.51 ADDITIVE-ONLY**: census **39/129/34 → 40/133/35** (§17b policies, P133-class trigger, REMINDER_SENT at all five vocabulary sites, the append_event whitelist pair); NO API contract change (the guide stays 3.98.0 + the P186 addendum)

**TDD:** RED 11/1 → **12/12**. The re-pin family was this cycle's real engineering: 24 census rows across 11 suites, 105 version tokens, the Docker cluster's own six pins (the coherence gates caught every one), the p91 doc-counts, and the p112 broad-except freeze honestly bumped 52→53 with the one deliberate catch minuted.

**Full matrix (all by execution):** pytest **3130 ×2** · vitest **1234** · e2e:full **86/86** · tsc 0 / eslint 0E · ruff ×3 0 · mypy 0/0 · rls_smoke 13/13 · env sweep zero-drift · static 253 + Docker 78 rows green post-bump.

**Deliverables:** [CHANGELOG 3.99.19](/home/z/my-project/ledgersg/CHANGELOG.md) · [DEPLOYMENT §4/§7/§13/§16](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) · [API guide P186 addendum](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) · poster + SKILL re-aligned (badge **4450**, corpus 3118→**3130** via `scripts/bump_status_corpus_p186.py`) · screenshots **2168–2175** pixel-verified · [worklog](/home/z/my-project/ledgersg/worklog.md) + [session_383 log](/home/z/my-project/ledgersg/docs/session_383.md) · the `.env.example` sweep passed with zero drift (no new env surface this cycle).

**Pushed:** commit `f98e720d` to main via the SSH wrapper (remote verified == HEAD), operator key shredded after. **Next register head: M-06** (the 4dp summary rounding context), then M-07/M-08/AUD-08/AUD-13.

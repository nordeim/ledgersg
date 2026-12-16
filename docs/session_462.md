Repo refreshed — P227 already landed upstream, and `docs/session_460.md` just came in. Now let me review the repo structure and core docs.
The workspace already has substantial prior work (P225–P227 landed upstream). Let me review the key session docs to understand current state before proceeding.
Session 460 shows P227 completed and pushed. Now let me review the remaining session docs and remediation plans to understand what's left for this session (Session 461 / P228).
P227 is fully executed. Now let me check the P226 plan, CHANGELOG head, and worklog head to confirm the current status and standing register.
Current state is clear: P227 landed (schema v1.2.70, pytest 3947, badge 5347), standing register holds four statutory redesigns + V10 access-token row. This session = Session 461 / P228. Let me mark progress and survey the environment per the sandbox SKILL.
Full-survival shape confirmed: PG 17, Redis, backend :8000, RLS daemon :8001, web :3000 all alive. Let me run the readiness probe (§8 of the sandbox SKILL).
The readiness gate requires DB verification + service health + the baseline matrix. Let me verify the DB state and service health first.
Both live DBs carry the v1.2.70 protections (txid seal + guard, 141 policies, 0 public-exec definers). Let me verify the schema file version + canonical census, and locate the compute twin's signature.
The twin check pattern may be wrong (SELECT INTO vs :=). Let me inspect the actual live body.
Live twin body is correct (SELECT INTO at 406 before variance at 417, filter dropped) — my earlier grep pattern was wrong, P227 is fully verified live. Now let me verify demo login and launch the baseline matrix.
The e2e infrastructure is confirmed. Let me launch the baseline matrix — pytest and vitest in background, fast gates in foreground.
Ruff from repo root hits `skills/` (excluded by instruction). Let me run the canonical backend-scoped ruff.
The runner confirms expected numbers (pytest 3947, vitest 1314). Let me verify my background pytest targets the right DB (test_ledgersg_dev, not the dev DB).
RLS daemon alive. Let me run rls_smoke now.
rls_smoke 17/17 green. Now the mobile-nav e2e live proof — the standing check. Let me see how the runner forwards spec args.
Mobile-nav e2e 7/7 live — the SIXTEENTH consecutive proof, NO TailwindCSS v4 bug. Let me check background suite progress and start the fresh-eyes audit of the P227 changes.
While the suites run, let me start the mandated fresh-eyes audit of the recent changes (P227). First, the diff stat.
P227 touched 9 source files + tests/docs. Let me dispatch parallel fresh-eyes audit subagents on the P227 changes while the baseline suites run — the mandated three-leg pattern.
All three audit legs returned solid findings. Let me check the baseline suites, then verify the key findings at source myself (the P227 discipline: every finding re-verified before planning).
pytest 3947/3947 green. Vitest log is empty — let me investigate.
Vitest died silently. Let me re-run it in the foreground.
vitest 1314/1314 — baseline matrix fully green (pytest 3947, vitest 1314, tsc/eslint/ruff 0, rls_smoke 17/17, mobile-nav 7/7 — 16th consecutive proof). Now let me verify each audit finding at source before planning.
P183 columns confirmed as base-table DEFAULT 0 (no backfill) — the ambiguity between legacy rows and computed pure-OS rows is real. Let me check for a trust signal (timestamps) on `gst."return"`.
`computed_at` exists but can't distinguish legacy from computed rows (old compute also set it). The marker-column approach is the honest fix. Let me verify the remaining findings: the compute's basis-write, the ladder gate census, the twin RC dead terms, and the docs drift.
All key findings verified at source. The RC dead terms and duplicate function confirmed. Let me verify the remaining findings (remedy phrase, cache/today, docs drift).
All findings verified. Let me check the p187 quantize census (my planned change may re-pin it) and the Python compute's OOS arm.
p187 pins 80 (assert) with a stale docstring 79 — my wave will re-pin in-step. Now let me look at the model + persistence path to plan the stored-OOS column fix precisely.
I have the complete picture. Let me do the final pre-plan verifications: manifest split, overlap body diff, and the p226 behavioral-row pattern.
Bodies are code-identical modulo comments — the family is pin-able. Let me check the router's current core block and the p226 behavioral pattern to mirror.
All verifications complete. Now let me write the P228 remediation plan.
Plan saved. Now the pre-execution validation pass — reading the gate patterns I'll mirror.
All patterns gathered. Let me check the p148 `_twin` helper and then write the Leg A gates.
Let me check the p213 sprint-surface pin pattern, then write all Leg A gate modules.
Now writing the Leg A gate modules. Module 1 — the stored-OOS disclosure gate:
Module 2 — the hardened ladder census:
Module 3 — the twin RC dead-term gate:
Let me check the conftest helper signatures before continuing.
The conftest helper takes only `(org, contact, **kwargs)` — my modules need the p148-style local helpers. Let me read them and fix my modules.
Now let me fix modules 1 and 3 with the proper p148-style helpers.
The two sales calls in module 3 still use the wrong helper — fixing:
Now modules 4-8 — rounding, remedy phrase, cache anchor, corpus pins, and router seam behavior:
Module 7 — the corpus pins gate:
Module 8 — the router seam behavioral rows + the date-deterministic alert row:
All 8 gate modules written. Now let me run them to confirm RED for the right reasons.
RED for the right reason (model lacks the field). Let me run the full set without -x to see all rows:
13 RED, 2 controls GREEN. Let me verify the legacy-shape row fails for the RIGHT reason (the false warning, not the fixture):
The W1 bug reproduced exactly — the derivation claims '10000.00' OOS on a legacy row. Now the remaining modules:
**Leg A complete: 20 RED rows for the right reasons, 13 GREEN controls.** Now Leg B — starting with the schema rung v1.2.71. First the base-table column:
Now the twin's INSERT column list and VALUES:
Now S2 — the RC dead-term removal in the apportionment block:
Now the version discipline — header, changelog block, rung ALTER, END banner:
Now the version header and END banner:
Schema rung complete. Now the Python fixes — P1 model field first:
Now the compute persistence line in return_service.py:
Let me verify the OOS key survives the payload conversion in calculation_service:
The payload carries all keys. Now the serializer — replacing the derivation with stored reads:
Now the apportionment field derivation:
Now P3 (remedy phrase) and P4 (cache key):
Now P4 — the cache-key anchor in dashboard_service:
All Python fixes in. Now the p187 re-pin and the p227 gate re-aim, then apply the rung to both live DBs. First the p187 pin:
Now the p227 disclosure gate re-aim (fixtures gain the stored OOS):
The p227 gate re-aimed. Now let me write the P228 corpus bump script (modeled on the P227 one) — it will carry the W7 surfaces so they can never drift again:
Now the rung application to both live DBs — the extract-and-apply script:
The extraction regex over-matched. Let me check the P227 script's approach:
The ALTER and body applied, but a `v_box1 - v_rc_value` occurrence remains somewhere. Let me find it:
The lesson comment inside the body contains the literal string. Let me rephrase it:
Rung applied and verified on both DBs. Now the P228 gates should go GREEN:
Two fixture fixes needed: the fiscal-period fixture for twin rows, and the regex must tolerate the quote-concatenation. Fixing:
Now add the fiscal-period fixture to both twin behavioral rows:
All 29 gate rows GREEN (module 7 corpus-pins stays RED until the docs re-aim). Now the affected families — p148, p227, p187, p108/p109, dashboard gates:
68/69 — only the known version-pin fallout. Let me run the version-pin sweep:
Most are historical narrative. Let me find the LIVE pins (asserting current version) vs history:
35 files with live pins. Let me check for historical mentions that must stay, then do the targeted sweep:
Now the version-pin sweep — a precise script for the live pins:
Now the full battery to inventory all remaining fallout:
3960 passed, 20 failed — all expected fallout classes. Let me inspect the non-obvious ones (p158, p107, p103):
Found it — my new comment's apostrophe ("compute's") flips the quote-pairing parity for the p158 literal-run scan. Let me strip apostrophes from all my new SQL comments:
p158 green. Now the p107/p103 changelog-newest pins and the lint issues in my scripts:
Now fix the lint issues in my scripts:
My gate modules have 3 lint errors. Fixing:
Lint gates green. Now the docs family — let me check the p91/p214 gate requirements first:
Clear inventory. Let me add the DEPLOYMENT §13 ladder row first:
Now the P228 corpus bump script. Let me check the poster's current wave references first:
The bump ran. Now the foot-prov (P182) needs its direct fix — the blanket swap missed it:
Now run the doc-truth gates to verify the corpus re-aim:
That one's historical narrative (a past run's expected output) — stays. Re-run the doc gates:
That comment IS gate-pinned (the in-step arithmetic convention). Fixing:
All doc gates green. Now the full battery confirmation:
**pytest 3980/3980 — full battery green.** Now the rest of the verification matrix — restart the RLS daemon on current code, then rls_smoke + census + scratch load:
rls_smoke 17/17. Now the fresh scratch-load validation — extending the P227 probe with the new column check:
Fresh scratch load PASSES with the v1.2.71 truth. Now the full e2e + vitest (mobile-nav = the 17th consecutive proof):
While the suites run, the docs batch. First the CHANGELOG entry:
Now the CHANGELOG entry and API guide note:
Now the API guide version note (3.99.32 → 3.99.33):
The window needs the measured in-step widening. Let me check the p207 window constant:
p207 green. Now the sandbox SKILL convention — let me check the conventions section:
Now the docker/ mirror addendum:
Now check e2e/vitest and write session_461.md:
Background npm jobs died again. Running in foreground — vitest first:
**e2e 86/86 — the mobile-nav family the SEVENTEENTH consecutive live proof, NO TailwindCSS v4 bug.** Now the screenshots — let me check the capture script pattern from session 459:
Web tree untouched (tsc/eslint baseline greens stand). Let me read the session-459 capture script and adapt:
Captured — but the flat reports shot (2750) may pixel-duplicate the trial-balance frame (the known trap). Let me run the pixel verification:
The pixel check caught the known duplicate class. Removing the flat duplicate (the P227 remedy):
All 10 pixel-verified distinct and non-blank. Now the .env.example zero-drift parity check:
All template pairs at exact parity. Let me verify .env.example is git-tracked, then write session_461.md and the worklog entry:
Now session_461.md:
Now the worklog entry (newest-first at head):
Now the P228 plan's execution record:
Now the final confirmation battery:
Final matrix green. Now the commit and SSH-wrapper push — let me read the procedure:
No ssh binary — I need the paramiko shim from Appendix A:
paramiko available in the venv. Writing the shim:
Key verified. Now the commit — let me review the change set first:
Clean change set. Staging and committing on main:
Committed `05f4ebb3`. Now the dry-run push via the wrapper:
Dry-run green. The real push:
The push is verified — remote `main` at `05f4ebb3`, key shredded, working tree clean. Let me close out the todo list.
## Session 461 / P228 — the P227-residuals wave (complete, pushed as `05f4ebb3` on main, remote-verified, key shredded)

**Environment & baseline:** Full-survival recycle shape (PG 17 with the v1.2.70 rung verified live on both DBs, Redis, venv, the :3000/:8000/:8001 trio — zero rebuild). Baseline green before any change: pytest 3947/3947 · vitest 1314/1314 · tsc/eslint/ruff 0 · rls_smoke 17/17 · **mobile-nav 7/7 live — the 16th consecutive proof, NO TailwindCSS v4 bug**.

**The mandated fresh-eyes audit** (three read-only legs over the P227 changes; the three 2026-12-16 reports' 55 rows fully re-mapped — six undispositioned Info rows recorded) found the **legacy OOS false-disclosure**: the P227 read-time derivation claimed a legacy pre-P183 row's *entire revenue* as out-of-scope (the v1.2.49 rung's DEFAULT-0-no-backfill posture; legacy/computed shapes are stored-identical), plus the twin's five dead RC apportionment terms, the ladder-census row's unimplemented promise, rounding/remedy/cache drifts, and four corpus surfaces the prior sweeps missed.

**The fix, TDD-first (33 gate rows across 8 modules, 20 RED → GREEN):** schema rung **v1.2.71** — the STORED `box13_out_of_scope` column (the compute persists what it already accumulates; the twin's INSERT writes it) + the dead RC terms removed — plus the HALF_UP warning, the honest remedy phrase, the anchor-suffixed cache key, the hardened enumerated ladder census, the core-seam behavioral rows, and the four corpus pins. Two mid-wave catches became **SKILL convention 14** (SQL-comment apostrophes flip the literal-run parity; a read-time derivation is not a stored truth).

**Final matrix:** pytest **3980/3980** · vitest 1314/1314 · e2e **86/86** (mobile-nav = the **17th** consecutive live proof) · rls_smoke 17/17 · census HOLDS 42/141 · **fresh scratch load carries the v1.2.71 truth** · badge 5347 → 5380 · screenshots 2744-2753 pixel-verified · `.env.example` parity · the full docs batch (CHANGELOG 3.99.61, API guide 3.99.33, poster, DEPLOYMENT §13, docker/ addendum). The dev/demo z_sandbox posture stayed untouched per your standing instruction; the register now includes **LSG10-I04** (column-grant tightening) alongside the four statutory redesigns, filing-governance defaults, branch-protection, and V10.

Suggested next: the registered redesigns (F7/F8/payments/UEN) each remain a future wave; the V10 access-token TTL row is the smallest next candidate.

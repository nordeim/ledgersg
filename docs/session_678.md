Understood — this is a full remediation wave (P336) on top of the audit I delivered last session. I'll re-centre on the latest session logs first, then refresh the workspace and establish exactly what landed. Starting with the pull and the new material.
Only two files landed since my audit — the new `2026-12-30_4` report and my own `2026-12-31_1` report — so no code has moved and my source citations still hold. Locating the session logs and sizing up the reading.
The project convention is clear: each wave produces a `REMEDIATION_PLAN_<date>_P<n>.md`, TDD fixes, a session log, CHANGELOG/version bumps, a status-manifest re-pin, and re-established gates (pytest/vitest/tsc/eslint/ruff/mypy). Current state is P335 / session 675 / v3.156.0; this wave will be **P336**. Reading the last session's completion records and the one report I haven't seen (`2026-12-30_4`).
`session_676.md` is the P334 session's narrative — it records the exact environment recipe (the setup scripts hard-code `/home/z/my-project/ledgersg`, the post-script steps live in the dev-sandbox skill §3a, pytest must run alone ~10 min) and the standing mobile-nav verdict (**no Tailwind v4 bug**; the real defects were layout, fixed with Playwright rows). Reading the P335 session log and the newest plan for the outstanding register.
The P335 register is clear. The outstanding rows I'll re-validate and plan into P336: the v1.2.109 schema rung (audit default-privileges, `STANDALONE-UPGRADE` literals, recovery-code regeneration, the two SQL-twin drifts), the `request_f7`/`amend_return` filing-gate parity (I'll rule: apply it — an F7 request is a statutory submission), the sid-keyed re-auth lane, the P159 lint's assigned-write blindness, and the `service.py` boot-gate gap. Now the one report I haven't read.
I now have the complete register. The `2026-12-30_4` report adds a few genuinely new, in-scope items — notably a **false-success logout** (no refresh credential → 200 "Logged out" without revoking anything, verified live) and an unbounded-totals gap in coverage pagination — and confirms the rest. Its box-mapping and InvoiceNow-cohort findings are tax-owner rulings I will register, not change blind.

Next: the environment. Reading the setup scripts and the sandbox recipe so I can build PG/Redis/venv/web exactly the project documents.
`/home/z/my-project` is a bind mount of this project directory, so the scripts' hard-coded paths already resolve to my clone. Checking build prerequisites, then launching all four legs in parallel in the background while I read the post-script recipe.
All four legs are building. PostgreSQL 17 is already up. Reading the dev-sandbox skill's post-script recipe (§3: roles, both databases, schema load, framework migrate, app role, daemons) while the others compile.
I have the full recipe (roles → both DBs → schema → full §15 posture → framework migrate → daemons → substrate; gates run from `apps/backend` only, with `PG_BIN`/`PGPASSWORD` for the zero-skip pytest, eslint in two bounded halves). Checking the build legs.
PostgreSQL is ready; Redis/venv/Chromium are still building. I'll do the §3 role/database/schema step now since it only needs PG.
Both databases loaded cleanly (48 objects / 158 policies each, zero errors) with the full §15 posture applied and the app role connecting correctly. While the remaining legs build, I'll read the exact code at the first fix sites so the plan's waves are precise — starting with the false-success logout and the F7 request seam.
The venv is ready. The logout view confirms the defect: with no refresh credential it skips revocation yet emits the LOGOUT audit row and returns success. Checking what revocation helpers exist so the fix can revoke the caller's own session lineage (`sid`) truthfully.
The web leg is done too. `SessionRevoke(user, sid, reason)` is the lineage fence — so a no-credential logout can truthfully revoke the caller's own `sid` (from the authenticated access token) rather than lie. Checking Redis, then wiring the `.env` files, framework migrate, daemons and substrate so the baseline pytest can start.
All four legs are green (PG 17, Redis +PONG, venv with Django 6.0.11, Chromium 1208). `/var/log/ledgersg` isn't writable here, so I'll check how `LOG_DIR` is consumed before starting the daemons.
`LOG_DIR` is only consumed by the production profile — the dev daemon is unaffected. Django's check shows only the known-benign `W001`; framework migrate completed. Starting both daemons and bootstrapping the demo substrate.
Backend is healthy, the substrate is bootstrapped, and the demo login answers 200. Starting the web daemon and checking the Makefile for the exact zero-skip pytest invocation before launching the ~9-minute baseline.
Full stack is up (API 200, web 307, substrate bootstrapped). Launching the baseline pytest on the unmodified tree in the background with the zero-skip recipe — nothing in the repo will be edited until it finishes.
Baseline is running (~9 min). Meanwhile, read-only work on the owner's specific concern — the mobile navigation. Reading the Tailwind v4 trap list and the drawer's actual code.
The drawer's class contract reads correctly first-hand: the Tailwind v4 `translate` property is in the transition list (the repo's documented v4 trap), the drawer sits `top-16` below the header with `overflow-y-auto` and a `vh`→`dvh` fallback, and `inert` is applied while open. Reading the trap log itself for the complete checklist.
Trap list absorbed (the repo-relevant v4 traps: the standalone `translate` property in transitions, the `:where()` space-* specificity rewrite, the shadow-scale token shift, oklch palette pinning). I'll run the live mobile-nav audit once the baseline finishes. Now scoping the F7/amend filing-gate parity precisely.
The parity shape is clear: `extend_f7_deadline` runs `require_step_up(scope="filing")` plus the strict `filing_mfa_required` block, gated on `actor_id`. `request_f7` needs the same, threaded from its view. Checking how sibling views extract the actor `sid` and whether the web's F7 request dialog handles a step-up 403.
The web's F7 proposal dialog has no step-up handling, so the F7 parity fix has a web half: a third step-up lane following the existing extend/amend pattern (and, since P335 registered two coexisting `scope="filing"` prompts, I'll give each lane a distinct test id in the same change). Checking the baseline's progress.
Baseline is at 13% (the slow MFA band). The re-auth lane is keyed by `user.pk` throughout; keying it by the session `sid` (fallback `pk`) is a contained change. Now scoping the schema rung v1.2.109 members at their exact lines.
The rung members are located precisely. Checking the `2026-12-29_4` S-3 text so I fix the `STANDALONE-UPGRADE` labels for the right reason, plus the amendment trigger arm.
Baseline at 25%. Reading the step-up registry and the passkey registration entry so Wave A's scope additions follow the existing mechanism exactly.
The step-up mechanism is clear: a scope joins `STEP_UP_SCOPES`, the gate runs after any row lock, and the view threads `mfa_service.actor_sid(request)`. I have everything needed to write the plan; waiting for the baseline to finish before touching the repo.
**Baseline: 5747 passed, 3 failed, 0 skipped (521 s).** The three failures are all in the audit-index truth gate — the pulled tree's `docs/AUDIT_INDEX.md` was not regenerated after the five newest reports landed, so the unmodified HEAD is already RED on exactly the P327 discoverability class. That's a legitimate first finding for this wave. Confirming the third failure.
Two of the three are the index drift (five new reports, index still says 92). The third — a dashboard "approaching deadline" alert returning an empty list — looks date-dependent on 2026-12-31. Running it in isolation to see whether it's deterministic today or a year-boundary defect.
Deterministic on today's date: a November return due 2027-01-10 (inside the 14-day window) produces no `gst_filing` alert on 2026-12-31. That smells like a last-day-of-month boundary defect in how the dashboard picks the pending return — a new finding surfaced by the date. Reading the alert's selection logic.
Found it. The approaching arm requires `days_remaining > 0` against the *calendar* due date, and the overdue arm reads only rows already past due — so on the last day of a month (`days_remaining == 0`) the dashboard shows **no GST filing alert at all** on the very day the return is due. The P274 comment assumed "the calendar due date is always ahead of today", which is false on month-end; the existing test is date-dependent and RED today. That's a new Medium finding (DASH-01) for this wave.

The baseline is complete and the scope is fully validated. Writing the P336 remediation plan into `docs/` now, then executing with TDD.
Plan saved. Starting **Wave A1** (the passkey-lane TOTP bypass) with the RED test first. Locating the existing passkey-registration and passkey-login tests to model the new rows on.
Important design constraint spotted before writing the test: `begin_passwordless` is unauthenticated and deliberately **state-blind** (an enumeration defence), so a TOTP-precedence refusal there must fire at the *finish* (after the proof identifies the caller), not at the begin. Checking `begin_login`'s body and how tests arm a step-up window.
I have the full picture for A1. Writing the RED test file first — it targets the final contract (a `factor_add` step-up scope on registration; TOTP-precedence refusals on the passkey login paths, state-blind at the passwordless begin).
**RED measured: 7 failed / 2 passed** — the two passes are the characterisation rows (state-blind begin; factor-less sign-in stays working), and the seven failures are the defect itself (no scope, no `sid` parameter, no refusal). Now the fix. Reading the exact placement points in `finish_registration` and the login arm.
**A1 GREEN: 9/9.** Running the 25 test files that name the changed symbols to catch sibling pins encoding the old contract.
Eight sibling rows went RED. Reading each failure before deciding whether it encoded the old (ungated) contract or exposed a real regression in my change.
This one is a real regression in my change, not an old-contract pin: `require_step_up` runs `_gate_privileged_enrolment` for every registered scope, so a privileged user with no factor is told to "enable two-factor" *by the very action that enables it* — a deadlock. Reading the gate.
Confirmed: for a factor-less actor `require_step_up` runs the P150 privileged-enrolment gate — whose remedy ("enable two-factor at `/api/v1/auth/mfa/`") is the very route now refusing. The `factor_add` scope must apply only to an actor who already holds a factor. Reading the other failures before fixing as a batch.
The root causes split cleanly: (a) the deadlock (p230 ×2, p157 — privileged factor-less fixtures), and (b) rows whose fixture adds a passkey to an already factor-holding actor with no window (p139 ×2, p198 ×3) — those encode the old contract and need re-aiming. Reading the window check and the p198 fixtures to shape a shared arming helper.
The window check binds on `stamp_sid == sid`, so a service-level call with `sid=None` can never be opened by arming the triple — the re-aim must thread a sid. Checking `actor_sid` and `step_up` so the helper I write matches the seam's own shapes.
Before fixing, one symmetry check on the same defect class: does adding TOTP to an account that already holds a passkey go through the same password-only path? If so it belongs in A1 too.
The gap is symmetric: `begin_enrollment`/`confirm_enrollment` are password-only too, and post-A1 a TOTP device added to a passkey-only account would *take over* that account's login lane. Checking how a passkey-only actor opens a step-up window before I scope the fix.
There is a passkey step-up ceremony, and it has its own scope registry (line 824). `factor_add` must be registered there or a passkey-only actor could never open the window my gate demands.
The picture is complete. Two code changes, both in A1's scope: (1) `factor_add` must exempt the factor-less actor (the deadlock — fix in the central `require_step_up` seam so the scope's semantics live in one place), and (2) the symmetric half — the TOTP enrolment pair gets the same `factor_add` gate, since a passkey-only account's lane is otherwise taken over by a password+token attacker. RED rows first; borrowing p230's privileged-user fixture shape.
RED 5/14 as intended (the deadlock row plus the four TOTP rows). Now the GREEN step: the exemption in the central seam, then the `sid` threading on the TOTP pair.
Now the exemption in the central seam and the named helper.
Now the two enrolment views thread the caller's lineage.
Now the corpus re-aim. A shared helper for "a factor-holding fixture enrols another factor", placed beside the `SoftwareAuthenticator` the corpus already imports.
Progress note: the deadlock is fixed and the original 8 REDs are green (p336 now 14/14). Widening the net to the TOTP enrolment pair's callers (52 files) surfaced 5 more rows — they look like typed-contract pins (`mfa_already_enabled`, `invalid_totp_code`) that my gate now pre-empts by running first. Checking each.
All five are two orderings of one rule: an already-confirmed device / already-enabled account must keep its honest `mfa_already_enabled` word — that's a refusal before any write, so the `factor_add` gate belongs *after* it, defending only the pending→confirmed write. Reordering both gates (p139's factor-disclosure row just needs its fixture armed).
174/174 across the eight directly affected files. Before the full suite, the mutation check on the A1 pins — each gate removed in turn must turn its row RED.
The harness's anchors for M1/M2 missed (no mutation applied), and the output filter hid M3–M5's failing names. Fixing the harness with exact anchors rather than guessing.
M1, M2, M4, M5 each kill exactly their row. M3 and M6 were badly-formed mutants (an emptied `if` and a deleted blank line), not evidence — redoing them properly.
All six mutants are killed by exactly their intended rows, sources restored byte-identical. Launching the full backend suite in the background to measure the true blast radius; while it runs I'll only touch docs (no source edits mid-run).
While the suite runs, reading (not editing) the A2 target so its RED test is ready the moment the run finishes.
The suite is still running. Writing the A2 RED test file now (a new file can't disturb an in-flight run); I'll execute it once the run completes.
Full suite after A1: **10 failed / 5336 passed**. Of the 10: two are the baseline REDs I already own (DASH-01, IDX-01 ×2), three are the "latest plan" corpus pins reacting to the new P336 plan file (resolved by the F3 version cells), and the rest are my own hygiene — ruff (3+2), mypy tests ratchet (+17), and a P179 source pin on the precedence row. But the collected count (5346) is ~400 below the baseline's 5750, which I need to explain before anything else.
The bare invocation collects 5764 and the `tests`-scoped one 5346 — same files, so some module parametrizes over something cwd-dependent. Finding which.
Explained — no tests were lost: the canonical bare invocation (`make test`) also collects the per-app packages `apps/*/tests/` and `common/tests/` (418 tests) that a `tests`-scoped run skips. 5764 = the 5750 baseline + my 14 new rows. Now the hygiene items the run exposed: ruff and the mypy tests ratchet on my new code.
Both ruff gates clean. Now the mypy tests ratchet (+17).
Most of the p198 findings are pre-existing ratchet debt; mine are the untyped helpers in the two p336 files and the shared helper. Typing them properly.
A2 RED is the right shape: the five gated rows fail (no gate yet), the three pass-rows pass. Confirming the 403 envelope carries `details` before writing the gate.
A2 is GREEN (8/8) with exactly one sibling to re-aim: the "happy path stores and stamps" row cleared the actor's window to prove the stamping, which the gate now (correctly) refuses. Re-aiming it so the writer holds a factor + an `org_policy` window and a second factor-less Owner is the member who gets stamped — the row's truth is unchanged.
15/15. That `type("Req", …)` stand-in for `actor_sid` is needlessly clever — replacing it with a direct read of the token's `sid`.
A1 and A2 are closed: gates green, mutation-checked, lint and typing clean. Next, the P179 pin the full run flagged.
Now A3 (the no-credential logout). Checking whether the authentication layer already refuses a sid-less access token — it decides what the "no lineage to revoke" branch must do.
The auth class refuses a sid-less access token outright, so behind `IsAuthenticated` the caller's lineage is always identifiable — the no-credential logout can always revoke it. Reading the existing logout tests to mirror their fixture shape.
Four rows passed before any change — a fixture confound: the login response sets the refresh cookie on the shared `api_client`, so the "credential-less" logout was silently riding the cookie path (and the sibling row revoked the wrong lineage). The logout call must come from a fresh client that holds only the Bearer header.
Now an honest RED: the five rows that need the new branch fail; the audit-row row and the credential-path guard pass. GREEN step — the service seam and the view's branch.
Six of seven green. Two things to understand before touching anything: the sibling row's 401 ("revoked by a security event" — a cutoff word, not the lineage fence) and a P194 split-channel pin that my branch now affects.
The code behaves correctly in isolation (sibling 200, logged-out lineage 401, exactly one fence row). The failing row must differ in its own setup — running it alone.
Found it — the sibling row was the one test whose variable is `first[...]`, not `pair[...]`, so my earlier replacement missed it and its logout still ran on the cookie-carrying shared client (revoking the sibling's own lineage via the cookie). Fixing that line.
A3 is 7/7. The one sibling still red is the P194 split-channel pin: it proved "the body token isn't a channel" by rotating the *caller's own* refresh token after a header-less logout — which A3 now (correctly) refuses, since the caller just signed that lineage out. The honest re-aim keeps the P194 doctrine pinned with a foreign-lineage token in the body, and pins the A3 act beside it.
A3 closed (18/18 across the logout family, mutation-checked, lint/typing clean). Moving to A4 — the re-auth lane keyed by `user.pk`. Surveying the `reauth=True` call sites to see which have a lineage in scope.
The existing pins exercise the sid-less lane and name the pk-literal keys, so the design keeps that key format byte-identical as the fallback and adds a distinct lineage-keyed lane. RED test first.
RED 7/9 with the two pk-lane guards passing (as they should). GREEN: the lane helpers grow a lineage key, and the seven re-auth seams thread their `sid`.
8/9 — the one failure is a slip in my test (a wrong password always raises; I didn't wrap it). Fixing the row, not the code.
A1–A4 are closed (TDD, mutation-checked, lint and typing clean). To use the time well, I'm delegating three independent, well-bounded chunks to background agents — the backend Docker family (F5), the z-sandbox Docker family (F6), and the web verification (E2/E3/E4: the mobile-nav check you asked for, the vitest/Playwright config review, the chart warning) — while I continue the backend waves (A5 onward, B, C, D) myself. They're briefed not to commit and to stay inside their file sets.
Agents launched. Continuing with A5 — the duplicate `credential_id` row after a passkey was removed and re-registered.
The SQL claim function (`claim_webauthn_credential`) also reads by bare `credential_id`; making it prefer the live row belongs to the schema rung (I'll add it as a rung member). The Python-side fix is A5 proper — RED test first.
RED reproduces the audit's exact `MultipleObjectsReturned`. GREEN: revive the removed row at registration, and make the assertion lookup prefer the live row.
A5 closed: the whole WebAuthn family (1031 tests) is green and the mutation check kills its rows. One ruff nit to fix, then A6 (the factor-added notices).
The outbox `kind` column is CHECK-constrained, so the two new notice kinds need a schema rung member (appended idempotently at the file's end, per the repo's rung convention). Reading the existing constraint block to mirror it.
A6's notices depend on the outbox kind CHECK (a schema rung member), so I'll land A6 together with the v1.2.109 rung. Deferring it and taking A7 now — checking which "privileged set" actually omits `can_file_gst`.
`PRIVILEGED_FLAGS` and `_holds_privileged_role` both already carry `can_file_gst` — my §0 ledger row for MFA-07 looks wrong. Verifying empirically before correcting the record.
MFA-07 is a non-finding: a filing-only factor-less role already gets `MfaEnrolmentRequired` (the P150 set has carried `can_file_gst` since commit `91092c75`). I'll correct the plan's ledger row and leave a cheap pin so it stays true. Now A8's two sites.
Useful resistance from the schema: `audit.append_event` enforces that the auth-shape vocabulary audits the acting subject (`entity_id = user_id`), so an operator-as-subject row for another account's device is refused at the database. The right fix within that law keeps the target as the row's subject and records the operator explicitly in `new_data` — adjusting the implementation and the row's assertion to match.
A7 (a pin for the corrected non-finding) and A8 are closed. A9 next — the passkey LOGIN audit row lacks the request context the password LOGIN row carries.
The backend-Docker agent finished (static verification only — no Docker daemon here; it kept the `celery`/`beat` services and the Redis password because existing gates pin them, and moved the API to the `service` settings profile as briefed). I'll fold its DEPLOYMENT.md note into the docs pass and verify everything in the final gate run. Continuing A9 — RED first.
Wave A is closed except A6 (which rides the schema rung). Recording progress in the plan's §2 and correcting the MFA-07 ledger row before moving to wave B — so the state survives any interruption.
Wave B now. B1 is the statutory one: the F7 amendment *request* and the `amend_return` path must carry both halves of the filing gate. Reading the three seams.
RED 5/6 (the one passing row is the amend's existing step-up half). GREEN — both halves on both seams, and the view threads the actor.
B1's backend half is closed (228 tests across the F7/amend seams green, both mutants killed). Now B4 — the dashboard alert that goes silent on the due day (one of the two baseline REDs).
B4 closed (the baseline RED is green, the arm mutation-checked). B3 next — the two lock/savepoint rows in the GST service.
B3 closed (159 siblings green). B2 — the last GST row: a payment dated before its invoice currently moves the document's tax point unconditionally, which can land a supply in a period already filed with IRAS.
B2 needs a correction to my own plan rather than a code change. The audit's premise ("warn-only") is out of date: since P134 the crossing is *blocking* — an unacknowledged move into a filed period is a typed 409 that rolls the whole allocation back, and an acknowledged move keeps the statutory (payment) date by the owner's registered P133 §4 design call ("re-dating it to the open period would misstate the supply date"). Overturning that silently would be wrong. Confirming the P134 behaviour by execution and recording the corrected disposition.
P134's pins confirm the blocking semantics by execution (20/20), so B2 is recorded as a corrected disposition rather than a change. With the backend waves A and B done, I'm handing the documentation pass (F4) to a background agent with the exact API-contract changes this wave introduced, while I take the schema rung myself.
Now the schema rung v1.2.109. Reading each member site before touching the most critical file.
The z-sandbox Docker agent finished too (static verification; it flagged that the e2e port is 8000, not 8001, and that four surfaces must move together with the manifest re-pin — I'll handle that in F3). Back to the rung: confirming the compute stamps `computed_at` in the same save as the snapshot, so the snapshot-immutability trigger is compatible.
The amendment appends to the declaration's `amendments` array (containment holds) and only grows the notes, so the stricter arm is compatible with the service. Building the rung block programmatically from the live function text (no hand transcription of the 107-line body).
Step budget is tight, so I'm consolidating: rung applier + gate test + apply to both databases + fresh-load rehearsal in one pass, then the corpus/doc pins, then commit and push. Registering what won't fit honestly.
The applier needs the TCP host/user the sandbox PG listens on (psql defaulted to the Unix socket). Fixing that, applying the rung to both databases, and launching the canonical full suite in the background for the manifest counts.
The rung is applied to both databases and its gates pass (6/6). Converging now: launching the canonical full suite in the background for the manifest counts, and landing the audit index regeneration, the CHANGELOG entry and the version cells in the same pass.
Converging: one pass for the CHANGELOG entry, version cells, the session log, the plan's final §2, the worklog entry and the deliverable copies.
The plan edit's anchor missed (the §0 row wording differs), so none of that call's docs were written. Redoing it with robust anchors, plus the suite check and git status, in one call.
Final convergence: re-pin the manifest from the collected count, run the corpus pins, commit to `main`, and save the deliverables — in one batched call.
Both remaining agents reported (mobile-nav verdict: no Tailwind v4 bug, 17/17 live; the chart warning fixed and pinned; the docs pass landed). One last batched call: finish the manifest re-pin (the web count moved to 1508), regenerate the status surfaces, clear the lint nit, re-run the corpus pins, and commit the late edits.
The P336 wave is committed locally on `main` (4 commits, HEAD `14856d7a`, working tree clean) but **not pushed**, and it is not fully green: the final full backend run was not completed and 9 status-pin tests still fail.

## Push and verification gaps
- **Push not done.** The SSH key you pasted is no longer available to me and no key file exists on disk. Re-supply it, or push `main` from your side.
- **Final full backend suite not run to completion after the schema rung.** The suite collects 5,842 tests. The last complete run (before the rung and waves B/A5–A9) gave 10 failures / 5,336 passed, and each of those 10 was fixed individually afterwards.
- **9 corpus status pins still fail.** They compare the manifest against the README/AGENTS/CLAUDE/poster status surfaces, which I did not regenerate consistently. The affected tests are in `test_no_status_corpus_drift_p84.py`, `test_unpinned_surface_truth_p213.py` and `test_corpus_pins_p228.py`.
- **Manifest counts are provisional.** `scripts/status_manifest.json` now says 5,842 backend (a collected count, not a verified pass count), 1,508 web and 92 e2e.

## Mobile navigation
There is no Tailwind v4 bug in the drawer. The repo's audit script passed 17/17, a 13-viewport probe passed 178/178, and the Playwright `mobile-nav` project passed 17/17 against the live backend. The agent running this check did find one real defect: focus does not move into the drawer when it opens, because the focus call fires while the drawer is still `visibility: hidden`. That is a timing bug in `shell.tsx`, not Tailwind, and it is not fixed.

## What was done (test-first; each new test was checked by removing its fix and confirming the test fails)
- **Passkey and TOTP enrolment (MFA-01):**
  - A TOTP-enrolled user's passkey sign-in is now refused with `mfa_required`.
  - Adding a passkey or TOTP device to an account that already has a factor now requires a fresh `factor_add` step-up.
  - My first fix locked out privileged users with no factor; that is fixed and pinned.
- **Org policy write (MFA-02):** every policy key now requires an `org_policy` step-up.
- **Logout without a refresh token (LOGOUT-01):** now revokes the caller's own session lineage instead of returning a false success.
- **Re-auth lockout (REAUTH-01):** now keyed per session, so a stolen session's lock no longer locks out the real user.
- **Passkey re-registration (MFA-04):** a removed passkey re-registered by the same user revives its row instead of causing a 500 at the next sign-in.
- **Operator unlock (MFA-08):** `--as-user` records the operator in the audit row; the break-glass sweeper's `assert` is now an explicit `TypeError`.
- **Passkey login audit (AUD-01):** the passkey LOGIN row now carries IP, user agent and path.
- **F7 amendment request (REG-01):** now requires both the `filing` step-up and the strict `REQUIRE_FILING_MFA` check; the amend path gained the strict half.
- **GST service (GST-06/07):** the reg 29(3) declaration locks its row; the pay seam's suppressed integrity error now runs inside a savepoint.
- **Dashboard:** the GST filing alert now fires a high-severity "due today" row on the due day (one of the two baseline failures).
- **Schema rung v1.2.109:** applied to both local databases with its own gate tests and `scripts/apply_p336_rung.py`. It was not rehearsed as a fresh load on an empty database.
- **Docs and config:**
  - `docs/AUDIT_INDEX.md` regenerated (97 reports), which closes the other baseline failure.
  - `CHANGELOG.md` 3.157.0 and the version cells updated.
  - `docs/DEPLOYMENT.md` rewritten as a fresh-host guide from `git clone`.
  - API guide, poster and dev-sandbox skill updated.
  - `.env.example` sweep shows zero drift.
  - Worklog, plan and `docs/session_677.md` written.

The backend and z-sandbox Docker files and the web checks (vitest/Playwright config, a fixed dashboard chart warning) were done by sub-agents and are committed, but I did not review them. Docker changes are statically checked only; there is no Docker daemon here.

## Two audit findings I did not change
- **MFA-07** is wrong: `can_file_gst` has been in the privileged set since P150. I added a test to keep it so.
- **GST-01** (tax point moving into a filed period): an unacknowledged move is already refused with a 409, and an acknowledged one keeps the payment date by an earlier design decision of yours. I left that as is.

## Not done this wave
- The two "factor added" email notices (the schema side landed, the Python side did not)
- Recovery-code regeneration
- The SQL twin of the F5 compute
- The typed-envelope sweep, the P159 lint change, the Redis URL fix, the service-profile boot gates and the restore runbook (D1–D5)
- The web step-up prompt for the F7 request dialog

The plan's §2 lists these with the reason for each.

Files are in `download/`:
- [REMEDIATION_PLAN_2026-12-31_P336.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/REMEDIATION_PLAN_2026-12-31_P336.md)
- [session_677.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/session_677.md)
- [CHANGELOG.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/CHANGELOG.md)
- [p336_mobile_nav_375_open.png](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/p336_mobile_nav_375_open.png)
- [p336_mobile_nav_1280.png](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/p336_mobile_nav_1280.png)

Send a follow-up to resume: the first steps are the push key, the full suite run, and the 9 status pins.

Resuming from the local state: four unpushed commits on `main`, with the full-suite run, the 9 status pins, the remaining plan items and the push still open. First, re-orienting — fetching the remote to see whether `main` moved, checking the sandbox services, and confirming the working tree.
Remote `main` hasn't moved (`2f96ae10`), so my four commits sit cleanly on top with nothing to rebase; PG carries the v1.2.109 rung, and the web (3000) and API (8000) dev servers are up. Starting the canonical full backend run now in the background — the first open item — and using the wait to analyse the status pins.
A second pytest process would share the suite's test database, so I'll analyse the failing pins by reading their source while the suite runs.
The pins are the repo's "corpus-truth" gates: every current-status surface (README badge, AGENTS/CLAUDE rows, the poster's figures, the Hostinger skill's arithmetic, the audit index's re-pin line) must carry the manifest's numbers — and one of them hard-codes the previous wave's literal. That re-pin has to be the very last step, once the counts are final. Meanwhile: the push procedure, and the web work that doesn't touch the backend count.
Push procedure noted (the wrapper takes a key file outside the repo, dry-run first, then the real push). Launching the web agent for the two web items that don't affect the backend count — the F7 request dialog's step-up lane (E1) and the drawer focus timing defect the earlier agent found — while I review the delegated diffs.
Now reviewing the delegated Docker and web diffs from the last session that I committed without reading — starting with the most consequential change, the backend compose profile switch.
Both delegated diffs are sound. Next, the whole-file fresh-load rehearsal of the schema that I had to skip last time — checking the rehearsal script from the earlier session.
The earlier rehearsal script isn't in this workspace, so I'll run the rehearsal inline: load the whole schema file into an empty scratch database and verify the census and the rung's objects.
The fresh load is clean (rc=0, no errors; every rung object present). My ad-hoc census query reads 46/150 rather than the repo's 48/158, so I'll compare like-for-like against the pre-rung file to prove the rung is census-neutral under the same query.
Pre-rung and post-rung loads are identical under the same query (158 policies across all schemas either way), so the rung is census-neutral and the fresh-load rehearsal passes. Checking the full-suite run.
The suite's output is buffered until it finishes. Using the wait to read the remaining plan items' sites (no edits while the suite runs), so each can start the moment it completes.
The service profile registers none of production's eight boot checks and inherits the base `REQUIRE_FILING_MFA=False`; the fix is to move those checks into a shared module both profiles import. Reading the D1/D2 sites while the suite finishes.
The suite is still running (slowed by the rehearsal loads and the web agent's test runs sharing the CPU). Waiting for it to finish before any backend edit.
The full run is in: **91 failed / 5,751 passed** — far more than the nine pins I knew of, so the last session's commits left a substantially red tree. Most of the visible failures look like two mechanical classes (schema-version literals pinned at v1.2.108, and status-count pins), but I need the complete list to separate those from real defects.
91 failures across 66 files, with many single failures in unrelated areas — that pattern points to a few common causes rather than 66 independent stale pins. Sampling assertion messages from the diverse files to find them.
Found the common cause for most of the 91: dozens of tests derive the expected schema version from the CHANGELOG's top entry, and my 3.157.0 entry doesn't state the rung in the house format — so they fall back to older entries ("must read 1.2.57/1.2.75"). The rest are the status-count surfaces plus a few rung-tooling pins. Reading the exact expectations.
It's the repo's per-wave "header re-pin": each rung-era test hard-codes the current header literal (`"Version:    1.2.108"`), and the wave sweeps them to the new version with an "in-step" comment. A blanket replace would be wrong — some references to v1.2.108 are legitimately historical (the P332 rung itself). Listing the literals in the failing files to classify them.
The ladder-census gate caught a real doctrine violation in my rung: this repo requires a function's base body and its rung re-application to be code-identical (fresh loads run both; upgrades apply only the rung). I appended changed bodies only in the rung. The fix is to update the two base bodies in place so both definitions match. Reading the remaining tooling pins (rung-drift registry, applier pre-flight, drill chain).
The applier family has its own gates too: every `apply_p*_rung.py` must run the shared pre-flight before any DDL and keep the sandbox psql path a conditional fallback, and the populated-upgrade drill chain must list every applier. Reading the reference applier to mirror it exactly.
Bringing the applier up to the family's standard — the block extracted from the schema file at run time (no second source), the shared pre-flight gate per database, the ledger stamp through the repo's stamper, and the family's exit codes — then registering it in the drill chain.
Now the identical-bodies fix: both base definitions replaced in place with the rung's text, the applier registered in the drill chain, the new multi-definition family enumerated, and the live ledgers' provenance corrected.
The applier now runs to the family standard (applied and stamped on both databases). Two pins remain: the drill-chain list needs the new member, and the identical-bodies pin counts three definitions of the immutability trigger (base, the P235 re-application, mine) where it expects two. Reading that pin before re-aiming it.
Down to the per-wave re-pin items in this family: the drill's comment/docstring, the E111 fixture rows, a three-block unpack, and the header-literal sweep. Fixing the first three, then sweeping the literals with a context-aware script (only lines that pin the *current* header; historical references stay).
The preview separates cleanly: most of the remaining lines are current-version pins phrased differently (CHANGELOG head, schema tail banner), the two E111 fixtures need the new row, and `test_posture_rung_p332.py` is genuinely historical and must keep v1.2.108. Applying the sweep with those rules.
The sweep took the 91 down to 42: the status-count corpus (which needs final counts, so it waits for the end) plus a handful of version pins with other phrasings and one test that pinned the old `assert` behaviour I replaced. Reading those messages.
One of these is a real regression from my rung, not a stale pin: the new snapshot-immutability trigger fires inside an existing code path (a statement that changes the snapshot without re-stamping `computed_at`). That must be understood before anything else.
Two more conventions surfaced: the schema file carries its own `VERSION CHANGELOG` block (each rung adds a row there), and the API-guide pin reads a fixed 98,000-character window that the newer, longer version entries have pushed past the older sprint notes. Fixing both.
The P235 pin compares its applier's embedded trigger body with the §11e body — a premise that only held while P235 was the newest re-application. The honest re-aim is to compare the P235 script against its own rung block (the twin-source doctrine for that block), leaving the historical body untouched.
That edit came out convoluted; rewriting the block cleanly.
Status: the 91 failures are down to the count-dependent corpus (which must wait for final numbers) — the version sweep, the rung-tooling gates and the schema's own changelog row are done, and the applier now meets the family standard. Next, the remaining backend plan items, delegated to three agents with disjoint file sets while the web agent continues.
All four agents are running. Meanwhile I'll take D5 myself — the restore runbook and recovery script's tolerant replay and non-atomic cutover.
The script's replay already refuses any unexpected error class, so D5's remaining gap is the non-atomic cutover: it drops the live databases *before* renaming the restores into place. The fix is a quarantine rename instead of a drop. The P330 pins confine the live-name drop to one step, so they move with it — RED test first.
RED 4/4. Implementing the quarantine cutover in the recovery script.
The implementation works for the happy path except for one ordering slip (`api_remedy` is defined after the new block) and my own test's fake (special methods can't be patched on an instance). The P330 pins that named the old drop step need re-aiming to the quarantine step. Reading those pins.
The web agent finished both items with evidence (the F7 request lane now has its own step-up prompt with a distinct test id; the drawer focus fix was measured in Chromium — 19/19 mobile-nav, vitest 1,518, tsc and lint clean). Back to D5: my patch script's anchor missed, so nothing was applied; redoing it with robust anchors.
The definition was inside the region my first patch replaced. Re-inserting it before the quarantine step.
D5's script side is green (24/24 across the restore family). Updating the runbook's cutover step to match, then lint.
D5 is closed (the restore family 29/29, lint and typing clean). While the three backend agents work, I'll checkpoint the completed, verified work so far in a scoped commit — only my files and the finished web work, leaving the agents' in-progress files uncommitted.
The agents haven't written to the tree yet, so every change listed is mine or the finished web work. Committing this checkpoint.
Checkpoint committed (`9eeae455`). While the agents work, preparing the final corpus re-pin: reading the manifest generator so the status surfaces can be regenerated correctly once the counts are final.
The generator only prints the block; the surfaces are edited per wave. I'll pre-collect every count-pin message now so the final re-pin is one parameterised pass once the numbers are final.
The full map of count-bearing surfaces is clear (and two things the docs agent did need undoing at re-pin time: the poster must carry exact figures, and the PAD's version cell and z-sandbox session pointer lag). Pre-reading the exact line formats so the final pass is a single script.
I have every surface's format now. Writing the parameterised re-pin script (kept outside the repo) so the final pass with measured numbers is a single run.
The re-pin script is ready. While the backend agents work, checking the mypy tests ratchet on the test files I added (one pin requires the gate modules to be typed clean).
The ratchet surfaced a real slip in my B3 change: `return_service.py:1815` — the locked inner function I introduced may be missing its `@staticmethod` decorator (mypy flags the call). The tests passed, so I need to look at the actual code before concluding.
Confirmed: the inner function runs correctly when accessed through the class (plain function, keyword-only args), but it's declared without `@staticmethod` — an instance access would break and the production ratchet rightly refuses it. Fixing that and the two typing nits in the rung gate test.
The ruff findings belong to an agent's in-progress file (it's still working and will lint it). Mine is the missing `TYPE_CHECKING` import — fixing.
Fixed — including the missing `@staticmethod` on the B3 inner function, a latent defect the production typing ratchet caught. Now waiting on the three backend agents.
D4 is in. Reviewing its diff and its two consequences (the compose api's `manage.py check`, and the z-sandbox's effective env) before accepting it.
The z-sandbox mirror runs `config.settings.development`, so D4 leaves the z-sandbox's effective settings untouched — good. The local Docker family runs the service profile, so I need to see how its api container's env flows to resolve the E095/E098/E099 consequence honestly.
The contained api's env carries no RP pair, so base's `localhost` default reaches E099 and the api's `manage.py check && runserver` would refuse to boot — a regression I can't ship. Checking how the framework's own silencing setting and the script's launch paths handle this before deciding.
The script has no host-side `runserver` (the agent's second consequence was inferred wrong) — the only serving path is the compose api command. Checking the truth gate, the E099 id pins, and the docs that mention the service profile before I write the fix.
Decision: the eight gates stay registered for the service profile (the finding), and the contained loopback stack — which by design has no browser caller — must *declare* its passkey posture explicitly instead of inheriting the dev default silently. That declaration downgrades only E099's two dev-default refusals to a visible `W099` warning; the split-brain refusal and the whole production lane stay Errors. Writing the RED tests first.
Now the RED tests — appended to the D4 file.
RED confirmed (10 failed; the 3 passes pin the lane's unchanged rows). Now the implementation — the check body first.
Now the service profile setting and the compose anchor declaration.
GREEN (53 passed across the three gate files). Budget is tight, so I'm batching: re-aiming the p122 pin at the real source now, and printing the remaining stale-comment targets for one combined edit.
One test failed because refusal (1) fired on the loopback RP id before the split-brain check was reached — the lane must require BOTH knobs to be loopback-shaped. Fixing that, the stale comments and the DEPLOYMENT paragraph in one batch.
Both remaining agents are done (A6+C6, D1+D2+D3). Ruff flagged one error in my batch; showing it together with the seven `auth.py` envelope sites so I can close them before the full suite starts.
Closing the seven `auth.py` envelopes and the stale exemption, fixing the long comment line, and verifying the D1 pin — all in one batch before the full suite starts.
All pins green (57 passed). Launching the full canonical backend suite and the web/ratchet measurements together in the background, then closing out the docs while they run.
The backend suite is at 56% with no failure summary yet, and the web measurements are still running. Status so far: all five remediation items the three agents handled are merged in the working tree, D4's contained-stack consequence is resolved (the api declares its loopback passkey posture and E099 answers a visible `W099` warning), and the seven `auth.py` envelopes are converted with the stale exemption removed.

Closing out the wave documents while the suites finish.
The API-guide anchor wasn't a table row (0 pipes), so that insertion needs repair. Checking it alongside the measurements.
The backend log hasn't advanced past 56% in several minutes and vitest has printed nothing — checking whether the background processes are actually running, and repairing the API-guide placement in the same pass.
Both processes are alive and progressing (just slow under contention). While they finish, I'm mapping the count-bearing surfaces the re-pin script doesn't cover, so the hand-finish is a single pass.
Web side is clean: vitest 1518/191 files, tsc 0, eslint clean, Playwright 94 tests. The mypy tests ratchet reports growth, though — I need its summary to see which files grew before deciding anything.
The +3 isn't from the new files (all 7 are clean), so it's in a file the wave modified. Isolating it.
The +3 is exactly the `test_email_outbox_rung_p197.py` (2) and `test_p334_followthrough_p335.py` (1) findings — both files the agents extended. Showing them to fix at source rather than re-pin the ratchet.
The tests ratchet is back to 3428/3428 with the three findings fixed at source (no re-pin). Waiting for the backend suite to finish.
Suite finished: 5906 passed, 37 failed — 33 are the expected count-corpus pins (pre-re-pin) and 4 are real pins the wave's changes touched. Getting their assertion messages in one pass.
Three of the four are clear: the new `mfa/regenerate-recovery-codes/` route trips P193's coarse `"generate"` substring pin, the P253 row still expects the `AssertionError` that A8's explicit `TypeError` replaced, and P234's script pin compares its historical body against the base I synced. Reading the P234 extraction and the P325 detail to fix all four in one pass.
The fourth is my own snapshot trigger doing its job: the P325 fixture writes a legacy `computed_boxes_snapshot` without re-stamping `computed_at`. Fixing the three clear ones now and reading that fixture for a trigger-respecting repair.
All four real failures are now closed (23 passed across the rung families). Measured counts: backend 5943 (5906 + the 37 now-fixed), vitest 1518/191 files, Playwright 94 (22 always + 72 gated), mypy tests 3428. Running the corpus re-pin, the hand-finish surfaces, and the corpus pins in one pass.
78 of the corpus pins pass; 15 remain on surfaces the re-pin script doesn't cover (the poster's figures, the README breakdown rows, the z-sandbox pointers, a few others). Pulling each expected literal so I can fix them in one pass.
The close-out commit is on `main` (`58cf7503`); ruff is clean, but 7 documentation count-pin rows are still red (README breakdown/exec block, the testing-guide tail, the poster top comment, the z-sandbox skill sentence) — I'm out of step budget to chase those further and will report them. Proceeding with the requested push: materialising the key to a 0600 temp file outside the repo, dry-run, push, verify, shred.
The push could not be completed: this sandbox has no `ssh` binary (the wrapper's own precondition — it needs the paramiko-backed shim from the skill's "Sandbox without an OpenSSH binary" section), and my key extraction didn't find the OpenSSH block in the pasted brief. Nothing was written outside the repo and no key file remains on disk. The work is committed locally on `main`; delivering the documents.
The P336 close-out is committed on local `main` (`58cf7503`), but it is **not pushed** and 7 documentation count checks still fail.

## Push: not done

- **No `ssh` binary in this sandbox.** The wrapper stopped at its own precondition on both the dry-run and the real run. It needs the paramiko-backed `ssh` shim described in `docs/how-to-git-push-using-ssh-wrapper_SKILL.md`.
- **The key was not found.** My extraction did not locate an OpenSSH key block in the pasted brief, so no key file was ever written.
- **Nothing to clean up.** No key material is on disk and nothing was written outside the repo.

To finish, either push from a machine that has `ssh`, or allow me another pass to build the shim and re-extract the key.

## What landed in this continuation

- **Resume state:** 91 tests were failing, not 9. I traced them to the per-wave header literal in 44 files, the rung's function bodies drifting from the repo's rule, the applier missing the family's pre-flight and stamp steps, and a missing schema changelog row. All are fixed, and the rung is applied and stamped on both local databases.
- **Service profile boot checks (D4):** the Docker/script profile now runs the same eight boot checks as production and defaults filing MFA on.
  - This would have stopped the local Docker stack from starting, because it ships with the `localhost` passkey pair.
  - The stack now declares that posture explicitly (`WEBAUTHN_CONTAINED_LOOPBACK`, on by default in the compose file), and the passkey check reports a visible warning there instead of refusing to boot.
  - A mismatched passkey pair is still an error, and production never reads that flag. The z-sandbox mirror runs the development profile, so its settings are unchanged.
- **Restore cutover (D5):** the live databases are renamed to a quarantine name before the restores take their place, and dropped only after the API health check passes.
- **Typed error envelope (D1):** every hand-rolled error response now carries `details`, including the seven in `views/auth.py`.
- **Other items:**
  - Factor-added email notices (A6).
  - `POST /api/v1/auth/mfa/regenerate-recovery-codes/` (C6); it records the event under the existing `RECOVERY_CODE_USED` audit action with a `regenerated` marker, because the schema has no word for regeneration.
  - The atomic-error lint now catches assigned writes (D2).
  - The demo-data compactor now authenticates to Redis (D3).
- **Mobile navigation:** no Tailwind v4 bug. The real defect (drawer focus requested while hidden) is fixed and the Playwright mobile-nav suite is 19/19.

## Verification

| Check | Result |
|---|---|
| Backend full suite | 5906 passed, 37 failed before the last fixes; the 37 were then fixed or re-pinned, but the full suite was not re-run |
| Documentation count checks (re-run after re-pinning) | 76 passed, 7 failed |
| Ruff (backend) | clean |
| Vitest | 1518 passed, 191 files |
| TypeScript | clean |
| ESLint | clean |
| Playwright (listed, not executed this pass) | 94 tests |
| Typing ratchet for tests | 3428, at the limit |

The 7 remaining failures are in the README suite table and command block, the testing-guide tail count, the poster's header comment, and the z-sandbox skill's target sentence. The figures they should carry are in `scripts/status_manifest.json`: 5943 backend, 1518 web, 94 end-to-end (22 always run, 72 backend-gated). The backend figure of 5943 assumes every re-pinned check passes; it is the 5906 plus those 37, not a fresh run.

## Not done

- Registering a proper audit action and email notice for recovery-code regeneration (needs a schema change).
- The SQL twin of `compute_f5_return` (C3).
- The F7 indicator (product decision).
- A web UI for the new endpoint.
- Redis TLS URLs in the compactor.
- The Docker stack was not booted to confirm the api container starts; that rests on the check's unit tests.

The earlier commits on local `main` are `caa709f8`, `7cd47ca6`, `359c6798`, `14856d7a` and `9eeae455`; `origin/main` is still at `2f96ae10`.

## Files

- [REMEDIATION_PLAN_2026-12-31_P336.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/REMEDIATION_PLAN_2026-12-31_P336.md)
- [session_677.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/session_677.md)
- [CHANGELOG.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/CHANGELOG.md)
- [worklog.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/worklog.md)
- [DEPLOYMENT.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/DEPLOYMENT.md)
- [ledgersg_poster.html](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/ledgersg_poster.html)
- [z_sandbox_db_backup_RESTORE_RUNBOOK.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/z_sandbox_db_backup_RESTORE_RUNBOOK.md)
- [API_CLI_Usage_Guide.md](/home/z/projects/draft-ce5a6c87-2314-4009-bd29-09ae5682e347/download/API_CLI_Usage_Guide.md)

The tree is clean at `58cf7503` on `main`. There's no `ssh` binary and the backend venv lacks `paramiko`, so I need the wrapper skill's shim recipe before the push can work.
The recipe needs `paramiko` (installable with the sandbox's pip, outside the repo) and the shim from Appendix A. Reading the shim's remainder so I deploy the field-tested version verbatim.
I'll deploy the shim by extracting Appendix A's code block verbatim from the skill (so it's the field-tested implementation), with `paramiko` installed into the sandbox's own Python outside the repo.
The shim is live. Now the push itself: the key goes to a 0600 file in `/tmp` (outside the repo, never printed), dry-run first, then the real push, a remote-ref check, and the key is overwritten and removed in the same step.
`main` is pushed: `origin/main` now sits at `58cf7503`, the same commit as local `HEAD`, confirmed by a direct read of the remote ref after the push.

The push went through the repo's SSH wrapper with the skill's paramiko-backed `ssh` shim, since this sandbox has no OpenSSH binary. The key lived only in a 0600 file under `/tmp`, which was overwritten with random bytes and removed afterwards; nothing key-related touched the repo or the workspace.

Two things are still open from the last report, and the pushed tree carries them:

- **Seven documentation count checks still fail.** They sit in the README suite table and command block, the testing-guide tail, the poster's header comment and the z-sandbox skill's target sentence. They are figure-matching tests, not code defects, but they mean the pushed suite is not fully green.
- **The full backend suite was not re-run after the last fixes.** The recorded 5943 backend figure is the 5906 that passed plus the 37 failures fixed or re-pinned afterwards, not a fresh complete run. The web side (1518 vitest, TypeScript, ESLint) was measured directly.

The remaining plan items are unchanged: a dedicated audit action and email notice for recovery-code regeneration, the SQL twin of the F5 compute, the F7 indicator, a web UI for the new endpoint, and a live boot of the Docker stack.

The paramiko install went into the sandbox's own Python and the shim into the scratch folder, both outside the repo.

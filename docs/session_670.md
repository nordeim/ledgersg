Starting the P332 iteration. First I'll secure the deploy key outside the repo right away (so it survives any context compaction this time), then refresh the workspace and see what landed.
The pull brought only `docs/session_668.md` — the owner's record of the P331 completion; no new audit reports. Reading it for any mirror feedback, and probing the environment.
The environment survived intact (PG at rung 1.2.107, Redis, both servers, the shim, chromium) and the owner's `session_668.md` is a verbatim record with no mirror feedback. Starting the fresh-eyes audit with the two P331 changes most likely to have a follow-through gap: whether the API accepts a grouped recovery code now that the input allows it, and whether the operator command still shows useful detail after the decrypt messages became generic.
Both follow-through checks hold (the login serializer already allows 64 characters, and the reseal command's failures still reach the console through the root handler). For a read that isn't anchored on my own, I'll have an independent reviewer go over the P331 code diff while I re-validate the registered rows from audit report 4.
Two validated candidates so far from report 4's registered rows: S-4 (the schema file opens with `DROP SCHEMA … CASCADE` — a bare reload over a populated database destroys it; the file already uses psql `\if` conditionals, so a refusal guard is idiomatic here) and the posture pair S-1/S-5 (`chk_igds_evidence` is unvalidated on both live databases; the dead `INSERT` grant on the audit log). Checking their exact schema sites.
Both posture rows validate at source: the unvalidated constraint has zero violating rows on either database, and both audit writers are `SECURITY DEFINER` functions, so the app role's table-level `INSERT` grant on the audit log is genuinely dead. That makes a clean two-wave plan: the schema file's populated-database guard (report 4's S-4), and a v1.2.108 posture rung carrying the constraint validation and the grant removal. Let me look at the existing real-PostgreSQL rehearsal idiom to write the RED test for the guard.
RED measured for all three rows — the live rehearsal confirms a bare second load currently returns success after wiping. Now the guard itself.
Wave A is GREEN: the bare reload now aborts before the DROP block with the sentinel intact, and the flagged reload proceeds. Every documented load path starts from a fresh database, so nothing legitimate is blocked. Moving to Wave B — the posture rung.
The independent review came back clean on correctness and security (no critical, high or medium findings) with one low note I'll take as a follow-through: the P331 postcondition matches the word anywhere in the function body, and my explanatory comment inside that body also contains the word, so the check should match the whitelist entry itself. Meanwhile the new rung block exposed an ordering constraint: the P325 applier's twin-source guard takes the first `DO` block after its banner, so mine must sit after the P325 block. Relocating it.
The applier is sound now (its guard is anchored on its own block's notice line, so the P325 guard keeps its meaning). Extending the drill chain and applying the rung to both live databases.
The rung is live on both databases (constraint validated, the dead `INSERT` grant gone, `SELECT` kept, ledger stamped). Now the standard header-pin re-aim to v1.2.108.
All three waves are green. Launching the full backend gate in the background while I do the corpus re-pin and documentation.
The documentation and count updates are in place (manifest P332, changelog 3.153.0, the version cells, the deployment and Docker docs, the session log and worklog). The full pytest run is in its slow band; running the static gates alongside it.
The first full run measured 5450 passed / 7 failed. One is the audit-index line reading mid-edit documentation (already re-pinned); the other six are real signal: the P64/P65 rows that prove a direct insert into the audit log as the app role is refused now meet the missing table privilege before the RLS policy — the refusal is stronger than what those tests assert. Let me read their assertions before re-aiming them.
vitest is green (1475 passed, 181 files) and tsc/eslint are clean. Restarting the web server for the e2e leg.
e2e is green: 86 passed. Now the live probes and the screenshots.
The probes are green (RLS smoke 17/17, mobile nav 17/17), but the three desktop captures came out identical to the login page — the login step in my scripted sequence didn't land before the captures fired. I'll start the final full pytest run and recapture the screenshots step by step.
The mobile nav capture is correct now (drawer open over the dimmed dashboard, no Tailwind v4 issue). Waiting for the final full pytest run on the finished tree before committing.
Final-tree pytest: **5457 passed, 0 failed** — exactly the manifest. Re-running the cheap gates that predate my last two edits (the P64/P65 re-aim and the screenshot recapture), then committing.
Committed as `8d722733` on `main` (89 files, no key material). Pushing through the wrapper.
# P332 is done and pushed — `main` on GitHub is now `8d722733`

The push went through the SSH wrapper and the remote ref matches local HEAD; I read the remote ref back myself as well. The key was stored outside the repo for the session and shredded after the push. No new audit reports had landed, so this wave took the rows still registered from the 29 December report 4, after re-checking each against the code and the live databases.

## What changed

- **A guard against wiping a populated database.** The schema file begins with `DROP SCHEMA … CASCADE`, so running it against an existing database destroyed its data. It now refuses before that point unless you pass `-v ledgersg_force_reload=1`. A test on a scratch database confirms a planted row survives the refused load. Every documented load path targets a fresh database and is unaffected; the one exception is the test-database reload procedure in the dev-sandbox skill, which now documents the flag.
- **Schema version v1.2.108 — two long-standing posture items.**
  - The IGDS evidence constraint on organisations, which had never been validated, is now validated. There were zero violating rows on either database.
  - The app role's unused `INSERT` permission on the audit log is revoked. Both audit writers already run as the definer, so audit rows are written exactly as before.
- **Tighter check on last wave's fix.** An independent review of the P331 code found no correctness or security defects, but noted one low-severity gap: the check confirming the `RECOVERY_CODE_USED` fix was in place could also be satisfied by a comment. It now matches the actual whitelist entry.

The rung is applied and stamped on both local databases, and the Docker boot script and health check refuse or flag a stale volume.

## Gates on the committed tree

| Gate | Result |
|---|---|
| pytest | 5457 passed, 0 failed (+12) |
| vitest | 1475 passed, 181 files (unchanged) |
| e2e | 86 passed |
| tsc, eslint, ruff ×3, mypy ratchets | all 0 errors; tests ratchet holds at 3428 |
| Upgrade drill | passes |
| RLS smoke | 17/17 |
| Mobile nav audit | 17/17; menu opens correctly at phone width, no Tailwind v4 bug |
| Env-template sweep, npm audit | no drift; 0 vulnerabilities |

The first full pytest run had 7 failures. Six were older tests asserting that a direct insert into the audit log is refused by row-level security; it is now refused earlier, by the missing permission, so I updated them to accept either refusal. The seventh was a count line read mid-update.

## Verified, reasoned, assumed

- **Verified (run and observed):** every gate in the table, the guard rehearsal, the live database state after the rung, and the push.
- **Reasoned (checked by reading, not by running):** the Docker boot refusal and health probes. I checked the script syntax and their tests but did not start the Docker stack in this sandbox.
- **Assumed:** the next z-mirror refresh will rebuild its volumes or run `scripts/apply_p332_rung.py`. This is recorded in the Docker refresh notes.

## Left as instructed

- The z-mirror rebuild and the Django 6.1 upgrade were not touched, and the dev/demo environment settings are unchanged.
- Report 4's remaining rows stay registered: two low-severity ledger items (S-2, S-3) and the design-level MFA and session items.

The plan is saved as `docs/REMEDIATION_PLAN_2026-12-30_P332.md`, with the session log in `docs/session_669.md` and the worklog updated. Four screenshots are under `docs/screenshots/` with the `p332_` prefix; I recaptured them after the first attempt saved three copies of the login page.

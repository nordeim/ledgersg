Starting the P331 iteration: refresh the workspace and check what landed since `388c7d2b`.
The pull brought only `docs/session_666.md` (the owner's record of the P330 completion) — no new audit reports; the five `2026-12-29` reports are the set remediated at P330. Reading the session record and probing the environment.
`session_666.md` is the owner's verbatim record of the P330 run — no new instructions. The environment survived intact this time (PG, both servers, the shim, chromium). Confirming Redis, then running the baseline mobile-nav probe before the fresh-eyes audit of the P330 diff.
Baseline: Redis PONG, mobile-nav 17/17. Now the fresh-eyes audit of the P330 diff — starting with a risk I can see in my own change: I gave `PaymentAllocation.org` an explicit `related_name`, which replaces the inherited `paymentallocation_set`.
No code consumes the old accessor, so nothing breaks today — but it is a silent rename of a reverse relation I introduced; I'll restore the inherited name. Next: the coverage service now evaluates `doc.lines.all()` several more times per document — checking whether the build prefetches lines (an N+1 risk).
The build and the stale read both prefetch `lines__tax_code`, so the extra evaluations are cache-served — no N+1 regression (only a tidiness item: `_supply_type` evaluates the line set three times). Now validating the remaining in-scope report-4 code rows at source — the recovery-code audit gap, the WebAuthn hygiene items, and the step-up alert role.
Two validate: the schema's audit vocabulary carries `RECOVERY_CODE_USED` (13 mentions) but the consume path never emits it, and a non-string `transports` entry reaches `",".join` unguarded. Checking the remaining hygiene rows.
The step-up error already sits inside the shared `Alert` (which carries `role="alert"`), so report 4's a11y claim does not reproduce. Checking the remaining facts the plan needs: whether the app role's `INSERT` grant on `audit.event_log` is truly dead (report 4's S-5), and which tests pin the texts I'd change.
Validation is complete. The P330 diff holds up under fresh eyes with two follow-through items of my own (the renamed reverse accessor; a repeated line-set evaluation), and report 4's remaining code-level rows split into three that validate and one that does not. Writing the P331 plan.
Plan saved. **Wave A** — finding the existing recovery-code test idiom for the RED row.
`emit` rides the `audit.append_event` definer function, whose CHECK vocabulary already admits `RECOVERY_CODE_USED` — so the emission needs no schema change. Writing the RED row.
RED measured. Emitting the row on the consume's success path.
The emit landed but no row appeared — the non-critical leg swallows a refusal. Checking whether the LIVE CHECK constraint actually admits the word (the schema text mentions it 13 times, possibly only in historical restatements).
No swallow was logged — the emit succeeded; the test's own read is what's filtered, because the consume sets the login-user GUC on the shared connection and the audit SELECT policy then hides the org-less row. Adjusting the test's read to clear the context first.
The real gate is visible now: `audit.append_event`'s **auth-shape branch** has its own action whitelist at the function level (`LOGIN … MFA_DEVICE_OPERATOR_UNLOCK`), and `RECOVERY_CODE_USED` isn't in it — the emit raises 42501 and the fail-open leg drops it. The CHECK constraint carries the word, but the definer function lags the vocabulary. Let me size what a rung bump costs before deciding.
The precedent is unambiguous: every prior auth-vocabulary extension (p240, p241, p249, p274) re-created `audit.append_event` through a rung applier. So Wave A is a v1.2.107 rung, not a service-only fix — my §0 validation checked the CHECK constraint but not the definer's own whitelist. I'll correct the plan and execute the minimal rung (the whitelist word only; S-1…S-5 stay registered). Let me read the function-recreation precedent and the ledger machinery.
Decision made and sized: Wave A becomes the **v1.2.107 rung** (function-body only — the definer's auth-shape whitelist gains `RECOVERY_CODE_USED`; census stays 48/158). Every prior vocabulary extension used a rung applier, so this follows the p240/p241/p249/p274 precedent. The ~40 header pins get the standard in-step re-pin. Starting with the schema file.
The v1.2.107 rung is applied and stamped on both live databases (function body verified carrying the word). Now the GREEN check on Wave A plus the re-pinned rung family.
Wave A is GREEN (6 rows: the emitted row, the refused control, the schema vocabulary, the applier/chain tail, the live-whitelist guard, the header/banners/changelog/seed). Moving to Wave B — the WebAuthn/MFA hygiene family.
RED measured for Wave B: `TypeError: sequence item 1: expected str instance, int found` reproduces (py_webauthn 3.0.1 passes a malformed transports list through to the service), and the bare-string case lands `'u,s,b'`. Now the fixes.
Wave B is GREEN (B1 transports, B2 both envelopes' generic bodies with logged operator detail, B3 the grouped recovery code). On to Wave C — the P330 follow-through.
All three waves are GREEN. Now the definitive backend gate runs in the background while I re-aim the corpus to P331 / v1.2.107.
The rung needs its container-lane mirror too (the P324/P326 precedent: a stale volume must refuse the first boot and surface UNHEALTHY, with the remedy copy naming the applier). Adding it now.
Static gates are all green on the final tree: ruff ×3 0, mypy 0/0 + 3428/3428, tsc 0, eslint 0, env sweep OK, npm audit 0, and the populated-upgrade drill answers **PARITY** with the p331 applier replaying over the populated volume. The full pytest and vitest runs are in flight; I'll write the session log and worklog while they finish.
vitest is green: **1475 passed (181 files)** — exactly the manifest. Restarting both dev servers on the final tree (the backend has been serving the pre-wave code under `--noreload`) so e2e, the smoke probes and the screenshots run against what ships.
pytest is green on the final tree: **5445 passed, 0 failed** (9m46s) — exactly the manifest. Launching the e2e leg.
e2e is green: **86 passed (6.2m)**. Now the live probes and the screenshots.
The mobile nav renders correctly at 390×844 (sidebar translated in, backdrop, active "Reports" row) — the compiled Tailwind v4 state read `translate: 0px / visibility: visible` live, so no v4 bug this wave either. Finalizing the gate records.
Final-tree pytest is green: **5445 passed, 0 failed** (8m28s) — the full matrix is complete on the exact tree being committed. Committing to main now.
# P331 complete and committed locally — the push needs the deploy key re-sent

The wave is finished, every gate is green on the committed tree, and `main` is one commit ahead of `origin/main` (`c065c89d`). **The push did not happen:** the ed25519 key you supplied in your message was written to `/tmp` for the P330 push and shredded afterwards as instructed, and the key text no longer exists anywhere I can read (the conversation was compacted and the session tools truncate long messages). Please re-send the key, or run `git push origin main` yourself — the wrapper command is `python3 docs/ssh_git_wrapper_v3.py --key-file <path>`.

## The headline: Wave A grew into a schema rung

The plan called the missing `RECOVERY_CODE_USED` audit row a service-layer fix. The RED test stayed red after I added the emission. The cause was in the database: `audit.append_event` keeps its own action whitelist for user-account events, and that list never included the word even though the audit-vocabulary constraint did. The writer refused the row and the fail-open path dropped it silently.

So the fix became schema rung **v1.2.107** (the function re-created with the word added), following what every earlier audit-vocabulary extension did. The schema object and policy counts are unchanged at 48 / 158. The rung is applied and stamped on both local databases, and the upgrade drill passes.

## What else changed

- **Wave B — WebAuthn/MFA hygiene:**
  - A malformed `transports` entry in passkey registration caused a 500 after the attestation had already verified; it is now filtered to its string members.
  - The "secret cannot be decrypted" errors for MFA and InvoiceNow credentials no longer expose key names and runbook sections to the client. The error codes are unchanged and the detail goes to the server log.
  - The login code field now accepts a recovery code typed with spaces or dashes (limit raised from 32 to 64 characters).
- **Wave C — follow-through on my P330 diff:**
  - The `PaymentAllocation.org` reverse accessor had been silently renamed; the inherited name is restored.
  - The InvoiceNow coverage classifier read a document's lines four times; it now reads them once.
- **Not reproduced:** the reported missing `role="alert"` on the step-up error. The shared alert component already carries it, so no change.
- **Container lane:** a stale database volume now refuses to boot instead of silently dropping the audit row, and the health check probes for the new word.

## Gates on the committed tree

| Gate | Result |
|---|---|
| pytest | 5445 passed, 0 failed (+22) |
| vitest | 1475 passed, 181 files (+1) |
| e2e | 86 passed |
| tsc, eslint, ruff ×3, mypy ratchets | all 0 errors; tests ratchet holds at 3428 |
| Upgrade drill | passes |
| RLS smoke | 17/17 |
| Mobile nav audit | 17/17; menu opens correctly at phone width, no Tailwind v4 bug |
| Env-template sweep, npm audit | no drift; 0 vulnerabilities |

All counts are updated across the manifest, changelog, version cells, API guide, deployment guide, Docker docs, poster and worklog. The plan, session log (`docs/session_667.md`) and four screenshots are in the commit.

## Standing items, unchanged

- z-mirror rebuild and the Django 6.1 upgrade were left alone as instructed, and the dev/demo environment settings were not touched.
- Report 4's remaining design rows are still registered for later waves.

I'll check where things stand against the plan, then finish the outstanding step — the push — with the key you've re-sent.
Status: the P331 commit `c065c89d` is on `main` (93 files), the tree is clean apart from the untracked Next.js artifact, and the only item left in the plan's §2 order is the SSH-wrapper push. Setting up the key outside the repo and checking the shim.
The dry-run authenticated and confirmed a clean fast-forward: remote `main` is still at `00b3e465`, so nothing landed there in the meantime. Pushing for real.
# P331 is pushed: `main` on GitHub is now `c065c89d`

The push went through the SSH wrapper and the wrapper confirmed the remote `main` matches local HEAD. I also read the remote ref back myself over HTTPS and saw the same commit. The key was written to `/tmp` with 0600 permissions, never entered the repo, and has been shredded.

## Plan and to-do status

| Item | Status |
|---|---|
| Wave A — `RECOVERY_CODE_USED` audit row (schema rung v1.2.107) | Done |
| Wave B — WebAuthn/MFA hygiene (transports, decrypt-error messages, grouped recovery code) | Done |
| Wave C — follow-through on the P330 diff (reverse accessor, single line-set read) | Done |
| Full gate matrix on the committed tree | Done, all green |
| Screenshots (4) | Done, in the commit |
| Count and version updates across the docs, manifest, changelog, Docker docs, poster | Done |
| Plan, `session_667.md`, worklog, dev-sandbox skill lessons | Done |
| Commit to `main` | Done, `c065c89d`, 93 files |
| Push via the SSH wrapper | Done this turn |

The remote had not moved since the session started (still `00b3e465`), so the push was a clean fast-forward with no merge needed. Nothing new was committed this turn; the only outstanding item was the push.

## Verified, reasoned, assumed

- **Verified (run and observed):**
  - pytest 5445 passed / 0 failed; vitest 1475 passed; e2e 86 passed.
  - Type-check, lint and the mypy ratchets are clean.
  - The upgrade drill passes; the RLS smoke test is 17/17.
  - The mobile nav audit is 17/17, and the menu opens correctly at phone width with no Tailwind v4 bug.
  - The push and the remote ref are confirmed as above.
- **Reasoned (read from code and docs, not run):**
  - No new audit reports landed; the five 2026-12-29 reports are the set already remediated.
  - A stale Docker volume will refuse to boot rather than silently drop the audit row. I checked the boot script's syntax and its test pins, but did not start the Docker stack in this sandbox.
- **Not reproduced:** the reported missing `role="alert"` on the step-up error; the shared alert component already has it.
- **Assumed:** the next z-mirror refresh will rebuild its volumes or run `scripts/apply_p331_rung.py`. This is recorded in the Docker refresh brief; the mirror itself was left untouched as instructed.

## Left as instructed

- The z-mirror rebuild and the Django 6.1 upgrade were not touched.
- The dev/demo environment settings are unchanged.
- The remaining design rows from audit report 4 stay registered for later waves.

`apps/web/AGENTS.md` remains untracked; it is a file the Next.js dev server generates and is excluded by convention.

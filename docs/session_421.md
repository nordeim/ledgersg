The workspace is refreshed with the latest remote commits. Now let me review the key documents — the P209 plan, the new external API audit report, and the current state.
Now I have a clear picture of the state. P209 (envelope unification) was delivered and pushed. The remote gained a new external API authorization audit report with 6 findings to validate. This session will be the P210 wave. Let me check the environment state first.
Environment survived intact (PG 17, Redis, backend :8000, web :3000, rls daemon :8001). Let me verify health and locate the venv and key operational commands.
Test commands confirmed. Let me launch the full baseline matrix in the background while I audit the external API authorization report's findings against the codebase.
Findings 1 and 2 confirmed live. Let me validate findings 3, 4, 6.
Findings 3 and 6 confirmed. Now let me validate finding 4 (duplicate global Owner roles seed) and finding 5 (guide P196 example).
Root cause of finding 4 found — the seed block isn't idempotent for NULL-org rows. Let me check the constraint and the live DB state.
Live DB has no duplicates (the audit's substrate did — re-seed without idempotence). Now finding 5 — the guide's P196 register→login example:
All 6 findings validated. Let me examine the `require_permission` helper and the banking 403 sites in detail.
Let me check baseline progress and review the remaining priority docs (worklog tail, CHANGELOG head).
The baseline launch failed (`--workers=1` unsupported — this pytest has no xdist). Let me relaunch with the canonical bare invocation.
Baseline running (~6-7 min). While it runs, let me review the remaining pulled docs and the skills catalog.
Let me scope the GST read-gate fix precisely — checking each GST view's methods.
The permission map is complete. Now let me scope the contact DELETE (finding 6) — web consumers and test fallout.
Let me study the schema-rung test convention before writing the plan.
Baseline is progressing. Now let me write the P210 remediation plan with all validated findings.
While the baseline completes, let me study the exact code sites for the fixes.
**Baseline re-proven: pytest 3704/3704 — the P209 matrix reproduced exactly.** Now let me check the banking routes and write the RED modules.
Now let me write the four RED modules. First, let me study GST test setup conventions.
Now let me write the RED modules. Starting with the banking 403 envelope module.
Now the seed-idempotence gate module (Leg C RED).
Now let me measure the full RED across the five modules.
Full RED measured: **19 failed / 3 passed**. Let me debug the seed module extraction and the sibling-posture failure.
The middleware requires accepted memberships (`accepted_at__isnull=False`). Let me fix the helpers in all four modules.
**Full RED measured: 13 failed / 9 passed** (A: 5F/1P · B-fiscal: 2F/1P · B-gst: 2F/5P · D: 2F/1P · C: 2F/1P). Now GREEN — Leg A, the banking typed-envelope family:
The messages carry "manage" before the object. Let me redo with the exact strings.
Leg A GREEN (6/6). Now Leg B — the fiscal-year and GST read gates.
Fiscal Leg B GREEN (3/3). Now the GST read gates.
All of Leg B GREEN. Now Leg D — the contact DELETE bodyless 204.
Leg D GREEN (3/3). Now Leg C — the seed idempotence rung v1.2.64 in the schema file.
All five modules GREEN. Now the schema rung v1.2.64 — header, banner, and VERSION CHANGELOG entry.
Now the version-pin sweep across the ~35 gate files (v1.2.63 → v1.2.64).
Let me audit the sweep for over-reach — historical attribution comments must stay at their named version.
The sweep is clean (assert lines only, no comment rows). Now let me measure the fallout — running the schema gates and the affected test families.
The expected fallout — the DEPLOYMENT §13 ladder row. Let me add it.
Schema gates green. Now Leg E — the guide's P196 register→login annotation.
Leg E done. Now launch the full fallout matrix in the background and run the web gates in parallel.
**Fallout matrix: pytest 3726/3726 — ZERO failures** (3704 baseline + 22 new P210 tests). Let me wait for vitest.
**vitest 1314/1314 (160 files).** Now eslint + the mypy tests pin.
The tests ratchet caught +4 — my new modules need typing fixes. Let me see the errors.
Tests pin HOLDS at 3441. Now the census on both DBs + the env sweep + restart the backend daemons onto the remediated tree.
The authoritative census is the docker-gate fresh-boot load. Let me run the docker backend-stack gate family.
The fresh-boot census (42/141) passed with the guarded seed. Now the env zero-drift gate and the corpus bump.
Env sweep zero-drift (38 keys). Now the corpus bump script (P210).
Now I'll write the P210 corpus bump script with the measured counts.
Corpus gate green. Now restart the backend daemons onto the remediated tree and live-verify.
Both daemons healthy on the remediated tree. Now the live-envelope proofs for the P210 surfaces.
All live proofs passed. The cleanup needs the ORM cascade (refresh tokens reference the user).
Residue clean. Now the rls_smoke on the remediated :8001 daemon.
rls_smoke 17/17. Now launch e2e:full in the background and start the docs batch.
Now the CHANGELOG P210 entry.
Now the API guide's P210 addendum + version bump.
e2e running. Let me continue the docs batch — the sandbox SKILL lessons.
While e2e runs, let me capture the session screenshots. First check the numbering convention.
The mobile pair is byte-identical — the drawer didn't open. Let me find the actual toggle selector.
The pair differs now (drawer opened). Let me visually verify the key screenshots.
The numbering is now clear: P208 session = 416 (raw in 417), P209 session = 418 (raw in 419), so my session = 420 (log: session_420.md). Let me align the plan/SKILL/CHANGELOG references.
Mobile-nav family green inside e2e. Now the worklog entry.
**e2e:full 86/86** — all gates green. Let me run the remaining static gates (the bare gate + scripts ruff) and do the final review.
Let me rename the screenshots to session420 (my session number) and verify CLAUDE.md's status row.
Final verification — re-run the P210 modules and key families after the post-matrix mechanical fixes.
All green. Now prepare the commit and the SSH-wrapper push.
Committed clean. Now the SSH-wrapper push.
The P210 wave is fully delivered and pushed. Here's the session summary:

## Delivered (commit `6e4f0aff`, pushed to `main`, remote verified, key shredded)

**The wave** — the external API authorization audit's six validated findings (its own verdict: "no authorization bypass found — Viewer is genuinely read-only"), each cross-validated at this tree then closed TDD-first (full RED: 13F/9P):

- **X-1** — the banking 403 family's ten plain-string sites now raise the typed `permission_denied` envelope (message text unchanged, toast UX byte-identical) — the last plain-string 403 in the API closed
- **X-2** — the fiscal-year list read spill retired (the class-level `CanCreateJournals` gated nothing but a GET-only view's read); the read joins the sibling periods posture
- **X-3** — the GST returns list/detail GETs member-open; every write keeps `CanFileGST` at the method level (read-only visibility IS the intent — the P14/M-5 doctrine, per the standing best-judgment mandate)
- **X-4** — the global-role seed becomes the five guarded `WHERE NOT EXISTS` INSERTs (Postgres can't dedupe NULL-org rows) — schema rung **v1.2.64**, census HOLDS at 42/141
- **X-5** — the guide's register→login example now states the P197 verified-email gate (the audit's own trap)
- **X-6** — the contact DELETE answers the bodyless 204 (the P106 verb doctrine)

**Matrix all green**: pytest **3726/3726** (+22, **zero fallout**) · vitest **1314/1314** · e2e:full **86/86** (mobile-nav 17/17 — **no TailwindCSS v4 bug**, verdict re-proven) · rls_smoke 17/17 · docker gates 60/60 · mypy pins hold · badge **5126** · live proofs on the restarted :8000 · screenshots 2344–2348.

Deliverables: [P210 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-14_P210.md) · [session_420.md](/home/z/my-project/ledgersg/docs/session_420.md) · [CHANGELOG](/home/z/my-project/ledgersg/CHANGELOG.md).

Forward register: R9-L6 (ACRA-conditional), F-09 (owner's SMTP), R9-M2(a) (owner policy) — the next audit's findings as you direct.

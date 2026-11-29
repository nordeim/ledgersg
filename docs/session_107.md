Repo cloned successfully. Let me check the size of key docs before reading.
Now let me read the session docs and remediation plan (shorter ones first).
The repo is at P49 delivered state (be8d581e). Let me check the commit timeline and the P49 plan/report to understand where the previous conversation left off.
P49 was delivered and pushed. Let me check the worklog and P49 plan/report to understand the current state and what the next cycle should be.
I now have the full P49 picture. The previous conversation delivered P49 completely (pushed at `be8d581e`). Per the repo's session rhythm, this cycle continues as the next sprint. Let me verify P49's deliverables are in the tree, then read the remaining core docs.
P49 deliverables verified in the tree. Now let me start the environment rebuild (the long pole) while reading docs. First, check the PG setup script and current pg state.
The PG data directory survived from the P49 session (initdb 14:20, active until 15:18). Let me check what else survived and read the deployment docs.
PG 17 binaries and data survived; Playwright chromium-1200 cached; Redis and node_modules/venv are gone. Let me read DEPLOYMENT.md — the authoritative fresh-host path.
I have the full deployment path. Let me start the environment rebuild — PG first (data survived), then Redis, venv, node_modules in parallel.
Stale `postmaster.pid` from the killed P49-era process. Following the P39 recycled-host recovery path from DEPLOYMENT.md:
P49-era databases and roles survived intact (30-table schema in dev, 38 in test as documented). Now Redis + .env files + installs. Let me check the env templates first.
Templates are documented. Now create .env files, install Redis, and kick off the backend venv + web npm installs.
Redis is up. Now the two long installs in parallel (background) while I continue reading core docs.
CLAUDE.md confirmed at 2.50.0/P49 (milestone sections are historical; the status block rolls forward). Let me check install progress and continue with the remaining docs.
Background processes were killed. Running the installs in the foreground with long timeouts instead.
Both installs complete. Now backend check + Playwright chromium.
Backend check green (the 1 known W001). Chromium 1208 installed (matches P49 docs). Now start the stack daemonized.
Stack is up. Now check how the :8001 RLS backend should be started (rls_smoke prerequisite).
Full stack is up (:8000, :8001 RLS, :3000). Environment complete. Let me update the todo list and verify the demo substrate survived, then run the baseline gates.
Substrate contract holds (CN-00001 APPROVED 218.00). Now let me dispatch a subagent to complete the core-docs deep-read while I run the baseline gates myself.
The doc-read subagent confirmed: this cycle is P50 (session 104), and surfaced 9 doc-drift findings. Now the baseline gates. Let me locate the probe scripts and run the backend suite.
Backend 1199P/0F/5S — exact P49 reproduction. Now vitest.
tsc 0 + eslint clean. Now ruff, lint-mechanical, npm audit, rls_smoke.
rls_smoke 13/13. Now the mobile-nav audit + translate probe (the named focus).
Mobile-nav 17/17 + translate probe PASS — the sixty-eighth settlement, no Tailwind v4 bug. Now the full e2e suite.
e2e 48/48 — baseline exact. Now the standing probes (P46/P47/P48) and coverage ratchet.
Coverage ratchet green. Now build:server + prod-CSP smoke (last heavy gates).
Full baseline matrix green — exact P49 reproduction on every gate. Now the audit phase (Mode C): the recent P49 changes + the doc drift found by the doc-read. Let me examine the P49 code diff closely.
The P49 diff is sound. Now let me audit the current bootstrap script state in full — especially the registered INFO-49-1 hazard and any remaining latent gaps.
The bootstrap script audit reveals remaining latent hazards of the P49 class: the step-4b guard counts ANY credit note (not APPROVED ones), step-4a's reuse is cap-unaware (the registered INFO-49-1), and several calls remain masked. Let me verify the p11 helper state and the backend cap formula.
The p11 helper is well-hardened. Now let me confirm the backend's cap formula and the list serializer fields.
The audit has surfaced a coherent finding chain. Let me examine the existing probe conventions to design the P50 probe, then verify the doc-drift sites myself.
All drift sites confirmed. Let me verify the list serializer fields and pagination ceiling (needed for the cap-aware pick design).
MAX_PAGE_LIMIT=1000 — the design inputs are validated. Now the .env.example zero-drift sweep (the standing task item).
The audit is complete with a coherent finding chain. Now let me build the TDD RED artifact — the P50 probe — following the repo's probe conventions.
Let me rewrite the probe cleanly and completely.
UEN format fix needed (9 digits + letter):
**RED executed — all three scenarios fail on the base tree for exactly the predicted reasons**: S1 the silent mask (exit 0, "reused: 1 existing", 0 APPROVED CNs), S2 the cap-unaware pick (218 > 109 on the wrong invoice), S3 the same-contact 400. Now let me write the P50 remediation plan.
It's 2026-11-30 in the user's timezone (Asia/Singapore). Now writing the P50 remediation plan following the repo convention.
Plan saved. Now validating the remaining contract details (F5 compute response shape, approve response shape) before executing the fix.
Contract shapes verified (approve returns the document with status; compute returns status COMPUTED). Now executing the GREEN implementation — the remediated bootstrap script.
Whitespace mismatch. Let me re-read the exact section and apply the edits in smaller pieces.
The file shows partial application. Let me check the full current state.
Only the PATCH edit applied. Let me rewrite the complete file cleanly with all the P50 changes.
Now let me write a deterministic line-based patch script for the remaining edits.
Off-by-one in the F5 block indices. Fixing:
Patch applied cleanly (316 lines, syntax OK). Let me verify the key sections of the remediated script, then run the probe.
The remediated script is in place. Now the GREEN gate — the probe re-run:
The M4 loud-failure hardening immediately caught a REAL latent defect — the script's Peppol ID `"019234:Demo Trading Pte Ltd"` is invalid (silently failing since forever behind the `|| true` mask). Let me check the validator's format.
The validator requires scheme ∈ {0195, 0088, 0060, 9901} — the script's `019234:...` has NEVER passed. Let me verify the live demo contact's profile (the silent casualty).
The demo contact's current profile carries the p11 spec's values (my e2e run overwrote them) — masking the fact that on every FRESH host the bootstrap's PATCH always 400'd (scheme "019234" is invalid). The M4 hardening caught a real, long-standing silent failure. Fixing the payload:
The core M1/M2/M3 fixes work (APPROVED CN lands in S2/S3). The loud F5 block caught ANOTHER latent defect: the return-creation response is a LIST envelope (`results[0].id`) — the pre-P50 `d.get("id")` was always empty, so the F5 compute NEVER ran on any fresh host. Fixing the extraction:
**PROBE PASS — 3/3 GREEN.** The TDD cycle is complete, and the M4 hardening caught two bonus latent defects (M5: invalid Peppol ID payload — the profile PATCH never landed on any fresh host; M6: the F5 envelope shape — the compute never ran). Let me update the plan with these executed findings.
Plan updated. Now T6 — the cold-start re-walk: wipe the dev DB, reload the schema, restart backends, run the FIXED bootstrap.
The FIXED bootstrap runs clean end-to-end. Now the substrate assertions — the §11 one-liner plus the M5/M6 evidence:
All substrate truths land for the first time on a fresh host (CN APPROVED, the truthful contact profile, the COMPUTED F5). Now the GREEN gate — e2e:full first-run:
**48/48 first-run** — the GREEN gate. Now T7, the full matrix on the remediated tree.
ruff 148/73 exact. Now the live gates: rls_smoke, mobile-nav, translate, probes.
The P47 probe fails on the fresh substrate (aged 2507 vs expected 2517.90, diff 10.90). Let me investigate — this needs to be understood before proceeding.
Let me examine the live substrate data to find the 10.90 discrepancy.
The report excludes INV-00022 (10.90 — the converted-quote invoice) while the probe counts it. Let me check the dates involved.
Root cause found — a date-boundary artifact: INV-00022 carries issue_date **2026-11-30** (org-local date) while the probe's UTC "today" is 2026-11-29; the report's as-at contract (P9) correctly excludes it. Let me check how the quotes journey dates its documents.
The backend's `TIME_ZONE = "Asia/Singapore"` + `USE_TZ` means `timezone.localdate()` (the convert flow) stamps **2026-11-30** while UTC is 11-29 16:45 — the probe's UTC `today` lags the org-local date. The report's as-at contract is correct; the probe has a timezone-boundary flaw (it ran in the 16:00–24:00 UTC window where SGT is already next-day — prior sessions ran before it). Let me check the dashboard's as-of basis before fixing the probe.
The dashboard uses `timezone.localdate()` (SGT = 11-30) while the probe queried as_at=UTC-today (11-29) — the probe compares two server surfaces at different as-of dates in the 16:00–24:00 UTC window (a latent daily-window flaw; prior sessions always ran before 16:00 UTC). This is a new tooling finding (M7). Fixing the probe to use the server's org-local date:
P47 probe PASS — all three surfaces now agree. Completing the matrix: build + CSP + coverage.
Full matrix GREEN. Now T8 — the screenshots. Let me review the session-101 capture conventions.
Now let me write the session-104 capture script. First, checking the contacts edit-dialog and GST F5 tab flows to pin the M5/M6 surfaces.
Now writing the session-104 capture script (352-359) with the M7 lesson applied (SGT date for the aged query):
All 8 captures done with DOM truths. Now the pixel verification script:
All pixel-verified. Now T10 — the docs truth pass. Starting with README's stale code blocks and the milestone section.
Now the P50 milestone section in README:
README done. Now CLAUDE.md version + status block:
Now AGENTS.md — the header truths, the stale E2E bullet, and the P50 lesson:
Now ledgersg_SKILL.md and the PAD:
The SKILL.md replace duplicated the old P49 segment. Let me repair it:
SKILL.md clean. Now the PAD:
Now DEPLOYMENT.md — the §9 guard-contract note:
Now the API guide addendum and ci.yml check:
Now the API guide's Last Updated line and the P50 Addendum:
Now ci.yml's header note:
Now the worklog entry (prepended, per convention):
Now the P50 report:
Now the session_104 polished log:
All docs written. Now the final verification — the intended-files check and a last gate confirmation:
File set is exactly as intended. Checking file modes (the P49 lesson — no executable-bit pollution):
Modes match. Final review of the complete bootstrap diff before committing:
The diff is complete and correct. Now the three commits per the repo convention:
All three commits made, tree clean. Now the push via the SSH wrapper — first the key materialization and the shim check:
The shim survived but paramiko needs reinstalling. Then materialize the operator key:
Dry-run clean — fast-forward `be8d581e..48a0f9a4` ready. The real push:
**Push verified** — remote main @ 48a0f9a4 == local HEAD, tree clean, keys shredded. Now the post-push raw logs (session_105/106, per the convention):
All pushes verified. Final state check and todo completion:
**P50 sprint delivered and pushed to `main`** (remote verified at `1da9b954`, tree clean, all keys shredded).

**The verdicts you asked for:**
- **Mobile nav: working as expected, no TailwindCSS v4 bug** — 17/17 (the sixty-eighth + sixty-ninth settlements) + the `translate` probe PASS; the trap-4 site statically clean.
- **Vitest + Playwright: in place and current** — 779 unit specs (92 files) + 48 e2e through the configs, all green; coverage ratchet green; no config changes required.
- **`.env.example`: zero drift both templates** — every var verified read by source.

**The sprint (P50 — the substrate-contract completion):** the bootstrap's guards now speak the substrate contract on *every re-run state*, execution-proven by the new standing gate `scripts/p50-probe-substrate-contract.js` (3 scratch-org recovery states — all 3 broken on the base tree, all 3 green after): the guard counts **APPROVED** credit notes (pre-P50 a VOID-only-CN org re-ran to a green "reused" echo with zero APPROVED CNs), the pick is **cap-aware** (the registered INFO-49-1 closed), and the CN's contact derives from the picked invoice. The loud-failure completion caught **two latent defects the masks had hidden for good** — the profile PATCH's Peppol ID was never valid (the truthful profile never landed on any fresh host) and the F5 id extraction read the wrong envelope (the compute never ran) — plus the P47 probe's timezone-window flaw. Proven by the strongest gate: wipe → schema → fixed bootstrap → three-way substrate assertion → **e2e 48/48 first-run**. Full matrix exact: 1199P · 779/779 · ruff 148/73 · rls 13/13 · CSP 5/5 · all probes re-PASS.

Key deliverables: [P50 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-11-30_P50.md) · [P50 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-11-30_P50_REPORT.md) · [session log](/home/z/my-project/ledgersg/docs/session_104.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · screenshots 352-359 · DEPLOYMENT.md + API guide updated.

**Suggested next:** INFO-50-1, INFO-48-1/48-2, the accumulated-substrate reset (now orthogonal — every re-run is recoverable), or the ruff UP batch.

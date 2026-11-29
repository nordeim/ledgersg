I'll start by internalizing the operating instructions from the attachment, then set up my task plan and workspace. Let me first check the current state of the workspace.
Repo cloned successfully on `main`. Now let me review the repository structure and core documentation files.
The repo is large. Let me check the top-level structure and find the core application directories.
The repo is a monorepo with `apps/`, `docs/`, `scripts/`, `skills/`, `docker/`. There's already a `.env.example` that I'll need to verify against the codebase. The doc files are very large (AGENTS.md 172KB, README.md 195KB, worklog.md 263KB), so I'll read them strategically. Let me start with the apps structure.
The web app already has vitest and playwright configs — I'll need to validate and enhance them per the task. Let me now review the session docs and remediation plans (most recent context first).
The session logs reveal the project rhythm: P48 was the last delivered sprint. Let me read session_98.md and session_97.md to fully understand the conventions.
Now I understand the sprint convention. This cycle will be P49. Let me read the P48 plan/report and the Tailwind V4 validation report.
Now let me read the Tailwind V4 validation report and check the worklog structure (newest entries prepended).
The Tailwind report documents 5 engine-level traps, with trap 4 (space-y selector rewrite) being the mobile-nav issue already fixed in session 9. Now let me check the worklog head (newest entries prepended) and the skills catalog.
The catalog confirms the relevant skills. Now let me review the core docs' headers (AGENTS.md, CLAUDE.md, README.md, PAD, SKILL) to internalize the current documented state.
AGENTS.md confirms the P48 state. Now let me read the DEPLOYMENT.md (needed both for environment setup now and for the update task later).
DEPLOYMENT.md is already comprehensive. Now let me check the environment state (what survived the sandbox recycle) and read the PG setup script + skill.
Full environment reset — PG data did NOT survive this time (unlike P48). This is the fresh-install path. Let me read the setup script and the rootless-postgresql skill.
Now let me start the PostgreSQL installation (this takes time), then continue with the rest of the stack.
PG 17 is up. Now create the LedgerSG role + databases and load the schema into both.
Schema loaded and verified (30 tables, 47 money columns — matches docs). Now Redis rootless install.
Redis is live. Now let me check the .env templates and provision the backend venv + web node_modules.
Both templates are documented. Now create the .env files and provision backend venv + web node_modules in parallel.
Both installed. Now run the backend check and read DEPLOYMENT.md §8-§9 for stack startup + demo substrate bootstrap.
Backend check green (1 known W001). I noticed DEPLOYMENT.md §9 still says "771 vitest tests (91 files)" — stale vs the P48 state (779/92). Noted for the docs pass. Now let me check the daemonize script and start the stack.
The schema creates `ledgersg_app` with the placeholder password. Now start the full stack daemonized (absolute interpreter paths per the documented lesson).
Full stack is up (:8000, :8001 RLS, :3000). Now bootstrap the demo substrate and install Playwright chromium in parallel.
Chromium 1208 installed (matches documented). Now reproduce the P48 baseline: backend pytest + vitest in parallel.
Backend 1199P/0F/5S and vitest 779/779 (92 files) reproduce exactly. Now the static gates: tsc, eslint, ruff, lint-mechanical, npm audit.
Static gates all exact (ruff 148/73, lint-mechanical 0, tsc 0, eslint 0, audit 0). Now the live gates: rls_smoke, mobile-nav audit, translate probe.
Mobile-nav audit **17/17 PASS** + translate probe PASS — the mobile navigation is working as expected, no Tailwind v4 bug (consistent with P48 findings). Now the live e2e suite.
3 e2e failures in p11.spec.ts — the documented baseline is 48/48. Let me investigate the failure details.
All 3 failures share one root: `ensureDemoActivity`'s invoice creation returns non-2xx. Let me examine the spec's payload.
The spec creates a new invoice when the bootstrap data doesn't satisfy its predicate. Let me reproduce the exact API error.
Login response shape differs. Let me check the actual token structure.
/auth/me/ doesn't carry orgs. Let me check how the e2e specs resolve the org ID.
INV-00014 satisfies the invoice predicate, but no APPROVED credit note exists (CN-00001 is DRAFT). The failing call is the CN creation. Let me reproduce it exactly.
The endpoint works. Let me extend the diagnostic script for the full CN reproduction with step-by-step output.
The contacts endpoint without query params returns non-JSON. Let me see the raw response.
The contacts URL pattern must be different. Let me check the backend URL routing.
My earlier search was mangled by rg's `-r` (replace) flag — the same documented pitfall. The real endpoint is `/invoicing/contacts/`. Let me fix the diagnostic and re-run.
The 400 says "The credit note contact must match the original invoice's contact." Let me check INV-00014's contact vs the list's first row.
INV-00014's contact is "E2E-P45-ORIGINAL" — created by a different spec than the CN's contact. Let me check INV-00014's reference and the e2e file inventory to understand the run order.
The picture is clear: credit-notes.spec.ts (P45 gates) runs BEFORE p11, creates INV-00014 with its own contact, and VOIDs its CN. Then p11's helper picks INV-00014 as postedInv but pairs it with `contacts.results[0]` (a different contact) → 400. On the P48 accumulated substrate, CN-00001 was APPROVED so the branch never ran. Let me check what the bootstrap does with its CN.
The bootstrap approves its CN (line 115) yet CN-00001 is DRAFT. Let me read the full step 4b block.
CN-00001 is 10.90 DRAFT — that's not the bootstrap's 200.00+GST CN. The bootstrap's CN apparently never landed. Let me query the DB directly.
The bootstrap's own CN never landed (silent `|| true` failure at 14:22) — that's the root of the fresh-host e2e failures. Let me test the bootstrap's exact CN payload against INV-00001 to find why.
Two findings now: (1) the `document_type` query filter seems ignored — the "SALES_INVOICE" query returned QT-00001 (a quote); (2) at bootstrap time the CN likely hit the credit cap against a 54.50 fodder invoice. Let me verify both.
**Bug found**: the view reads the type filter from `type` (line 189), but the bootstrap script queries `document_type=` — silently ignored. So `CN_COUNT` counted ALL 13 documents (not 0) and the CN block was skipped entirely. Let me verify against the service, the API guide contract, and git history.
Root cause fully established. The bootstrap script uses `document_type=` but the API contract is `?type=` (documented in the API guide line 351). On a fresh host the CN_COUNT guard counts ALL docs → the APPROVED CN never lands → p11's helper pairs a reused postedInv (another spec's invoice, different contact) with `contacts.results[0]` → 400. This fresh-host failure mode was invisible on the P48 accumulated substrate (INFO-46-2 class). Let me check the list ordering and complete the remaining baseline gates.
Ordering confirmed (`-issue_date, -document_number`). Now the last baseline gates: build:server + prod-CSP smoke.
Build + prod-CSP 5/5. Baseline fully characterized — the only deviation is the 3 fresh-host p11 e2e failures (my first execution-proven finding). Let me update the todo list and continue the audit.
The wrong-param class is confined to the bootstrap script (4 sites); the web app and e2e specs all use `?type=` correctly. Now let me audit the P48 posting-basis changes (the most recent backend change).
The P48 diff is well-documented. Let me re-run the standing live probes (P48, P47, P46) to verify the contracts hold on this tree.
All three probes PASS. Now the standing task: verify the vitest + playwright configs.
Both configs verified in place and current. Now the .env.example zero-drift sweep.
Zero drift on both env templates. Let me run the standing full-surface + money-truth walks and the coverage ratchet to complete the audit.
The full-walk shows only the documented INFO-45-1 class; money truths are internally consistent (TB balanced 3,111.28, aged AR 2,790.40 = dashboard). Now the coverage ratchet.
Coverage ratchet green. Now let me finalize the audit by examining the p11 helper's exact structures for the fix design.
The audit picture is complete. Let me verify the API guide's documents-list filter documentation and check for any remaining doc drift.
The README's "48/48 re-proven on the first run of a fresh DB" claim (line 648) is now execution-disproven on a truly fresh host — another docs-truth item. Let me check the remaining recent commits and git state, then finalize the audit.
My earlier `chmod +x` altered tracked file modes. Let me check and restore the original modes to keep the diff clean.
Working tree clean. Let me complete the mobile-nav verification with a static check of the documented Tailwind v4 trap fixes in globals.css.
Mobile nav verdict complete: 17/17 + translate PASS + trap-4 site statically clean. Now let me review the full P48 plan structure to mirror its conventions for the P49 plan.
Now I understand the plan structure conventions. Let me check the session log numbering convention (session_96 vs 97, 99 vs 100) before writing the P49 plan.
The convention is clear: P49 = session 101 (polished), with post-push raw logs 102/103. Now let me verify the exact bootstrap sites for the fix design, then write the P49 plan.
All sites confirmed. Let me check the CI workflow to complete the config verification picture.
All context gathered. Now let me write the P49 remediation plan with the detailed TODO list.
Plan saved. Now the validation pass against the codebase before execution — checking the bootstrap fodder targets and remaining dependencies.
The plan is validated (the P25 comment even documents the same fresh-host lesson class). Now executing Phase 2 — T1+T2: the bootstrap fix.
T1+T2 done. Now T3: the p11.spec.ts contact-consistency fix.
Now verify the edits compile and lint clean.
All green. Now T4: the cold-start re-walk — wipe ledgersg_dev, reload schema, restart backends, run the FIXED bootstrap.
**The fix is proven** — step 4b now carries the APPROVED CN id. Let me run the substrate assertion (the exact check that goes into DEPLOYMENT §11).
T4 gate PASS — CN-00001 APPROVED 218.00 against the bootstrap invoice. Now T5: the GREEN gate — the full e2e suite on the fresh substrate.
**T5 GREEN: 48/48 first-run on the fresh substrate** — the cold-start path is restored. Now T6: the full gate matrix. Backend + vitest in parallel first.
Full matrix GREEN. Now T7: the screenshots. Let me review the session-98 capture conventions.
I have the conventions. Let me check the credit-notes route for the P49 feature capture, then write the session-101 capture script.
Now let me write the session-101 capture script (344-351).
All 8 captures done. Now the pixel verifier (the repo convention).
All pixel-verified. T7+T8 complete. Now T9: the docs truth pass. Starting with README — the P48 milestone section and the e2e row to correct.
Now the README updates — the P49 milestone section, the status-table rows, and the fresh-DB claim corrections.
README done. Now CLAUDE.md — check its structure and version header.
CLAUDE.md done. Now AGENTS.md — the header truths + the P49 lesson.
Now the P49 lesson section in AGENTS.md.
AGENTS.md done. Now ledgersg_SKILL.md and the PAD version headers.
Now the PAD header (3.38.0 → 3.39.0 + the P49 note).
Now DEPLOYMENT.md: the P49 revision note, §9 counts, and §11 substrate assertion.
DEPLOYMENT.md done. Now ci.yml header counts + the API guide validation.
ci.yml is current. For the API guide, the P23 "no API-surface change" addendum is the exact precedent for a no-contract-change session. Let me check it.
The guide's convention is clear. Let me add the P49 note to the "Last Updated" line and a P49 addendum section (the P23 no-change precedent), keeping v3.16.0.
Now add the P49 Addendum section to the guide (after the P48 Addendum).
Now ci.yml header note, then the worklog + session log + P49 report.
Now the P49 report.
Now the session-101 polished log and the worklog entry.
All docs written. Now the final verification pass — the intended-files check and a last suite confirmation.
The file set is exactly as intended. Let me check the P48 screenshot commit convention to group files correctly.
Convention confirmed. Let me do a final review of the two code diffs, then make the three commits.
The diffs are exact. Making the three commits per the repo convention.
All three commits made, tree clean. Now the push — let me read the SSH wrapper skill and script.
The procedure is clear (with the `--remote` override for ledgersg per the P48 lesson). Let me check the ssh binary, paramiko, and the wrapper's default remote.
No ssh binary, no paramiko (the documented recycled-environment state), and the wrapper defaults to ely-beauty — the `--remote` override is needed. Let me install paramiko and deploy the shim.
Now materialize the operator key to /tmp per the runbook (0600, never inside the repo).
Key parses (ed25519). Now deploy the shim on PATH and dry-run.
Dry-run clean — fast-forward `986f6788..39c0ca2b` ready. Real push now.
**Push verified** — remote main @ 39c0ca2b == local HEAD. Now shred the operator key per the runbook.
Pushed and verified. Per the repo convention, now the post-push raw session log (session_102.md) for the next session's review.
All pushed and verified. Final state check.
**P49 sprint delivered and pushed to `main`** (remote verified at `7af9c85b`, tree clean, all keys shredded).

**The verdicts you asked for:**
- **Mobile nav: working as expected, no TailwindCSS v4 bug** — 17/17 (the sixty-sixth + sixty-seventh settlements) + the `translate` probe PASS; the trap-4 site statically clean.
- **Vitest + Playwright: in place and current** — 779 unit specs (92 files) + 48 e2e through the configs, all green; the coverage ratchet green.

**The sprint (P49 — the fresh-host substrate truth):** the environment was fully rebuilt (PG data included), and the cold-start baseline broke exactly where nobody had looked: the demo-substrate bootstrap queried `?document_type=` — a param the API silently ignores (the contract is `?type=`) — so every fresh host shipped **without its APPROVED credit note** and the p11 e2e trio failed **45/48**, masked for 25+ sessions by the accumulated substrate. Fixed (zero production source files): the 4 script sites now speak `?type=`, the CN creation fails **loud**, and the p11 helper derives the CN's contact from its original invoice. Proven by the strongest gate available: dev DB wiped → schema reloaded → fixed bootstrap → substrate asserted (CN-00001 APPROVED, 218.00) → **e2e 48/48 first-run**. Full matrix exact: 1199P · 779/779 · ruff 148/73 · rls 13/13 · CSP 5/5; P46/P47/P48 probes re-PASS; `.env.example` zero-drift.

Key deliverables: [P49 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-11-29_P49.md) · [P49 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-11-29_P49_REPORT.md) · [session log](/home/z/my-project/ledgersg/docs/session_101.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · screenshots 344-351 in `docs/screenshots/` · DEPLOYMENT.md updated (fresh-host guide re-walked live + the §11 substrate assertion) · API guide validated live (no contract change — the `?type=` filter pinned both ways in the new P49 Addendum).

**Suggested next:** INFO-49-1 (the bootstrap's cap-aware reuse predicate), INFO-48-1 (persisted recognition state), INFO-48-2 (the currency-allocation model), or the accumulated-substrate reset (INFO-46-2).

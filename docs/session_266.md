Starting **session 265 / P123** — the next standing sprint. Checking workspace survival and pulling the user's `session_265.md` commit.
The workspace survived (twelfth consecutive session) and the pull brought `session_265.md`. Reading it, then setting up the sprint.
`session_265.md` is the narrative log of my completed P122 sprint — this is **session 265 / P123**. The register's next item in audit 1's roadmap order: **M-01 — the tax-code catalogue parity**. Setting up the sprint, starting baselines, and re-validating the finding.
Mobile-nav: **17/17 — the 72nd consecutive verdict: NO TailwindCSS v4 bug**. TSC 0. M-01 confirmed as the catalogue parity finding. Reading the full finding and both sources of truth.
Mobile-nav verdict recorded. Reading the Python source (correct path), the SQL seed block, and the consumers of `IRAS_TAX_CODES`.
Now the SQL seed side — reading the schema's `gst.tax_code` seed block and the live DB rows.
The SQL seed's 13 current system codes vs the Python 8. Notably the SQL INSERT has no `is_gst_charged` column — checking the model, the live DB rows, and the ES/IM state.
The live DB confirms both: ES has `is_gst_charged=t` (the audit's mismatch — semantically wrong for an exempt supply) and IM is absent from system rows. Dumping all 13 rows + the column default + the consumers.
**Baseline: pytest 2031 (60.95s)** — matches P122. And the dump reveals the systemic shape: **all 13 system rows carry `is_gst_charged=t`** (the CREATE TABLE line 701 default `TRUE`, never set by any seed INSERT) — the ES mismatch is one symptom of a blind-default seed gap. Surveying the consumers, then attempting the IRAS catalogue verification.
`is_gst_charged` is a live API filter — the blind default makes `?is_gst_charged=false` return nothing (a genuine API-visible bug). Now attempting the IRAS catalogue verification for the missing codes.
Partial corroboration from ERP vendors. Fetching the NetSuite F5-box mapping table (the operational mapping of IRAS codes) to verify the missing codes' box semantics.
The Oracle page timed out. Trying the gitlab mirror of the same table.
The vendor catalogue confirms DS/ES33/ESN33/ME definitions (and **no NG exists** — the audit's NG is unconfirmed; I'll skip it honestly). One more gap to check: the seed INSERTs never set `name` either. Checking, then writing the plan.
All system rows have NULL `name` too — the seed never sets it. Checking the nearby org-bootstrap block (3495-3520) before designing the edits.
The nearby block is the COA bootstrap (no conflict). The design is complete — writing the P123 plan.
Plan saved. Checking `get_iras_tax_codes_info`'s consumers before writing the RED suite.
The endpoint tests are shape-tolerant (SR/0.09 preserved). Writing the RED suite — the literal 18-code catalogue spec as the reviewable parity gate.
Two muddled assertions to clean up before running the RED suite.
The working directory reset to the repo root. Re-running with the backend prefix.
26 failed, 2 passed. Verifying the 2 green are the expected design pins.
**RED is exactly right: 26 failed (the gaps), 2 passed (the org-seed + 35/117 design pins).** Now implementing — the schema v1.2.24 restructure first (the §14e current catalogue: explicit `is_gst_charged` + `name`, the 5 new codes, the correction UPDATE).
Now the service rewrite — retiring the constant, the lazy accessor, the three consumers.
The dev DB still shows 13 — the new INSERTs didn't land on the existing DB (the re-run's whole-VALUES INSERT fails on the first duplicate). Diagnosing how the §13 ladder handles seed re-runs.
0 errors yet no new rows — there must be a guard wrapper I need to see. Checking the section's opening and whether the correction UPDATE ran.
DS landed and ES is corrected — the seed worked. Recounting both DBs to resolve the 13 anomaly.
The dev DB is correct (18/18) — the earlier "13" was my `head` truncating psql mid-file via SIGPIPE (a real lesson: never pipe a schema load through `head`). The test DB needs a full untruncated re-run.
Both DBs at 18 codes, 0 errors. Running the P123 suite to GREEN.
**P123 suite GREEN: 28/28.** Now the blast-radius arbiter — the full suite.
12 failed (2047 passed) — the head was cut. Identifying all twelve.
10 version gates + 2 seed-text pins (RS/TX-RE) whose regexes broke on the restructured column lists. Reading those two to update them in-step.
Legitimate in-steps — the semantic pins survive, only the text shape changed. Applying the two seed-pin updates + the ten version-gate in-steps + the §13 rung.
All test in-steps green — only the §13 rung's anchor text mismatched. Reading the actual rung.
**FULL SUITE GREEN: 2059** (2031 + 28). Now the verification matrix — run 2 in the background, the quality gates in the foreground.
Mypy shrank to 684 (retiring the dict removed findings), rls_smoke 13/13, sweep zero drift. Ruff has 1 error — checking.
Ruff 0. Verifying my new file contributes zero mypy findings, then vitest + e2e.
Vitest 920/920 clean. Checking run 2 + fixing the 3 mypy findings on my test file.
**Run 2: 2059 (79.92s) — ×2 green.** Fixing the 3 findings: widening the service annotation + typing the fixtures.
No house pattern — I'll annotate cleanly (zero findings on my lines). Applying the three fixes.
All clean. Now e2e ×2 + mobile-nav (the 73rd verdict).
The e2e pair moved to background (~11 min). Using the time: the corpus manifest bump (2059 / badge 3060) + surfaces + Docker gates.
Path slip — using the absolute path.
Docker 14 + corpus 4 = 18 green. While the e2e pair runs, applying the full docs batch.
The heredoc died at parse (an unescaped quote inside the API-guide string) — nothing applied. Checking the e2e results, then re-running the batch with the string fixed.
The mobile-nav line is missing from the log (a Node stack trace hints it crashed oddly). Re-running it standalone.
The mobile-nav script is crashing now (it passed 17/17 earlier this session). Getting the full error.
Just a cwd slip — running from the repo root.
The script's navigation timed out — checking whether the web server is still healthy.
Both servers healthy. Reading the script's line-28 navigation to understand the timeout.
The script's demo login timed out. Testing the login directly.
The demo login genuinely fails — the schema re-run on the dev DB reset state that the demo substrate normally re-seeds (in past sprints the compactor ran before the screenshots). Re-running the substrate compactor to restore the demo user.
"no user for demo@ledgersg.sg" — the demo user is GONE. The schema re-run wiped user data this time. Examining what the schema drops on re-run (the line-78 cascade).
The schema is a full DROP-AND-RECREATE (`DROP SCHEMA … CASCADE` ×7) — every re-run wipes all data. The demo substrate must be re-seeded after it. Finding the seeding entry point.
`bootstrap_demo_substrate_session40.sh` is the substrate seed. Checking the skill's documented flow and the script's usage.
The bootstrap is the documented post-fresh-DB step (idempotent, DEPLOYMENT §9). Running it to restore the demo substrate.
Substrate restored, login works. Running the compactor + the mobile-nav probe.
**Mobile-nav: 17/17 — the 73rd consecutive verdict: NO TailwindCSS v4 bug.** The full matrix is green. Now eslint + the screenshots, then re-running the docs batch (the earlier parse error meant none of it applied).
Screenshots 1224-1231 pixel-verified, eslint/tsc clean. Re-applying the docs batch (the earlier parse error applied nothing).
All gates green. Adding this session's schema-wipe lesson to the sandbox skill (the user asked it match my experience).
The skill has a lessons list — adding this session's two lessons (the schema-load wipe + the SIGPIPE trap).
Duplicate numbering — fixing the list renumber.
The list is clean. Now the worklog entry + the session_265 final log, then the commit + push.
Now the final commit and push.
The Session 265 / P123 sprint is complete and pushed. Final report:

## Session 265 / P123 — the tax-code catalogue — pushed to `main` @ `031edb03`

**Push:** a clean fast-forward `191cd64c..031edb03` via the SSH wrapper (remote verified `refs/heads/main @ 031edb0 == local HEAD`; both key copies — mine and the wrapper's temp file — shredded). The workspace survived with all processes (the twelfth consecutive session), so no rebuild was needed.

**The remediation — audit 1's M-01 (Medium), schema v1.2.24, TDD RED-first (+28 backend tests, 2031 → 2059):**

- **The finding, re-validated live and worse than filed:** besides the filed 8-Python-code vs 13-SQL-code split (IM per-org only; ZP/EP/OP/RS/TX-RE/TX-E SQL-only; the reserved guard covering only 8 codes), **every** current system row carried the blind `is_gst_charged DEFAULT TRUE` (no seed INSERT ever set it — the audit's ES mismatch was one symptom, and the `?is_gst_charged=false` API filter returned nothing), and `name` was NULL on all 13 rows.
- **All four fix legs:** (1) the SQL seed is the **single source** — the service's `IRAS_TAX_CODES` constant is retired; `get_system_tax_codes()` reads the live system rows, and the reserved guard, the org seed and the IRAS-info accessor all read it (the guard now refuses a shadow of *any* system code); (2) the seed INSERTs set `is_gst_charged` + `name` explicitly, plus the idempotent correction UPDATE for existing hosts; (3) IM joins the system catalogue; (4) DS / ES33 / ESN33 / ME join as **vendor-verified** additions (NetSuite's Singapore GST implementation of the IRAS list; **NG is not added** — it doesn't exist in the sourced catalogue, per the audit's own "Assumed pending confirmation" caveat). The parity gate pins the literal 18-code catalogue spec against the live DB.
- **Two environment lessons (now in the sandbox skill):** the schema is a full DROP-AND-RECREATE, so the dev-DB re-run wiped the demo substrate — restored via the documented bootstrap + compactor (the mobile-nav probe was the detector); and never pipe a schema load through `head` — SIGPIPE killed psql mid-file leaving a plausible partial state.

**Your mobile-nav question:** working as expected — **17/17, the 73rd consecutive verdict: NO TailwindCSS v4 bug** (the repo's v4 setup is CSS-first and clean; the historical "bug" was correct CSS per the validation report).

**Verification matrix (all green):** pytest **2059 ×2** (49.38s / 79.92s) · vitest **920/920** (clean first run) · tsc 0 · eslint clean · ruff **0 tree-wide** · mypy **684≤823 — the sprint removed 11 findings** · **e2e:full 81/81 ×2** (both first-run clean) · rls_smoke **13/13 as `ledgersg_app`** · corpus gate 4/4 (manifest 2059 / badge **3060**) · Docker static gates 14/14 · env sweep zero drift · screenshots **1224-1231** pixel-verified · schema gates: **v1.2.24** with 35/117 unchanged (seed DML only).

**Docs batch:** the P123 plan, CHANGELOG, the manifest + six surfaces, README row (v0.8.8), AGENTS/CLAUDE heads (CLAUDE 2.120.0), DEPLOYMENT (P123 preamble + §13 v1.2.24 rung), API guide 3.57.0, both posters, the sandbox skill (§8 numbers + the two new lessons), the `.env.example` P123 entry, the worklog, and the session_265 log.

Report copies: [P123_SESSION_265_SUMMARY.md](/home/z/my-project/download/P123_SESSION_265_SUMMARY.md) · [REMEDIATION_PLAN_2026-12-07_P123.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-07_P123.md). The remediated codebase lives at https://github.com/nordeim/ledgersg (main @ `031edb03`).

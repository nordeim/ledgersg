Starting **session 264 / P122** — the next standing sprint. Checking workspace survival and pulling the user's `session_264.md` commit.
The workspace survived (eleventh consecutive session) and the pull brought `session_264.md`. Reading it, then setting up the sprint.
`session_264.md` is the narrative log of my completed P121 sprint — this is **session 264 / P122**. The register's top item in audit 1's roadmap order: **M-05 — the role-password hardening**. Setting up the sprint, starting baselines, and re-validating the finding.
Mobile-nav: **17/17 — the 70th consecutive verdict: NO TailwindCSS v4 bug**. TSC 0. Now re-validating audit 1's M-05 finding and the password seams.
M-05 is the **known database-role password** issue — the schema §15 ships both login roles with the published password, and no guard rejects a *known password*. Reading the §15 seam, the compose defaults, and the E095 boot guard.
The E095 guard checks only *superuser status* — no *known-password* check, exactly as the audit says. Now surveying the full blast radius: the Docker initdb path, `setup_pg_z.sh`'s role handling, and the P110 fresh-boot expectations.
The Docker path already has `03-app-role.sh` (required in-script) — but the compose default `:-CHANGE_ME_IN_PRODUCTION` still ships the placeholder, and the schema §15 embeds it directly. Surveying the remaining seams.
The full seam map is clear. Checking the remaining blast radius: tests referencing the placeholder, the E095 test shape to mirror, and the background baseline.
**Baseline: pytest 2019 (59.69s)** — matches P121. Seven test files reference the placeholder — examining how each uses it.
Critical finding: my sandbox's `ledgersg_app` **actually runs on the placeholder password** — the tests connect with it (the audit's exact "unrotated deployment" shape, in dev). The P80 runbook-truth test is the key blast-radius item. Reading it.
P80 self-consistently gates the runbook↔test password (not the schema) — the dev-parity password stays. Now reading the orchestrator's mint block and production.py's import sensitivity to finalize the design.
The design is complete. Writing the P122 plan.
Plan saved. Writing the RED suite.
8 failed + 4 errors — let me see the full picture (the head was cut): the two unexpected failures and the fixture error.
Two test-side issues: the fixture's SECRET_KEY doesn't reach base.py's reader, and the 35/117 test needs the `django_db` mark. Diagnosing both.
The import works standalone — the fixture error is the cached `base` module (the dev SECRET_KEY leaks through the star-import). Fixing the fixture (patch `base.SECRET_KEY`), adding the `django_db` mark, then re-running.
11 failed + 1 passed — the head was cut. Checking the full list and the persistent dev-parity failure.
The `REPO_ROOT` path is one level short (`apps/backend.parent` = `apps`, not the repo). Fixing.
**RED is exactly right: 10 failed (the gaps), 2 passed (the design pins).** Now implementing all four legs.
Now the E096 boot guard in production.py (after E095).
The heredoc missed the `Path` import — the E096 edit didn't apply. Re-applying.
11 passed — only the orchestrator mint test remains. Checking the actual line vs my regex.
The file has one backslash (`'\n'`); my regex expects two. Fixing the test pattern.
**P122 suite GREEN: 12/12.** Now the blast-radius arbiter — the full suite (the version pins + any production-boot interaction with the new guard).
9 failures = exactly the 8 version pins + the §13 gate — zero behavioral fallout (the production-boot tests don't trip the new guard). Applying the 8 pin in-steps + the §13 v1.2.23 rung.
The batch stopped at p109 (a comment-wrap mismatch) — p120 applied, the rest didn't. Reading each file's actual pin text and patching individually.
Applying the version-pin in-steps with the exact per-file strings.
All pins green — only the §13 ladder gate remains (the earlier batch died before the rung). Adding it.
**FULL SUITE GREEN: 2031** (2019 + 12). Now the verification matrix — run 2 in the background, the quality gates in the foreground.
Ruff has 1 fixable finding and mypy grew 695→697. Checking both.
Fixing both: the ruff I001 auto-fix and the missing `-> None` annotations in my test file.
Ruff still reports one hidden finding and mypy stayed at 697. Checking both precisely.
The remaining 8 are multi-line signatures my regex missed. Fixing those + the TC003, and checking the run-2 result.
**Run 2: 2031 (57.40s) — the ×2 is green.** Ruff 0. The mypy regex still missed — inspecting the actual signature shape.
The three multi-line defs need direct `-> None` on their closing line.
Still 8 — listing them directly to see what they actually are.
The 8 findings are the *params* and inner defs — annotating them all.
Down to 2 — checking lines 231 and 247.
My file is clean, but the ratchet is still 697 (2 above P121's 695). Checking production.py's new lines.
My E096 mirrors E095's two findings — but I can do better: annotate it cleanly and drop the unused ignore, returning to 695.
Ratchet back to **695** (zero findings on the sprint's lines), full suite 2031 twice. Now vitest + e2e ×2 with the §7a log discipline.
e2e 81/81 — but vitest shows 1 failed test, with zero web-source changes. Investigating.
920/920 on the re-run — the first run's single failure was flaky. One more run to confirm stability and capture the name if it recurs.
Vitest stable (920/920 ×2 after one flaky first run — reported honestly below). Now e2e run 2 + mobile-nav.
**e2e 81/81 ×2 · mobile-nav 17/17 (the 71st verdict).** Now the Docker gates + the corpus manifest bump (2031 / badge 3031) + the six surfaces.
Docker 14/14, but one corpus check failed — finding the missed surface.
The badge math: 2031+920+81 = **3032**, not 3031. Fixing the manifest + all surfaces.
Corpus green. Now the README milestone row (v0.8.7) + the screenshots.
Screenshots 1216-1223 pixel-verified. Now the full docs batch.
All gates green. Now the worklog entry + the session_264 final log, then the commit + push.
Now the final commit and push.
**PUSH SUCCEEDED — remote verified: `main @ 3895183 == local HEAD`** (clean fast-forward, both key copies shredded).
The Session 264 / P122 sprint is complete and pushed. Final report:

## Session 264 / P122 — the known database-role password — pushed to `main` @ `38951835`

**Push:** a clean fast-forward `0815fe6d..38951835` via the SSH wrapper (remote verified `refs/heads/main @ 3895183 == local HEAD`; both key copies — mine and the wrapper's temp file — shredded). The workspace survived with all processes (the eleventh consecutive session), so no rebuild was needed.

**The remediation — audit 1's M-05 (Medium), schema v1.2.23, TDD RED-first (+12 backend tests, 2019 → 2031):**

- **The finding:** "Known database-role password shipped in the schema and compose defaults … A deployment that loads the schema without rotating leaves the roles reachable by anyone who can reach port 5432." Verified live in four places: the schema §15 (both roles created `WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION'`), the compose's `:-CHANGE_ME_IN_PRODUCTION` fallback (the API side `:?`-required, the DB side falling back — the audit's exact drift), the orchestrator's placeholder mint into `.docker.env`, and no known-password boot guard (E095 checks only the superuser shape).
- **The fix, all four legs:** (1) §15 creates both roles **NOLOGIN** — the placeholder string is gone from the schema file — with a psql bootstrap seam (`--set=app_password=…`): absent variables leave the roles NOLOGIN (fail-closed — the deployment is unreachable, never open with a known password); (2) the compose password is `:?`-required; (3) the orchestrator mints a random; (4) the **`ledgersg.E096` production boot guard** (the E095 precedent): since PostgreSQL can't verify a SCRAM verifier in SQL (`pg_authid` is superuser-only), *attempting* the known password **is** the check — a successful login probe as the serving role fails the boot.
- **The dev-parity note:** this sandbox's own `ledgersg_app` runs on the placeholder — the documented, P80-gated dev convention, left intact; the schema/compose/orchestrator simply stop being its source.

**Your mobile-nav question:** working as expected — **17/17, the 71st consecutive verdict: NO TailwindCSS v4 bug** (the repo's v4 setup is CSS-first and clean; the historical "bug" was correct CSS per the validation report).

**Verification matrix (all green):** pytest **2031 ×2** (50.69s / 57.40s) · vitest **920/920** (one flaky first-run failure that never reproduced across two clean re-runs — reported honestly; zero web-source change) · tsc 0 · eslint 0 errors · ruff **0 tree-wide** · mypy **695≤823** (zero findings on the sprint's lines) · **e2e:full 81/81 ×2** (both first-run clean) · rls_smoke **13/13 as `ledgersg_app`** · corpus gate 4/4 (manifest 2031 / badge **3032**) · Docker static gates 14/14 · env sweep zero drift · screenshots **1216-1223** pixel-verified · schema gates: **v1.2.23** with 35/117 unchanged (role DDL only).

**Docs batch:** the P122 plan, CHANGELOG, the manifest + six surfaces, README row (v0.8.7), AGENTS/CLAUDE heads (CLAUDE 2.119.0), DEPLOYMENT (P122 preamble + §13 v1.2.23 rung with the fresh-host bootstrap step), API guide 3.56.0 (boot-time only — no endpoint change), both posters, the sandbox skill §8, the `.env.example` P122 re-verification entry, the worklog, and the session_264 log.

Report copies: [P122_SESSION_264_SUMMARY.md](/home/z/my-project/download/P122_SESSION_264_SUMMARY.md) · [REMEDIATION_PLAN_2026-12-07_P122.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-07_P122.md). The remediated codebase lives at https://github.com/nordeim/ledgersg (main @ `38951835`).

# LedgerSG Remediation Plan P90: The E2e Row-Scoping Hardening (the P89 Spec Family's Latent Order-Dependence, Reproduced Deterministically) + The Dead-Var/Scaffold-Drift Hygiene Batch + The Docs-Truth Batch

**Date:** 2026-12-04 (session 199/200)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-04_P89.md` (executed at `b1a05510`, pushed; `2a4f07f0` added the session_198 transcript — the P89 sprint log)
**Inputs validated this session (a fresh clone + the SURVIVING-DATA recovery path):** the P89 register (the SECURITY DEFINER read functions + the standing F-13 remainder) re-verified honest and unmotivated — AND the full-sprint audit re-run on the fresh tree surfaced four real, verified findings (below), none of them product-code: the e2e spec family carries a latent order-dependent flake (the exact failure mode the P89 session observed live in its own full-run), the e2e tree carries four dead vars (plus one cascade), the backend scaffold carries three ruff findings, and the docs carry one ungated stale count plus one recovery-doctrine gap. This sprint closes all four — the hygiene-hardening pass the repo's own doctrines (P69 no-dead-code, P74 e2e run-stability, the corpus-truth gate) each predict.

## 1. The findings (verified live, this session)

### Finding A — the e2e row-scoping defect class in `e2e/email-invitations.spec.ts` (the P89 session's own live observation, this session reproduced deterministically)

The P89 session log (`docs/session_199.md`, lines 107-115) documents the live full-run failure: *"62/63 — the revoked-token spec failed only in the full run… The `find((i) => i.id)` in my test grabs the FIRST pending invitation — not necessarily the right one."* The defect class, verified line-by-line on the current tree:

1. **Test 1 (the invite-unregistered row), line 130** — `await expect(table.getByText(/no account yet/i)).toBeVisible()` is an UNSCOPED single-match locator on a table that renders ONE row PER pending invitation. Any other outstanding invitation (a leftover from a failed earlier run — the P89 session itself hit exactly that, line 85 of its log: *"Two leftover 'Emailed' rows from failed earlier runs"*) makes Playwright strict mode fail: `resolved to 2 elements`. The sibling assertion at line 129 (`getByText(/emailed/i).first()`) tolerates the collision; line 130 does not.
2. **Test 3 (the revoked-token path), lines 230-232** — `rosterBody.pending_invitations.find((i) => i.id)?.id` grabs the FIRST pending invitation in the response array, not necessarily this test's own invitation (keyed by its `email`). With any other outstanding invitation present, the test withdraws the WRONG row — its own stays unrevoked, the claim with the emailed token then SUCCEEDS, and the expected typed-error alert never appears: an order-dependent false failure.
3. **Test 1, line 133** — `page.getByRole("button", { name: /^withdraw invitation$/i })` — the same first-row collision on the withdraw CTA (two emailed rows → two buttons → strict mode violation).

**The deterministic RED repro (validated this session on the P89 code):** seed ONE decoy invitation for a different unregistered email in the demo org (via the API), then run the spec file standalone — test 1 fails with the exact strict-mode violation (`getByText(/no account yet/i) resolved to 2 elements`), the same class the P89 session observed live. The e2e substrate-intolerance doctrine (P74's run-stability closure, P47's robust-to-accumulated-rows closure) is the repo's own precedent: the specs must be robust to whatever rows the substrate already carries.

### Finding B — the dead vars in the P88/P89 e2e tree (eslint: 4 warnings, 0 errors)

`npx eslint .` on the current tree (this session, verbatim):

- `e2e/members.spec.ts:126` — `orgId` assigned, never used (the invite-round-trip test does everything through the UI; the API org id is dead) — **plus its cascade**: `ownerToken` (line 125) becomes dead the moment `orgId` goes (its only consumer is the `defaultOrgId` call producing the dead binding).
- `e2e/members.spec.ts:169` — `context` destructured in the test signature, never used.
- `e2e/members.spec.ts:190` — `memberToken` assigned, never used (the member's UI login re-authenticates via `uiLogin`; the API token has no consumer).
- `e2e/email-invitations.spec.ts:169` — `emailField` assigned, never used (line 170 asserts on `page.getByLabel(...)` directly).

Zero errors — the gate passes — but this is the exact dead-binding class the P69 no-dead-exports/no-dead-symbols closure institutionalized for the src tree; the e2e tree should not carry the same cruft. The repo's whole-tree eslint gate prints 4 warnings on every run; the honest state is 0/0.

### Finding C — the backend scaffold ruff drift (3 findings)

`ruff check .` tree-wide on the current tree: `conftest.py` I001 (unsorted import block) + `manage.py` W293 ×2 (whitespace on blank lines). All cosmetic, all `--fix`-able, none in product code — the P89 gate convention ("ruff 0 on touched files") never touches these two scaffold files, so they drifted below the gate's floor. The honest state (P30's whole-tree posture) is 0 findings tree-wide.

### Finding D — docs drift: one stale count + one recovery-doctrine gap

1. **DEPLOYMENT.md §9, line 581** — `npm test  # 795 vitest tests (97 files, …)` — stale by four sprints (the current count: **845 tests, 101 files**). The corpus-truth gate pins §7's pytest count but NOT §9's vitest count — ungated staleness by construction (the gate's own blind spot, noted here for the record; the fix is the count itself, not a new gate pin — the P84 doctrine moves pins only at suite-count changes, and this sprint changes none).
2. **The sandbox-setup runbook's §9 recovery rows are destructive-only.** §2's path for a half-alive `pg/data` is `pg_ctl stop; rm -rf pg/data` — wiping a data dir that may hold BOTH LIVE DATABASES. This session's recycle hit the exact opposite shape (the P39-class empty-dir loss with FULLY SURVIVING data): PG refused to start on missing empty housekeeping subdirs (`pg_notify`, …, then `pg_logical/snapshots` at the end-of-recovery checkpoint), and the correct repair was to recreate the missing EMPTY directories and restart — recovering `ledgersg_dev` (45 tables/103 policies — the P89 state, Django framework tables included) + `test_ledgersg_dev` (39 tables) + both roles intact, zero data loss. The runbook should teach BOTH rows: the dir-loss-with-surviving-data shape (non-destructive) and the genuinely-stale-cluster shape (§2's destructive path).
3. The standing sprint docs batch — CLAUDE header, AGENTS status block, README P90 milestone row, the API guide addendum, both posters, the worklog, session_199/200, the `.env.example` re-verification — all pinned to the POST-P90 truth (suite counts UNCHANGED this sprint: pytest 1405 · vitest 845 · e2e 63 · badge 2313 — the manifest does not move; no suite-count change, no manifest bump, the P84 doctrine).

### Finding E — the standing register, re-verified honest

- **The SECURITY DEFINER read functions: still honestly unmotivated** (re-verified this session, the fourth consecutive sprint): every `audit.event_log` reference in the tree is an `AuditEventLog.emit` writer (the P65 definer path) plus model/test files; no API endpoint reads the audit log; all membership/roster reads are org-scoped RLS reads through the ORM. The P85-P89 rationale holds unchanged: read-function surface area with zero current consumers. **Registered, deliberately not built this sprint.**
- **The standing F-13 remainder** (git-lfs / archive-branch / skills-submodule): the third-rail class. **Registered, untouched.**

## 2. The plan (TDD, RED-first where a behavior changes)

### T1 — the row-scoping fix in `e2e/email-invitations.spec.ts` (RED-first with a live decoy)

The RED (the deterministic repro, executed BEFORE the fix): invite a decoy unregistered email (`p90-decoy-<ts>@example.com`) into the demo org via the API → run `email-invitations.spec.ts` standalone → test 1 fails with the strict-mode violation (the decoy row collides with the unscoped locators). Then:

1. **Test 1**: scope the row assertions to the row containing the test's OWN email — `const row = table.getByRole("row", { name: new RegExp(escapedEmail, "i") })`; assert `row.getByText(/no account yet/i)`, `row.getByText(/emailed/i)`, and scope the withdraw CTA (`row.getByRole("button", { name: /^withdraw invitation$/i })` + the dialog flow unchanged). The row-disappearance assertion (`table.getByText(email)` not visible) stays — it is already email-scoped.
2. **Test 3**: key the invitation by the test's email — extend the inline type to `pending_invitations: Array<{ id: string; email: string }>` and `find((i) => i.email === email)` (the serializer exposes `email` — verified in `EmailInvitationSerializer`; the roster envelope carries it — pinned by the P89 endpoint tests).
3. Remove the dead `emailField` binding (line 169 — Finding B's fourth var, same file, same edit).

**The GREEN**: re-run the spec standalone with the decoy STILL PRESENT — 3/3 (cruft-insensitivity proven live, the P74 doctrine) — then withdraw the decoy via the API (the substrate self-cleaning doctrine), then re-run standalone on a clean substrate — 3/3 again.

### T2 — the dead-var removal in `e2e/members.spec.ts`

Remove `ownerToken` + `orgId` (the round-trip test's API scaffolding — the test is fully UI-driven), `context` (the test signature drops to `async ({ page })`), `memberToken` (and its login-response extraction). Verified: `LoginResponse` and `apiLoginToken`/`defaultOrgId` keep their other consumers (the journey test at line 169 still uses them). **GREEN**: `npx eslint .` → **0 errors, 0 warnings**; `npx tsc --noEmit` → 0; `members.spec.ts` standalone → 4/4 (the removals are provably behavior-free — none of the dead vars feeds any assertion).

### T3 — the backend scaffold ruff fix

`ruff check --fix` on `conftest.py` + `manage.py` (the I001 import sort + the two W293 whitespace lines — purely cosmetic; the diff verified line-by-line). Then `ruff check .` tree-wide → **0 findings**. **The inertness proof**: the full pytest re-run POST-change (the standing POST-change gate, run ×2) — 1405P/0F/0S both runs, byte-identical behavior.

### T4 — the docs batch (the truth surfaces, all pinned to the POST-P90 state)

1. **DEPLOYMENT.md** — §9's stale count: `795 vitest tests (97 files)` → `845 vitest tests (101 files)`; §16's P90 revision entry (the insertion point: immediately after the P89 entry, before the P87 entry — the established appendix order), documenting the sprint's four finds + the gates + the surviving-data recovery path this session walked.
2. **The sandbox-setup runbook** (`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`) — §9's troubleshooting table gains the non-destructive PG recovery row (the P39-class dir-loss with surviving data: recreate the missing EMPTY housekeeping dirs — `pg_notify pg_serial pg_snapshots pg_stat_tmp pg_replslot pg_tblspc pg_twophase` + `pg_logical/snapshots` + `pg_logical/mappings` — then restart; verify the schema counts BEFORE any destructive decision); §8's readiness numbers stay at the P89 truth (unchanged this sprint).
3. **CLAUDE.md** — the governing header (2.88.0): the P90 status + the four finds + the gate matrix.
4. **AGENTS.md** — the P90 status block (the established top-insertion convention), closing with the P91 register.
5. **README.md** — the P90 milestone row (the established `#### P90 Sprint:` shape at the head of the milestone section) + the corpus note: counts unchanged (1405 · 845 · 63 · badge 2313 — no manifest movement, the P84 doctrine honored at a no-change sprint).
6. **API_CLI_Usage_Guide.md** — the 3.24.0 header + the P90 addendum: NO API-surface change this sprint (the honest statement — the spec-family hardening is test-tree-only); the e2e row-scoping contract note for future spec authors (the P74 doctrine's extension).
7. **Both posters** (`docs/ledgersg-poster_ds1.html` + `docs/ledgersg_poster_qw4.html`) — the counts surfaces (unchanged) + the sprint-note line (the e2e hardening + the hygiene pass), the established convention.
8. **worklog.md** — the P90 entry (the head insertion).
9. **docs/session_199.md** + **docs/session_200.md** — the session log pair (199 = this sprint's user-side transcript context; 200 = the sprint's own log, the established two-file convention at P88/P89).
10. **`.env.example`** — the sweep re-verification (zero drift, the 21st consecutive re-verification; no new keys this sprint — no code path reads a new env var).

### T5 — the screenshots (session 200 → 696-703)

The canonical pair: `node scripts/capture-screenshots-session.js 200` + `python3 scripts/verify-screenshots-session.py 200` — the 8 standing surfaces, numbered 696-703 (the P86 convention). The substrate compactor (`scripts/compact_demo_substrate.py`) runs FIRST (the captures assert the canonical state), and NO suite runs overlap the capture (the P89 lesson: the e2e re-created documents mid-capture).

### T6 — the final gates (the standing matrix, all POST-change)

pytest ×2 (1405P/0F/0S — unchanged) · vitest 845/845 (unchanged) · tsc 0 · **eslint 0/0 (the warning count closes: 4 → 0)** · **ruff tree-wide 0 (3 → 0)** · mypy 596/823 (the ratchet holds — no Python surface touched beyond cosmetic scaffold) · e2e:full 63/63 (unchanged) · mobile-nav 17/17 + translate (the TWENTY-SEVENTH consecutive sprint, no TailwindCSS v4 bug) · the corpus-truth gate 4/4 (no manifest movement) · the p83 probe 9/9 · the env sweep zero-drift · npm audit 0 + pip-audit 0 · the screenshots pixel-verified.

## 3. The validation of this plan against the codebase (performed before execution)

- Finding A verified line-by-line this session (`email-invitations.spec.ts` lines 130/133/230-232 on the current HEAD); the decoy-repro method validated by the P89 session's own live observation; the serializer's `email` field verified (`EmailInvitationSerializer` exposes it — the roster envelope carries `email`).
- Finding B verified verbatim (`npx eslint .` → exactly the 4 warnings listed, 0 errors); the cascade (`ownerToken`) verified by usage-walk.
- Finding C verified verbatim (`ruff check .` → exactly the 3 findings, all `--fix`-able, all cosmetic).
- Finding D verified: DEPLOYMENT §9 line 581 read on the current tree; the runbook's §9/§2 destructive-only recovery rows read; the non-destructive recovery path WALKED LIVE this session (both databases recovered intact — the counts above are the live evidence).
- Finding E re-verified: the audit-log reference walk (`grep` — all `.emit` writers), the register re-read.
- The baseline reproduced BEFORE any change (this session, on the fresh clone + surviving data): pytest **1405 ×2** · vitest **845/845 (101 files)** · tsc 0 · eslint 0E/4W · ruff 3 · mypy **596/823 OK** · env sweep **zero drift** · e2e:full in-flight at plan time (63/63 expected — the P89 gate; to be re-proven POST-change per the standing convention).

## 4. The open decisions (resolved here, per the sprint's standing authority)

1. **Scope discipline: no product-code changes this sprint.** The four findings are all test-tree/scaffold/docs; the SECURITY DEFINER register stays honestly unmotivated (Finding E). A hygiene sprint that touches zero product code is the honest shape for the audit's findings — not a manufactured product feature.
2. **The corpus manifest does NOT move** (no suite-count change — the P84 doctrine's exact no-change case). The six pinned surfaces stay valid as-is; the badge comment stays 2313.
3. **The DEPLOYMENT §9 count fix is a content fix, not a new gate pin** — pinning §9's vitest count would couple the gate to a surface the P84 gate intentionally left unpinned; the honest fix is the stale number itself.
4. **The row-scoping fix follows the P74 precedent** (scope locators to the row/column identity, never bare table-wide single-match) — not `.first()` suppression, which hides the collision instead of resolving it.

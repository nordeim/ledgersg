# LedgerSG Remediation Report P90: The E2e Row-Scoping Hardening + The Dead-Var/Scaffold/Docs-Truth Hygiene Batch

**Date:** 2026-12-04 (session 199/200)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-04_P90.md` (validated against the codebase before execution — all four findings verified live, the RED reproduced deterministically)
**Prior:** the P89 report (`docs/REMEDIATION_2026-12-04_P89_REPORT.md`, executed at `b1a05510`, pushed)

## 0. The environment (the SURVIVING-DATA recovery path — the sprint's own live walk)

The sandbox recycle wiped the repo tree, the venv, node_modules and the Redis build, but the PG data directory survived in the P39-class half-alive shape (the empty housekeeping subdirs lost). The **non-destructive repair** — recreate the missing EMPTY dirs (`pg_notify`, `pg_serial`, `pg_snapshots`, `pg_stat_tmp`, `pg_replslot`, `pg_tblspc`, `pg_twophase`, `pg_logical/snapshots`, `pg_logical/mappings`, …), remove the stale `postmaster.pid`, restart and let WAL recovery finish — recovered **both live databases intact**: `ledgersg_dev` at the full P89 state (45 tables / 103 policies, the Django framework tables included), `test_ledgersg_dev` (39 tables), both roles — **zero data loss, no schema reload**. The rest of the stack rebuilt per DEPLOYMENT §2-§11 (Redis 7.2.5 from source, the backend venv, node_modules, chromium-1208 matching `@playwright/test` 1.58.2). This recovery path is now the sandbox runbook's §9 row (T4 below) — the genuine gap this session found in its own setup doctrine.

**The baseline (reproduced BEFORE any change, this session, on the fresh clone):** pytest **1405P/0F/0S ×2** (91.4s + 74.1s) · vitest **845/845 (101 files)** · e2e:full **63/63 (4.7m)** · tsc **0** · eslint **0 errors / 4 warnings** (the finding) · ruff **3 findings** (the finding) · mypy **596/823 OK** (the ratchet holds) · the p83 probe **9/9** · the env sweep **zero drift** — no live defect in the product code; the audit's four finds were all in the test/scaffold/docs trees.

## 1. T1 — the e2e row-scoping hardening (RED-first, the headline) — GREEN

**The RED (deterministic, before the fix):** a decoy invitation seeded for `p90-decoy-<ts>@example.com` in the demo org via the API (the dispatch's discriminated 201 payload confirmed live), then `email-invitations.spec.ts` standalone: test 1 failed with **exactly the P89 session's observed failure mode** — `Error: strict mode violation: getByRole('table', { name: /organisation members/i }).getByText(/no account yet/i) resolved to 2 elements` (the decoy's row + the test's own row). The latent hazards fixed:

- **Test 1** (the invite-unregistered row): the unscoped single-match assertions (`getByText(/emailed/i).first()` tolerated the collision; the unsuppressed `getByText(/no account yet/i)` did not) and the unscoped withdraw CTA (two emailed rows → two `Withdraw invitation` buttons → the same strict-mode class).
- **Test 3** (the revoked-token path): the first-row grab `pending_invitations.find((i) => i.id)` — with any other outstanding invitation present (the P89 full-run case), the test withdraws the WRONG invitation; its own stays unrevoked, the claim with the emailed token then SUCCEEDS, and the expected typed-error alert never appears.

**The fix (per the P74/P47 run-stability doctrine, made structural):** every row assertion scoped to the row carrying the test's OWN email — `const row = table.getByRole("row", { name: new RegExp(escapedEmail, "i") })` with `row.getByText(/emailed/i)`, `row.getByText(/no account yet/i)`, `row.getByRole("button", { name: /^withdraw invitation$/i })` — and the API-side invitation find keyed by the invitation's own field: `find((i) => i.email === email)` (the `EmailInvitationSerializer` exposes `email` — verified live in `apps/core/serializers/organisation.py:455-468`, and the invite POST's discriminated payload carried it in the decoy probe). Never `.first()` suppression; never the first-element grab.

**The GREEN:** the spec re-run with the decoy STILL PRESENT — **3/3** (cruft-insensitivity proven live). Then the cleanup (the substrate self-cleaning doctrine): the decoy withdrawn via the API — together with a `p89-ghost-…` leftover from the failed RED run itself (the exact failed-earlier-run class the fix guards against; `pending_invitations` verified `[]` after) — and a final clean-substrate run: **3/3** again.

## 2. T2 — the dead-var closure in `e2e/members.spec.ts` — GREEN

The four eslint warnings (the P88/P89 e2e tree's dead bindings) removed: `orgId` (the round-trip test's unused API scaffolding) **plus its cascade `ownerToken`** (whose only consumer was the `defaultOrgId` call producing the dead `orgId`), `context` (the test signature drops to `async ({ page })`), `memberToken` (its login-response extraction removed with it — the member's UI journey re-authenticates via `uiLogin`), and `emailField` in `email-invitations.spec.ts` (removed within T1's file edit). Verified: `LoginResponse`, `apiLoginToken` and `defaultOrgId` keep their other consumers (the journey test). **The GREEN: `npx eslint .` → 0 errors 0 warnings (4 → 0); `npx tsc --noEmit` → 0; `members.spec.ts` standalone → 4/4** — the removals provably behavior-free (none of the dead vars fed any assertion).

## 3. T3 — the backend scaffold ruff drift — GREEN

`ruff check --fix` on `conftest.py` (I001 — the import block sort: `import pytest`/`from decimal import Decimal` → the stdlib/third-party ordering) + `manage.py` (W293 ×2 — whitespace on two blank lines). The diff verified line-by-line: purely cosmetic, zero behavior surface. **The GREEN: `ruff check .` tree-wide → 0 findings (3 → 0)** — the P30 whole-tree posture restored; the scaffold files sat below the touched-files gate's floor since their authoring. **The inertness proof: the full POST-change pytest ×2 — 1405P/0F/0S both runs.**

## 4. T4 — the docs-truth batch — DONE

- **DEPLOYMENT.md**: §9's stale count `795 vitest tests (97 files)` → the live **845 (101 files)** (the corpus gate pins §7, not §9 — the ungated staleness was the blind spot; the count fixed, no new pin per the P84 doctrine at a no-change sprint); §16's P90 revision entry (inserted after the P89 entry, the established appendix order) documenting the four finds, the surviving-data recovery path, the gates, and the P91 register.
- **The sandbox-setup runbook** (`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`): §9's troubleshooting table gains **two rows** — (1) the **non-destructive PG recovery** (the P39-class half-alive `pg/data`: the symptom chain `pg_notify` → `pg_logical/snapshots` at the end-of-recovery checkpoint, the repair command, the verify-before-destructive-decision doctrine, and the rule that §2's `rm -rf pg/data` is for the genuinely-stale cluster only); (2) the **e2e row-scoping convention** for future spec authors (the symptom, the cause, the scoped-locator pattern).
- **CLAUDE.md**: the governing header — 2.88.0, the P90 status (the four finds + the environment path + the gate matrix + the P91 register), the P89 status demoted to `(prior)`.
- **AGENTS.md**: the P90 status block (the top-insertion convention) — the same content, closing with the P91 register.
- **README.md**: the P90 milestone row (the `#### 🎉 P90 Sprint:` shape at the head of the Latest Milestone section) — the environment path, the four P90-M items, the gate, the corpus note (the manifest does NOT move).
- **API_CLI_Usage_Guide.md**: 3.24.0 header + the P90 addendum — the honest statement (**NO API-surface change this sprint**) + the row-scoped-assertion contract note for spec authors (the pattern block, the deterministic repro reference).
- **Both posters**: `ledgersg-poster_ds1.html` (the P90 comment line, the counts unchanged) + `ledgersg_poster_qw4.html` (`tests passing · P90`, `90 remediation sprints`, the membership card's P90 hardening note).
- **worklog.md**: the P90 entry (the head insertion).
- **`.env.example`**: the sweep re-verification — **zero drift** (backend: 19 config reads / 20 template keys / 0 missing; web: 1 read / 2 keys / 0 missing); no new keys this sprint (no code path reads a new env var) — the 21st consecutive re-verification recorded.

## 5. The standing register (re-verified honest, the fifth consecutive sprint)

- **The SECURITY DEFINER read functions: still honestly unmotivated.** The reference walk re-run this session: every `audit.event_log` reference in the tree is an `AuditEventLog.emit` writer (the P65 definer path) plus model/test files; no API endpoint reads the audit log; all membership/roster reads are org-scoped RLS reads through the ORM. The P85-P89 rationale holds unchanged.
- **The standing F-13 remainder** (git-lfs / archive-branch / skills-submodule): the third-rail class. Untouched.

## 6. The gate (all POST-change, all green)

| Gate | Result |
| --- | --- |
| pytest (POST-change ×2) | **1405P/0F/0S ×2** (38.7s + 67.7s — unchanged; the scaffold fix inert) |
| vitest | **845/845 (101 files)** (unchanged) |
| e2e:full | **63/63** (6.1m — unchanged; 15 always-green + 48 backend-gated) |
| tsc | **0 errors** |
| eslint | **0 errors / 0 warnings** (4 warnings → 0 — the closure) |
| ruff | **0 tree-wide** (3 → 0 — the closure) |
| mypy | **596/823** (the ratchet holds; no Python surface touched beyond cosmetic scaffold) |
| mobile-nav | **17/17** + translate re-proven POST-change — the TWENTY-SEVENTH consecutive sprint, **no TailwindCSS v4 bug** |
| corpus-truth | **4/4** — the manifest does NOT move (no suite-count change: 1405 · 845 · 63 = 15+48 · badge 2313, the P84 doctrine's exact no-change case) |
| p83 probe | **9/9 PASS** |
| env sweep | **zero drift** (no new keys) |
| npm audit / pip-audit | **0 / 0** |
| screenshots | **8 (704-711) pixel-verified** via the canonical pair (the substrate compactor run first; no suite overlapped the capture) |

## 7. The P91 register

The SECURITY DEFINER read functions (still honestly unmotivated — re-verified for the fifth consecutive sprint; the motivating consumer that would justify them remains unbuilt) + the standing F-13 remainder (git-lfs / the archive-branch / the skills-submodule — the third-rail class). The register is documented in AGENTS.md's P90 status block, CLAUDE.md's header, DEPLOYMENT.md's §16 P90 entry, and the worklog — ready for the next sprint's plan.

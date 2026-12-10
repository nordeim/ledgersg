# Session 355 — P173 — the gst_payment sid-seam repair + the TTL-ADR completion + the invariants typing slice

The full task chain (the owner's cycle prompt): the workspace refresh
(the pull brought the owner's `0a9d6f09` — the raw session_354 log
upload, doc-only), the docs review, the environment legs (all four
survived between sessions — the health endpoint green on arrival),
the codebase audit with the repo's own skills, the mobile-nav
verdict, the vitest/playwright verification, the two audit reports
validated against the live tree, the remediation plan, the TDD
execution, the screenshots, the `.env.example` verification, the
DEPLOYMENT/API-guide/poster/SKILL/Docker batch, and the commit +
push.

## The state at start (validated, not assumed)

- `git log`: `0a9d6f09` (the owner's raw session_354 log, +95 lines,
  one file — verified doc-only) over the pushed P172 `e9fe5e6e`.
- The environment: PG 17 rootless + Redis + the backend runserver +
  the web dev server ALL still live (the sandbox survived with its
  processes; the §4b role-password seam applied — the first full
  pytest ran clean, no re-bootstrap needed).
- The tests/ tree re-measured: **4333 raw / 281 files** (the P171-loss
  remainder + the two P172 test files) — the forward register's head.

## The baselines (all green, the standing matrix)

pytest **2940/2940** · vitest **1075/1075 (138 files)** · e2e:full
**86 (85 + 1 documented fail-soft skip)** · tsc 0 · eslint 0E ·
ruff 0 both gates · mypy ratchet **0/0** · env sweep zero drift ·
mobile-nav **17/17 (verdict #139: NO TailwindCSS v4 bug)** + the
translate probe PROBE PASS. (One operational note: a background
`nohup`-launched vitest run dies silently ~3 minutes in on this
sandbox — foreground runs are stable at ~197 s; the SKILL's new
§8a-quarterlies carries the lesson.)

## The audit reports (re-validated finding-by-finding)

**Report 1**: 4/4 High closed or sub-item-deferred; 10/12 Medium
closed (M-06/M-08 partial — the registered product/schema decisions);
10/10 Low closed (P172's M-01 + L-02 verified genuinely closed in
the code). **Report 2**: all High closed or ADR-deferred; 7/7 Medium;
L-01 **PARTIAL** — the P172 ADR existed but its own residuals never
landed (no in-code pointers, no docs-index/census registration, a
wrong test-file citation). **Report 3**: closed at HEAD.

**The validation's own live find (this cycle's Leg A):** the
`gst_payment` step-up seam threads no sid — `pay_return`'s gate call
omitted the `sid=` its own template (`file_return`) threads, so the
P149 lineage gate refused EVERY MFA-enabled caller (fail-closed but
the happy path unreachable; the web pay flow had no typed-403 branch
at all). Verified live at every site before planning.

## The sprint (the plan's legs, TDD RED-first)

- **Leg A — the sid-seam repair:** the backend rows RED first (the
  fresh-bound window opens the seam; the view threads the callers'
  sid; the foreign-lineage arms stay refused at both levels; the
  source pins) → `pay_return` gains `actor_sid` + the view sources
  `mfa_service.actor_sid(request)`. The web half: the pay dialog's
  typed 403 renders the `StepUpPrompt` — the dialog YIELDS (the live
  catch: the first wiring left the dialog overlay blocking the
  prompt's inputs) — and the verified retry re-fires the same
  mutation with the captured payload (+3 vitest rows).
- **Leg B — the TTL-ADR completion:** the in-code pointers at
  `docs/ADR-P172-TTL-doctrine.md`; the ADR registered in the docs
  index + the census `LIVE_DOCS` set; the ADR's citation corrected.
- **Leg C — the I-01 residuals:** the PAD/AGENTS/README "PostgreSQL
  16" diagram labels → 17 (+ the README prerequisite's floor line).
- **Leg D — the invariants typing slice (the P171 Leg B re-run):**
  the family's top-8 files (p109 67 · p106 42 · p148 38 · p119 35 ·
  p129 31 · tieout 30 · p111 28 · p108 28), each triple-gated (mypy
  → 0, ruff → clean, the file's pytest selection green) — **536 →
  237, the family suite 222/222**; the rebuilt annotator +
  post-pass ride `scripts/` (the P171 originals were lost).

## The verification matrix (final, all green)

pytest **2946/2946 (+6)** · vitest **1078/1078 (+3)** · e2e:full
**86** · tsc 0 · eslint 0E · ruff 0 both gates + the scripts profile
· mypy ratchet **0/0** · rls_smoke **13/13** · mobile-nav **17/17
(verdict #139, re-verified POST-change)** + translate PROBE PASS ·
env sweep zero drift · corpus + census + Docker gates green (badge
4101 → **4110**; the manifest + the six surfaces + the AGENTS twin
moved in-commit — the p159 gate caught the AGENTS twin live, the
bump script extended). NO schema rung — **v1.2.44 HOLDS, the census
UNCHANGED at 39/129/34**.

## The deliverables

The plan ([REMEDIATION_PLAN_2026-12-10_P173.md]) · CHANGELOG 3.99.6 ·
DEPLOYMENT §16 P173 row · the API guide's P149 addendum note + the
version header (a behavior repair, no surface change) · the
PAD/AGENTS/README PG-17 labels + the corpus surfaces · the poster
P173 alignment · the sandbox SKILL §8 + §8a-quarterlies (the
re-validation doctrine, the background-vitest trap, the tree
measurement, the AGENTS-twin bump lesson) · the session_355
screenshot set (1880–1888, 9/9 md5-unique, pixel-verified) · the
`.env.example` trio re-verified (zero drift) · the Docker static
gates re-validated (both stacks reviewed — the owner's `158cd31c`
batch stands; no rewrite warranted this cycle) · the worklog entry +
this log.

## The push

Via the wrapper (`docs/ssh_git_wrapper_v3.py`) with the owner's key
through the paramiko shim (`/home/z/my-project/bin/ssh`, the
runbook's Appendix A form): the dry-run first, the push to main,
the remote-ref verification, the key shred. No new branch — main
only, per the mandate.

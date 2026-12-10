# Session 363 — P177: the reminder-recipient RLS repair + the enrolment-prompt five-surface batch + the lister-default footgun rung

**2026-12-11 · base `4b780237` (the owner's session_362 raw-log over the pushed P176 `260304c3`) · schema rung v1.2.46 FUNCTION-ONLY — the census UNCHANGED at 39/129/34 · plan: `docs/REMEDIATION_PLAN_2026-12-11_P177.md`**

## The mandate and the state at start

The owner's full cycle chain (refresh → docs → env → audit → mobile-nav →
vitest/playwright verification → the two audit reports validated → the
remediation plan → TDD execution → screenshots → .env.example → the
docs/Docker batch → worklog → commit + push). `git pull` brought the
owner's doc-only commit: `docs/session_362.md` (the raw P176 log — the
session numbering: this session's polished log is 363).

The environment survived between sessions (PG 17 rootless + Redis +
the backend :8000 + the app-role rls server :8001 + the web dev server
:3000 all live; the live DBs at v1.2.45 with the NINE beat rows seeded
— the P176 reminder row among them, verified live). The mandated
core-docs review ran as two parallel condensed-briefing passes
(AGENTS/CLAUDE + README/PAD/SKILL). The baseline gates re-run green
BEFORE any change: pytest 2991/2991 (×2 consecutive — 122 s and
104 s) · vitest 1107/1107 (foreground, 203 s; the first background
attempt died mid-run — the known background-Node death) · tsc 0 ·
eslint 0E (3 documented warnings) · ruff 0 all three gates · mypy
ratchet 0/0 · rls_smoke 13/13 · mobile-nav **17/17 — verdict #145: NO
TailwindCSS v4 bug** + translate PROBE PASS · env sweep zero drift ·
the typing remainder re-measured (`mypy tests` → 4045/275).

## The audit re-validation — the FIFTH live-find cycle

Both 2026-12-09 reports re-validated finding-by-finding at the live
tree: report 1 = 25 CLOSED (H-03's statutory pair landed at P176,
re-verified) · 3 PARTIAL (M-04 accepted-design, M-06 scope-half,
M-08 residuals — Box 13 still document-derived, verified open) · 1
N-A; report 2 = 16 CLOSED · I-04 re-opened to PARTIAL (the closure
was honest in dev/pytest; the app-role deployment shape is this
cycle's live find — Leg A re-closes it) · 1 PARTIAL (H-02
ADR-deferred) · 1 OPEN registered product decision (I-05) · 2 N-A.

- **F-1 (HIGH, the live find — CONFIRMED BY EXECUTION): the P176
  filing-due reminder flow's recipient query is RLS-blind under the
  app-role serving role — the I-04 flow was dead-on-arrival in the
  contained stack.** The service queried the milestone returns INSIDE
  the per-org `tenant_context` window but called
  `_filing_capable_emails(org_id)` OUTSIDE it: `set_config(..., true)`
  is transaction-scoped, the GUC reverts when the with-block commits,
  and the `core.user_organisation` SELECT policy admits ZERO rows
  under the NULL GUC pair. Under the compose stack's
  `DB_USER=ledgersg_app`, every org answered "no filing-capable
  member" — the sweep sent NOTHING, every day, forever. The probe
  (the two-connection shape): app-role with no GUC → **0 recipients**;
  the same query inside the window → **1 recipient**. The pytest
  superuser connection was the blind spot (the exact P174 class, in
  the P176 code's own blast radius). The sibling sweeps keep ALL
  their RLS-bound reads inside the window — the P176 service
  diverged from the house pattern it cited.
- **F-2 (MEDIUM, the registered forward item #5): the
  `mfa_enrolment_required` refusal had no persistent surface on any
  step-up-gated dashboard surface** — the P176 Alert-gate comment
  claimed "the prompt... ARE the feedback for those codes", but no
  enrolment prompt rendered anywhere except the login page. The only
  feedback was the transient generic toast.
- **F-4 (the registered footgun, four cycles of proof): the
  `list_organisation_ids` `p_active_only DEFAULT TRUE` default** —
  P174 introduced it, P175 routed around it, P176 remembered FALSE;
  the default itself was the defect.
- **F-5 (LOW): the reminder template's dead `user_name` variable**
  (always "Hello there" — one email goes to many recipients).

## The sprint (TDD RED-first)

- **Leg A — the reminder-recipient RLS repair.** RED 4 rows (the
  two-connection blindness+seam pair; the source-order gate rows —
  the honest discriminating pin under the superuser connection; the
  greeting row) → GREEN: both RLS-bound reads ride the SAME tenant
  window (the breach-clock sweep's own shape; the recipient read
  stays lazy, the short-circuit preserved); the template greets the
  honest `Hello,`.
- **Leg B — the enrolment-prompt five-surface batch.** RED 11 vitest
  rows → GREEN: the shared `EnrolmentRequiredPanel` (the login-page
  P157 copy class — the enrolment-window story + the manager-rescue
  remedy, deliberately NO code input: the member has no factor)
  rendered by the five hosts (receive/make payment incl. the
  acknowledge-retry path, the reports file/pay flows, the audit-log
  export, the members role-change) + the five hooks' toast skips
  gain the enrolment code (the panel IS the feedback).
- **Leg C — the lister-default footgun rung (schema v1.2.46
  FUNCTION-ONLY).** RED 5 rows → GREEN: `p_active_only` defaults
  FALSE (the all-orgs statutory semantics — the SAFE failure
  direction: a forgotten argument over-includes a deactivated org's
  sweep, never the silently-dead statutory alert); every call site
  passes its argument explicitly (the inertness pin); the rung
  applied live to BOTH DBs via the §13 ladder (as the SUPERUSER);
  the version-pin family re-pinned in-step (79 tokens); the P174
  bare-call live-DB pair re-pinned to the new default contract.

## The verification matrix (all green)

pytest **3000/3000 (+9; three consecutive clean runs — 151 s, 86 s,
85 s)** · vitest **1118/1118 (+11, foreground, two runs)** ·
**e2e:full 86/86 PASSED (6.1 m, the live runner; the daemonized
backend with the fresh /tmp/backend.log — the P176 lesson held)** ·
tsc 0 · eslint 0E (3 pre-existing warnings) · ruff 0 all three gates
(**the mechanical gate caught the new test file's SIM117 LIVE —
fixed in-commit; the bare gate caught the F401**) · mypy ratchet
**0/0** · rls_smoke **13/13** (the app-role server on :8001) ·
mobile-nav **17/17 — verdict #146: NO TailwindCSS v4 bug
(re-verified PRE- and POST-change)** + translate PROBE PASS · env
sweep zero drift (no new env keys) · corpus + census + Docker gates
green (badge 4184 → **4204**; the manifest + the six surfaces + the
AGENTS twin moved in-commit; the census UNCHANGED at 39/129/34 —
the rung is FUNCTION-ONLY, never table DDL; the docker static gates
+ the cross-cluster coherence + the repin `--check` all green).

The live catches this session (the honest record): the ruff
mechanical gate caught the new test file's nested-with (SIM117) and
the bare gate caught the unused pytest import (F401) — both fixed
in-commit before the push. The P91 doc-drift gate caught the missing
DEPLOYMENT §13 rung row (added). The first vitest run's transient
"Errors 1" line (an unhandled rejection) did not recur on the
re-run — recorded, not suppressed. The background vitest death
recurred at the baseline (re-run foreground per the SKILL doctrine).

## The deliverables batch

The plan · CHANGELOG 3.99.10 · DEPLOYMENT §13's v1.2.46 rung row +
the §16 P177 row + the §7 expected counts · the API guide's P177
addendum (**NO API surface change** — the guide stays 3.94.0) · the
poster P177 alignment (the 4,204 headline + the provenance rows) ·
the sandbox SKILL §8 counts (3000/1118) + the §8a-duodecies lessons
(five: the tenant-window lesson — the GUC dies at the commit; the
comment-as-contract audit; the default-flip closure; the repin
ordering; the lint-gate catches) · the session_363 screenshot set
(2008-2016, 9/9 md5-unique, pixel-verified —
`scripts/verify-screenshots-p177.py` +
`scripts/capture-screenshots-session363.js`) · the `.env.example`
trio re-verified (sweep zero drift) · the corpus bump script
(`scripts/bump_status_corpus_p177.py`) · the repin script
(`scripts/p177_repin_version_family.py`) · the docker README's
version label · this log + the worklog entry.

## Forward (registered, not executed)

The tests-tree typing remainder (**4045/275** by this session's
re-measurement — grown with the P176 suites) · M-06's seam extension
(a product ADR each) · M-08's remaining legs (Box 13 GL sourcing +
the DB CHECK — a schema rung; the F-4 footgun is now closed) · F-7
(the sid-less WebAuthn finish's asymmetry — a polish row) · the
reminder flow's own product increments (per-return preferences; a
digest shape) · the standing product decisions (the OVR catalogue +
myTax ADR-P154 reopen conditions).

# Remediation Plan — P104: the admin-unlock + breach-log + re-send + Docker-ops batch

> **Date:** 2026-12-06 · **Sprint:** P104 · **Session:** 228-follow-on
> **Source register:** the P103 report's forward register (docs/
> REMEDIATION_2026-12-06_P103_REPORT.md §5) — the admin unlock console,
> the web re-send surface, the breach-notification surface (operator
> runbook territory), M-01, L-01 (the daemon-gated class), MFA
> (long-term), F-13 — plus this session's operator instruction: the
> Docker container deployment improvement for the backend services
> (PostgreSQL + the dev databases, Redis, the backend API) as a fully
> contained AI-agent-consumable environment.
>
> **M-01 verified CLOSED this session (P96, re-read live):** the
> forward register's M-01 entry was stale — `config/settings/base.py`
> already carries `SECRET_KEY = config("SECRET_KEY")` with NO default
> (P96), dev/testing set their own labelled throwaways, production/
> service reject weak keys (H-06 gates), and
> `tests/security/test_settings_hygiene_p96.py` pins the whole contract
> (no `django-insecure-change-in-production` literal; no `default`
> kwarg). Zero code change — the register is corrected in this plan.
> **L-01's digest pin is likewise already landed** (P95: the Dockerfile,
> postgres:16-alpine and redis:7-alpine all carry `@sha256:` digests in
> `docker-compose.yml`/`Dockerfile`); the LIVE build proof needs the
> daemon this sandbox lacks — re-registered forward, honestly.
>
> **Baseline reproduced before any change:** backend **1642P/0F/0S**
> (`pytest --reuse-db --no-migrations`, 44.58s — the ×2 confirmation
> run launched alongside the plan) · vitest **877** (in flight, the
> P103-pinned count) · the dev stack live (PG 17 :5432 rootless at
> v1.2.12 — 34 domain objects / 113 policies probed live, Redis :6379,
> the 8000 dev server, web :3000) · `git pull` clean (HEAD `bcf48af1`
> — the upstream session_228 log).

## 0. The findings, validated live (the pre-execution audit)

**A — the admin unlock console (Open, Verified by grep + read).** The
P101 lockout stamps `failed_login_attempts` + `locked_until` on
`core.app_user` and the login gate consults them; the ONLY unlock path
is the 15-minute expiry. No unlock code path exists (grep over
apps/core: zero `unlock` hits outside banking's row-lock idiom), no
admin surface, no audit word. An operator watching a locked-out user
(5 wrong passwords) waits out the timer with no recourse — the
P101-era gap the forward register names. The roster's
`MembershipSerializer` carries no lock state, so the web roster cannot
even SHOW a locked member.

**B — the breach-notification surface (Open, Verified by grep).**
PDPA 2020 Part 6A (ss 26A–26B): a data-intermediary/organisation must
assess a suspected breach, keep the assessment even when it concludes
"not notifiable", and notify PDPC (significant-scale ≥ 500 individuals
or significant-harm classes) and the affected individuals (harm
classes). grep over the backend: **zero `breach` hits** — no table, no
service, no endpoint. The P102 PDPA batch (consent/DNC/export/erase/
masking/matrix) closed every M-03 item except this one; audit report 2
names it PDPA-03 "Retention limitation / **breach readiness**" and the
P103 register carried it forward. What is needed is the RECORD surface
(the operator-runbook class): a log a DPO-operator writes into when a
suspected breach occurs, tracking the assessment decision and the two
notification duties — NOT automated detection (the platform cannot
detect its tenants' breaches).

**C — the web re-send surface (half-built, Verified by read).** The
backend side is complete: `POST /api/v1/auth/verify-email/`
(`verify_email_request_view`, always-calm, 5/hour/IP) exists since
P101. The web side does not exist: the verify-email landing page's
failed state tells the user to "Sign in and request one from your
profile" — **a false affordance** (the profile/settings surface has no
re-send control; grep over src/: zero `verifyEmail` call sites besides
the confirm POST). The page the user actually lands on (with a dead/
expired link in hand) is the natural surface for the calm re-send form.

**D — the Docker ops batch (operator instruction).** The compose stack
is already the P98 shape (5 services: db/redis/api/celery/beat;
digest-pinned images; least-privilege serving role; loopback-bound
infrastructure ports; both dev databases through the initdb hooks) and
`check_docker_health.py` already walks all five containers + the HTTP
contract + the both-databases doctrine. The gap for the
**AI-agent-consumable** purpose (this session's instruction): the
orchestrator (`backend_api_service_docker.sh`) has `up/down/reinit/db/
seed/manage/version/restart/status/logs/health/smoke` — but NO
container-side test entry (`test`: the contained suite the stack
exists to serve — the 02-test-db.sh test database has no consumer
entry point through the orchestrator) and NO interactive entry
(`shell`: the agent's exec path into the api container). Both are
small, self-contained, statically verifiable additions (the existing
stack gates pin the command roster — they move with the additions).

**F — the standing re-verifications (each session's carry):**
mobile-nav (the 42nd consecutive TailwindCSS-v4 verdict — the code
read this session confirms the P23 fix stands:
`transition-[transform,translate,visibility]` on the drawer), the
vitest/playwright config review (both configs live and pinned — the
"add vitest and playwright suites" instruction landed in P101 and has
run since; this sprint re-proves the counts), the corpus manifest, the
poster/skill/docs alignment batch.

## 1. The work items (TDD, RED-first)

### P104-A (the admin unlock console)

- **A1 — the service seam.** `apps/core/services/auth_service.py`
  gains `unlock_member_account(org_id, membership_id, actor_user)`:
  the membership is fetched RLS-scoped (the org's roster), the target
  user's `locked_until` is cleared + `failed_login_attempts` reset to
  0 (a lock EXPIRED or LIVE is cleared either way — idempotent-calm),
  the `ACCOUNT_UNLOCKED` audit row lands on the app_user-shape
  (entity `core.app_user`, the P101 emission precedent), and the
  response carries the before/after state. The actor must hold
  `can_manage_users` (the roster's own gate) — and the actor may not
  unlock THEMSELVES through this surface (the lockout is the
  credential-stuffing defense; self-unlock through an authenticated
  session is a lower bar than the login gate by design — the typed
  `self_unlock_refused`).
- **A2 — the API surface.** `POST /orgs/{org_id}/members/
  {membership_id}/unlock/` (MemberUnlockView — IsOrgMember +
  CanManageUsers, the roster's own gating precedent; a typed
  `membership_not_found` 404). The `MembershipSerializer` gains the
  read-only `user_locked` (+ `user_locked_until`) fields so the
  roster surface can SHOW the state (the unlock affordance must be
  state-derived, never decorative).
- **A3 — the web surface.** The settings members card: the roster row
  renders the Locked badge (from `user_locked`) and — for
  can-manage-users actors — the Unlock button (confirm dialog with
  the honest copy: the lock is the credential-stuffing defense),
  posting through the new endpoint. Vitest pins the badge + the
  gated affordance + the calm copy.

### P104-B (the breach-notification log — the PDPA s26 record surface)

- **B1 — the table.** `core.pdpa_breach_log` (schema v1.2.13, the
  consent_record precedent verbatim — §21-position CREATE IF NOT
  EXISTS + the §17b-pattern RLS four policies):
  `org_id` (FK organisation), `reported_by_id` (FK app_user — the
  DPO-operator writing the record), `discovered_at` (timestamptz,
  NOT NULL — s26's clock starts at discovery), `breach_class`
  (CHECK: UNAUTHORISED_ACCESS/UNAUTHORISED_DISCLOSURE/LOSS/
  ALTERATION/DESTRUCTION — the s26A classes), `affected_count`
  (int, NOT NULL, CHECK ≥ 0 — the significant-scale ≥ 500 test),
  `description` (text, NOT NULL — what happened, minimised),
  `containment_action` (text — what was done), `assessment_outcome`
  (CHECK: NULL/NOT_NOTIFIABLE/NOTIFIABLE_PDPC/NOTIFIABLE_PDPC_INDIVIDUALS
  — the s26B decision, NULL while the assessment is open),
  `pdpc_notified_at` + `individuals_notified_at` (timestamptz, the
  two duty stamps), `status` (CHECK: OPEN/ASSESSED/CLOSED — the
  record lifecycle), the created_at/updated_at pair + the
  updated_at trigger. **No auto-magic:** the platform records the
  operator's assessment — it does not detect breaches (the honest
  scope; the detection class is a tenant-side process).
- **B2 — the service + audit words.**
  `apps/core/services/breach_log_service.py`: `log_breach` (the
  OPEN record mint — `PDPA_BREACH_LOGGED` on the row's own org-
  bearing entity) + `assess_breach` (the outcome + the two duty
  stamps — idempotent-calm re-assessment, a CHANGED outcome
  supersedes and re-audits `PDPA_BREACH_UPDATED`) + `list_breaches`
  (the org-scoped read, newest-first, paginated the roster
  precedent). The two words ride the §9 CHECK + the re-add block +
  the auth-shape list stays untouched (the emission is on the
  breach row itself, the entity whitelist gains
  `('core', 'pdpa_breach_log')`).
- **B3 — the API surface.** `POST /orgs/{org_id}/pdpa/breach-log/`
  (BreachLogListCreateView — the PDPA module's own
  can_manage_data-gating precedent: the DPO-operator write surface,
  `IsOrgMember` + the manage-org flag) + `GET` (the list read —
  `IsOrgMember`) + `PATCH /orgs/{org_id}/pdpa/breach-log/{id}/`
  (the assessment update). The web surface is deliberately NOT built
  this sprint: the log is the operator/API console (the P103
  ack-ingest precedent — pytest-pinned, agent-consumable); the DPO
  web console is registered forward.

### P104-C (the web re-send surface — the false affordance retired)

- The verify-email landing's failed state replaces the false "Sign
  in and request one from your profile" copy with the honest inline
  form: the email input + the Re-send button → `POST /api/v1/auth/
  verify-email/` → the always-calm 200 copy ("If that email is
  registered and unverified, a verification link has been sent")
  rendered verbatim (the calm contract is the feature; the form must
  not leak the registered/unregistered distinction in ANY state —
  loading, error, success). A resend-cooldown is client-side only
  (the 5/hour/IP server budget is the real bound). Vitest pins:
  the form renders on the failed state; the calm copy renders on
  200; an ApiError renders the typed message without the
  registered/unregistered distinction; the network error renders
  the connection copy.

### P104-D (the Docker ops batch — the agent-consumable completion)

- **D1 — `test` subcommand.** `backend_api_service_docker.sh`
  gains `test`: `docker compose exec api .venv/bin/pytest
  --reuse-db --no-migrations` (the suite's canonical invocation,
  the Makefile's own command verbatim — inside the container, against
  the contained test database 02-test-db.sh provisioned). The
  contained stack now SERVES the suite, not just the API — the
  1642-gate runs without a host venv (the agent-consumable claim
  made executable).
- **D2 — `shell` subcommand.** `docker compose exec api bash` — the
  interactive entry for the agent/operator (the troubleshooting
  path: manage.py shell, psql probes, the live state).
- **D3 — the static gates move with the additions.** The stack-gate
  tests that pin the orchestrator's command roster (the
  test_docker_backend_stack_p93-p98 family) gain the two entries;
  `check_docker_health.py` is UNCHANGED (its surface — the five
  containers + the HTTP contract — is not extended by two exec
  entry points; the health walk stays the P98 shape).
- **D4 — the docs surfaces.** README/AGENTS/CLAUDE Docker sections
  gain the P104 note (the test/shell entries + the agent-consumable
  posture); DEPLOYMENT.md's Docker ladder entry updated in the
  docs batch.

### P104-E (the standing re-verifications — no code unless they fail)

- Mobile-nav: the agent-browser live walk (open/close/translate
  probes) — the 42nd consecutive verdict.
- vitest/playwright config review: both live (the P101 batch); the
  counts re-proven at the closing gate.
- The corpus manifest + the six status surfaces, the posters, the
  sandbox skill, the .env.example sweep (expected zero new knobs:
  the unlock/breach surfaces carry no env reads — service constants
  the P100 numbering doctrine; the sweep re-executed live to prove
  it), the screenshots (the P104 money shots: the members card's
  Locked badge + Unlock dialog; the verify-email re-send form).

## 2. The mechanical/docs batch

- Schema **v1.2.13**: the two audit words (ACCOUNT_UNLOCKED,
  PDPA_BREACH_LOGGED/UPDATED) in the §9 CHECK + the re-add block;
  the whitelist entry; the new table + its §21 RLS block; the
  changelog row + the header bump; both databases reloaded (the
  §4 counts move 34 → 35 domain objects; the policy count moves
  with the four policies); DEPLOYMENT §13 ladder row + §4/§7
  counts; the p91 ladder gates move to v1.2.13.
- The API guide 3.38.0 + the P104 addendum (the unlock + the
  breach-log contracts: the self-unlock refusal, the calm re-send
  copy, the s26 record schema, the two audit words).
- The corpus manifest (backend 1642+N / web 877+M / e2e 74) + the
  six status surfaces; CLAUDE 2.101.0 + the AGENTS/README heads +
  the README P104 milestone.
- Both posters (ds1: the P104 history line + the stat; qw4: the
  badge + sprint counters).
- The dev-sandbox skill §8 readiness numbers.
- `.env.example`: the re-verification entry (zero new knobs —
  proven by the live sweep).
- The screenshots 885+ (the money shots above + the standing set:
  dashboard/banking/mobile-nav).
- worklog.md + the session log (session_229).

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (1642 → 1642+N: the new RED files' counts) · vitest
(877 → 877+M) · tsc 0 · eslint 0/0 · ruff 0 tree-wide ·
lint-mechanical 0 · format-check 0 · mypy ratchet measured (651/823
or the re-measured headroom) · **e2e:full 74/74** · mobile-nav
(the 42nd verdict) · rls_smoke 13/13 · the corpus gate 4/4 · the
schema gates (v1.2.13 header + changelog + the §13 ladder row + the
§4 count 35/117) · the Docker gates (the stack family incl. the
two new subcommands; no daemon — the static set) · the env sweep
(zero knobs) · the screenshots pixel-verified.

## 4. Registered forward (deliberately not executed)

MFA (long-term), the DPO web console for the breach log, the
user-session/audit read surface, the live Docker build proof (no
daemon in this sandbox — re-registered), L-01's live re-verification
(the digests are pinned; the build needs a daemon), F-13 (the
operator's own decisions — the P81 doctrine).

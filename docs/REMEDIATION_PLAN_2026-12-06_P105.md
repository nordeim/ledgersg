# Remediation Plan — P105: the DPO web console + the audit-log read + the user-session read batch

> **Date:** 2026-12-06 · **Sprint:** P105 · **Session:** 229-follow-on
> **Source register:** the P104 report's forward register (docs/
> REMEDIATION_2026-12-06_P104_REPORT.md §4) — the DPO web console for
> the breach log, the user-session/audit read surface, MFA (long-term,
> stays forward), the live Docker build proof (no daemon in this
> sandbox — re-registered), F-13 (the operator's own decisions).
>
> **Baseline reproduced before any change:** backend **1679P/0F/0S ×2**
> (`pytest --reuse-db --no-migrations`, 45.34s + 44.31s) · vitest
> **887/887 (110 files)** (146.95s) · the dev stack live (PG 17 :5432
> rootless at v1.2.13 — **35 domain objects / 117 policies probed live
> on both databases**; the test DB's +2 are the Django auth_group
> framework tables, outside the domain-object convention; Redis :6379,
> the 8000 dev server, web :3000) · `git pull` clean (HEAD `b3bb094e` —
> the upstream session_230 log) · the audit-report closure sweep
> re-verified (A01–A08/A12/A19 P95; M-01/L-02/L-05/A20 P96; A09/A13
> P97; M-02/M-04 P98; A11/L-04 P99; A18 P100; A14 P101; M-03 P102+P104;
> M-06/M-07/M-08 P103; H-03 refuted P95; M-05 refuted P97 — every
> code from the two 2026-12-05 reports is CLOSED or refuted except the
> register forward below).

## 0. The findings, validated live (the pre-execution audit)

**A — the DPO web console for the breach log (Open, Verified by grep
+ read).** The P104-B backend surface is complete and pinned:
`breach_log_service` (log_breach/assess_breach/list_breaches) +
`POST/GET /orgs/{org}/pdpa/breach-log/` (BreachLogListCreateView —
can_manage_org-gated write, member read) + `PATCH /orgs/{org}/pdpa/
breach-log/{id}/` (the s26B assessment). The web side does not exist:
grep over `apps/web/src` finds ZERO `breach-log` consumers — the
`api-client.ts` `pdpa` block carries one seam (subjectAccess), the
`use-pdpa.ts` hooks carry the consent/DNC/erase/subject-access set,
and the settings surface has no breach card. A DPO-operator who wants
to log or assess a suspected breach must drive the raw API — the
web console is the registered forward item.

**B — the audit-log read surface (Open, Verified by grep).**
`audit.event_log` is written everywhere (the SECURITY DEFINER
append_event, the trigger rows, the service emission sites) and read
NOWHERE: the schema's own §17 SELECT-policy comment states "no API
endpoint reads audit.event_log — verified". grep confirms: zero
read views, zero read services, zero URLs. An org operator who wants
to see the trail (who approved what, when the void landed, who
unlocked the member) has no surface — the platform's own IRAS-grade
audit trail is a write-only vault. The RLS posture already scopes the
read correctly (`org_id = core.current_org_id()`), so the surface is
a first reader, not a policy change.

**C — the user-session read surface (Open, Verified by grep + read).**
The token-blacklist infrastructure is complete (the simplejwt
token_blacklist app, schema §15b; `auth_service.revoke_all_sessions`
blacklists every outstanding refresh token on password change) but is
a bulk-writer's tool: there is no per-session listing and no
single-session revoke. A user who wants to see WHERE they are logged
in (and sign out a stale device) cannot — grep over `apps/core`:
zero OutstandingToken consumers outside the revoke-all site and the
refresh-blacklist check. The account-security batch (P101/A14) landed
reset/verify/lockout; the session-visibility seam (audit report 1's
A14 account-security register; audit report 2's R-07 stolen-refresh
replay posture) is the remainder.

**D — the standing re-verifications (each session's carry):** the
mobile-nav drawer's P23 fix re-read intact (`transition-
[transform,translate,visibility]` + the standalone `translate`
property — the 43rd consecutive code read; the agent-browser live
walk rides the closing gate) · the vitest/playwright configs live
(the P101 batch; the counts re-proven at the closing gate) · the
corpus manifest, the poster/skill/docs alignment batch · the Docker
static gates re-proven (no daemon — the live build proof stays
re-registered forward).

## 1. The work items (TDD, RED-first)

### P105-A (the DPO web console for the breach log)

- **A1 — the api-client + hook seams.** `api-client.ts`'s `pdpa`
  block gains `breachLog` + `breachLogDetail(id)`; `use-pdpa.ts`
  gains `useBreachLog` (the list read), `useLogBreach` (the POST),
  `useAssessBreach` (the PATCH) + the `BreachLogRow` type mirroring
  `BreachLogSerializer` (the s26A class, the significant-scale
  marker, the s26B outcome, the two duty stamps, the status).
- **A2 — the card.** `settings/components/breach-log-card.tsx`: the
  org's breach records (newest-first — class badge, status, scale,
  the ≥ 500 significant-scale highlight, the outcome stamps), the
  log form (can_manage_org-gated — discovered_at, breach class,
  affected count, description, containment action), and the assess
  flow (the outcome select + the two optional duty stamps — the
  honest copy: the record is KEPT either way, the platform records
  the operator's assessment, it does NOT detect breaches). Mounted
  in `settings-client.tsx` beside the PrivacyCard. Vitest pins: the
  list renders; the log form's typed errors surface inline; the
  assess flow stamps the outcome; the ungated viewer sees the
  records but not the write affordances (the member-read /
  manager-write contract).

### P105-B (the audit-log read surface — the first reader)

- **B1 — the service seam.** `apps/core/services/audit_read_service.py`
  gains `list_events(org_id, action=None, entity_table=None, limit,
  offset)`: the RLS-scoped newest-first read with the `?limit=N&
  offset=M` pagination convention (the P24 additive contract —
  `results`/`count`/`next`/`previous`, limit absent = the unpaginated
  envelope, a bounded default), the action + entity_table filters,
  and the count as the TOTAL matching rows. The rows ride the
  `AuditEventLog` model (unmanaged, the §17 SELECT policy already
  scopes org reads — NULL-org pre-auth rows are NOT readable in org
  context, by construction).
- **B2 — the API surface.** `GET /orgs/{org_id}/audit-log/`
  (AuditLogListView — IsOrgMember + can_manage_org: the governance
  gate, the breach-log write's own posture; the trail carries user
  emails/IPs/paths — the manager-scoped read is the honest cut) +
  the `AuditEventSerializer` (the action, the entity triple, the
  actor email, the changed_fields list, ip/user_agent/request_path,
  created_at — old_data/new_data included as the trail's substance;
  the read is the org-governance surface over the org's own rows).
  The schema comment's "no user-facing read surface widens" note is
  corrected in the same batch (the first reader has arrived — the
  comment, not the policy, is what changes).
- **B3 — the web card.** `settings/components/audit-log-card.tsx`
  (can_manage_org-gated): the recent trail (action badge, entity,
  actor, the changed-fields chips, the timestamp), the action +
  entity filters, the pagination controls, and the empty state's
  honest copy. Vitest pins: the rows render; the filters ride the
  query; the pagination envelope drives the pager; the ungated
  member sees no card.

### P105-C (the user-session read surface — the "where am I signed in" console)

- **C1 — the service seam.** `auth_service` gains
  `list_sessions(user)` (the user's OWN outstanding refresh tokens —
  jti, created_at, expires_at, is_current against the request's
  refresh cookie) + `revoke_session(user, jti)` (blacklist the ONE
  outstanding token; the typed `session_not_found` 404 when the jti
  is not the user's own; the typed `current_session_refused` when
  the jti IS the caller's live refresh cookie — the logout endpoint
  owns that flow, and the refusal keeps the surface from leaving a
  dead cookie + a still-valid access token in the caller's browser).
  The revoke is scoped `OutstandingToken.objects.filter(user=user,
  jti=...)` — a forged jti can only name one of the user's own rows.
- **C2 — the API surface.** `GET /auth/sessions/` +
  `DELETE /auth/sessions/{jti}/` (IsAuthenticated, non-org-scoped —
  the auth-namespace precedent: the surface reads the caller's own
  cookie on `/api/v1/auth/`, so the current marker derives from the
  cookie the browser already sends there). No new audit words (the
  token lifecycle is not an org event; the LOGIN/LOGOUT emissions
  remain the auth trail).
- **C3 — the web card.** `settings/components/sessions-card.tsx`: the
  active sessions (the current device's row marked, the others'
  created/expiry dates), the Sign-out-other-devices button per row
  (confirm dialog with the honest copy), the calm empty state.
  Vitest pins: the rows render with the current marker; the revoke
  confirm flow; the typed current_session_refused surfaces inline;
  the refresh after revoke drops the row.

### P105-D (the standing re-verifications — no code unless they fail)

- Mobile-nav: the agent-browser live walk (open/close/translate
  probes) — the 43rd consecutive verdict.
- vitest/playwright config review: both live (the P101 batch); the
  counts re-proven at the closing gate.
- The corpus manifest + the six status surfaces, the posters, the
  sandbox skill, the `.env.example` sweep (expected zero new knobs:
  no surface reads an env var — service constants), the screenshots
  (the P105 money shots: the breach-log card's log form + the
  assessed row; the audit-log card's trail; the sessions card's
  current-marker row + the revoke dialog), the Docker static gates
  (the p93-p98 + p104 family re-proven).

## 2. The mechanical/docs batch

- NO schema change: no new tables, no policy change, no vocabulary —
  the three surfaces read EXISTING infrastructure (audit.event_log's
  §17 SELECT policy; token_blacklist's OutstandingToken; the P104-B
  breach API). The version stays v1.2.13 (35/117). The drift gates
  (p91/p84/p68/p98 + the version pin) are expected to hold unchanged.
- The API guide 3.39.0 + the P105 addendum (the three surfaces'
  contracts: the audit-log's pagination + filters + the governance
  gate; the sessions' current marker + the two typed refusals; the
  breach console's first web consumer).
- The corpus manifest (backend 1679 → 1679+N / web 887 → 887+M /
  e2e 74) + the six status surfaces; CLAUDE 2.102.0 + the
  AGENTS/README heads + the README P105 milestone.
- Both posters (ds1: the P105 history line; qw4: the badge + sprint
  counters).
- The dev-sandbox skill §8 readiness numbers.
- `.env.example`: the re-verification entry (zero new knobs — proven
  by the live sweep).
- The screenshots 891+ (the money shots above + the standing set:
  dashboard/banking/mobile-nav).
- worklog.md + the session log (session_230-follow-on: the P105
  sprint log file).

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (1679 → 1704: the new RED files' counts — 22 the three
surfaces + 3 the rotation-tracking contract the P105-C surface
exposed mid-sprint [the sprint's second live find, fixed at the source
with the canonical outstand() step: the pre-P105 rotation minted a BARE
untracked successor that escaped the outstanding list — invisible to
the sessions surface and to the password-change bulk revoke]) · vitest
(887 → 887+M) · tsc 0 · eslint 0/0 · ruff 0 tree-wide ·
lint-mechanical 0 · format-check 0 · mypy ratchet measured (665/823
or the re-measured headroom) · e2e:full 74/74 · mobile-nav (the 43rd
verdict, the agent-browser live walk) · rls_smoke 13/13 · the corpus
gate 4/4 (the manifest bumped FIRST) · the schema gates (v1.2.13
header + the §4 count 35/117 — UNCHANGED) · the Docker gates 28/28
(static — no daemon) · the env sweep zero drift · the screenshots
pixel-verified.

## 4. Registered forward (deliberately not executed)

MFA (long-term), the live Docker build proof (no daemon in this
sandbox — re-registered), F-13 (the operator's own decisions — the
P81 doctrine), the audit-log export/digest surface (the read landed
first; the export class rides a future sprint), the breach-log e2e
spec (the web console's Playwright walk — this sprint's vitest pins
the DOM truths; the live-stack e2e class is the follow-on).

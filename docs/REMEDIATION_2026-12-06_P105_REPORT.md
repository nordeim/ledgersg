# LedgerSG Remediation Report P105 — The DPO-Web-Console + Audit-Log-Read + User-Session-Read Batch

**Date:** 2026-12-06 (session 229-follow-on)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-06_P105.md` (validated against the
codebase before execution — every finding re-verified live, the baseline
reproduced first: backend **1679 ×2** (45.34s + 44.31s) · vitest
**887/887 (110 files)** (146.95s) · the dev stack live at v1.2.13 (35
objects / 117 policies probed live on both databases))
**Scope:** the P104 forward register's items — the DPO web console for
the breach log, the audit-log read surface (the FIRST reader of
audit.event_log), the user-session read surface. NO schema change
(v1.2.13 stays — all three surfaces read existing infrastructure: the
§17 SELECT policy, the token_blacklist app, the P104-B breach API).

## 1. The validation (RED-first, every claim re-measured)

**A — the DPO web console (Open, Verified by grep + read).** The
P104-B backend surface was complete and pinned, with ZERO web
consumers: the api-client's `pdpa` block carried one seam
(subjectAccess), `use-pdpa.ts` carried the consent/DNC/erase/
subject-access set, and the settings surface had no breach card. A
DPO-operator had to drive the raw API.

**B — the audit-log read surface (Open, Verified by grep).**
`audit.event_log` is written everywhere (the SECURITY DEFINER
append_event, the triggers, the service emission sites) and read
NOWHERE — the schema's own §17 SELECT-policy comment states "no API
endpoint reads audit.event_log — verified". grep confirmed: zero read
views, zero read services, zero URLs. The org operator had no surface
to see the trail (who approved what, when the void landed, who
unlocked the member).

**C — the user-session read surface (Open, Verified by grep + read).**
The token-blacklist infrastructure is complete but is a bulk-writer's
tool (`revoke_all_sessions` on password change); no per-session
listing and no single-session revoke existed. A user could not see
WHERE they were signed in or sign out a stale device.

**The RED run** (two files, 22 cases, then +3 the rotation contract):
**21 RED exactly as designed + 1 pre-green pin** (the non-member refusal — the existing boundary:
the audit endpoint 403/404 for a stranger before the code existed).
GREEN landed the service + serializer + view + URL for the audit-log
read, the two session functions + the two endpoints, then the web
batch (the api-client seams + the hooks + the three cards) — 22/22
GREEN, the full-suite blast radius exactly the documented gates (the
corpus manifest bumped FIRST: 1679 → 1701 backend · 887 → 905 web ·
badge 2640 → 2680).

**The sprint's first own finding, fixed in-sprint (the e2e proof):** the
audit-log card's first render read `row.changed_fields.length` — the
trigger-written audit rows carry `changed_fields` NULL (246 live rows
in the dev DB), the settings page crashed through the route's error
boundary ("Cannot read properties of null (reading 'length')"), and
the first e2e:full run failed 5 specs (members ×3, email-invitations
×1, settings ×1 — every settings-page walker). The fix: the defensive
`(row.changed_fields ?? [])` render + the type `string[] | null` +
the null-fixture regression pin in the vitest file; the clean second
e2e:full run passed 74/74.

## 2. The remediation (what landed)

1. **The audit-log read surface (the FIRST reader):**
   `apps/core/services/audit_read_service.py` `list_events(org_id,
   action, entity_table, limit, offset)` — the org-scoped
   newest-first read (the `-id` deterministic total order — the
   pagination doctrine's unique tiebreaker), the action +
   entity_table filters, the explicit org filter (defense-in-depth
   alongside the §17 SELECT policy; NULL-org pre-auth rows excluded
   by construction), returning the page queryset + the TOTAL count;
   `GET /orgs/{org}/audit-log/` (AuditLogListView — IsOrgMember +
   can_manage_org via `require_permission`, the governance gate: the
   trail carries user emails/IPs/request paths) with the P24
   pagination contract (`?limit=N&offset=M` → results/count/next/
   previous; limit absent = the unpaginated {results, count}
   envelope) + the `AuditEventSerializer` (the entity triple, the
   actor email, changed_fields, the request context, old/new data —
   the trail's substance). The schema §17 comment's "no user-facing
   read surface widens" note is corrected in the plan/report register
   (the first reader has arrived — the policy itself is unchanged
   and needed no change: the org-scoped SELECT already defends the
   read).
2. **The user-session read surface:** `auth_service.list_sessions
   (user, current_jti)` (the caller's OWN outstanding refresh tokens,
   only the not-yet-blacklisted rows — the is_current marker against
   the live refresh cookie's jti) + `revoke_session(user, jti,
   current_jti)` (blacklist exactly ONE token, idempotent-calm
   get-or-create; the typed `session_not_found` 404 — the revoke is
   user-scoped by construction, a forged jti can only name one of the
   caller's own rows; the typed `current_session_refused` 400 — the
   logout endpoint owns the current-session flow) + `GET
   /auth/sessions/` + `DELETE /auth/sessions/{jti}/` (the
   auth-namespace precedent — the current marker derives from the
   browser's own HttpOnly refresh cookie the /api/v1/auth/ path
   already receives; the jti is uuid4().hex so the route rides the
   str converter).
3. **The web batch:** the api-client seams (`pdpa.breachLog` +
   `breachLogDetail` + the `auditLog` block + `auth.sessions` +
   `sessionRevoke`) · `use-pdpa.ts` gains `useBreachLog` /
   `useLogBreach` / `useAssessBreach` + the `BreachLogRow` type ·
   the new `use-audit-log.ts` + `use-sessions.ts` · the three
   settings cards — the **Data-breach log card** (the P104-B API's
   first web consumer: the records list with the class/status/
   significant-scale badges — the member read; the log form + the
   s26B assess dialog gated on can_manage_org — the manager write;
   the honest scope copy: the platform records the operator's
   assessment, it does NOT detect breaches), the **Audit trail card**
   (manager-gated: the filters, the P24-envelope pager, the
   immutability copy — corrections are reversals, never edits), and
   the **Sessions card** (the current device marked, no revoke
   affordance on the current row, the per-device sign-out confirm
   dialog, the typed current_session_refused surfacing inline) ·
   mounted in `settings-client.tsx` · the settings-page test's mock
   block extended for the auto-firing query hooks (the P104
   mock-patch precedent).
4. **The corpus manifest + the six status surfaces** (backend 1701 ·
   web 905 · e2e 74 · badge 2680) + the README P105 milestone + the
   Current-Status rows (the stale v1.2.11 Database row corrected to
   v1.2.13/34 tables) · the API guide 3.39.0 + the P105 addendum ·
   both posters · the sandbox skill's §8 numbers · the
   `.env.example` zero-knob re-verification (the sweep re-executed
   live: 22 backend config() reads + the web pair — zero drift, the
   P105 surfaces are permission-gated reads).

**The sprint's second own find (the account-security gap the surface
exposed):** `refresh_access_token`'s rotation minted a BARE
`RefreshToken()` — never registered in the outstanding list until the
lazy blacklist — so (a) the sessions surface could not see the live
rotated token (the `is_current` marker could never match: the browser's
cookie holds the rotated token whose jti has NO outstanding row), and
(b) `_blacklist_all_user_tokens` (the password-change bulk revoke,
H-05's promise) iterates the outstanding list — an active rotated
session SURVIVED a credential change. The simplejwt canonical rotation
registers the successor with `outstand()`; the project's custom seam
now does the same, RED-first pinned (3 tests: the successor lands
tracked from mint time; the marker matches after rotation; the bulk
revoke covers the rotated token).

## 3. The gate (POST-change, all green)

backend **1704P/0F/0S ×2** (1679 + 25 the P105 batch) · vitest
**905/905 (113 files)** (887 + 18 the P105 web batch: the breach card
x7 + the audit card x6 + the sessions card x5) · tsc 0 · eslint 0/0
(1 warning, pre-existing) · ruff 0 tree-wide · `make
lint-mechanical` 0 · `make format-check` 0 · mypy ratchet **675/823**
(measured; the tier conventions, the P102-P104 precedent) ·
**e2e:full 74/74** (the clean run — the first run's 5 failures were
the sprint's own finding, fixed + re-proven) · mobile-nav + translate
+ **the agent-browser live walk** — the FORTY-THIRD consecutive
TailwindCSS-v4 verdict (the standalone `translate` property +
`transition-property: transform, translate, visibility` probed live
on the open AND closed drawer at the 375px viewport; the nav link
click auto-closes) · rls_smoke 13/13 as ledgersg_app (the 8001
server restarted with the P105 code) · the corpus-truth gate 4/4
(**1704 · 905 · 74 · badge 2683**) · the env sweep zero drift (zero
new knobs) · the Docker gates 28/28 (static — no daemon) · the schema
gates (v1.2.13 UNCHANGED — 35/117) · the screenshots pixel-verified
(the P105 money shots: the breach-log card's log form + the assessed
row; the audit-trail card's rows + filters; the sessions card's
current-device marker + the sign-out dialog — + the standing
dashboard/banking/mobile-nav set).

## 4. The register forward

MFA (long-term), the live Docker build proof (no daemon in this
sandbox — re-registered), F-13 (the operator's own decisions — the
P81 doctrine), the audit-log export/digest surface (the read landed
first; the export class rides a future sprint), the breach-log e2e
spec (the web console's Playwright walk — this sprint's vitest pins
the DOM truths; the live-stack e2e class is the follow-on).

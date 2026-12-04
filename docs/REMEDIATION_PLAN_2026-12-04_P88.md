# LedgerSG Remediation Plan P88: The Members-Management UI (the P87 endpoints' first frontend consumer) + the Roles List Endpoint (the API seam the UI needs) + the Invitations Surface (the invited member's accept affordance)

**Date:** 2026-12-04 (session 195/196)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-04_P87.md` (executed at `d3008d23`, pushed; the user's `08e02e9d` added session_195 — the P87 transcript)
**Inputs validated this session:** the P87 deferred register's primary item — **the members-management UI** — re-verified against the live tree, PLUS one NEW finding from this session's audit sweep (no roles list endpoint exists; the invite/role-change dropdowns have no data source). The other register items (email-token invitations for unregistered users, the SECURITY DEFINER read functions, the N+1 perf batch) stay REGISTERED, deferred; the standing F-13 remainder (git-lfs / archive-branch / skills-submodule) stays third-railed.

## 1. The findings (verified live, this session)

### Finding A — the P87 membership endpoints have ZERO frontend consumers (the register's own item)

The six P87 endpoints (`GET/POST /api/v1/{org_id}/members/`, `PATCH/DELETE .../members/{id}/`, `GET /api/v1/auth/invitations/`, `POST .../accept/`) shipped in `apps/core/views/members.py` with a 34-test backend batch — and a full grep of `apps/web/src` for `members/`/`invitations/` endpoint references returns **nothing**: the settings page has no members surface, and the invited user has **no surface anywhere to see or accept a pending invitation** (the auth provider's org list is accepted-only by construction — `get_user_organisations` filters `accepted_at__isnull=False`). The API surface exists but the product feature is unreachable by a human.

### Finding B — no roles list endpoint exists (new this session, Verified)

The invite form and the per-row role-change control both need the set of valid roles (`role_id`). The URL tree walk (`apps/core/urls/__init__.py`, `auth.py`, `organisation.py`) confirms **no roles route exists**. The role data IS there — the dev substrate carries 5 system roles (Accountant, Admin, Bookkeeper, Owner, Viewer; `org_id IS NULL`) plus one Owner role per org — and `membership_service.invite_member` already validates the target role must belong to the org OR be a system role. The missing seam: a `GET /api/v1/{org_id}/roles/` list endpoint. Without it the UI would hardcode role names (an unvalidated client-side fabrication — the exact anti-pattern this repo does not ship).

### Finding C — the standing probes (re-verified at baseline this session)

The full P87 baseline reproduced on this host BEFORE any change: pytest **1367/1367** · vitest **800/800** (97 files) · tsc 0 · eslint 0 · **e2e:full 56/56** · **mobile-nav 17/17 + translate PASS** (the three specs: mobile-nav 7 + mobile-nav-ci 4 + navigation 6) — the TWENTY-FIFTH consecutive no-TailwindCSS-v4-bug verdict, to be re-proven POST-change · mypy ratchet **630/823 OK** · the p83 probe 9/9 · the `.env.example` sweep zero drift. No live defect — the sprint's targets are the register items, not regressions.

### Finding D — the register's deferred items (honest scope)

The email-token invitations for unregistered users (delivery, tokens, expiry — a product feature beyond this sprint), the SECURITY DEFINER read functions (the SQL sprint), the N+1 perf batch (the payment-void recompute, the dashboard cash-position, the invoicing status counts), and the F-13 heavy remainder (git-lfs / archive-branch / skills-submodule — the third-rail class). None blocks this sprint; all remain REGISTERED.

### Finding E — the tenant contextvar leak (NEW, discovered DURING execution, Verified live)

The P88 roles-endpoint test batch exposed it: `TenantContextMiddleware.__call__` sets the `_current_org_id` contextvar for every org-scoped request and **never resets it** — the value leaks past the request end on the executing context. `TenantModel.save()` auto-fills `org_id` from that contextvar whenever a tenant row is saved with org unset — so a tenant row created after ANY org-scoped request inherits the PREVIOUS request's org (a cross-tenant data-corruption vector; the first observed failure was the P88 system-role FK violation). The fix: the token/finally reset in the middleware (the standard contextvar discipline), pinned RED-first by `tests/middleware/test_tenant_context_leak_p88.py` (the contextvar is None after the request; a Role saved post-request stays a system role).

## 2. The plan (TDD, RED-first)

### T1 — the roles list endpoint (the missing API seam, RED-first)

`GET /api/v1/{org_id}/roles/` — a new `RoleListView` in `apps/core/views/members.py` (org-scoped, `IsOrgMember`), returning the org's own roles + the system roles (`org_id IS NULL OR org_id=org`), ordered system-first then name, via `RoleSerializer` in the P21/BE-M6 `{results, count}` envelope. The RED-first pytest batch (`tests/core/test_roles_endpoint_p88.py`, ~8 tests): the envelope shape; the member-gets-200 path; the unauth 401; the non-member 403 (the middleware's org gate); a viewer-member CAN read (roster visibility is not admin-gated — the same posture as the members roster); no other-org role leakage (a second org's Owner role is absent).

### T2 — the frontend hooks + api-client seams (RED-first)

- `apps/web/src/lib/api-client.ts` `endpoints`: `members: { list: (orgId) => \`/api/v1/${orgId}/members/\`, detail: (orgId, id) => ... }`, `roles: { list: (orgId) => \`/api/v1/${orgId}/roles/\` }`, and the auth-surface `invitations: { list: "/api/v1/auth/invitations/", accept: (id) => \`/api/v1/auth/invitations/${id}/accept/\` }` — plus the `api-client-endpoints.test.ts` rows.
- `apps/web/src/hooks/use-members.ts` (the `use-organisation.ts` convention): `MembershipRow` (the MembershipSerializer contract), `useMembers(orgId)` (query `[orgId, "members"]`), `useInviteMember(orgId)` / `useChangeMemberRole(orgId)` / `useRevokeMember(orgId)` (mutations invalidating `[orgId, "members"]`, toasting the typed outcomes), `useRoles(orgId)` (query `[orgId, "roles"]`), `useMyInvitations()` (query `["invitations"]`), `useAcceptInvitation()` (invalidates `["invitations"]` AND calls `refreshOrganisations()` — the accepted org must appear in the switcher without a reload).
- The vitest batch (`src/hooks/__tests__/use-members.test.tsx`, ~12 tests RED-first): the roster query contract, the invite mutation's URL/payload/invalidation, the typed-error propagation (the ApiError message surfaces), the role-change + revoke flows, the invitations pair's accept-then-refresh contract.

### T3 — the MembersCard on Settings (the roster + the management controls, RED-first)

`apps/web/src/app/(dashboard)/settings/components/members-card.tsx`, mounted in `settings-client.tsx` after the Organisation card:

- **The roster table** (a real `<table>` with a caption, `<th scope="col">`s — the accessibility contract): member email, full name, role, state (Active / Pending badge), invited-by/date where present. Every member sees the roster.
- **The invite form** (only `hasPermission("can_manage_users")`): the email `<Input>` + the role `<Select>` (fed by `useRoles`) + the invite Button; the typed backend errors surface inline (user_not_found / already_member / role_not_in_org — the ApiError message text).
- **The per-row role change** (gated the same): a role Select per row + apply; the last_owner guard's typed error surfaces.
- **The revoke affordance** (gated the same): a per-row "Remove" Button with a confirm Dialog (the existing `ui/dialog.tsx`) — revoke for an accepted member, withdraw for a pending one; the 204 → roster refetch.
- Loading (skeleton rows) / error / empty states explicit; the mutation buttons disable while pending; toasts on success.
- The vitest batch (`settings/__tests__/members-card.test.tsx`, ~14 tests RED-first): the roster renders all columns; pending vs active badges; the invite form hidden for a non-manager (`hasPermission: false`); the invite happy path (submit → mutate called with `{email, role_id}`); the typed error surfaces; the role-change flow; the revoke confirm flow; the loading/empty states. The existing `settings-page.test.tsx` gains the `@/hooks/use-members` mock (the blast radius, anticipated).

### T4 — the InvitationsCard on the Dashboard (the invited member's surface, RED-first)

`apps/web/src/app/(dashboard)/dashboard/components/invitations-card.tsx`, mounted in `dashboard-client.tsx` in BOTH branches — the org-less "No Organisation Selected" state (a pending-only member lands exactly there) and above the normal metrics:

- Renders ONLY when `useMyInvitations()` returns a non-empty list (zero noise for the uninvited — the query is enabled for any authed user; the card itself is conditional).
- Each row: org name, role, invited date, an Accept Button. Accept → `useAcceptInvitation` → the toast + `refreshOrganisations()` → the org appears in the switcher; the card re-renders empty.
- The vitest batch (`dashboard/__tests__/invitations-card.test.tsx`, ~10 tests RED-first): hidden when empty; the row contract; the accept mutation's payload; the accept-then-refresh contract; the pending state disables the button; the error path surfaces.

### T5 — the e2e spec (the live round-trip, backend-gated)

`apps/web/e2e/members.spec.ts` (~5 tests, `E2E_API_URL`-gated like every backend-gated spec, skipping green with a reason otherwise — the bcrs-deposit-toggle doctrine; **no financial rows written**; the p10 register precedent covers user rows):

1. **The roster renders** — the demo user's own membership row (email + Owner role + Active badge) is visible on the settings page.
2. **The typed error path** — inviting an unregistered email surfaces the backend's `user_not_found` message inline (a zero-write assertion).
3. **The invite → pending → revoke round-trip** — register a fresh user via the register API (the p10 doctrine), invite them via the UI as Viewer, the Pending row renders, revoke it via the UI, the row is gone (the membership row is deleted — the surface under test, self-cleaned; the user row remains, the register precedent).
4. **The invitations card round-trip** — as the invited user (a second browser context logged in as the fresh user with a fresh pending invite): the card renders on the org-less dashboard, Accept, the org appears in the org switcher. Cleanup: revoke the membership via the API as the owner (the substrate stays compact).
5. **The can_manage_users gating** — as the fresh accepted Viewer member: the settings roster renders WITHOUT the invite form (the permission gate, e2e-level).

### T6 — the gates + the corpus bump + the docs batch

- The full gate post-change: pytest ×2 · vitest · tsc 0 · eslint 0 · ruff 0 on touched files · the mypy ratchet (the new view typed clean; may only shrink) · e2e:full · **mobile-nav 17/17 + translate re-proven POST-change** (the standing ask — the TWENTY-FIFTH consecutive verdict) · the p83 probe · the `.env.example` sweep (zero drift expected — no new env vars) · npm audit + pip-audit.
- The corpus-truth bump: `scripts/status_manifest.json` → backend 1367+~10 · web_unit 800+~36 · e2e 56+5 → badge recomputed; the six surfaces move in the SAME commit (the corpus gate fails a drift).
- The screenshots: the canonical capture pair, session 196 → 672-679 (8 captures, DOM-truth asserted + pixel-verified).
- The docs batch: the four governing headers (CLAUDE 2.86.0 / SKILL 2.70.0 / PAD 3.75.0 / AGENTS P88 status), the README (the P88 milestone entry + the corpus surfaces + the badge), the API guide 3.22.0 + the P88 addendum (the roles endpoint + the members UI journey), DEPLOYMENT §16 revision, both posters, the sandbox-setup runbook skill (this session's environment lesson: the host policy blocks raw-socket probes — probe Redis with a client binary or a Python socket, never bash /dev/tcp), worklog + session_196 + the P88 report.

## 3. What this plan deliberately does NOT do (the honest scope)

- **Email-token invitations for unregistered users** — the invite model remains "grant an existing user access"; token delivery/expiry is a registered future product feature.
- **The SECURITY DEFINER read functions** — still deferred; the P85 rationale holds (build them when a surface motivates them; the members surface reads via org-scoped RLS like every other roster).
- **The N+1 perf batch** — the audit sweep's registered notes ride P89+.
- **The F-13 heavy remainder** (git-lfs / archive branch / submodule) — the third rail; registered, not executed.
- **A members "page"** (vs the settings card) — the settings surface is where the roster belongs (the org-management home; the P6/P10 pattern of the fiscal + InvoiceNow + change-password cards).

## 4. The validation record (pre-execution, this session)

- The full P87 baseline reproduced BEFORE any change (Finding C's matrix — every number executed above).
- Finding A verified: the grep walk of `apps/web/src` (zero `members/` or `invitations/` endpoint references); the settings + dashboard clients read in full (the two mount surfaces).
- Finding B verified: the URL tree walk; the dev substrate's role rows read directly (5 system roles + per-org Owners); the P87 service's role guard (`org=org OR org__isnull=True`) confirmed as the endpoint's scoping rule.
- The conventions read in full: `use-organisation.ts` + its vitest batch (the hook/test template), `settings-client.tsx` (the mount point + the existing card pattern), `fiscal-card.test.tsx` + `bcrs-deposit-toggle.spec.ts` (the vitest/e2e templates), the `ui/select`/`ui/dialog`/`ui/badge` primitives, the auth provider's `hasPermission`, the api-client's endpoints + ApiError shapes, the corpus manifest + the canonical capture script, the P87 serializers + views (the exact contracts).
- The e2e doctrine verified: the p10 register precedent (user + org rows ARE writable when the endpoint is the surface under test; financial rows never), the bcrs gating pattern (skip green without `E2E_API_URL`).

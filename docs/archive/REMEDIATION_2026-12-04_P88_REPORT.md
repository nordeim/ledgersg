# LedgerSG — Remediation Report P88: The Members-Management UI (the P87 Endpoints' First Frontend Consumer) + the Roles List Endpoint + the Tenant-Contextvar Leak Fix

**Date executed:** 2026-12-04 (session 195/196) · **Base:** `08e02e9d` (main)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-04_P88.md` · **Session log:** `docs/session_196.md`
**The findings:** the P87 deferred register's primary item (**the members-management UI**) — re-verified live this session (the P87 six endpoints had ZERO frontend consumers; the invited user had no surface anywhere to see or accept a pending invitation) — PLUS two NEW findings (**no roles list endpoint existed** — the invite/role-change dropdowns' missing data source; and **the tenant contextvar leak**, discovered live DURING execution).

## 1. The verified findings

### Finding A — the P87 membership endpoints had zero frontend consumers (the register's own item)

The six P87 endpoints shipped with a 34-test backend batch and no UI: the settings page had no members surface, and the invited member had no invitations surface (the auth provider's org list is accepted-only by construction). The product feature was unreachable by a human.

### Finding B — no roles list endpoint existed (new, Verified)

The URL tree walk confirmed no roles route. The invite form and the per-row role-change control need the valid role set; the dev substrate carries 5 system roles (Accountant, Admin, Bookkeeper, Owner, Viewer) plus per-org Owners — the data existed, the seam did not.

### Finding C — the tenant contextvar leak (new, discovered during execution, Verified live)

The P88 roles-endpoint test batch failed with an FK violation: `TenantContextMiddleware.__call__` sets the `_current_org_id` contextvar and never resets it; `TenantModel.save()` auto-fills `org_id` from that contextvar — so a tenant row saved with org unset after ANY org-scoped request inherited the PREVIOUS request's org (a cross-tenant corruption vector; a system role became org-scoped to a stale org). Fixed with the token/finally contextvar reset; RED-first pinned by `tests/middleware/test_tenant_context_leak_p88.py`.

## 2. The executed remediation (TDD RED-first)

- **T1 — the roles list endpoint:** `GET /api/v1/{org_id}/roles/` (`RoleListView` in `apps/core/views/members.py` — the org's own roles + the system roles via one Q filter, the `{results, count}` envelope, `RoleSerializer` rows, `IsOrgMember`-readable by every accepted member). The 6-test batch RED-first (the envelope + serializer shape, the viewer-member read, the unauth/non-member/pending gates, the no-cross-org-leak, the system-roles merge).
- **T2 — the hooks + api-client seams:** `apps/web/src/hooks/use-members.ts` (useMembers / useRoles / useInviteMember / useChangeMemberRole / useRevokeMember + the auth-surface pair useMyInvitations / useAcceptInvitation — the accept calls `refreshOrganisations()`), the `endpoints.members/roles/invitations` seams (+5 endpoint rows). The 9-test vitest batch RED-first (the URL/payload/invalidation contracts, the typed-error propagation, the accept-then-refresh contract).
- **T3 — the Settings Members card:** `settings/components/members-card.tsx` — the roster table (caption + `th scope="col"`, Active/Pending badges); the `can_manage_users`-gated invite form (the email input + the role select fed by `useRoles`; the typed errors inline — user_not_found / already_member / role_not_in_org); the role-change dialog; the revoke/withdraw confirm dialog. The 12-test vitest batch RED-first (the gating, the flows, the typed error, the loading/error/empty states); the existing settings-page test gained the benign hooks mock.
- **T4 — the dashboard InvitationsCard:** `dashboard/components/invitations-card.tsx` — renders ONLY when pending invitations exist, on BOTH dashboard branches (the org-less branch is where a pending-only member lands). Plus the **auth-provider fix**: `refreshOrganisations` now selects the default/first org for an org-less user (the accept journey previously left `currentOrg` null — the newly accepted org never became active without a reload). The 5-test vitest batch RED-first; the dashboard-truth test gained the benign mock.
- **T5 — the e2e round-trips:** `apps/web/e2e/members.spec.ts` (4 backend-gated specs): the roster renders; the typed `user_not_found` error surfaces inline (zero writes); the invite → pending row → withdraw self-cleaning round-trip; the invited user's journey — the dashboard card → accept → the switcher lists the org → the Viewer's read-only roster (the `can_manage_users` gate, e2e-level; cleanup via the API revoke). Register/invite/membership surfaces only — the p10 doctrine, no financial rows.

## 3. The gate (post-change, every number executed)

pytest **1376P/0F/0S ×2** (1367 + 9: 6 roles-endpoint + 3 contextvar-leak) · vitest **831/831** (100 files; 800 + 31: the hooks batch + the members-card + the invitations-card + the endpoint rows) · tsc 0 · eslint 0 · ruff 0 on touched files · mypy **630/823 — the ratchet HELD** (the new files typed clean, zero net growth) · **e2e:full 60/60** (56 + 4; 15 always + 45 backend-gated) · mobile-nav **17/17 + translate PASS** — the TWENTY-FIFTH consecutive sprint, NO TailwindCSS v4 bug (re-proven POST-change) · the corpus-truth gate **4/4** (the manifest + the six surfaces moved together: **1376 · 831 · 60 = 15+45 · badge 2267**) · the p83 probe 9/9 · the `.env.example` sweep zero drift (the twentieth re-verification recorded) · npm audit 0 + pip-audit 0 · 8 screenshots (672-679) DOM-truth asserted + pixel-verified via the canonical pair.

## 4. The deferred register (honest)

**P89+**: the email-token invitations for unregistered users (delivery, tokens, expiry — the documented invite-model boundary); the SECURITY DEFINER read functions (the SQL sprint — still unmotivated: all membership reads are org-scoped RLS reads); the N+1 perf batch (the payment-void recompute, the dashboard cash-position, the invoicing status counts); the standing F-13 remainder (git-lfs / archive branch / submodule — the third-rail class, not executed).

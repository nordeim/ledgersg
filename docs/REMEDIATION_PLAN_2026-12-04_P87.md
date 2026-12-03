# LedgerSG — Remediation Plan P87: The Membership-Management Endpoints (invite / accept / revoke / role-change — the P85 seam's first real consumers) + the On-Surface Model Hygiene (the double-@property) + the BCRS Hint Wiring (F-15)

**Date:** 2026-12-04 (session 193/194)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-03_P86.md` (executed at `1dcd18f0`, pushed; the user's `16dad9ae` added session_193 — the P86 transcript)
**Inputs validated this session:** the P86 deferred register's first item — **the invite/revoke endpoints (the product feature)** — re-verified against the live tree this session, PLUS two NEW findings from the fresh-session audit sweep (the double-`@property` on `UserOrganisation.is_active`, the P86 BCRS toggle's unwired `aria-describedby`). The F-13 heavy remainder (git-lfs / archive-branch / skills-submodule) stays REGISTERED, not executed (the third-rail rationale: a history rewrite on a live public main with 86+ pushed sprints).

## 1. The findings (verified live, this session)

### Finding A — no membership-management surface exists (the register's own item)

The P85 census still holds (re-verified): the ONLY production `UserOrganisation` writes are the org-creation create (`organisation_service.py:288`) and the `is_default` flag update (`views/auth.py:377`). There is NO invite / accept / revoke / role-change surface — the audit's B-9 window (F-07) now has its invalidation trio (`common/membership_cache.py` — the P85 seam) sitting with **zero real mutation consumers**: the window cannot be demonstrated closed-by-construction until a revoke surface exists. The DB layer is ready: `core.user_organisation` carries the invitation columns (`invited_at`, `invited_by`, `accepted_at` — the model mirrors them), RLS on the table is complete (SELECT/INSERT/UPDATE/DELETE, `org_id`-scoped), and `verify_membership` already requires `accepted_at__isnull=False` (the C-04 posture).

**The design constraint (verified live this session):** org-scoped routes require ACCEPTED membership — the middleware's `_verify_org_membership` delegates to `verify_membership` (positive-only, `accepted_at__isnull=False`). A PENDING member therefore CANNOT reach any org-scoped endpoint: the accept surface MUST live on the non-org-scoped auth surface (`apps/core/urls/auth.py`'s namespace), not under `api/v1/{org_id}/`.

### Finding B — the doubled `@property` on `UserOrganisation.is_active` (new, Verified live)

`apps/core/models/user_organisation.py:70-72` stacks `@property` TWICE on `is_active`. Executed live this session: any instance access raises `TypeError: 'property' object is not callable`. Zero production consumers today (the audit sweep + manual grep agree: `auth.py:315` reads `membership.org.is_active` — the Organisation field, unaffected) — dead code with a latent crash trap, sitting DIRECTLY on this sprint's target surface (the new members serializer will want membership state). The P69 dead-contract sweep missed it (its walk predates or skipped the property form).

### Finding C — the P86 BCRS toggle's `aria-describedby` was never wired (new, Verified)

The P86 plan's own spec: *"Accessible: a real `<input type="checkbox">` with a `<label>`, keyboard-operable, `aria-describedby` the hint."* The implementation (`invoice-line-row.tsx:252-279`) renders the hint paragraph with `id={line-N-bcrs-hint}` but the checkbox never references it — the id is dead weight and the hint is not programmatically associated. The vitest test asserted only text presence (`getByText(/GST-exempt/i)`), not the association. LOW severity; the fix is one attribute + one RED test.

### Finding D — the audit-sweep residue (registered, not this sprint)

The mechanical sweep's notes: the payment-void recompute N+1 (`payment_service.py:526-533`), the dashboard cash-position per-account aggregates (`dashboard_service.py:355-375`), the invoicing status counts (`invoicing/views.py:519-530`), the journal serializer's swallowed `DoesNotExist` (`journal/serializers.py:145-147`), the f-string `CREATE SCHEMA` identifier (bounded, hardcoded list — `common/db/backend/base.py:47`). All Low/Info — the perf-debt register rides P88+; none blocks this sprint.

## 2. The plan (TDD, RED-first)

### T1 — the membership-management service (the core, RED-first)

`apps/core/services/membership_service.py` (new; the service-layer doctrine — ALL business logic, `transaction.atomic()` here):

- `list_members(org)` → the org's memberships with `user`/`role` select_related, ordered by `accepted_at NULLS LAST`, then `user__email`.
- `invite_member(org, invited_by, email, role_id)`:
  - User lookup by `email__iexact` — **404-typed error `user_not_found`** (the invite model here is "grant an existing user access"; email-token invites for not-yet-registered users are a future product feature — the API guide documents the boundary).
  - Duplicate guard: existing membership (accepted OR pending) → **409 `already_member`**.
  - Role guard: the role must belong to THIS org (`org=org`) OR be a system role (`org__isnull=True`) → else **400 `role_not_in_org`**.
  - Create with `accepted_at=None`, `invited_by=invited_by.id`, `invited_at=timezone.now()` — the model's invitation columns finally get their first writer.
  - Call `invalidate(user.id, org.id)` (belt-and-braces, the P85 org-creation precedent: every membership mutation carries the seam).
- `accept_membership(membership, user)`:
  - Only the invited user (`membership.user_id == user.id`) → else **403**.
  - Idempotent: already-accepted → return as-is (200).
  - Set `accepted_at=timezone.now()`; call `invalidate(user.id, org.id)` — the accept transition.
- `revoke_membership(org, membership)`:
  - The last-accepted-OWNER guard: if the target is an accepted member whose role `name="Owner"` with `can_manage_users=True` and no OTHER accepted Owner remains → **400 `last_owner`** (an org can never strand itself ownerless).
  - Delete the row; call `invalidate(user.id, org.id)` — **THE B-9 closer: the cached-True window dies at the revoke site**.
- `change_member_role(org, membership, new_role_id)`:
  - Same role guard as invite; same last-Owner guard when moving an Owner away from the Owner role.
  - Update; call `invalidate` (the seam at every mutation, by construction).

### T2 — the endpoints (thin views, the repo's conventions)

`apps/core/views/members.py` (new) + URL wiring in `apps/core/urls/organisation.py` (the org-scoped surface) and `apps/core/urls/auth.py` (the user-side surface):

| Route | Method | Permission | Behavior |
|---|---|---|---|
| `/api/v1/{org_id}/members/` | GET | IsOrgMember | roster incl. pending (the members list) |
| `/api/v1/{org_id}/members/` | POST | IsOrgMember + CanManageUsers | invite `{email, role_id}` |
| `/api/v1/{org_id}/members/{membership_id}/` | PATCH | IsOrgMember + CanManageUsers | role change `{role_id}` |
| `/api/v1/{org_id}/members/{membership_id}/` | DELETE | IsOrgMember + CanManageUsers | revoke / withdraw invite |
| `/api/v1/auth/invitations/` | GET | IsAuthenticated | MY pending invitations (`accepted_at IS NULL`, mine only) |
| `/api/v1/auth/invitations/{membership_id}/accept/` | POST | IsAuthenticated | the member accepts (Finding A's constraint) |

- `CanManageUsers` permission class — NEW (`apps/core/permissions.py`, `permission_field="can_manage_users"`; the class the Role model's own flag was built for).
- The list envelope: `{results, count}` (the P21/BE-M6 convention). Typed error codes through the custom handler (the `common/exceptions.py` shapes). The serializer: a NEW `MembershipSerializer` (member email, role name + id, state fields `invited_at` / `accepted_at` / `is_default`) — NEVER the double-`@property` (T3 fixes it first so the serializer may read it safely).

### T3 — the `is_active` double-`@property` fix (Finding B, RED-first)

- RED: a unit test reading `UserOrganisation().is_active` — raises `TypeError` today → GREEN after removing the duplicate decorator (the property keeps its semantics: `accepted_at is not None`).
- The new serializer (T2) consumes the now-working property — the fix is ON the sprint's own surface, not speculative.

### T4 — the BCRS hint wiring (Finding C, RED-first)

- RED (vitest): `expect(checkbox).toHaveAccessibleDescription(/GST-exempt/i)` — fails today (no association) → GREEN after `aria-describedby={`line-${index+1}-bcrs-hint`}` lands on the checkbox (the hint element already carries the matching id).

### T5 — the gates + the corpus bump + the docs batch

- pytest full suite (RED-first batches move the count: the membership service/endpoint tests + the is_active unit + any guard test) — run ×2 at the end.
- vitest (799 + 1) · tsc 0 · eslint 0 · e2e:full 56/56 (unchanged — no browser surface this sprint; the members UI is the registered P88 item) · mobile-nav 17/17 + translate re-proven POST-change (the standing ask — the TWENTY-FOURTH consecutive verdict) · mypy ratchet (the new files must type clean; ratchet may only shrink) · ruff 0 on touched files · the corpus-truth gate: manifest bump + the six surfaces in the SAME commit · `.env.example` sweep · npm/pip audit · the screenshots (canonical capture pair, session 194 → 648-655) · the docs batch: the API guide (the new endpoints + the invite/accept/revoke journeys + the can_manage_users note), DEPLOYMENT (the §16 revision + the new surface), README/CLAUDE/PAD/AGENTS status surfaces, both posters, the sandbox-setup skill (this session's experience), worklog + session_194 + the P87 report.

## 3. What this plan deliberately does NOT do (the honest scope)

- **The members-management UI** (the frontend surface for invite/revoke): registered for the P88-class sprint — the API surface + its contracts come first (the P86 pattern: the API seam, then the affordance).
- **Email-token invitations for unregistered users** (delivery, tokens, expiry): a product feature beyond the register's item — the invite model here is "grant an existing user".
- **The SECURITY DEFINER read functions**: still deferred (the P85 rationale holds — build them when a surface motivates them; the members surface does not need them: all reads are org-scoped RLS reads).
- **The F-13 heavy remainder** (git-lfs / archive branch / submodule): the third rail — registered, not executed.
- **The N+1 perf batch** (Finding D): the perf-debt register, P88+.

## 4. The validation record (pre-execution, this session)

- The full P86 baseline reproduced on the freshly-built host BEFORE any change: pytest **1333/1333** · vitest **799/799** (97 files) · tsc 0 · eslint 0 · **e2e:full 56/56** · **mobile-nav 17/17 + translate PASS** (first-run — the standing ask; the twenty-fourth consecutive no-Tailwind-bug verdict will be re-proven POST-change) · mypy **630/823 ratchet OK** · the p83 probe **9/9** · the `.env.example` sweep **zero drift** — no live defect in the gate matrix.
- Finding A verified live: the mutation-site census (2 sites), the middleware's accepted-only gate, `get_user_organisations`'s accepted-only filter, the RLS policy set on `core.user_organisation`, the invitation columns on the model, the P85 seam's invalidation trio waiting for consumers.
- Finding B verified live: the `TypeError` reproduced by direct execution (`'property' object is not callable`); zero consumers confirmed by grep (production + tests).
- Finding C verified live: the checkbox JSX carries no `aria-describedby`; the hint id exists unreferenced; the test asserted text presence only.
- The URL conventions read in full (org-scoped prefix `api/v1/{org_id}/`, the auth namespace for non-scoped routes); the permission-class pattern (`HasOrgPermission.permission_field`); the list-envelope convention; the typed-exception shapes.

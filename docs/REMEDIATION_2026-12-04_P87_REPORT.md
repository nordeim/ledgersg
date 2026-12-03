# LedgerSG — Remediation Report P87: The Membership-Management Endpoints (the Invite/Accept/Revoke/Role-Change Surface — the B-9 Window Closed at the Revoke Site) + the On-Surface Model Hygiene + the BCRS Hint Wiring

**Date executed:** 2026-12-04 (session 193/194) · **Base:** `16dad9ae` (main)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-04_P87.md` · **Session log:** `docs/session_194.md`
**The findings:** the P86 deferred register's first item (**the invite/revoke endpoints — the product feature**) — re-verified live this session (the P85 mutation-site census still held); PLUS two NEW audit finds (**the `UserOrganisation.is_active` doubled `@property`** — any read raised `TypeError`, verified live; **the P86 BCRS toggle's unwired `aria-describedby`**).

## 1. The verified findings

### Finding A — no membership-management surface existed (the register's own item)

The only production `UserOrganisation` writes were the org-creation create (`organisation_service.py:288`) and the `is_default` flag update (`views/auth.py:377`) — the P85 invalidation trio had **zero real consumers**, so the registered B-9 window (a revoked member keeping access up to the 300s cache TTL) could not be closed by construction. The design constraint verified live: org-scoped routes require ACCEPTED membership (the middleware's `verify_membership` gate filters `accepted_at`), so the accept surface must live on the NON-org-scoped auth namespace.

### Finding B — the doubled `@property` on `UserOrganisation.is_active` (new, Verified live)

`apps/core/models/user_organisation.py` stacked `@property` twice — any instance read raised `TypeError: 'property' object is not callable` (executed RED). Zero consumers pre-P87 (dead code — the P69 dead-contract sweep's blind spot: the property form), sitting directly on this sprint's target surface.

### Finding C — the P86 BCRS toggle's `aria-describedby` was never wired (new, Verified)

The P86 plan's own spec called for `aria-describedby` the hint; the implementation rendered the hint with an id nothing referenced. The P86 vitest assertion checked text presence only.

## 2. The executed remediation (TDD RED-first)

- **T1 — the service seam** (`apps/core/services/membership_service.py`): `invite_member` (an existing user by `email__iexact`; a PENDING membership with `invited_by`; typed guards `user_not_found` 404 / `already_member` 409 / `role_not_in_org` 400), `accept_membership` (only the invited member, idempotent), **`revoke_membership` (the last-Owner guard; THE B-9 closer — the cached-True dies at the revoke site)**, `change_member_role` (the same guards) — **every mutation carries the P85 `invalidate` seam**.
- **T2 — the six endpoints**: the org-scoped members surface (`GET /api/v1/{org_id}/members/` roster incl. pending · `POST .../members/` invite · `PATCH .../members/{id}/` role change · `DELETE .../members/{id}/` revoke — `can_manage_users`-gated via the NEW `CanManageUsers` permission class, the Role model's own flag finally consumed) + the member's own non-org-scoped pair (`GET /api/v1/auth/invitations/` my pending · `POST .../accept/` — the verified constraint). The `MembershipSerializer` (roster row with the invitation state, `is_active` via the fixed property). The last-Owner guard: an org can never strand itself ownerless (typed 400 `last_owner` on revoke AND on role change).
- **T3 — the `is_active` fix**: the duplicate decorator removed; the property now reads `accepted_at is not None` (RED: `TypeError` on 3 test shapes → GREEN).
- **T4 — the BCRS hint wiring**: `aria-describedby={`line-${index+1}-bcrs-hint`}` on the checkbox (RED: `toHaveAccessibleDescription` → GREEN; the P86 plan's spec completed).

## 3. The gate (post-change, every number executed)

pytest **1367P/0F/0S ×2** (1333 + the 34-test P87 batch: 17 service + 14 endpoint + 3 property) · vitest **800/800** (799 + the hint-association spec; 97 files) · tsc 0 · eslint 0 · ruff 0 on touched files · mypy **630/823 — the ratchet HELD** (the new files typed clean: the service signatures, the view annotations, the QuerySet/serializer generics; zero net growth) · **e2e:full 56/56** (unchanged — no browser surface this sprint) · mobile-nav **17/17 + translate PASS** — the TWENTY-FOURTH consecutive sprint, NO TailwindCSS v4 bug (re-proven POST-change) · the corpus-truth gate **4/4** (the manifest + the six surfaces moved together: **1367 · 800 · 56 = 15+41 · badge 2223**) · the p83 probe 9/9 · the `.env.example` sweep zero drift (no new env vars) · npm audit 0 · pip-audit 0 · the runbook truth gate 5/5 (the P87 counts written, the floor rule green) · 8 screenshots (656-663) DOM-truth asserted + pixel-verified via the canonical pair.

## 4. The deferred register (honest)

**P88+**: the members-management UI (the frontend surface — the API seam + contracts shipped this sprint); the email-token invitations for unregistered users (delivery, tokens, expiry — the documented invite-model boundary); the SECURITY DEFINER read functions (the SQL sprint — now motivated by the membership surface); the N+1 perf batch (the audit sweep's registered notes: the payment-void recompute, the dashboard cash-position, the invoicing status counts); the standing F-13 remainder (git-lfs / archive branch / submodule — the third-rail class, not executed).

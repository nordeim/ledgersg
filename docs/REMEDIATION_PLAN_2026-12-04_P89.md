# LedgerSG Remediation Plan P89: The Email-Token Invitations for Unregistered Users (the Registered Invite-Model Boundary Closure) + The N+1 Perf Batch (the P87 Sweep's Registered Notes)

**Date:** 2026-12-04 (session 197/198)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-04_P88.md` (executed at `0c24574b`, pushed; the user's `649419af` added session_197 — the P88 transcript)
**Inputs validated this session:** the P88 deferred register's primary item — **the email-token invitations for unregistered users** — re-verified against the live tree (the P87 invite service raises typed `user_not_found` for any email without an account, `membership_service.py:137-140`; the P88 e2e spec itself PINS the 404 — the contract this sprint replaces), PLUS **the N+1 perf batch** (the P87 plan's registered notes, all three re-verified live this session: the payment-void recompute, the dashboard cash-position, the invoicing status counts). The SECURITY DEFINER read functions stay REGISTERED with the honest P88 rationale (below); the standing F-13 remainder (git-lfs / archive-branch / skills-submodule) stays third-railed.

## 1. The findings (verified live, this session)

### Finding A — the invite model excludes unregistered users (the register's own item)

`invite_member` (P87) resolves the email to an EXISTING `AppUser` and raises typed `user_not_found` otherwise — the documented boundary: "grant an existing user access; email-token invitations for unregistered users (delivery, tokens, expiry) are a registered future product feature". The consequence in the product: a manager inviting a colleague who has no LedgerSG account receives an error instead of an invitation. The P88 UI surfaced the typed error inline (`user_not_found`) — the contract this sprint deliberately REPLACES (the plan's own open decision, resolved below).

### Finding B — the N+1 trio (the P87 sweep's registered notes, re-verified live)

1. **The payment-void recompute** — `apps/banking/services/payment_service.py:526-549`: after the allocations are deleted, the per-document loop re-derives `amount_paid` with ONE `PaymentAllocation.objects.filter(document=document)` SUM **per document** — O(N) queries where 1 grouped aggregate would do (the P29 doctrine's exact disease, on the void path).
2. **The dashboard cash-position** — `apps/reporting/services/dashboard_service.py:339-377` (`calculate_cash_on_hand`): per bank-account loop, TWO aggregates (received + made) **per account** — O(2N) queries; the return value only ever needs the org-wide totals.
3. **The invoicing status counts** — `apps/invoicing/views.py:510-550` (`DocumentSummaryView.get`): per-status COUNT loop + per-type COUNT loop (~10-12 queries) + a **Python-side SUM over a queryset** (`sum(doc.total_incl for doc in outstanding)` — an unaggregated full-table walk materialised row-by-row).

All three: the response bytes are correct (pinned by existing tests) — the cost is invisible to the byte-level contract. The P29 doctrine applies: query-count gates RED-first, the fixes at the service/view seam.

### Finding C — the standing probes (re-verified at baseline this session)

The full P88 baseline reproduced on this host BEFORE any change: pytest **1376/1376 ×2** (37.5s + 64.2s) · vitest **831/831** (100 files) · tsc 0 · eslint 0 · mypy ratchet **630/823 OK** · p83 probe **9/9** · the `.env.example` sweep zero drift · npm audit 0 + pip-audit 0 · e2e:full + mobile-nav 17/17 + translate re-proven (in-flight at plan time, to be re-proven POST-change — the standing ask). No live defect — the sprint's targets are the register items, not regressions.

### Finding D — the SECURITY DEFINER read functions: honestly STILL unmotivated (deferred again)

Re-verified live this session: **no API endpoint reads `audit.event_log`** (the only references are `AuditEventLog.emit` — the P65 definer WRITER — plus model/test files); all membership reads (the P87/P88 roster, invitations, roles list) are org-scoped RLS reads via the ORM. The P85/P87/P88 rationale holds unchanged: a per-table read-function migration is migration-weight surface area with zero current consumers. Additionally verified live this session: the runtime DB role (`DB_USER=ledgersg`) is a SUPERUSER on this sandbox host — RLS is defense-in-depth against query bugs here, with `ledgersg_app` as the RLS-subject boundary (the F-07 documented architectural limit, unchanged). **Registered, deliberately not built this sprint.**

### Finding E — the live design constraint verified for the claim flow

The claim surface must live on the **auth namespace** (`/api/v1/auth/...`): the tenant middleware skips auth-surface paths (`tenant_context.py:172-177`), so the claimer's requests run with NULL org context — the same constraint that forced the P87 accept endpoint onto the auth surface. Verified live: the P87 accept UPDATE and the auth-surface reads work under the runtime connection (the superuser role); the new table's RLS policies mirror `core.user_organisation`'s §17b shape regardless (the SQL-First discipline — every tenant table carries the pattern; the schema is the contract for hosts that run the app as the RLS-subject role).

## 2. The plan (TDD, RED-first)

### T1 — the `core.email_invitation` table (SQL-First §20, v1.2.5)

A new idempotent DDL section in `apps/backend/database_schema.sql` (the §19 precedent — safe to apply to any v1.2.4 database in place):

- Columns: `id UUID PK`, `org_id UUID NOT NULL → core.organisation ON DELETE CASCADE`, `email VARCHAR(254) NOT NULL` (stored lowercased), `role_id UUID NOT NULL → core.role ON DELETE RESTRICT`, `token_hash CHAR(64) NOT NULL UNIQUE` (sha256 hex of the single-use token), `invited_by UUID → core.app_user`, `invited_at TIMESTAMPTZ NOT NULL DEFAULT NOW()`, `expires_at TIMESTAMPTZ NOT NULL`, `accepted_at TIMESTAMPTZ`, `accepted_by UUID → core.app_user`, `revoked_at TIMESTAMPTZ`, `created_at/updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()`.
- Partial unique index: `UNIQUE (org_id, email) WHERE accepted_at IS NULL AND revoked_at IS NULL` (one outstanding invitation per email per org; re-inviting after a claim/withdraw is a fresh row).
- Index on `email` (the claim-time lookup is by token, but the roster/withdraw walks are org-scoped; the email index serves the inviter's duplicate guard).
- RLS: enable + force + the §17b policy set (SELECT: `current_org_id() IS NULL OR org_id = current_org_id()` — the pre-context read for the auth surface; INSERT/UPDATE/DELETE: org-scoped).
- The Django model `EmailInvitation` (`apps/core/models/email_invitation.py`, `managed=False`, `db_table = 'core"."email_invitation'` — the `user_organisation.py` pattern), registered in `apps/core/models/__init__.py`; the schema-conformance gate (`tests/invariants/test_schema_conformance.py`) picks it up automatically (model columns must exist in the live schema — the drift gate).
- The DDL applied to BOTH live databases (`ledgersg_dev` + `test_ledgersg_dev`) via psql as the superuser (the SQL-First contract; the test DB persists under `--reuse-db`).

### T2 — the service: `apps/core/services/email_invitation_service.py`

The invite dispatch happens at the P87 service's boundary; the new module owns the unregistered path:

- `invite_unregistered(org, invited_by, email, role_id) -> EmailInvitation` — guards (typed, the P87 vocabulary): the role must belong to the org or be a system role (reuse `_load_role`); no outstanding invitation for `(org, email)` → `DuplicateResource` (409, code `invitation_already_sent`); no existing membership for that email (the caller dispatches existing users to the P87 path first — the guard is belt-and-braces). Creates the row: `token = secrets.token_urlsafe(32)` (the capability, delivered by email ONLY — never returned to the inviter), `token_hash = sha256(token)`, `expires_at = now + 7 days` (the module constant). Sends the email (the console backend in dev/test; `DEFAULT_FROM_EMAIL`; a plain-text template `core/email/invitation_email.txt` — the invoice-email task's `render_to_string` convention): subject `You're invited to join {org.name} on LedgerSG`, body with the claim link `{INVITATION_WEB_URL}/register?email={email}&token={token}`. Logs the structured invite line.
- `claim(token, user) -> UserOrganisation` — the hash lookup, then the typed guards in order: not found (404 `invitation_not_found`); revoked (400 `invitation_revoked`); expired (400 `invitation_expired`); already accepted (409 `invitation_already_claimed`); the authenticated user's email (lowercased) ≠ the invitation's email (403 `email_mismatch` — the identity binding that makes the token matter: registration has no email verification, so email-match alone would be claimable by a squatter; the token proves receipt). Creates the `UserOrganisation` (accepted state — the token IS the acceptance proof; `invited_by` recorded, `invited_at` carried), marks the invitation claimed (single-use), carries the P85 invalidation seam (`invalidate(user.id, org.id)` — the grant site, the org-creation precedent), logs.
- `withdraw(org, invitation_id)` — the inviter's affordance: `revoked_at = now` (typed 404 on a foreign id — `_load_invitation` scoped to the org).
- `list_outstanding(org)` — the org's unclaimed + unrevoked + unexpired invitations (the roster envelope's new array).
- The new settings seam: `INVITATION_WEB_URL` (read via decouple config in `config/settings/base.py`, default `http://localhost:3000`) — the ONLY new env var this sprint; `.env.example` gains the key (the env sweep's standing contract: a code-read key must exist in the template), the live `apps/backend/.env` gains the dev value.

### T3 — the endpoints (views + URLs, the P87/P88 surface extended)

- `POST /api/v1/{org_id}/members/` — the dispatch: an existing user → the P87 path byte-identical (membership pending row, 201 `MembershipSerializer`); an unregistered email → `invite_unregistered` → 201 with `{"kind": "email_invitation", "email", "role": {…}, "invited_at", "expires_at", "invited_by"}` (the discriminated payload; the P87 response shape stays untouched — the key-level test assertions hold). CanManageUsers-gated (unchanged). The typed `user_not_found` code becomes unreachable by design (documented in the API guide addendum).
- `GET /api/v1/{org_id}/members/` — the roster envelope gains `pending_invitations: [ … ]` (additive; `count` still counts memberships — the email invitations are a separate array, the P87 assertions hold).
- `DELETE /api/v1/{org_id}/members/invitations/{invitation_id}/` — withdraw (CanManageUsers-gated; 204; typed 404 on a foreign/claimed invitation).
- `POST /api/v1/auth/email-invitations/claim/` — the claimer's surface (auth namespace — Finding E): payload `{"token"}`, `IsAuthenticated`, returns the same membership summary shape as the P87 accept endpoint.
- The pytest batch RED-first (`tests/core/test_email_invitations_p89.py` — service contracts ~14 tests; `tests/core/test_email_invitation_endpoints_p89.py` — the dispatch/envelope/withdraw/claim + the guard matrix ~12 tests; the P87 `test_invite_unknown_email_is_typed_404` is REPLACED by the new dispatch contract — the obsolete assertion is deleted, its replacement pins the 201 email-invitation shape).

### T4 — the N+1 batch (the P29 doctrine: fixes at the seam, gates RED-first)

`tests/integration/test_n1_batch_query_counts_p89.py` — three gates, each with a fixture that carries MORE rows than the bounded-query pin (the P29 `detail_fx` convention) so the multiplication is visible in the RED run:

1. **payment-void recompute**: one grouped `PaymentAllocation.objects.filter(document_id__in=…).values("document_id").annotate(total=Sum("allocated_amount"))` AFTER the allocation delete (run after, not before — the delete removes this payment's rows); the per-document status recompute stays in Python on the already-locked rows; `save(update_fields=…)`. Gate: the void's SELECT count is bounded and document-count-independent. Counter-pin: the recomputed `amount_paid`/`status` per document stay byte-identical (the existing response tests + the gate's own row assertions).
2. **cash-position**: `BankAccount … aggregate(Sum("opening_balance"))` (active accounts only) + ONE received-aggregate + ONE made-aggregate over `Payment` filtered by `bank_account__org_id` + `bank_account__is_active=True` + `is_voided=False` (the original per-account semantics preserved exactly — inactive accounts excluded, voided excluded). Gate: 3 queries, account-count-independent. Counter-pin: `money()` output identical.
3. **DocumentSummaryView**: `values("status").annotate(count=Count("*"))` + `values("document_type").annotate(count=Count("*"))` + `aggregate(Sum("total_incl"))` on the outstanding filter + the overdue COUNT — 4-5 queries total (was ~12 + a Python-side walk). Gate: the view's query count ≤ 5. Counter-pin: the response body stays byte-identical (`str(quantize)` included).

### T5 — the frontend hooks + api-client seams (RED-first)

- `api-client.ts`: `endpoints.members.invitation(orgId, id)` (the withdraw DELETE), `endpoints.invitations.claim = "/api/v1/auth/email-invitations/claim/"` (+ the endpoint-test rows).
- `use-members.ts`: `EmailInvitationRow` (the backend contract), the members-envelope type gains `pending_invitations`, `useWithdrawInvitation(orgId)` (invalidates `[orgId, "members"]`), `useClaimInvitation()` (posts `{token}` → invalidates `["invitations"]` + calls `refreshOrganisations()` — the P88 accept-hook convention), and `useInviteMember`'s success toast discriminates the payload (`kind === "email_invitation"` → "Email invitation sent to {email} — they can register from the link in their inbox").
- The vitest batch (RED-first, the P88 file extended): the withdraw URL/invalidation contract, the claim URL/payload/refresh contract, the invite's discriminated toast.

### T6 — the MembersCard: the outstanding email invitations surface (RED-first)

Below the membership roster, the email-invitation rows (visible to every member — the roster posture): email, role, an **Emailed** state badge, the expiry date, and — `can_manage_users`-gated — a **Withdraw** button with the same confirm-dialog pattern. The invite form itself is unchanged except: the `user_not_found` inline error is gone (unreachable by design — the new typed errors `already_invited` etc. still surface inline). The vitest batch extends: the invitation rows render, the withdraw flow, the gating, the empty state.

### T7 — the register page: the invite-link claim journey (RED-first)

`/register?email={email}&token={token}` — the link from the invitation email: the email input prefills from the query param (`useSearchParams`); after a successful `register()`, the token is claimed (`useClaimInvitation`) → on success the toast + `refreshOrganisations()` (the org list picks the org up — the P88 auth-provider fix) → route to `/dashboard`; on a typed claim failure (expired / revoked / already claimed / mismatch) the error surfaces as the page's Alert and the journey falls back to the standard org-creation route (the account exists either way). A small vitest batch pins the param reading, the claim call, and the error surfacing.

### T8 — the e2e round-trips (backend-gated, the p10 doctrine)

`apps/web/e2e/email-invitations.spec.ts` (3 specs, `E2E_API_URL`-gated; **no financial rows**):

1. **The invite-unregistered row** — invite an unregistered email via the UI → the Emailed row renders → withdraw via the UI → gone (self-cleaning; zero membership rows — the surface under test).
2. **The full claim journey** — invite `p89-{ts}@example.com` via the API → read the console-backend delivery from the dev-server log (`E2E_BACKEND_LOG`, default `/tmp/backend.log` — the canonical daemonize location; the email is the real delivery channel) → extract the claim link → navigate → the register page shows the prefilled email → register → the claim fires → the switcher lists the org → the roster shows the new ACTIVE row → cleanup: revoke via the API.
3. **The revoked-token path** — withdraw the invitation, then claim with the token from the email → the typed error surfaces on the register page (zero memberships).

The P88 `members.spec.ts` typed-`user_not_found` test is REPLACED by the new dispatch contract (the unregistered invite now succeeds — the row renders; the same file's other three journeys unchanged).

### T9 — the gates + the corpus bump + the docs batch

- The full gate POST-change: pytest ×2 · vitest · tsc 0 · eslint 0 · ruff 0 on touched files · the mypy ratchet (new files typed clean; may only shrink) · e2e:full · **mobile-nav 17/17 + translate re-proven POST-change** (the standing ask — the TWENTY-SIXTH consecutive verdict) · the p83 probe · the env sweep (one deliberate new key — `INVITATION_WEB_URL` in the template; the sweep's zero-drift contract now includes it) · npm audit + pip-audit.
- The corpus-truth bump: `scripts/status_manifest.json` → backend 1376+~29 · web_unit 831+~20 · e2e 60+3 → badge recomputed; the six surfaces move in the SAME commit.
- The screenshots: the canonical pair, session 198 → 688-695 (DOM-truth asserted + pixel-verified).
- The docs batch: the four governing headers (CLAUDE 2.87.0 / SKILL 2.71.0 / PAD 3.76.0 / AGENTS P89 status), the README (the P89 milestone + corpus surfaces + badge), the API guide 3.23.0 + the P89 addendum (the dispatch contract, the claim endpoint, the envelope's `pending_invitations`, the `user_not_found` retirement), DEPLOYMENT §16 P89 revision (the schema §20 step in the fresh-host path + the INVITATION_WEB_URL knob), both posters (the counts + the membership journey now includes email invitations), the sandbox-setup runbook (the P89 counts + the e2e's log-reading convention), the `.env.example` (+INVITATION_WEB_URL, the sweep re-verified), worklog + session_198 + the P89 report.

## 3. What this plan deliberately does NOT do (the honest scope)

- **The SECURITY DEFINER read functions** — deferred again with the live re-verification (Finding D): no consumer exists (no endpoint reads `audit.event_log`; membership reads are org-scoped RLS reads); the per-table read-function migration is speculative surface area until a read consumer motivates it. The register keeps it; the F-07 architectural limit stays documented.
- **Email delivery beyond the console backend** — the sandbox has no SMTP; dev/test delivery is the console backend (stdout → the daemonize log — the e2e reads the real channel). Production SMTP wiring stays the DEPLOYMENT.md knob story.
- **The F-13 heavy remainder** (git-lfs / archive branch / skills submodule) — the third rail; registered, not executed.
- **An invitations UI for the inviter beyond the roster rows** — the outstanding invitations render in the Members card (the roster posture); no separate page.
- **A login-page token carryover** — the claim surface is the REGISTER journey (the invitation exists only for emails with no account at invite time; the already-registered recipient is the documented edge — the owner withdraws and re-invites as the existing-user flow).

## 4. The validation record (pre-execution, this session)

- The full P88 baseline reproduced BEFORE any change (Finding C's matrix — every number executed above; e2e:full + mobile-nav to re-proven POST-change).
- Finding A verified: the P87 service's `user_not_found` raise read in full; the P88 e2e's typed-404 test read in full (the contract being replaced).
- Finding B verified: all three sites read in full (`payment_service.py:480-557`, `dashboard_service.py:315-394`, `invoicing/views.py:480-559`); the P29 query-count gate convention read in full (the `CaptureQueriesContext` + fixture pattern).
- Finding D verified live: the audit-log read-consumer grep (zero endpoint reads); the runtime role's superuser status probed directly in the dev DB; the RLS policy set + FORCE flags read from `pg_policy`/`pg_class`.
- Finding E verified live: the middleware's auth-surface skip list read in full; the §17b policy shape read from the live DB; the P87 accept flow's auth-surface UPDATE probed as the runtime role (passes).
- The conventions read in full: `membership_service.py` + `members.py` (the guards/vocabulary), `organisation.py` serializers (the MembershipSerializer/InviteMemberSerializer contracts), `urls/auth.py` + `urls/__init__.py` (the wiring), `database_schema.sql` §17b/§18/§19 (the DDL-section discipline), `user_organisation.py` (the model-mapping pattern), `test_schema_conformance.py` (the drift gate), `exceptions.py` (the typed-error hierarchy), the invoice-email task (the EmailMultiAlternatives + `render_to_string` convention), `use-members.ts` + `members-card.tsx` + `register/page.tsx` + `auth-provider.tsx` (the frontend surfaces), the P87/P88 endpoint test files (the fixture + assertion patterns), `members.spec.ts` (the e2e patterns), the members/roles vitest batches (the mock patterns), the corpus manifest + the drift gate + the capture script (the standing conventions).
